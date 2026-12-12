"""Tests for .github/scripts/scan-locally.sh (spec 0014, R11 and F13).

    python3 scripts/run-tests.py

Each test makes a throwaway repository standing in for the main checkout,
with a state root beside it, holding a copy of scan-locally.sh and stubs in
place of install-scanner.sh and security-scan.sh, and runs it as a session
would, reading its exit status, what it printed and its log. Needs bash 4.4
or later (on a Mac, Homebrew's).
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}

# The stub scan exits with the status the test names for each tool, and
# says which tool and mode it was given.
# The stub install fails, as a hash mismatch would, for a tool named in
# STUB_INSTALL_FAILS.
INSTALL = ('#!/bin/sh\ncase " $STUB_INSTALL_FAILS " in *" $1 "*) '
           'echo "install-scanner: hash mismatch for $1" >&2; exit 1 ;; esac\necho "installed $1"\n')
SCAN = ('#!/bin/sh\necho "scanned $1 $2"\n'
        'eval "s=\\${STUB_STATUS_$(echo "$1" | tr - _):-0}"\nexit "$s"\n')


def find_bash() -> str:
    for candidate in [shutil.which("bash"), "/opt/homebrew/bin/bash", "/usr/local/bin/bash", "/bin/bash"]:
        if not candidate or not Path(candidate).exists():
            continue
        out = subprocess.run([candidate, "-c", "echo ${BASH_VERSINFO[0]} ${BASH_VERSINFO[1]}"],
                             capture_output=True, text=True).stdout.split()
        if out and (int(out[0]), int(out[1])) >= (4, 4):
            return candidate
    raise AssertionError("needs bash 4.4 or later")


class ScanLocallyTest(unittest.TestCase):
    def setUp(self):
        self.bash = find_bash()
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.main = self.tmp / "website"
        scripts = self.main / ".github" / "scripts"
        scripts.mkdir(parents=True)
        shutil.copy2(REPO / ".github/scripts/scan-locally.sh", scripts / "scan-locally.sh")
        for name, text in (("install-scanner.sh", INSTALL), ("security-scan.sh", SCAN)):
            (scripts / name).write_text(text)
            (scripts / name).chmod(0o755)
        subprocess.run(["git", "init", "-q", str(self.main)], check=True, env={**os.environ, **GIT_ENV})
        self.logs = self.main / ".claude" / "state" / "logs"
        self.logs.mkdir(parents=True)
        self.state = self.tmp / "website-state"
        self.state.mkdir()
        # A python3.12 for the Python tools' branch; the stub install never runs it.
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        (self.bin / "python3.12").write_text("#!/bin/sh\nexit 0\n")
        (self.bin / "python3.12").chmod(0o755)

    def tearDown(self):
        self._tmp.cleanup()

    def run_scan(self, *args: str, **statuses: int) -> subprocess.CompletedProcess:
        env = {**os.environ, **GIT_ENV, "AAFA_SCAN_CACHE": str(self.tmp / "cache"),
               "PATH": f"{self.bin}:{os.environ['PATH']}"}
        env.update({f"STUB_STATUS_{tool}": str(s) for tool, s in statuses.items()})
        return subprocess.run([self.bash, str(self.main / ".github/scripts/scan-locally.sh"), *args],
                              cwd=self.main, capture_output=True, text=True, env=env, timeout=60)

    def lines(self, text: str) -> list[str]:
        return [line for line in text.splitlines() if line.strip()]

    def test_every_tool_runs_after_one_fails_and_the_worst_status_wins(self):
        log = self.logs / "scans.log"
        p = self.run_scan("exiftool", "bandit", "report", "--log", str(log), exiftool=2)
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        for out in (p.stdout, log.read_text()):
            self.assertIn("scanned exiftool report", out)
            self.assertIn("scanned bandit report", out)
            self.assertIn("== scan-locally: exiftool exit 2", out)
            self.assertIn("== scan-locally: bandit exit 0", out)
            self.assertEqual(self.lines(out)[-1], "WORK COMPLETE: scan-locally exit 2")
        self.assertEqual(self.lines(p.stdout), self.lines(log.read_text()))

    def test_both_passing_give_0(self):
        log = self.state / "scans.log"
        p = self.run_scan("exiftool", "bandit", "--log", str(log))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("scanned exiftool gate", p.stdout)   # the mode defaults to gate
        self.assertIn("scanned bandit gate", p.stdout)
        self.assertEqual(self.lines(p.stdout)[-1], "WORK COMPLETE: scan-locally exit 0")
        self.assertEqual(self.lines(log.read_text())[-1], "WORK COMPLETE: scan-locally exit 0")

    def test_a_finding_and_a_failure_give_2_and_a_finding_alone_1(self):
        p = self.run_scan("bandit", "exiftool", bandit=1, exiftool=2)
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertEqual(self.lines(p.stdout)[-1], "WORK COMPLETE: scan-locally exit 2")
        p = self.run_scan("bandit", "exiftool", bandit=1)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertEqual(self.lines(p.stdout)[-1], "WORK COMPLETE: scan-locally exit 1")

    def test_a_failed_install_fails_that_tool_without_scanning_and_the_others_run(self):
        for tool in ("exiftool", "bandit"):   # both kinds of install
            with self.subTest(tool=tool):
                other = "bandit" if tool == "exiftool" else "exiftool"
                env_before = os.environ.get("STUB_INSTALL_FAILS")
                os.environ["STUB_INSTALL_FAILS"] = tool
                try:
                    p = self.run_scan(tool, other)
                finally:
                    if env_before is None:
                        del os.environ["STUB_INSTALL_FAILS"]
                    else:
                        os.environ["STUB_INSTALL_FAILS"] = env_before
                self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
                self.assertIn(f"hash mismatch for {tool}", p.stdout)
                self.assertNotIn(f"scanned {tool} gate", p.stdout)
                self.assertIn(f"== scan-locally: {tool} exit 2", p.stdout)
                self.assertIn(f"scanned {other} gate", p.stdout)
                self.assertIn(f"== scan-locally: {other} exit 0", p.stdout)
                self.assertEqual(self.lines(p.stdout)[-1], "WORK COMPLETE: scan-locally exit 2")

    def test_a_reader_that_goes_early_stops_nothing_and_the_log_ends_with_the_marker(self):
        log = self.logs / "scans.log"
        env = {**os.environ, **GIT_ENV, "AAFA_SCAN_CACHE": str(self.tmp / "cache"),
               "PATH": f"{self.bin}:{os.environ['PATH']}", "STUB_STATUS_bandit": "1"}
        scan = subprocess.Popen([self.bash, str(self.main / ".github/scripts/scan-locally.sh"),
                                 "exiftool", "bandit", "--log", str(log)],
                                cwd=self.main, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
        self.assertEqual(len(scan.stdout.read(1)), 1)
        scan.stdout.close()   # the reader goes, as `| head -c1` would
        self.assertEqual(scan.wait(timeout=60), 1)
        text = log.read_text()
        self.assertIn("scanned exiftool gate", text)
        self.assertIn("== scan-locally: exiftool exit 0", text)
        self.assertIn("scanned bandit gate", text)
        self.assertIn("== scan-locally: bandit exit 1", text)
        self.assertEqual(self.lines(text)[-1], "WORK COMPLETE: scan-locally exit 1")

    def test_a_tool_it_doesnt_install_fails_and_the_others_run(self):
        p = self.run_scan("shellcheck", "exiftool")
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("shellcheck is pinned as a Linux x86-64 build", p.stdout)
        self.assertIn("== scan-locally: shellcheck exit 2", p.stdout)
        self.assertIn("scanned exiftool gate", p.stdout)
        self.assertIn("== scan-locally: exiftool exit 0", p.stdout)
        self.assertEqual(self.lines(p.stdout)[-1], "WORK COMPLETE: scan-locally exit 2")

    def test_a_log_not_allowed_is_refused_before_any_scan(self):
        old = self.logs / "old.log"
        old.write_text("old\n")
        for log, reason in ((self.tmp / "elsewhere.log", "isn't under"), (old, "is there already")):
            with self.subTest(log=log):
                p = self.run_scan("exiftool", "--log", str(log))
                self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
                self.assertIn(reason, p.stderr)
                self.assertNotIn("scanned", p.stdout)
                self.assertEqual(self.lines(p.stdout)[-1], "WORK COMPLETE: scan-locally exit 2")
        self.assertFalse((self.tmp / "elsewhere.log").exists())
        self.assertEqual(old.read_text(), "old\n")

    def test_usage_errors_end_with_the_marker(self):
        for args in ((), ("gate",), ("exiftool", "gate", "bandit"), ("exiftool", "--log")):
            with self.subTest(args=args):
                p = self.run_scan(*args)
                self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
                self.assertIn("scan-locally.sh:", p.stderr)
                self.assertNotIn("scanned", p.stdout)
                self.assertEqual(self.lines(p.stdout)[-1], "WORK COMPLETE: scan-locally exit 2")


if __name__ == "__main__":
    unittest.main()
