"""Tests for scripts/run-tests.py (spec 0014, R9 and F11).

    python3 scripts/run-tests.py

Each test makes a throwaway checkout holding a copy of the runner (with
the two scripts it loads) and stub test modules, runs the runner there as a
session or CI would, and reads its exit status, what it printed and its
log. The check of the lowest Python version is run in this process, with
the version stubbed.
"""

import contextlib
import importlib.util
import io
import os
import shutil
import time
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = ("run-tests.py", "run-logged.py", "pr-state.py")
GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}

PASSING = """import unittest
class T(unittest.TestCase):
    def test_one(self):
        self.assertTrue(True)
    def test_two(self):
        self.assertTrue(True)
"""
FAILING = """import unittest
class T(unittest.TestCase):
    def test_fails(self):
        self.assertEqual(1, 2, "the failure the stub makes")
"""
NO_TESTS = "x = 1\n"
# What Python 3.9.6 does for a module with no tests: "Ran 0 tests", "OK", exit 0.
NO_TESTS_EXIT_0 = """import os, sys
sys.stderr.write("\\n----------------------------------------------------------------------\\n"
                 "Ran 0 tests in 0.000s\\n\\nOK\\n")
sys.stderr.flush()
os._exit(0)
"""
SLEEPS = """import time, unittest
class T(unittest.TestCase):
    def test_sleeps(self):
        time.sleep(60)
"""


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True,
                          env={**os.environ, **GIT_ENV}).stdout


class Checkout:
    def __init__(self, tmp: Path, modules: dict[str, str]):
        self.top = tmp / "website"
        (self.top / "scripts" / "tests").mkdir(parents=True)
        for name in SCRIPTS:
            shutil.copy2(REPO / "scripts" / name, self.top / "scripts" / name)
        for name, text in modules.items():
            (self.top / "scripts" / "tests" / f"{name}.py").write_text(text)
        git(self.top, "init", "-q")
        git(self.top, "add", "-A")
        git(self.top, "commit", "-q", "-m", "stubs")
        self.logs = self.top / ".claude" / "state" / "logs"
        self.logs.mkdir(parents=True)
        self.state = tmp / "website-state"
        self.state.mkdir()

    def run(self, *args: str, env: dict | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.top / "scripts" / "run-tests.py"), *args],
                              cwd=cwd or self.top, capture_output=True, text=True,
                              env={**os.environ, **GIT_ENV, **(env or {})}, timeout=120)


class RunTestsTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def checkout(self, modules: dict[str, str]) -> Checkout:
        return Checkout(self.tmp, modules)

    def assertMarkerLast(self, out: str, status: int) -> None:
        lines = [line for line in out.splitlines() if line.strip()]
        self.assertEqual(lines[-1], f"WORK COMPLETE: run-tests exit {status}", out)
        self.assertEqual(sum(line.startswith("WORK COMPLETE:") for line in lines), 1, out)

    def test_passing_modules_give_0(self):
        c = self.checkout({"test_a": PASSING, "test_b": PASSING})
        p = c.run()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("test_a: exit 0, ran 2 tests", p.stdout)
        self.assertIn("test_b: exit 0, ran 2 tests", p.stdout)
        self.assertIn("all 2 modules passed", p.stdout)
        self.assertMarkerLast(p.stdout, 0)

    def test_a_failing_module_gives_1_and_its_output(self):
        c = self.checkout({"test_a": PASSING, "test_b": FAILING})
        p = c.run()
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("test_a: exit 0, ran 2 tests", p.stdout)
        self.assertIn("test_b: exit 1, ran 1 tests: failed", p.stdout)
        self.assertIn("the failure the stub makes", p.stdout)
        self.assertIn("1 of 2 modules failed: test_b", p.stdout)
        self.assertMarkerLast(p.stdout, 1)

    def test_a_module_that_runs_no_tests_gives_1_whatever_it_exits(self):
        for stub, name in ((NO_TESTS, "exits 5 in newer Pythons"), (NO_TESTS_EXIT_0, "exits 0")):
            with self.subTest(name=name):
                tmp = self.tmp / name.replace(" ", "-")
                tmp.mkdir()
                c = Checkout(tmp, {"test_a": PASSING, "test_none": stub})
                p = c.run()
                self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
                self.assertRegex(p.stdout, r"test_none: exit \d+, ran 0 tests: failed")
                self.assertIn("1 of 2 modules failed: test_none", p.stdout)
                self.assertMarkerLast(p.stdout, 1)

    def test_the_modules_run_with_the_runners_own_interpreter(self):
        seen = self.tmp / "seen"
        flag = self.tmp / "stub-python-ran"
        module = (f"import sys, unittest\nopen({str(seen)!r}, 'w').write(sys.executable)\n" + PASSING)
        c = self.checkout({"test_a": module})
        stub = self.tmp / "bin"
        stub.mkdir()
        (stub / "python3").write_text(f"#!/bin/sh\ntouch {flag}\nexit 1\n")
        (stub / "python3").chmod(0o755)
        p = c.run(env={"PATH": f"{stub}:{os.environ['PATH']}"})
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertFalse(flag.exists(), "the python3 first on PATH ran")
        self.assertEqual(os.path.realpath(seen.read_text()), os.path.realpath(sys.executable))
        self.assertMarkerLast(p.stdout, 0)

    def test_no_modules_gives_2(self):
        c = self.checkout({"helper": PASSING})
        p = c.run()
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("can't run: no modules scripts/tests/test_*.py", p.stdout)
        self.assertMarkerLast(p.stdout, 2)

    def test_an_older_python_gives_2_before_anything_runs(self):
        spec = importlib.util.spec_from_file_location("run_tests", REPO / "scripts" / "run-tests.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        out = io.StringIO()
        with mock.patch.object(sys, "version_info", (3, 11, 9, "final", 0)), \
                mock.patch.object(module, "run_all", side_effect=AssertionError("ran the tests")), \
                contextlib.redirect_stdout(out):
            status = module.main([])
        self.assertEqual(status, 2, out.getvalue())
        self.assertIn("needs Python 3.12 or later; this is 3.11.9", out.getvalue())
        self.assertMarkerLast(out.getvalue(), 2)

    def test_a_module_past_its_time_is_stopped_and_failed(self):
        c = self.checkout({"test_a": PASSING, "test_slow": SLEEPS})
        p = c.run("--timeout", "2")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("test_slow: stopped after 2 seconds: failed", p.stdout)
        self.assertIn("test_a: exit 0, ran 2 tests", p.stdout)
        self.assertMarkerLast(p.stdout, 1)

    def test_a_copy_runs_from_outside_any_checkout(self):
        where = self.tmp / "where"
        module = ("import os, subprocess, unittest\n"
                  f"open({str(where)!r}, 'a').write(os.getcwd() + '\\n')\n"
                  "class T(unittest.TestCase):\n"
                  "    def test_outside(self):\n"
                  "        r = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True)\n"
                  "        self.assertNotEqual(r.returncode, 0, 'the copy is in a checkout')\n"
                  "    def test_version(self):\n"
                  "        import scripts.tests.marker as m\n"
                  "        self.assertEqual(m.VERSION, 'committed')\n")
        c = self.checkout({"test_a": module, "marker": "VERSION = 'committed'\n"})
        # A change in the working tree shows in a copy of the working tree,
        # not in a copy of the commit.
        (c.top / "scripts" / "tests" / "marker.py").write_text("VERSION = 'changed'\n")
        p = c.run("--copy", "HEAD")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("a copy of the tracked files at HEAD", p.stdout)
        self.assertMarkerLast(p.stdout, 0)
        p = c.run("--copy")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("a copy of the tracked files at the working tree", p.stdout)
        self.assertIn("'changed' != 'committed'", p.stdout)
        self.assertMarkerLast(p.stdout, 1)
        for line in where.read_text().splitlines():
            self.assertFalse(Path(line).resolve().is_relative_to(c.top.resolve()), line)

    def test_a_copy_of_a_commit_that_isnt_there_gives_2(self):
        c = self.checkout({"test_a": PASSING})
        p = c.run("--copy", "no-such-commit")
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("no-such-commit isn't a commit here", p.stdout)
        self.assertMarkerLast(p.stdout, 2)

    def test_the_log_holds_what_was_printed(self):
        c = self.checkout({"test_a": PASSING})
        log = c.state / "tests.log"
        p = c.run("--log", str(log))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(log.read_text(), p.stdout)
        self.assertMarkerLast(log.read_text(), 0)

    def test_its_own_status_when_its_output_is_closed_early(self):
        # A reader that takes one byte and goes (`| head -c1`): the runner
        # must still exit with its own status, and the log still end with
        # the marker, not exit 120 from the interpreter's flush at exit.
        for modules, status in (({"test_a": PASSING}, 0), ({"test_a": PASSING, "test_b": FAILING}, 1)):
            with self.subTest(status=status):
                c = Checkout(Path(tempfile.mkdtemp(dir=self.tmp)), modules)
                log = c.state / "tests.log"
                runner = subprocess.Popen(
                    [sys.executable, str(c.top / "scripts" / "run-tests.py"), "--log", str(log)],
                    cwd=c.top, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                    env={**os.environ, **GIT_ENV})
                self.assertEqual(len(runner.stdout.read(1)), 1)
                runner.stdout.close()
                self.assertEqual(runner.wait(timeout=120), status)
                self.assertMarkerLast(log.read_text(), status)

    def test_an_interrupt_stops_the_module_and_ends_with_the_marker(self):
        # Ctrl-C reaches the runner's process group, not the module's own
        # session: the runner passes it on, stops, and ends with the marker.
        started = self.tmp / "started"
        sleeper = ("import pathlib, time, unittest\n"
                   "class T(unittest.TestCase):\n"
                   "    def test_sleeps(self):\n"
                   f"        pathlib.Path({str(started)!r}).write_text('x')\n"
                   "        time.sleep(60)\n")
        c = self.checkout({"test_a": PASSING, "test_b": sleeper, "test_c": PASSING})
        log = c.state / "tests.log"
        runner = subprocess.Popen(
            [sys.executable, str(c.top / "scripts" / "run-tests.py"), "--log", str(log)],
            cwd=c.top, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            env={**os.environ, **GIT_ENV}, start_new_session=True)
        deadline = time.monotonic() + 60
        while not started.exists():   # test_b is running from here
            self.assertIsNone(runner.poll())
            self.assertLess(time.monotonic(), deadline)
            time.sleep(0.1)
        os.killpg(runner.pid, signal.SIGINT)
        output, _ = runner.communicate(timeout=30)
        shown = output.decode()
        self.assertEqual(runner.returncode, 130, shown)
        text = log.read_text()
        self.assertIn("test_b: stopped by signal 2: failed", text)
        self.assertNotIn("test_c", text)
        self.assertNotIn("Traceback", shown)
        self.assertMarkerLast(text, 130)
        self.assertMarkerLast(shown, 130)

    def test_a_log_not_allowed_gives_2_and_writes_nothing(self):
        c = self.checkout({"test_a": PASSING})
        old = c.logs / "old.log"
        old.write_text("old\n")
        for log, reason in ((self.tmp / "elsewhere.log", "isn't under"), (old, "is there already")):
            with self.subTest(log=log):
                p = c.run("--log", str(log))
                self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
                self.assertIn(reason, p.stdout)
                self.assertNotIn("test_a:", p.stdout)
                self.assertMarkerLast(p.stdout, 2)
        self.assertFalse((self.tmp / "elsewhere.log").exists())
        self.assertEqual(old.read_text(), "old\n")


if __name__ == "__main__":
    unittest.main()
