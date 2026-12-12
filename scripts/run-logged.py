#!/usr/bin/env python3
"""Run one long command where it can be watched, and mark its end.

    python3 -I scripts/run-logged.py <name> <log> -- <command> [<argument>...]

Spec 0014, R7. Runs the command, its standard output and error shown and
written to the log as they come, and when it ends writes, to both, a last
line `WORK COMPLETE: <name> exit <status>`, the end marker, then exits with
the command's status. Only the end of the whole job writes that line, so a
watcher (or a person) can tell the end from a step's own "done" or
"exit 0" (CLAUDE.md's lesson "Watch a command of several steps by what its
last step writes"); `scripts/progress.py`'s tick reads it (R13).

- `<name>` is letters, digits, `.`, `_` and `-` only.
- `<log>` must not exist yet (an old log's marker would read as this run's
  end), and must be under the main checkout's `.claude/state/logs/` or
  the state root beside it (`<parent>/<name>-state/`, spec 0013, R4),
  each found from the folder the wrapper runs in, as
  `scripts/pr-state.py` finds them, and compared with links resolved.
  Its folder must be there already: nothing is made but the log itself.
- A command that can't be started gives the marker with exit 127, and the
  wrapper exits 2.
- While the command runs, the wrapper ignores the interrupt and hang-up
  signals, which reach the command through the process group they share
  (Ctrl-C, or a Terminal tab closed), and passes on a terminate signal
  sent to the wrapper alone. A command ended by a signal gives 128 plus
  the signal's number, and the wrapper exits with that. When the terminal
  has gone, the output and the marker still go to the log.
- A refusal (a name or log not allowed) writes nothing and exits 1; a
  wrapper that can't find the main checkout exits 2.

The scripts that write the marker themselves (`scripts/run-tests.py`,
R9, and `.github/scripts/scan-locally.sh`, R11) are never run through the
wrapper, so a log holds one marker. `allowed_log` and `open_new_log` are
used by `scripts/run-tests.py` too, so the two agree on where a log may go.
"""

from __future__ import annotations

import importlib.util
import os
import re
import signal
import subprocess
import sys
from pathlib import Path

NAME = re.compile(r"[A-Za-z0-9._-]+")
MARKER = "WORK COMPLETE: {name} exit {status}"


class Refused(Exception):
    """Exit 1, writing nothing."""


class CantLook(Exception):
    """Exit 2."""


def _pr_state():
    """`scripts/pr-state.py`, loaded by its path (the scripts run with -I)."""
    path = Path(__file__).resolve().parent / "pr-state.py"
    spec = importlib.util.spec_from_file_location("pr_state", path)
    if spec is None or spec.loader is None:
        raise CantLook("can't load scripts/pr-state.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def shown(text: object) -> str:
    """Any path under the home folder as ~/..., never in full."""
    home = str(Path.home())
    text = str(text)
    return text.replace(home, "~") if home and home != "/" else text


def log_places(cwd: Path) -> list[Path]:
    """The folders a log may be under, links resolved."""
    pr_state = _pr_state()
    try:
        main = pr_state.main_checkout(cwd)
    except pr_state.CantLook as error:
        raise CantLook(str(error)) from None
    return [(main / ".claude" / "state" / "logs").resolve(),
            pr_state.state_root_path(main).resolve()]


def allowed_log(log: str, cwd: Path) -> Path:
    """The log's absolute path, once it is shown to be new and in a place allowed."""
    path = Path(log)
    if not path.is_absolute():
        path = cwd / path
    if os.path.lexists(path):
        raise Refused(f"the log {path} is there already: give a new one, so an old marker can't read as this run's end")
    folder = path.parent
    try:
        folder = folder.resolve(strict=True)
    except OSError:
        raise Refused(f"the log's folder {path.parent} isn't there") from None
    if not folder.is_dir():
        raise Refused(f"the log's folder {path.parent} isn't a folder")
    places = log_places(cwd)
    if not any(folder == place or folder.is_relative_to(place) for place in places):
        raise Refused(f"the log {path} isn't under the main checkout's .claude/state/logs/ or the state root")
    return folder / path.name


def open_new_log(path: Path):
    """Open the log for writing, failing if it appeared since it was checked."""
    try:
        return open(path, "xb")
    except FileExistsError:
        raise Refused(f"the log {path} is there already") from None
    except OSError as error:
        raise CantLook(f"can't make the log {path} ({type(error).__name__})") from None


class Out:
    """Writes to the terminal while it is there, and to the log always."""

    def __init__(self, log):
        self.log = log
        self.terminal = True
        self.last = b"\n"

    def write(self, data: bytes) -> None:
        if not data:
            return
        self.last = data[-1:]
        self.log.write(data)
        self.log.flush()
        if self.terminal:
            try:
                sys.stdout.buffer.write(data)
                sys.stdout.buffer.flush()
            except (OSError, ValueError):   # the terminal has gone: the log goes on
                self.terminal = False
                # Point standard output at nothing, so the interpreter's own
                # flush of what is left at exit can't fail (it exits 120 then).
                try:
                    devnull = os.open(os.devnull, os.O_WRONLY)
                    os.dup2(devnull, sys.stdout.fileno())
                    os.close(devnull)
                except (OSError, ValueError):
                    pass

    def marker(self, name: str, status: int) -> None:
        if self.last != b"\n":
            self.write(b"\n")
        self.write((MARKER.format(name=name, status=status) + "\n").encode())


def status_of(returncode: int) -> int:
    return 128 - returncode if returncode < 0 else returncode


def run(name: str, log: Path, command: list[str]) -> int:
    child: subprocess.Popen | None = None
    pending_term = False

    def ignore(signum, frame):  # the command gets these through its process group
        pass

    def pass_on_term(signum, frame):
        nonlocal pending_term
        if child is not None and child.poll() is None:
            child.send_signal(signal.SIGTERM)
        else:
            pending_term = True

    # Handlers, not SIG_IGN: a caught signal is reset to its default when the
    # command is executed, where an ignored one would be inherited.
    signal.signal(signal.SIGINT, ignore)
    signal.signal(signal.SIGHUP, ignore)
    signal.signal(signal.SIGTERM, pass_on_term)
    with open_new_log(log) as handle:
        out = Out(handle)
        try:
            child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
        except (OSError, ValueError) as error:
            out.write(f"run-logged: couldn't start {shown(command[0])} ({type(error).__name__})\n".encode())
            out.marker(name, 127)
            return 2
        if pending_term:
            child.send_signal(signal.SIGTERM)
        assert child.stdout is not None
        fd = child.stdout.fileno()
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            out.write(chunk)
        status = status_of(child.wait())
        out.marker(name, status)
    return status


def parse(argv: list[str]) -> tuple[str, str, list[str]]:
    if len(argv) < 4 or argv[2] != "--":
        raise Refused("usage: run-logged.py <name> <log> -- <command> [<argument>...]")
    name, log, command = argv[0], argv[1], argv[3:]
    if not NAME.fullmatch(name):
        raise Refused(f"the name {name!r} may hold only letters, digits, '.', '_' and '-'")
    return name, log, command


def main(argv: list[str] | None = None) -> int:
    try:
        name, log, command = parse(sys.argv[1:] if argv is None else argv)
        path = allowed_log(log, Path.cwd())
        return run(name, path, command)
    except Refused as error:
        print(f"run-logged: {shown(error)}", file=sys.stderr)
        return 1
    except CantLook as error:
        print(f"run-logged: can't look: {shown(error)}", file=sys.stderr)
        return 2
    except Exception as error:  # any other failure: only its type, which holds no path
        print(f"run-logged: can't look: failed unexpectedly ({type(error).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
