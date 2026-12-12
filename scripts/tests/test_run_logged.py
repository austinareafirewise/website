"""Tests for scripts/run-logged.py (spec 0014, R7 and F8).

    python3 scripts/run-tests.py

Each test makes a throwaway git repository standing in for the main
checkout, with its `.claude/state/logs/` and a state root beside it, and
runs the wrapper there as a session would, reading its exit status, what
it showed and what it wrote to the log.
"""

import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "run-logged.py"
GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


class Checkout:
    def __init__(self, tmp: Path):
        self.main = tmp / "website"
        self.main.mkdir()
        subprocess.run(["git", "init", "-q", str(self.main)], check=True, env={**os.environ, **GIT_ENV})
        self.logs = self.main / ".claude" / "state" / "logs"
        self.logs.mkdir(parents=True)
        self.state = tmp / "website-state"
        (self.state / "work").mkdir(parents=True)

    def run(self, *args: str, **kwargs) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=self.main,
                              capture_output=True, env={**os.environ, **GIT_ENV}, **kwargs)


PY = sys.executable


class RunLoggedTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.c = Checkout(self.tmp)

    def tearDown(self):
        self._tmp.cleanup()

    def last_line(self, path: Path) -> str:
        return [line for line in path.read_text().splitlines() if line.strip()][-1]

    def test_a_passing_command_ends_with_the_marker(self):
        log = self.c.logs / "pass.log"
        p = self.c.run("pass", str(log), "--", PY, "-c", "print('one'); print('two')")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(log.read_text(), "one\ntwo\nWORK COMPLETE: pass exit 0\n")
        self.assertEqual(p.stdout.decode(), log.read_text())   # what was shown is what was logged

    def test_a_failing_command_gives_its_status(self):
        log = self.c.state / "work" / "fail.log"
        p = self.c.run("fail.1", str(log), "--", PY, "-c",
                       "import sys; sys.stderr.write('bad'); sys.exit(3)")
        self.assertEqual(p.returncode, 3, p.stderr)
        # Standard error is shown and logged too; a last line without its
        # newline is ended before the marker.
        self.assertEqual(log.read_text(), "bad\nWORK COMPLETE: fail.1 exit 3\n")
        self.assertEqual(p.stdout.decode(), log.read_text())

    def test_a_command_that_cant_be_started_gives_127_and_exit_2(self):
        log = self.c.logs / "none.log"
        p = self.c.run("none", str(log), "--", str(self.tmp / "no-such-command"))
        self.assertEqual(p.returncode, 2, p.stderr)
        self.assertEqual(self.last_line(log), "WORK COMPLETE: none exit 127")
        self.assertIn("couldn't start", log.read_text())
        self.assertEqual(p.stdout.decode(), log.read_text())

    def test_an_interrupt_to_the_process_group_gives_130(self):
        # As Ctrl-C does: the signal goes to the whole process group, the
        # wrapper ignores it and the command ends by it (F8).
        log = self.c.logs / "int.log"
        p = subprocess.Popen([sys.executable, "-I", str(SCRIPT), "int", str(log), "--",
                              "/bin/sh", "-c", "echo started; exec sleep 30"],
                             cwd=self.c.main, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             start_new_session=True, env={**os.environ, **GIT_ENV})
        self.wait_for(log, "started")
        os.killpg(p.pid, signal.SIGINT)
        out, err = p.communicate(timeout=20)
        self.assertEqual(p.returncode, 130, err)
        self.assertEqual(self.last_line(log), "WORK COMPLETE: int exit 130")
        self.assertEqual(out.decode(), log.read_text())

    def test_a_terminate_signal_to_the_wrapper_alone_is_passed_on(self):
        log = self.c.logs / "term.log"
        p = subprocess.Popen([sys.executable, "-I", str(SCRIPT), "term", str(log), "--",
                              "/bin/sh", "-c", "echo started; exec sleep 30"],
                             cwd=self.c.main, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             start_new_session=True, env={**os.environ, **GIT_ENV})
        self.wait_for(log, "started")
        p.send_signal(signal.SIGTERM)
        out, err = p.communicate(timeout=20)
        self.assertEqual(p.returncode, 128 + signal.SIGTERM, err)
        self.assertEqual(self.last_line(log), f"WORK COMPLETE: term exit {128 + signal.SIGTERM}")

    def test_the_marker_still_reaches_the_log_when_the_terminal_has_gone(self):
        log = self.c.logs / "gone.log"
        read, write = os.pipe()
        os.close(read)   # nothing reads what the wrapper shows
        try:
            p = subprocess.run([sys.executable, "-I", str(SCRIPT), "gone", str(log), "--",
                                PY, "-c", "print('x' * 100000)"],
                               cwd=self.c.main, stdout=write, stderr=subprocess.PIPE,
                               env={**os.environ, **GIT_ENV}, timeout=30)
        finally:
            os.close(write)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.last_line(log), "WORK COMPLETE: gone exit 0")
        self.assertIn("x" * 100000, log.read_text())

    def wait_for(self, log: Path, text: str) -> None:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            # The wrapper sets its signal handlers before it starts the
            # command, so once the command's output is in the log they are set.
            if log.exists() and text in log.read_text():
                return
            time.sleep(0.05)
        self.fail(f"{text!r} never reached the log")

    # --- refusals, writing nothing ---

    def assertRefused(self, p: subprocess.CompletedProcess, reason: str) -> None:
        self.assertEqual(p.returncode, 1, p.stderr)
        self.assertEqual(p.stdout, b"")
        self.assertIn(reason, p.stderr.decode())

    def test_an_existing_log_is_refused(self):
        log = self.c.logs / "old.log"
        log.write_text("old run\nWORK COMPLETE: old exit 0\n")
        p = self.c.run("new", str(log), "--", PY, "-c", "print('ran')")
        self.assertRefused(p, "is there already")
        self.assertEqual(log.read_text(), "old run\nWORK COMPLETE: old exit 0\n")

    def test_a_log_elsewhere_is_refused(self):
        for log in (self.tmp / "elsewhere.log", self.c.main / "x.log",
                    self.c.main / ".claude" / "state" / "x.log"):
            with self.subTest(log=log):
                p = self.c.run("x", str(log), "--", PY, "-c", "print('ran')")
                self.assertRefused(p, "isn't under the main checkout's .claude/state/logs/ or the state root")
                self.assertFalse(log.exists())

    def test_a_link_out_of_an_allowed_place_is_refused(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        (self.c.logs / "link").symlink_to(outside)
        p = self.c.run("x", str(self.c.logs / "link" / "x.log"), "--", PY, "-c", "print('ran')")
        self.assertRefused(p, "isn't under")
        self.assertEqual(list(outside.iterdir()), [])

    def test_a_relative_log_in_an_allowed_place_is_accepted(self):
        p = self.c.run("rel", ".claude/state/logs/rel.log", "--", PY, "-c", "print('ran')")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual((self.c.logs / "rel.log").read_text(), "ran\nWORK COMPLETE: rel exit 0\n")

    def test_a_name_with_other_characters_is_refused(self):
        for name in ("a b", "a/b", "x:y", "", "é"):
            with self.subTest(name=name):
                log = self.c.logs / "n.log"
                p = self.c.run(name, str(log), "--", PY, "-c", "print('ran')")
                self.assertRefused(p, "may hold only letters, digits")
                self.assertFalse(log.exists())

    def test_without_the_separator_it_is_refused(self):
        p = self.c.run("x", str(self.c.logs / "s.log"), PY, "-c", "print('ran')")
        self.assertRefused(p, "usage: run-logged.py")
        self.assertFalse((self.c.logs / "s.log").exists())

    def test_outside_a_checkout_it_cant_look(self):
        bare = self.tmp / "bare"
        bare.mkdir()
        p = subprocess.run([sys.executable, "-I", str(SCRIPT), "x", str(bare / "x.log"), "--", PY, "-c", "1"],
                           cwd=bare, capture_output=True, env={**os.environ, **GIT_ENV, "GIT_CEILING_DIRECTORIES": str(self.tmp)})
        self.assertEqual(p.returncode, 2, p.stderr)
        self.assertIn("can't look", p.stderr.decode())
        self.assertFalse((bare / "x.log").exists())


if __name__ == "__main__":
    unittest.main()
