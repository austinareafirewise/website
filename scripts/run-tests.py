#!/usr/bin/env python3
"""Run the scripts' tests, the one way they are run, locally and in CI.

    python3 scripts/run-tests.py [--copy [<commit>]] [--log <path>] [--timeout <seconds>]

Spec 0014, R9 (TODO.md, T157 and T150). Runs every module
`scripts/tests/test_*.py` of the checkout this script is in, one at a
time, each as `<this interpreter> -m unittest scripts.tests.<module>`,
from the top of the checkout: the interpreter that runs this script, never
the `python3` first on PATH, so the version checked below is the version
the tests run on.

- `--copy [<commit>]` runs them instead from a copy of the files git
  tracks, at the commit given or, without one, as they are in the working
  tree, made under a temporary folder outside any checkout, so a test that
  passes only because of where it runs is caught (CLAUDE.md's lesson "A
  test can pass only because of where it runs"). The copy is removed
  afterwards.
- `--log <path>` writes what is printed to a new log too, under the main
  checkout's `.claude/state/logs/` or the state root, as
  `scripts/run-logged.py` allows (spec 0014, R7). Never run this script
  through that wrapper: it writes the end marker itself.
- `--timeout <seconds>` changes the time each module is given (below).

It prints each module's name, exit status and count of tests run, and the
output of each module that failed, and ends with the end marker,
`WORK COMPLETE: run-tests exit <status>`, as its last line in every case.
A module passes only when it exits 0 and its `Ran <n> tests` line gives
more than 0: only Python 3.13 and later exit 5 when no test ran (3.9.6
exits 0 with `OK`; CLAUDE.md's lesson). A module still running after its
time is stopped, with everything it started, and counted failed (spec
0014, F11).

Exits 0 when every module passed; 1 when any failed or ran no tests; 2
when it couldn't run them (a Python older than the lowest version below,
no modules found, a copy that failed, a log not allowed).
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

# The lowest Python the scripts and their tests need (spec 0014, R9; T150).
# Stated here once; docs/this-repository.md names it, and the Script tests
# workflow runs on it.
LOWEST_PYTHON = (3, 12)

# Each module's time. The slowest module took 58 seconds on the
# maintainer's computer on 2026-12-11 (scripts/tests/test_scan_needed.py;
# the next, test_pr_state.py, 41); ten times that leaves room for a slower
# runner and a loaded machine.
MODULE_TIMEOUT = 600

TOP = Path(__file__).resolve().parents[1]
MARKER = "WORK COMPLETE: run-tests exit {status}"
RAN = re.compile(r"^Ran (\d+) tests? in ", re.M)
GIT_CONFIG = {"GIT_CONFIG_COUNT": "2",
              "GIT_CONFIG_KEY_0": "color.ui", "GIT_CONFIG_VALUE_0": "never",
              "GIT_CONFIG_KEY_1": "core.quotePath", "GIT_CONFIG_VALUE_1": "false"}


class CantRun(Exception):
    """Exit 2."""


def shown(text: object) -> str:
    home = str(Path.home())
    text = str(text)
    return text.replace(home, "~") if home and home != "/" else text


def run_logged():
    """`scripts/run-logged.py`, for where a log may go."""
    spec = importlib.util.spec_from_file_location("run_logged", TOP / "scripts" / "run-logged.py")
    if spec is None or spec.loader is None:
        raise CantRun("can't load scripts/run-logged.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Out:
    def __init__(self):
        self.log = None
        self.terminal = True

    def say(self, text: str = "") -> None:
        line = shown(text) + "\n"
        if self.terminal:
            try:
                sys.stdout.write(line)
                sys.stdout.flush()
            except (OSError, ValueError):   # the reader has gone: the log goes on
                self.terminal = False
                # Point standard output at nothing, so the interpreter's own
                # flush of what is left at exit can't fail: it would exit 120
                # in place of the runner's status (CLAUDE.md's lesson).
                try:
                    devnull = os.open(os.devnull, os.O_WRONLY)
                    os.dup2(devnull, sys.stdout.fileno())
                    os.close(devnull)
                except (OSError, ValueError):
                    pass
        if self.log is not None:
            self.log.write(line.encode())
            self.log.flush()


def git(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    env = {**os.environ, **GIT_CONFIG}
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(name, None)
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=False, env=env)


def make_copy(commit: str | None, into: Path) -> Path:
    """A copy of the tracked files, at the commit or as in the working tree."""
    dest = into / "checkout"
    dest.mkdir()
    if commit is not None:
        sha = git("rev-parse", "--verify", "-q", f"{commit}^{{commit}}", cwd=TOP)
        if sha.returncode != 0:
            raise CantRun(f"{commit} isn't a commit here")
        archive = into / "files.tar"
        with open(archive, "wb") as f:
            made = subprocess.run(["git", "archive", "--format=tar", sha.stdout.decode().strip()],
                                  cwd=TOP, stdout=f, stderr=subprocess.PIPE, check=False,
                                  env={**os.environ, **GIT_CONFIG})
        if made.returncode != 0:
            raise CantRun("git archive failed")
        with tarfile.open(archive) as tar:
            tar.extractall(dest, filter="data")
    else:
        listed = git("ls-files", "-z", cwd=TOP)
        if listed.returncode != 0:
            raise CantRun("git couldn't list the tracked files")
        for name in listed.stdout.decode().split("\0"):
            if not name:
                continue
            source = TOP / name
            target = dest / name
            if not os.path.lexists(source):   # deleted in the working tree
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_symlink():
                os.symlink(os.readlink(source), target)
            else:
                shutil.copy2(source, target)
    inside = git("rev-parse", "--show-toplevel", cwd=dest)
    if inside.returncode == 0:
        raise CantRun("the copy is inside a git checkout, so it would show nothing")
    return dest


class Interrupted(Exception):
    """The run was stopped by a signal (Ctrl-C, a closed tab, a terminate)."""

    def __init__(self, number: int):
        super().__init__(number)
        self.number = number


STOPPED: list[int] = []                       # the signal that stopped the run, once one has
RUNNING: list[subprocess.Popen] = []          # the module running now, if any


def stop(number: int, _frame) -> None:
    """A signal handler: remember the signal and pass it on to the module.

    Each module runs in a session of its own (so a module past its time can
    be stopped with everything it started), out of reach of the terminal's
    signals; this passes them on, so a Ctrl-C or a closed tab stops the
    module too, rather than leaving it running after the runner has gone.
    """
    if not STOPPED:
        STOPPED.append(number)
    for process in RUNNING:
        try:
            os.killpg(process.pid, number)
        except (ProcessLookupError, PermissionError):
            pass


def run_module(top: Path, module: str, timeout: float) -> tuple[int | None, int, str, float]:
    """Exit status (None when stopped), tests run, output, seconds."""
    start = time.monotonic()
    if STOPPED:
        raise Interrupted(STOPPED[0])
    process = subprocess.Popen([sys.executable, "-m", "unittest", f"scripts.tests.{module}"],
                               cwd=top, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               start_new_session=True)
    RUNNING.append(process)
    try:
        return finish_module(process, timeout, start)
    finally:
        RUNNING.remove(process)


def finish_module(process: subprocess.Popen, timeout: float, start: float) -> tuple[int | None, int, str, float]:
    try:
        output, _ = process.communicate(timeout=timeout)
        status: int | None = process.returncode
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)   # it and everything it started
        except ProcessLookupError:
            pass
        output, _ = process.communicate()
        status = None
    text = output.decode(errors="replace")
    found = RAN.findall(text)
    ran = int(found[-1]) if found else 0
    return status, ran, text, time.monotonic() - start


def run_all(top: Path, timeout: float, out: Out) -> int:
    modules = sorted(p.stem for p in (top / "scripts" / "tests").glob("test_*.py"))
    if not modules:
        raise CantRun(f"no modules scripts/tests/test_*.py in {top}")
    out.say(f"run-tests: {len(modules)} modules, with Python {sys.version.split()[0]} ({sys.executable}), in {top}")
    failed = []
    for module in modules:
        status, ran, text, seconds = run_module(top, module, timeout)
        if STOPPED:
            out.say(f"{module}: stopped by signal {STOPPED[0]}: failed")
            raise Interrupted(STOPPED[0])
        if status is None:
            verdict = f"stopped after {timeout:g} seconds: failed"
        elif status != 0:
            verdict = f"exit {status}, ran {ran} tests: failed"
        elif ran == 0:
            verdict = "exit 0, ran 0 tests: failed, no test ran"
        else:
            verdict = f"exit 0, ran {ran} tests"
        ok = status == 0 and ran > 0
        if not ok:
            failed.append(module)
            for line in text.rstrip("\n").splitlines():
                out.say(f"    {line}")
        out.say(f"{module}: {verdict} ({seconds:.1f}s)")
    if failed:
        out.say(f"run-tests: {len(failed)} of {len(modules)} modules failed: {', '.join(failed)}")
        return 1
    out.say(f"run-tests: all {len(modules)} modules passed")
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Run the scripts' tests (spec 0014, R9).")
    p.add_argument("--copy", nargs="?", const="", default=None, metavar="COMMIT",
                   help="run from a copy of the tracked files, at COMMIT or as in the working tree")
    p.add_argument("--log", help="a new log under .claude/state/logs/ or the state root")
    p.add_argument("--timeout", type=float, default=MODULE_TIMEOUT, help="seconds each module is given")
    return p


def main(argv: list[str] | None = None) -> int:
    out = Out()
    status = 2
    try:
        if sys.version_info[:2] < LOWEST_PYTHON:
            raise CantRun(f"needs Python {'.'.join(map(str, LOWEST_PYTHON))} or later; "
                          f"this is {'.'.join(map(str, sys.version_info[:3]))}")
        try:
            a = parser().parse_args(argv)
        except SystemExit as error:   # argparse has printed the usage
            if not error.code:
                return 0               # --help: nothing was run
            raise CantRun("bad arguments (see the usage above)") from None
        if a.timeout <= 0:
            raise CantRun("--timeout must be more than 0")
        if a.log is not None:
            logged = run_logged()
            try:
                path = logged.allowed_log(a.log, Path.cwd())
                out.log = logged.open_new_log(path)
            except (logged.Refused, logged.CantLook) as error:
                raise CantRun(f"log: {error}") from None
        if a.copy is None:
            status = run_all(TOP, a.timeout, out)
        else:
            with tempfile.TemporaryDirectory(prefix="run-tests-") as tmp:
                try:
                    top = make_copy(a.copy or None, Path(tmp))
                except OSError as error:
                    raise CantRun(f"the copy failed ({type(error).__name__})") from None
                out.say(f"run-tests: a copy of the tracked files at {a.copy or 'the working tree'}")
                status = run_all(top, a.timeout, out)
    except CantRun as error:
        out.say(f"run-tests: can't run: {error}")
        status = 2
    except Interrupted as error:
        out.say(f"run-tests: stopped by signal {error.number}")
        status = 128 + error.number
    except Exception as error:  # only the type: its text can hold a path
        out.say(f"run-tests: can't run: failed unexpectedly ({type(error).__name__})")
        status = 2
    out.say(MARKER.format(status=status))
    if out.log is not None:
        out.log.close()
    return status


if __name__ == "__main__":
    for _number in (signal.SIGINT, signal.SIGHUP, signal.SIGTERM):
        signal.signal(_number, stop)
    sys.exit(main())
