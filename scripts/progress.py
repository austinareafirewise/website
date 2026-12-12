#!/usr/bin/env python3
"""Keep the progress tables, their watch lists, the tick and the dashboard.

    python3 -I scripts/progress.py [--dir <work>] start [--previous <name>] <title>
    python3 -I scripts/progress.py [--dir <work>] add <work> <time so far> <state> <estimate>
    python3 -I scripts/progress.py [--dir <work>] step <text>
    python3 -I scripts/progress.py [--dir <work>] retitle <title>
    python3 -I scripts/progress.py [--dir <work>] watch <kind> <field>...
    python3 -I scripts/progress.py [--dir <work>] unwatch <file or number>
    python3 -I scripts/progress.py usage < <lines: limit TAB used TAB resets>
    python3 -I scripts/progress.py tick

Spec 0011, R5 and R6 (as amended for spec 0013), and spec 0013, R4 and
R11. Each table is `progress.md` in a state folder: without `--dir`, the
coordinating session's, the main checkout's own `.claude/state/`; with
it, a pull request's, `<work>/` in the state root beside the main
checkout, `<parent>/<name>-state/`, where `pull-requests.tsv` is too
(spec 0013, R4). Nothing here makes the state root: one missing is
"couldn't look" for `--dir`, and the tick prints that for it each minute
and goes on over `.claude/state/` (spec 0013, F33). Until 2026-12-11 a
pull request's folder was `.claude/state/<work>/`, which a worktree
session can't write with its Edit and Write tools (spec 0013, F34). The
main checkout is the parent folder of
`git rev-parse --path-format=absolute --git-common-dir`, never
`--show-toplevel`, which in a worktree gives the worktree, whose own
`.claude/state/` is a stale copy the desktop app made (spec 0013, R4).

`start` begins a piece of work's table, keeping the previous one as
`progress-<name>.md`; in the coordinating session's folder it is refused
while `pull-requests.tsv` lists a pull request and the table is there,
since that table carries every session's rows (spec 0014, R15); `add`
adds a row, newest first, stamping the Clock from the local clock; `step`
adds a row for a step of the session's own (its Work cell `own step`) and
records the step and when it started in the folder's `progress.step`
(spec 0014, R16); `retitle` rewrites line 1 only; `watch` and `unwatch`
are the only way the folder's `watching.txt` changes, and `watch fork`
takes a state file in the folder's own state folder and paths inside the
checkout the fork works in, refusing any other (spec 0014, R17); `usage`
writes the coordinating session's `.claude/state/usage.md` from lines
`<limit><TAB><used><TAB><resets>` on its standard input (spec 0014, R15);
`tick` runs until stopped, one on the computer: every 10 seconds it adds a
row for each piece of work a folder lists (or, with nothing listed, for
the session's last own step) when that folder has had no row for 50
seconds, flags a line whose state hasn't changed in its last three rows
(spec 0014, R13), copies each pull request's new rows into the
coordinating session's table (spec 0014, R15), prints a line for each
open pull request each minute and a line whenever a piece of work's state
changes, and rewrites `.claude/state/dashboard.md`, the one view of the
open pull requests, with the account's usage under it. The tick never
takes a line off a watch list: a line whose work has written the end
marker (`WORK COMPLETE: ...`, spec 0014, R7) gets an "ended" state, for
the session to check and `unwatch`.

Exit status: 0 done; 1 refused, with a message naming what is wrong, and
no file changed; 2 couldn't look (not in a git checkout, no state
folder or state root, `pull-requests.tsv` unreadable), naming only what
it couldn't read, or the error's type for anything unexpected. The tick runs until
stopped and exits 0 then.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import dataclasses
import errno
import fcntl
import hashlib
import json
import os
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Callable, Iterator

TITLE_PREFIX = "# Progress: "
HEADER = "| Clock | Work | Time so far | State | Estimate |"
RULE = "| --- | --- | --- | --- | --- |"
DASHBOARD_TITLE = "# Dashboard"
DASHBOARD_HEADER = "| Branch | PR | Stage | Work running | Last row |"
DASHBOARD_RULE = "| --- | --- | --- | --- | --- |"
# Spec 0011's form, before spec 0014's R15: a dashboard still in it is
# rewritten in the new form, once, rather than refused (spec 0014, F19).
OLD_DASHBOARD_HEADER = "| Pull request | Stage | Work running | Last row |"
OLD_DASHBOARD_RULE = "| --- | --- | --- | --- |"
COORDINATING = "coordinating session"
# Spec 0014, R7 and R13: the end marker a whole job writes as its last line.
MARKER = re.compile(r"WORK COMPLETE: [A-Za-z0-9._-]+ exit ([0-9]+)")
AGENT_MARKER = "WORK COMPLETE:"
STALL_ROWS = 3           # unchanged rows before a line is flagged (the maintainer's threshold)
STALL_FLAG = f"; no change in {STALL_ROWS} rows: check it is still running"
# Clock times and durations (HH:MM, m:ss, h:mm:ss), taken out before states are compared.
TIMES = re.compile(r"(?<![0-9])[0-9]+:[0-9]{2}(?::[0-9]{2})?(?![0-9])")
DATED = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}-")
USAGE_READ = re.compile(r"Read at ([0-9]{2}:[0-9]{2}) \(([0-9]+(?:\.[0-9]+)?)\)\.")
USAGE_STALE = 5 * 60     # seconds after which the usage snapshot is stale
NAME = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*")
DIGITS = re.compile(r"[0-9]+")
COMMIT = re.compile(r"[0-9a-f]{7,40}")
KINDS = ("fork", "reviewer", "command", "ci")
LOCK_WAIT = 5.0          # seconds an operation waits for a folder's lock
ROW_EVERY = 50.0         # seconds without a row before the tick adds one
PASS_EVERY = 10.0        # seconds between the tick's passes
LOOK_TIMEOUT = 10.0      # seconds a look at GitHub (or git) may take
CELL_MAX = 140           # characters in a cell built from a file or output
# Git's output is parsed, so a user's colour settings must not reach it
# (CLAUDE.md, git: `color.ui=always`), and a reviewer's "checkout changed"
# must see untracked files whatever the user's `status.showUntrackedFiles`
# (CLAUDE.md, git).
GIT_ENV = {"GIT_CONFIG_COUNT": "3", "GIT_CONFIG_KEY_0": "color.ui", "GIT_CONFIG_VALUE_0": "never",
           "GIT_CONFIG_KEY_1": "core.quotePath", "GIT_CONFIG_VALUE_1": "false",
           "GIT_CONFIG_KEY_2": "status.showUntrackedFiles", "GIT_CONFIG_VALUE_2": "normal"}


class Refused(Exception):
    """An operation that changes nothing: exit 1, with the message."""


class CantLook(Exception):
    """Something the script must read couldn't be read: exit 2."""


def print_line(line: str) -> None:
    """Print one line of output at once, so a watcher sees it as it comes."""
    print(line, flush=True)


@dataclasses.dataclass
class Context:
    """Where the files are, and what the tick uses for time and output."""

    main: Path                                   # the main checkout
    pr_state: Path                               # scripts/pr-state.py
    clock: Callable[[], float] = time.time
    sleep: Callable[[float], None] = time.sleep
    out: Callable[[str], None] = dataclasses.field(default=print_line)
    look_timeout: float = LOOK_TIMEOUT

    @property
    def state(self) -> Path:
        return self.main / ".claude" / "state"

    @property
    def root(self) -> Path:
        """The state root beside the main checkout (spec 0013, R4)."""
        return self.main.parent / (self.main.name + "-state")


# --- finding the files ----------------------------------------------------

def main_checkout(cwd: Path) -> Path:
    """The main checkout of the repository `cwd` is in (spec 0013, R4)."""
    try:
        result = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                cwd=cwd, capture_output=True, text=True, check=False,
                                env={**os.environ, **GIT_ENV}, timeout=LOOK_TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise CantLook(f"couldn't run git ({type(error).__name__})") from None
    if result.returncode != 0 or not result.stdout.strip():
        raise CantLook("not in a git checkout")
    return Path(result.stdout.strip()).parent


def root_problem(ctx: Context) -> str | None:
    """Why the state root can't be used, or None; nothing is made (spec 0013, R4 and F33)."""
    name = f"{ctx.main.name}-state"
    try:
        mode = os.stat(ctx.root).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return f"no state root {name} beside the main checkout"
    except OSError as error:
        return f"can't use the state root {name} ({type(error).__name__})"
    if not stat.S_ISDIR(mode):
        return f"the state root {name} isn't a folder"
    try:
        os.listdir(ctx.root)
    except OSError as error:
        return f"can't use the state root {name} ({type(error).__name__})"
    return None


def folder_for(ctx: Context, work: str | None, *, must_exist: bool = True) -> Path:
    """The state folder an operation writes: `.claude/state/`, or a pull request's in the state root."""
    if work is None:
        if not ctx.state.is_dir():
            raise CantLook("the main checkout has no .claude/state folder")
        return ctx.state
    if not NAME.fullmatch(work):
        raise Refused(f"--dir {work!r}: a folder name is letters, digits, '.', '_' and '-', not starting with '.'")
    problem = root_problem(ctx)
    if problem:
        raise CantLook(problem)
    folder = ctx.root / work
    if must_exist:
        # Decided by `os.stat` and its exception, not `is_dir()`, which
        # reads a folder it can't look at as not there (CLAUDE.md's lesson).
        try:
            is_folder = stat.S_ISDIR(os.stat(folder).st_mode)
        except (FileNotFoundError, NotADirectoryError):
            is_folder = False
        except OSError as error:
            raise CantLook(
                f"can't use {ctx.main.name}-state/{work} ({type(error).__name__})"
            ) from None
        if not is_folder:
            raise Refused(f"--dir {work}: there is no folder {ctx.main.name}-state/{work}")
    return folder


def label(ctx: Context, folder: Path) -> str:
    """A folder's name as messages give it: below the main checkout, or below its parent."""
    if folder.is_relative_to(ctx.main):
        return str(folder.relative_to(ctx.main))
    return str(folder.relative_to(ctx.main.parent))


# --- the lock and writing a file whole -----------------------------------

@contextlib.contextmanager
def locked(path: Path, wait: float = LOCK_WAIT) -> Iterator[None]:
    """Hold `fcntl.flock` on `path`, or refuse after `wait` seconds."""
    try:
        handle = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
    except OSError as error:
        raise CantLook(f"couldn't open the lock {path.name} ({type(error).__name__})") from None
    try:
        deadline = time.monotonic() + wait
        while True:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError as error:
                if error.errno not in (errno.EWOULDBLOCK, errno.EAGAIN, errno.EACCES):
                    raise CantLook(f"couldn't take the lock {path.name} ({type(error).__name__})") from None
                if time.monotonic() >= deadline:
                    raise Refused(f"{path.name} is held by another writer; nothing changed") from None
                time.sleep(0.05)
        yield
    finally:
        os.close(handle)


def write_whole(path: Path, text: str) -> None:
    """Write `text` to a temporary file of its own beside `path`, then move it into place."""
    handle, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as stream:
            stream.write(text)
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(temporary)
        raise


def read_text(path: Path) -> str | None:
    """A file's text, or None when it isn't there; anything else can't be looked at."""
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, NotADirectoryError):
        return None
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"couldn't read {path.name} ({type(error).__name__})") from None


# --- the table -------------------------------------------------------------

def escape(cell: str) -> str:
    """Write every `|` not already escaped as `\\|` (GitHub's tables split at a bare one)."""
    return re.sub(r"(?<!\\)\|", r"\\|", cell)


def cut(text: str) -> str:
    """Cut a cell built from a file or a command's output to CELL_MAX characters."""
    return text if len(text) <= CELL_MAX else text[: CELL_MAX - 1] + "…"


def no_break(value: str, what: str) -> None:
    if "\n" in value or "\r" in value:
        raise Refused(f"{what} holds a line break, which would break the table")


def checked_lines(text: str | None, name: str) -> list[str]:
    """The table's lines, refusing a table that isn't laid out as R6 sets."""
    if text is None:
        raise Refused(f"there is no {name}; start one with `start`")
    lines = text.split("\n")
    if len(lines) < 4 or not lines[0].startswith(TITLE_PREFIX) or lines[2] != HEADER or lines[3] != RULE:
        raise Refused(f"{name}'s lines 1, 3 and 4 aren't the title, header and rule rows it must have")
    return lines


def clock_cell(now: float) -> str:
    return time.strftime("%H:%M", time.localtime(now))


def row_line(now: float, cells: list[str]) -> str:
    for cell in cells:
        no_break(cell, "a cell")
    return "| " + " | ".join(escape(cell) for cell in [clock_cell(now), *cells]) + " |"


def read_last(folder: Path) -> float | None:
    """When a row was last added (progress.last), or None when missing or unreadable."""
    try:
        return float((folder / "progress.last").read_text(encoding="utf-8").strip())
    except (OSError, ValueError, UnicodeDecodeError):
        return None


def insert_rows(folder: Path, rows: list[list[str]], now: float, name: str) -> None:
    """Add rows under the header, newest first, and record when; the caller holds the lock."""
    if not rows:
        return
    insert_lines(folder, [row_line(now, cells) for cells in rows], name)
    write_whole(folder / "progress.last", f"{now}\n")


def insert_lines(folder: Path, new: list[str], name: str) -> None:
    """Put whole row lines under the header, without recording when; the caller holds the lock."""
    lines = checked_lines(read_text(folder / "progress.md"), name)
    write_whole(folder / "progress.md", "\n".join(lines[:4] + new + lines[4:]))


def start(ctx: Context, folder: Path, title: str, previous: str | None) -> str:
    no_break(title, "the title")
    if previous is not None and (not NAME.fullmatch(previous) or ".." in previous):
        raise Refused(f"--previous {previous!r}: a name is letters, digits, '.', '_' and '-', not starting with '.'")
    if folder == ctx.state and (folder / "progress.md").exists():
        # Spec 0014, R15: the coordinating table carries every session's rows,
        # so it is started afresh only when no pull request is open (or when
        # there is none, which `exists()` above lets through).
        prs, _ = pull_requests(ctx)
        if prs:
            raise Refused(f"{label(ctx, folder / 'progress.md')} carries every session's rows and "
                          f"pull-requests.tsv lists {len(prs)} pull request(s): it is started afresh "
                          "only when none is open; nothing changed")
    with locked(folder / "progress.lock"):
        table = folder / "progress.md"
        kept = None
        if table.exists():
            if previous is None:
                raise Refused(f"{label(ctx, table)} is there: give --previous <name> to keep it")
            kept = folder / f"progress-{previous}.md"
            if kept.exists():
                raise Refused(f"{label(ctx, kept)} is already taken; nothing changed")
        text = f"{TITLE_PREFIX}{title}\n\n{HEADER}\n{RULE}\n"
        if kept is not None:
            os.link(table, kept)  # fails rather than overwrite, should it appear meanwhile
        write_whole(table, text)
        with contextlib.suppress(FileNotFoundError):
            (folder / "progress.last").unlink()
    return f"started {label(ctx, table)}" + (f"; kept the previous one as {kept.name}" if kept else "")


def add(ctx: Context, folder: Path, cells: list[str]) -> str:
    if len(cells) != 4:
        raise Refused(f"a row takes four cells (work, time so far, state, estimate); {len(cells)} given")
    now = ctx.clock()
    with locked(folder / "progress.lock"):
        insert_rows(folder, [cells], now, label(ctx, folder / "progress.md"))
    return f"added a row to {label(ctx, folder / 'progress.md')}"


def retitle(ctx: Context, folder: Path, title: str) -> str:
    no_break(title, "the title")
    with locked(folder / "progress.lock"):
        table = folder / "progress.md"
        lines = checked_lines(read_text(table), label(ctx, table))
        write_whole(table, "\n".join([TITLE_PREFIX + title] + lines[1:]))
    return f"retitled {label(ctx, table)}"


def step(ctx: Context, folder: Path, words: list[str]) -> str:
    """A row for a step of the session's own, recorded in progress.step (spec 0014, R16)."""
    text = " ".join(words).strip()
    if not text:
        raise Refused("a step needs its text")
    no_break(text, "the step")
    now = ctx.clock()
    with locked(folder / "progress.lock"):
        insert_rows(folder, [["own step", "0:00", text, ""]], now, label(ctx, folder / "progress.md"))
        write_whole(folder / "progress.step", f"{now}\t{text}\n")
    return f"added the step to {label(ctx, folder / 'progress.md')}"


def read_step(folder: Path) -> tuple[float, str] | None:
    """The last step recorded (when it started, its text), or None when missing or unreadable."""
    try:
        text = (folder / "progress.step").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    began, tab, words = text.rstrip("\n").partition("\t")
    try:
        when = float(began)
    except ValueError:
        return None
    if not tab or not words.strip() or "\n" in words:
        return None
    return when, words


def waiting_or_done(text: str) -> bool:
    """A step waiting on someone, or done: shown bare and never flagged (spec 0014, R16)."""
    return text.startswith("waiting for") or text == "done"


def usage(ctx: Context, text: str) -> str:
    """Write .claude/state/usage.md whole from the account's limits (spec 0014, R15)."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines:
        raise Refused("no lines on standard input: give one line per limit, `<limit><TAB><used><TAB><resets>`")
    rows = []
    for number, line in enumerate(lines, start=1):
        fields = line.split("\t")
        if len(fields) != 3 or any(not field.strip() or "\r" in field for field in fields):
            raise Refused(f"line {number} isn't `<limit><TAB><used><TAB><resets>`; nothing written")
        rows.append("| " + " | ".join(escape(field.strip()) for field in fields) + " |")
    now = ctx.clock()
    body = ["# Usage", "", f"Read at {clock_cell(now)} ({now}).", "",
            "| Limit | Used | Resets |", "| --- | --- | --- |", *rows]
    with locked(ctx.state / "dashboard.lock"):
        write_whole(ctx.state / "usage.md", "\n".join(body) + "\n")
    return f"wrote {label(ctx, ctx.state / 'usage.md')} ({len(rows)} limit(s))"


# --- the watch list ----------------------------------------------------------

@dataclasses.dataclass
class Watched:
    kind: str
    start: int
    fields: list[str]          # after kind and start

    @property
    def key(self) -> str:
        """What `unwatch` names it by: its state file, log or pull request number."""
        return self.fields[0]

    @property
    def name(self) -> str:
        """The Work cell: a file without `agent-` and `.md` or `.log`, or `CI #<n>`."""
        if self.kind == "ci":
            return f"CI #{self.fields[0]}"
        base = Path(self.fields[0]).name
        if self.kind == "command":
            return base[:-4] if base.endswith(".log") else base
        base = base[6:] if base.startswith("agent-") else base
        return base[:-3] if base.endswith(".md") else base


def parse_watch(tokens: list[str]) -> Watched | None:
    """A watch line's tokens in one of R6's forms, or None."""
    if len(tokens) < 3 or tokens[0] not in KINDS or not DIGITS.fullmatch(tokens[1]):
        return None
    kind, fields = tokens[0], tokens[2:]
    if kind == "fork" and len(fields) < 2:
        return None
    if kind == "reviewer" and (len(fields) != 3 or not COMMIT.fullmatch(fields[2])):
        return None
    if kind in ("command", "ci") and len(fields) != 1:
        return None
    if kind == "ci" and not DIGITS.fullmatch(fields[0]):
        return None
    return Watched(kind, int(tokens[1]), fields)


def read_watching(folder: Path) -> list[str]:
    text = read_text(folder / "watching.txt")
    return [] if text is None else [line for line in text.splitlines() if line.strip()]


def fork_paths(ctx: Context, folder: Path, checkout: Path, fields: list[str]) -> list[str]:
    """A fork's fields as its watch line keeps them, or refused (spec 0014, R17; T193).

    The state file must be in the folder's own state folder; every other
    path inside the checkout the fork works in, each resolved (a relative
    one against that checkout, links followed, one not made yet allowed)
    and kept relative to the checkout's top, so `git diff` and `git
    status` in that checkout can read it (they refuse a path outside it).
    """
    top = checkout.resolve()
    state_file = resolve(fields[0], checkout).resolve()
    if not state_file.is_relative_to(folder.resolve()):
        raise Refused(f"the state file {fields[0]} isn't in {label(ctx, folder)}; nothing written")
    kept = [fields[0]]
    for path in fields[1:]:
        found = resolve(path, checkout).resolve()
        if not found.is_relative_to(top):
            raise Refused(f"the path {path} isn't inside the checkout the fork works in; nothing written")
        kept.append(found.relative_to(top).as_posix() or ".")
    return kept


def watch(ctx: Context, folder: Path, kind: str, fields: list[str], checkout: Path | None) -> str:
    """Add a line to the folder's watch list; `checkout` is where its work runs, None when not listed."""
    if checkout is None:
        raise Refused(f"{label(ctx, folder)} isn't listed in pull-requests.tsv")
    for field in fields:
        if not field or any(ch.isspace() for ch in field):
            raise Refused(f"a field holds a space or a line break, or is empty: {field!r}")
    start_at = str(int(ctx.clock()))
    if parse_watch([kind, start_at, *fields]) is None:
        raise Refused(f"{kind} {' '.join(fields)}: not one of the forms `fork <state file> <path>...`, "
                      "`reviewer <state file> <scratch folder> <commit>`, `command <log>` or `ci <number>`")
    if kind == "fork":
        fields = fork_paths(ctx, folder, checkout, fields)
    with locked(folder / "progress.lock"):
        lines = read_watching(folder)
        write_whole(folder / "watching.txt", "\n".join(lines + [" ".join([kind, start_at, *fields])]) + "\n")
    return f"watching {kind} {fields[0]} in {label(ctx, folder)}"


def unwatch(ctx: Context, folder: Path, key: str) -> str:
    with locked(folder / "progress.lock"):
        lines = read_watching(folder)
        keep, gone = [], []
        for line in lines:
            parsed = parse_watch(line.split())
            (gone if parsed is not None and parsed.key == key else keep).append(line)
        if not gone:
            raise Refused(f"no line of {label(ctx, folder / 'watching.txt')} names {key}")
        if len(gone) > 1:
            raise Refused(f"{len(gone)} lines of {label(ctx, folder / 'watching.txt')} name {key}; nothing changed")
        write_whole(folder / "watching.txt", "\n".join(keep) + ("\n" if keep else ""))
    return f"stopped watching {key} in {label(ctx, folder)}"


# --- pull-requests.tsv, through pr-state.py --------------------------------

@dataclasses.dataclass
class PullRequest:
    branch: str
    worktree: Path
    work: str
    number: str
    session: str
    stage: str

    @property
    def title(self) -> str:
        return f"#{self.number}" if self.number != "-" else self.branch


def pull_requests(ctx: Context) -> tuple[list[PullRequest], list[str]]:
    """The open pull requests `pr-state.py prs list` gives, and the lines it reported.

    `pull-requests.tsv`'s form has one owner, `pr-state.py`; this reads it
    only through that script, so the two can't disagree.
    """
    try:
        result = run([sys.executable, "-I", str(ctx.pr_state), "prs", "list"], ctx.main,
                     ctx.look_timeout)
    except subprocess.TimeoutExpired:
        raise CantLook("pr-state.py prs list didn't finish") from None
    if result is None or result.returncode != 0:
        raise CantLook("pr-state.py prs list couldn't look at pull-requests.tsv")
    found, problems = [], [line for line in result.stderr.splitlines() if line.strip()]
    for number, line in enumerate(result.stdout.splitlines(), start=1):
        fields = line.split("\t")
        if len(fields) != 6 or not NAME.fullmatch(fields[2]) or not fields[1].startswith("/"):
            problems.append(f"output line {number}: not six fields of a pull request")
            continue
        found.append(PullRequest(fields[0], Path(fields[1]), fields[2], fields[3], fields[4], fields[5]))
    return found, problems


def checkout_of(ctx: Context, work: str | None) -> Path | None:
    """The checkout a folder's work runs in: the main checkout, or the worktree its line names; None when not listed."""
    if work is None:
        return ctx.main
    prs, _ = pull_requests(ctx)
    for pr in prs:
        if pr.work == work:
            return pr.worktree
    return None


# --- running a look ---------------------------------------------------------

@dataclasses.dataclass
class Ran:
    returncode: int
    stdout: str
    stderr: str


def run(command: list[str], cwd: Path, timeout: float, env: dict[str, str] | None = None) -> Ran | None:
    """Run a command, stopping it (and anything it started) after `timeout` seconds.

    Returns None when it couldn't be started; raises TimeoutExpired when stopped.
    """
    try:
        process = subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   stdin=subprocess.DEVNULL, text=True, errors="replace",
                                   env={**os.environ, **GIT_ENV, **(env or {})}, start_new_session=True)
    except OSError:
        return None
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(OSError):
            os.killpg(process.pid, signal.SIGKILL)
        process.communicate()
        raise
    return Ran(process.returncode, stdout, stderr)


def git(args: list[str], cwd: Path, timeout: float, env: dict[str, str] | None = None) -> Ran | None:
    return run(["git", *args], cwd, timeout, env)


# --- each kind of work's state (spec 0004, R7) ------------------------------

def mmss(seconds: float) -> str:
    """m:ss under an hour, h:mm:ss from an hour on."""
    total = max(0, int(seconds))
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def resolve(path: str, base: Path) -> Path:
    return Path(path) if path.startswith("/") else base / path


def last_lines(text: str, count: int) -> list[str]:
    """The last lines that aren't blank, a line ending at LF, CR or both (F20)."""
    lines = [line.strip() for line in re.split(r"\r\n|\r|\n", text)]
    return [line for line in lines if line][-count:]


def fork_state(item: Watched, base: Path, ctx: Context) -> str:
    paths = item.fields[1:]
    diff = git(["diff", "--shortstat", "HEAD", "--", *paths], base, ctx.look_timeout)
    status = git(["status", "--porcelain", "--untracked-files=all", "--", *paths], base, ctx.look_timeout)
    if diff is None or status is None or diff.returncode != 0 or status.returncode != 0:
        return "couldn't look at its diff"
    numbers = {key: int(value) for value, key in
               re.findall(r"(\d+) (file|insertion|deletion)", diff.stdout)}
    files, added, removed = numbers.get("file", 0), numbers.get("insertion", 0), numbers.get("deletion", 0)
    for line in status.stdout.splitlines():
        if line.startswith("?? "):
            files += 1
            try:
                added += (base / line[3:]).read_bytes().count(b"\n")
            except OSError:
                pass
    change = f"{files} file(s), +{added} -{removed}" if files else "no changes"
    state_text = read_text(resolve(item.fields[0], base)) or ""
    last = last_lines(state_text, 1)
    return f"{change}; last: {last[0]}" if last else change


def reviewer_state(item: Watched, base: Path, ctx: Context, now: float) -> str:
    state_file, scratch, commit = resolve(item.fields[0], base), resolve(item.fields[1], base), item.fields[2]
    try:
        data = state_file.read_bytes()
        written = state_file.stat().st_mtime
    except OSError:
        return "couldn't look at its state file"
    newlines = data.count(b"\n")
    first = (f"running; state file {newlines} lines, {len(data)} bytes, "
             f"last written {mmss(now - written)} ago")
    parts = [first]
    if not scratch.exists():
        parts.append("no scratch folder yet")
    else:
        count = 0

        def fail(error: OSError) -> None:
            raise error
        try:
            for _, _, names in os.walk(scratch, onerror=fail):
                count += len(names)
            parts.append(f"scratch {count} file(s)")
        except OSError:
            parts.append("couldn't count its scratch files")
    status = git(["status", "--porcelain"], base, ctx.look_timeout)
    head = git(["rev-parse", "HEAD"], base, ctx.look_timeout)
    if status is None or head is None or status.returncode or head.returncode:
        parts.append("couldn't look at the checkout")
    elif status.stdout.strip() or not head.stdout.strip().startswith(commit):
        parts.append("checkout changed")
    else:
        parts.append("checkout unchanged")
    parts.append(branch_moved(base, commit, ctx))
    return "; ".join(parts)


def branch_moved(base: Path, commit: str, ctx: Context) -> str:
    """Whether the checkout's branch on GitHub has moved past `commit`."""
    try:
        branch = git(["symbolic-ref", "--short", "HEAD"], base, ctx.look_timeout)
        if branch is None or branch.returncode != 0:
            return "branch on GitHub: couldn't tell"
        remote = git(["ls-remote", "origin", f"refs/heads/{branch.stdout.strip()}"], base, ctx.look_timeout,
                     {"GIT_SSH_COMMAND": "ssh -o BatchMode=yes -o ConnectTimeout=5", "GIT_TERMINAL_PROMPT": "0"})
    except subprocess.TimeoutExpired:
        return "branch on GitHub: couldn't tell"
    if remote is None or remote.returncode != 0 or not remote.stdout.strip():
        return "branch on GitHub: couldn't tell"
    sha = remote.stdout.split()[0]
    return "branch on GitHub not moved" if sha.startswith(commit) or commit.startswith(sha) \
        else "branch on GitHub moved past it"


def command_state(item: Watched, base: Path) -> str | None:
    text = read_text(resolve(item.fields[0], base))
    if text is None:
        return None
    lines = last_lines(text, 3)
    # Spec 0014, R13 and F9: only the last line that isn't blank, and only
    # the marker's exact form, is the end; a marker mid-log, or a step's own
    # "exit 0" or "done", isn't.
    ended = MARKER.fullmatch(lines[-1]) if lines else None
    if ended:
        return f"ended (exit {int(ended.group(1))}): check it has stopped"
    return "; ".join(lines) or "log empty"


def agent_ended(path: Path) -> bool:
    """Whether an agent's state file ends with the marker (spec 0014, R13).

    Only whether its last line that isn't blank begins `WORK COMPLETE:` is
    tested; no other text of the file is shown or kept, so a reviewer's
    findings never reach the author (the one exception to "never what its
    state file says"). A file it can't read isn't ended.
    """
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    last = last_lines(text, 1)
    return bool(last) and last[0].startswith(AGENT_MARKER)


def ci_state(item: Watched, base: Path, ctx: Context) -> str:
    try:
        result = run(["gh", "pr", "checks", item.fields[0]], base, ctx.look_timeout,
                     {"GH_PROMPT_DISABLED": "1"})
    except subprocess.TimeoutExpired:
        return "couldn't tell"
    if result is None:
        return "couldn't tell"
    checks = []
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        fields = line.split("\t")
        if len(fields) < 2 or fields[1] not in ("pass", "fail", "pending", "skipping"):
            return "couldn't tell"
        checks.append(f"{fields[0]}: {fields[1]}")
    pending = any(check.endswith(": pending") for check in checks)
    if result.returncode in (0, 1) and checks and not pending:
        # Spec 0014, R13: every check has finished (exit 0, or 1 having listed
        # checks with none pending): the counts, for the session to read and unwatch.
        counts = [f"{sum(check.endswith(': ' + kind) for check in checks)} {kind}"
                  for kind in ("pass", "fail", "skipping")]
        return "all checks finished: " + ", ".join(c for c in counts if not c.startswith("0 "))
    if result.returncode in (0, 8) and checks:
        return "; ".join(checks)
    if result.returncode == 1 and checks:
        return "; ".join(checks)
    if result.returncode == 1 and "no checks reported" in result.stderr:
        return "no checks yet"
    return "couldn't tell"


def state_of(item: Watched, base: Path, base_gone: bool, ctx: Context, now: float) -> str:
    """One piece of work's State cell, before cutting."""
    if item.kind in ("fork", "reviewer"):
        if base_gone:
            return "couldn't look: its worktree is gone"
        if not resolve(item.fields[0], base).exists():
            return "starting"
        if agent_ended(resolve(item.fields[0], base)):
            return "ended: check its report is in"
        return fork_state(item, base, ctx) if item.kind == "fork" else reviewer_state(item, base, ctx, now)
    if item.kind == "command":
        state = command_state(item, base)
        return "its log isn't there yet" if state is None else state
    # `gh pr checks <number>` answers from any checkout of the repository, so a
    # pull request whose worktree is gone still gets its CI row (spec 0011, F30).
    return ci_state(item, ctx.main if base_gone else base, ctx)


# --- the tick -----------------------------------------------------------------

@dataclasses.dataclass
class Folder:
    """One table the tick keeps: a pull request's, or the coordinating session's."""

    path: Path
    title: str               # what its lines are called: #<n>, its branch, or what it is
    stage: str
    base: Path               # where its relative paths are read
    base_gone: bool
    problem: str | None = None
    rows: list[list[str]] = dataclasses.field(default_factory=list)
    running: list[str] = dataclasses.field(default_factory=list)
    keys: list[str] = dataclasses.field(default_factory=list)
    full: list[str] = dataclasses.field(default_factory=list)       # each row's state, uncut
    counted: list[bool] = dataclasses.field(default_factory=list)   # whether R13's stall count applies
    branch: str = "-"        # the dashboard's Branch cell
    number: str = "-"        # the dashboard's PR cell
    prefix: str | None = None  # a pull request's rows' prefix in the coordinating table (R15)
    described: str = ""      # its branch's description, which agents' names repeat


def gather(ctx: Context) -> list[Folder]:
    """Every folder the tick goes over this pass, with what it found wrong."""
    folders = []
    missing = root_problem(ctx)
    if missing:  # spec 0013, F33: its line each minute; the coordinating session's table goes on
        folders.append(Folder(ctx.root, "state root", "-", ctx.main, False, problem=f"couldn't look: {missing}",
                              branch="state root"))
        prs, problems = [], []
    else:
        try:
            prs, problems = pull_requests(ctx)
        except CantLook as error:
            ctx.out(f"{clock_cell(ctx.clock())} couldn't look: {error}")
            # Spec 0014, R15: the dashboard says so in one row.
            folders.append(Folder(ctx.root / "pull-requests.tsv", "pull-requests.tsv", "-", ctx.main, False,
                                  problem=f"couldn't look: {error}", branch="pull-requests.tsv"))
            prs, problems = [], []
    for problem in problems:
        ctx.out(f"{clock_cell(ctx.clock())} pull-requests.tsv: {problem}; skipped")
        # Spec 0011, R6: "couldn't look" for that line in the dashboard too.
        # The path is the file itself, so no table is read or added to.
        folders.append(Folder(ctx.root / "pull-requests.tsv", "pull-requests.tsv", "-", ctx.main, False,
                              problem=f"couldn't look: {problem}", branch="pull-requests.tsv"))
    for pr in prs:
        described = pr.branch.rsplit("/", 1)[-1]
        folder = Folder(ctx.root / pr.work, pr.title, pr.stage, pr.worktree, not pr.worktree.is_dir(),
                        branch=DATED.sub("", described, count=1) if DATED.match(described) else described,
                        number=pr.number, described=described,
                        prefix=f"#{pr.number}" if pr.number != "-" else described)
        if not folder.path.is_dir():
            folder.problem = "couldn't look: its state folder is missing"
        elif not (folder.path / "progress.md").exists():
            folder.problem = "not started"
        folders.append(folder)
    if (ctx.state / "progress.md").exists():
        folders.append(Folder(ctx.state, COORDINATING, "-", ctx.main, False, branch=COORDINATING))
    return folders


def look_all(ctx: Context, folders: list[Folder], now: float) -> None:
    """Every folder's rows, the looks at GitHub run at the same time (F31)."""
    jobs: list[tuple[Folder, int, Watched]] = []
    for folder in folders:
        if folder.problem:
            continue
        try:
            lines = read_watching(folder.path)
        except CantLook as error:
            folder.problem = f"couldn't look: {error}"
            continue
        for number, line in enumerate(lines, start=1):
            item = parse_watch(line.split())
            if item is None:
                folder.rows.append([f"line {number}", "—", "can't read this line of watching.txt", ""])
                folder.keys.append(f"line {number}")
                folder.full.append(folder.rows[-1][2])
                folder.counted.append(False)
                continue
            folder.rows.append([item.name, mmss(now - item.start), "", ""])
            folder.keys.append(f"{item.kind} {item.key}")
            folder.full.append("")
            folder.counted.append(True)
            folder.running.append(f"{item.kind} {shown_name(item.name, folder.described)} "
                                  f"{mmss(now - item.start)}")
            jobs.append((folder, len(folder.rows) - 1, item))
        if not lines:
            # Spec 0014, R16: with nothing listed, the session's own last step.
            recorded = read_step(folder.path)
            if recorded is None:
                folder.rows.append(["—", "—", "no work running", ""])
                folder.keys.append("none")
                folder.counted.append(False)
            else:
                began, text = recorded
                bare = waiting_or_done(text)
                so_far = mmss(now - began)
                state = f"{text}, {so_far} so far" if bare else f"own step: {text}, {so_far} so far"
                folder.rows.append(["own step", so_far, cut(state), ""])
                folder.keys.append("step")
                folder.counted.append(not bare)
            folder.full.append(folder.rows[-1][2] if recorded is None else state)
    if not jobs:
        return
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        futures = {pool.submit(state_of, item, folder.base, folder.base_gone, ctx, now): (folder, index)
                   for folder, index, item in jobs}
        for future, (folder, index) in futures.items():
            try:
                state = future.result()
            except Exception as error:  # one look failing must not stop the tick
                state = f"couldn't look ({type(error).__name__})"
            folder.full[index] = state
            folder.rows[index][2] = cut(state)


def last_row_clock(folder: Folder) -> str:
    try:
        lines = (folder.path / "progress.md").read_text(encoding="utf-8").split("\n")
    except (OSError, UnicodeDecodeError):
        return "—"
    if len(lines) > 4 and lines[4].startswith("| "):
        return lines[4][2:].split(" | ", 1)[0]
    return "—"


def shown_name(name: str, described: str) -> str:
    """A name as the dashboard shows it: without the branch's description it repeats (spec 0014, R15)."""
    if described and name.startswith(described + "-") and len(name) > len(described) + 1:
        return name[len(described) + 1:]
    return name


def compared(state: str) -> str:
    """A state with its clock times and durations taken out, for R13's count (spec 0014)."""
    return TIMES.sub("", state)


def read_stall(folder: Path) -> dict[str, list]:
    """The last state the tick found for each line, and how many rows running (progress.stall)."""
    try:
        data = json.loads((folder / "progress.stall").read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {key: value for key, value in data.items()
            if isinstance(value, list) and len(value) == 2 and isinstance(value[0], str)
            and isinstance(value[1], int)}


def flag_stalls(folder: Folder) -> None:
    """Count each line's unchanged rows, and flag one unchanged in three (spec 0014, R13).

    Called under the folder's lock, only when the tick adds its rows, so a
    row a session adds itself doesn't count; the count is kept in
    progress.stall so a tick that restarts carries on counting.
    """
    old, new = read_stall(folder.path), {}
    for index, key in enumerate(folder.keys):
        if not folder.counted[index]:
            continue
        state = compared(folder.full[index])
        before = old.get(key)
        count = before[1] + 1 if before is not None and before[0] == state else 1
        new[key] = [state, count]
        if count >= STALL_ROWS:
            folder.rows[index][2] = cut_to(folder.full[index], CELL_MAX - len(STALL_FLAG)) + STALL_FLAG
    write_whole(folder.path / "progress.stall", json.dumps(new, sort_keys=True) + "\n")


def cut_to(text: str, size: int) -> str:
    return text if len(text) <= size else text[: size - 1] + "…"


def add_due(ctx: Context, folder: Folder, now: float) -> None:
    """Add the folder's rows when none was added for ROW_EVERY seconds."""
    try:
        with locked(folder.path / "progress.lock"):
            last = read_last(folder.path)
            if last is not None and last <= now and now - last < ROW_EVERY:
                return
            flag_stalls(folder)
            insert_rows(folder.path, folder.rows, now, label(ctx, folder.path / "progress.md"))
    except (Refused, CantLook, OSError) as error:
        message = str(error) if not isinstance(error, OSError) else type(error).__name__
        ctx.out(f"{clock_cell(now)} {folder.title}: couldn't add its row: {message}; trying again next pass")
        if folder.title != COORDINATING:
            folder.problem = folder.problem or "couldn't look: its table can't be added to"


def prefixed(row: str, prefix: str) -> str:
    """A pull request's row as the coordinating table carries it: its Work cell after `<prefix>: `."""
    end = row.find(" | ", 2)
    if not row.startswith("| ") or end < 0:
        return row
    return row[: end + 3] + escape(prefix) + ": " + row[end + 3:]


def tail_digest(rows: list[str]) -> str:
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()


def copied_record(rows: list[str]) -> str:
    """progress.copied: the newest row copied, with how many rows end the table at it and their digest.

    Rows are only ever put in at the top, so the rows from the bottom up to
    the newest one copied stay as they are while the table goes on; the
    count and digest tell that row apart from a later row of the same text
    (a row the tick adds in the same minute with the same state, or a table
    started afresh whose first row reads the same), which the text alone
    can't.
    """
    return f"{len(rows)}\t{tail_digest(rows)}\t{rows[0]}\n"


def copied_count(rows: list[str], record: str | None) -> int:
    """How many of the table's rows, from the bottom, were copied already; 0 when the record no longer fits (F22)."""
    if record is None:
        return 0
    count, _, rest = record.rstrip("\n").partition("\t")
    digest, _, newest = rest.partition("\t")
    if not count.isdigit() or not 0 < int(count) <= len(rows):
        return 0
    tail = rows[len(rows) - int(count):]
    return int(count) if tail[0] == newest and tail_digest(tail) == digest else 0


def copy_rows(ctx: Context, folder: Folder, now: float) -> None:
    """Copy a pull request's new rows into the coordinating session's table (spec 0014, R15).

    Only the tick writes the coordinating table for a pull request. The
    newest row copied is kept in the folder's progress.copied (with what
    tells it apart from a row of the same text: `copied_record`), so each
    row is copied once across a restarted tick; a retitle copies nothing;
    when that row is no longer in the table (started afresh, edited by
    hand), every row there now is copied, once (F22). A copy doesn't change the
    coordinating folder's progress.last. A refused copy leaves the pull
    request's rows as they are and is tried again at the next pass (F18).
    """
    table = folder.path / "progress.md"
    try:
        with locked(folder.path / "progress.lock"):
            lines = checked_lines(read_text(table), label(ctx, table))
            record = read_text(folder.path / "progress.copied")
        rows = [line for line in lines[4:] if line.startswith("| ")]
        new = rows[: len(rows) - copied_count(rows, record)]
        if not new:
            return
        with locked(ctx.state / "progress.lock"):
            insert_lines(ctx.state, [prefixed(row, folder.prefix or folder.title) for row in new],
                         label(ctx, ctx.state / "progress.md"))
        with locked(folder.path / "progress.lock"):
            write_whole(folder.path / "progress.copied", copied_record(rows))
    except (Refused, CantLook, OSError) as error:
        message = str(error) if not isinstance(error, OSError) else type(error).__name__
        ctx.out(f"{clock_cell(now)} {folder.title}: couldn't copy its rows to the coordinating table: "
                f"{message}; trying again next pass")


def usage_lines(ctx: Context, now: float) -> list[str]:
    """The account's usage under the dashboard, with its age (spec 0014, R15); the caller holds the lock."""
    try:
        text = read_text(ctx.state / "usage.md")
    except CantLook:
        return ["Usage: couldn't read usage.md."]
    if text is None:
        return ["Usage: hasn't been read yet."]
    stamp = USAGE_READ.search(text)
    table = [line for line in text.split("\n") if line.startswith("|")]
    if stamp is None or len(table) < 3:
        return ["Usage: couldn't read usage.md."]
    age = now - float(stamp.group(2))
    stale = ", stale" if age > USAGE_STALE else ""
    return [f"Usage: read {stamp.group(1)}, {max(0, int(age // 60))} min ago{stale}.", "", *table]


def dashboard(ctx: Context, folders: list[Folder], now: float) -> None:
    """Rewrite the one view of the open pull requests, in pull-requests.tsv's order (spec 0014, R15)."""
    path = ctx.state / "dashboard.md"
    rows = []
    for folder in folders:
        if folder.title == COORDINATING and not folder.running:
            continue
        work = folder.problem or ("; ".join(folder.running) if folder.running else "—")
        rows.append("| " + " | ".join(escape(cell) for cell in
                                         [folder.branch, folder.number, folder.stage, work,
                                          last_row_clock(folder)]) + " |")
    if not any(folder.prefix or folder.problem for folder in folders):
        rows.insert(0, "| no pull request is open | - | - | — | — |")
    try:
        with locked(ctx.state / "dashboard.lock"):
            old = read_text(path)
            if old is not None:
                lines = old.split("\n")
                new_form = len(lines) >= 4 and lines[0] == DASHBOARD_TITLE and lines[2] == DASHBOARD_HEADER \
                    and lines[3] == DASHBOARD_RULE
                old_form = len(lines) >= 4 and lines[0] == DASHBOARD_TITLE \
                    and lines[2] == OLD_DASHBOARD_HEADER and lines[3] == OLD_DASHBOARD_RULE
                if not new_form and not old_form:  # spec 0014, F19: the old form is rewritten once
                    raise Refused("dashboard.md's lines 1, 3 and 4 aren't as they must be; not rewritten")
            body = [DASHBOARD_TITLE, "", DASHBOARD_HEADER, DASHBOARD_RULE, *rows, "", *usage_lines(ctx, now)]
            write_whole(path, "\n".join(body) + "\n")
    except (Refused, CantLook, OSError) as error:
        message = str(error) if not isinstance(error, OSError) else type(error).__name__
        ctx.out(f"{clock_cell(now)} dashboard: {message}")


def tick_pass(ctx: Context, seen: dict[str, str], heartbeat: list[str | None]) -> None:
    """One pass: rows where due, change lines, the minute's lines and the dashboard."""
    now = ctx.clock()
    folders = gather(ctx)
    look_all(ctx, folders, now)
    for folder in folders:
        if folder.problem:
            continue
        for key, cells in zip(folder.keys, folder.rows):
            ident = f"{folder.path}\0{key}"
            if ident in seen and seen[ident] != cells[2]:
                ctx.out(f"{clock_cell(now)} change: {folder.title}: {cells[0]}: {cells[2]}")
            seen[ident] = cells[2]
        add_due(ctx, folder, now)
    for folder in folders:
        if folder.prefix is not None and (folder.path / "progress.md").exists():
            copy_rows(ctx, folder, now)
    minute = clock_cell(now)
    if heartbeat[0] != minute:
        heartbeat[0] = minute
        for folder in folders:
            if folder.title == COORDINATING and not folder.running:
                continue
            if folder.problem:
                ctx.out(f"{minute} {folder.title} {folder.stage}: {folder.problem}")
                continue
            work = "; ".join(f"{cells[0]} {cells[1]} {cells[2]}" for cells in folder.rows)
            ctx.out(f"{minute} {folder.title} {folder.stage}: {work} | last row {last_row_clock(folder)}")
    dashboard(ctx, folders, now)


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def claim_tick(ctx: Context) -> Path:
    """Record this tick in progress.tick, refusing while another is running (F19)."""
    record = ctx.state / "progress.tick"
    for _ in range(2):
        try:
            handle = os.open(record, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            text = read_text(record) or ""
            if DIGITS.fullmatch(text.strip()) and alive(int(text.strip())):
                raise Refused(f"a tick is already running (process {text.strip()})") from None
            with contextlib.suppress(FileNotFoundError):
                record.unlink()  # stale: its process has gone
            continue
        with os.fdopen(handle, "w") as stream:
            stream.write(f"{os.getpid()}\n")
        return record
    raise Refused("couldn't claim progress.tick; another tick may be starting")


def tick(ctx: Context, passes: int | None = None) -> str:
    folder_for(ctx, None)
    record = claim_tick(ctx)
    seen: dict[str, str] = {}
    heartbeat: list[str | None] = [None]
    try:
        count = 0
        while passes is None or count < passes:
            tick_pass(ctx, seen, heartbeat)
            count += 1
            if passes is None or count < passes:
                ctx.sleep(PASS_EVERY)
    finally:
        with contextlib.suppress(OSError):
            if (read_text(record) or "").strip() == str(os.getpid()):
                record.unlink()
    return "tick stopped"


# --- the command line ----------------------------------------------------------

class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # a usage error is a refusal, not "couldn't look"
        raise Refused(message)


def parser() -> Parser:
    top = Parser(prog="progress.py", description=__doc__.splitlines()[0])
    top.add_argument("--dir", dest="work", help="a pull request's state folder in the state root")
    commands = top.add_subparsers(dest="command", required=True, parser_class=Parser)
    p = commands.add_parser("start")
    p.add_argument("--previous")
    p.add_argument("title")
    p = commands.add_parser("add")
    p.add_argument("cells", nargs="*")
    p = commands.add_parser("retitle")
    p.add_argument("title")
    p = commands.add_parser("step")
    p.add_argument("text", nargs="+")
    commands.add_parser("usage")
    p = commands.add_parser("watch")
    p.add_argument("kind", choices=KINDS)
    p.add_argument("fields", nargs="+")
    p = commands.add_parser("unwatch")
    p.add_argument("key")
    commands.add_parser("tick")
    return top


def dispatch(ctx: Context, argv: list[str]) -> str:
    arguments = parser().parse_args(argv)
    if arguments.command == "tick":
        if arguments.work is not None:
            raise Refused("tick takes no --dir: one tick goes over every folder")
        return tick(ctx)
    if arguments.command == "usage":
        if arguments.work is not None:
            raise Refused("usage takes no --dir: the usage is the coordinating session's")
        folder_for(ctx, None)
        return usage(ctx, sys.stdin.read())
    folder = folder_for(ctx, arguments.work)
    if arguments.command == "start":
        return start(ctx, folder, arguments.title, arguments.previous)
    if arguments.command == "add":
        return add(ctx, folder, arguments.cells)
    if arguments.command == "retitle":
        return retitle(ctx, folder, arguments.title)
    if arguments.command == "step":
        return step(ctx, folder, arguments.text)
    if arguments.command == "watch":
        return watch(ctx, folder, arguments.kind, arguments.fields, checkout_of(ctx, arguments.work))
    return unwatch(ctx, folder, arguments.key)


def main(argv: list[str] | None = None) -> int:
    try:
        ctx = Context(main=main_checkout(Path.cwd()), pr_state=Path(__file__).resolve().parent / "pr-state.py")
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
        print(dispatch(ctx, sys.argv[1:] if argv is None else argv))
        return 0
    except Refused as error:
        print(f"refused: {error}", file=sys.stderr)
        return 1
    except CantLook as error:
        print(f"couldn't look: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 0
    except Exception as error:  # any failure at all means it couldn't look
        print(f"couldn't look: failed unexpectedly ({type(error).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
