#!/usr/bin/env python3
"""Keep the state that several pull requests, each in a worktree of its own, share.

    python3 scripts/pr-state.py main-checkout
    python3 scripts/pr-state.py state-root
    python3 scripts/pr-state.py make-state-root
    python3 scripts/pr-state.py move-state
    python3 scripts/pr-state.py delete-stale-copies
    python3 scripts/pr-state.py prs add --branch B --worktree PATH --state WORK
                                        [--pr N] [--session ID] [--stage STAGE]
    python3 scripts/pr-state.py prs set --branch B [--pr N] [--session ID] [--stage STAGE]
    python3 scripts/pr-state.py prs remove --branch B
    python3 scripts/pr-state.py prs rename --branch OLD --to NEW
    python3 scripts/pr-state.py prs list
    python3 scripts/pr-state.py prs count
    python3 scripts/pr-state.py next-id
    python3 scripts/pr-state.py removal-check --branch B
    python3 scripts/pr-state.py remove --branch B
    python3 scripts/pr-state.py lock take --pr N
    python3 scripts/pr-state.py lock release --pr N
    python3 scripts/pr-state.py lock status
    python3 scripts/pr-state.py merge-prepare --pr N --worktree PATH

Spec 0013 sets what it does (R4, R5, R7, R10, R12, R15). Run from the main
checkout or from any worktree of it: every file it keeps is in the state
root, `<parent>/<name>-state/` beside the main checkout, which is found as
the parent folder of `git rev-parse --path-format=absolute
--git-common-dir` (R4). The state root is outside every checkout, so a
worktree session can write it (F34). Until 2026-12-11 these files were
under the main checkout's `.claude/state/`, which the desktop app doesn't
let a worktree session's Edit and Write tools change.

- `main-checkout` prints the main checkout's absolute path.
- `state-root` prints the state root's absolute path, for the other
  scripts, tools and sessions to find the state by.
- `make-state-root` makes the state root, with `pull-requests.tsv`'s
  header, and refuses one already there. No other command makes it: each
  stops with "couldn't look" when it is missing or can't be used (F33).
- `move-state` moves, once, what the state root takes from the main
  checkout's `.claude/state/`: `pull-requests.tsv`, the ID counter,
  `memory/` and `specs/`. It reads the old `pull-requests.tsv` and the old
  locks' place to decide, and refuses, moving nothing, while a pull
  request is open there or a lock is held there, on a source it can't
  read, and on a target already in the state root other than the header
  `make-state-root` wrote or an empty folder. The folders of finished
  work stay where they are.
- `delete-stale-copies` deletes the copies of `.claude/state/` and
  `.claude/tools/` that the desktop app puts in a new worktree. It refuses,
  deleting nothing, unless it runs in a linked worktree (`--git-dir` differs
  from `--git-common-dir`) and each folder is under that worktree's own top,
  never the main checkout's (F28).
- `prs` keeps the state root's `pull-requests.tsv`: a header line, then one
  line per open pull request with six tab-separated fields (branch,
  worktree, state, pr, session, stage). Every change is made under a lock
  held across the read, the write and the move into place (R5). `list`
  prints each valid line's fields, tab-separated, and reports each invalid
  line on standard error as `line <n>: <reason>`; `count` prints how many
  valid lines there are below the header (R9 counts those). Each pull
  request's state folder is named for its branch's description, exactly
  the part after the branch's last `/` (spec 0014, R15): `add` refuses a
  line whose state isn't, and one whose folder is there already holding a
  `work.md` whose `Branch: ` line is missing or names another branch.
  `rename`, after a session's branch rename failed (spec 0013, F3; spec
  0014, F16), renames the line's state folder to the new branch's
  description and then rewrites the line's branch and state, under the
  same lock; it refuses, changing nothing, when the new branch has a line
  or its folder name is taken, or the folder's `watching.txt` lists any
  work, and puts the folder back when the line can't be written.
- `next-id` hands out the next TODO.md ID from one counter, never below one
  more than the highest `T<digits>` in TODO.md and CHANGELOG.md on
  `origin/main`, fetched first (R7).
- `removal-check` checks a pull request's worktree before it is removed, and
  says how its branch is to be deleted (R10). `remove` runs it again, then
  removes the worktree with `git worktree remove` (never `--force`), deletes
  the branch, checks that neither is listed any more, and removes the pull
  request's line. The session is archived in the app between the two, as
  CLAUDE.md's procedure says.
- `lock` takes, releases and reports the merge lock, a folder made with
  `mkdir` that holds the pull request's number and the time it was taken
  (R15). A lock is never removed by anyone but its holder: a lock left
  behind is reported, with its holder and time, for the maintainer to decide.
- `merge-prepare` takes the merge lock, fetches `origin/main` and says
  whether the pull request's branch is `behind` it (take out the
  assembled fragments, merge `main`, then assemble again) or `up-to-date`
  (no merge of `main`), keeping the lock;
  when it fails, it releases the lock it took.

Exit status: 0 done; 1 refused, or found something, with a message saying
what; 2 couldn't look, with a message saying why. A message shows a path
under the home folder as ~/..., and an unexpected error by its type only.
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HEADER = ("branch", "worktree", "state", "pr", "session", "stage")
STAGES_FIXED = ("building", "fact-check", "approval", "merging", "done")
ROUND = re.compile(r"round-[1-9][0-9]*")
TODO_ID = re.compile(r"\bT([0-9]+)\b")
LOCK_WAIT = 5.0  # seconds a writer waits for a state file's lock
# The ignored paths a worktree may hold at its removal (spec 0013, R10), and
# ESLint's install and known-bad samples (spec 0016).
ALLOWED_IGNORED_EXACT = (".github/a11y/node_modules/", ".github/eslint/node_modules/",
                         ".github/eslint/known-bad/", ".claude/settings.local.json")
CARRY_OVER = "## Carry-over"
SENT = "- [sent] "
# Git's output must not change with the user's configuration (CLAUDE.md, git lessons).
GIT_CONFIG = {
    "GIT_CONFIG_COUNT": "4",
    "GIT_CONFIG_KEY_0": "color.ui", "GIT_CONFIG_VALUE_0": "never",
    "GIT_CONFIG_KEY_1": "core.quotePath", "GIT_CONFIG_VALUE_1": "false",
    "GIT_CONFIG_KEY_2": "advice.forceDeleteBranch", "GIT_CONFIG_VALUE_2": "false",
    # A user's status.showUntrackedFiles = no would hide untracked files from the
    # removal check (F1), and make --ignored=matching fail.
    "GIT_CONFIG_KEY_3": "status.showUntrackedFiles", "GIT_CONFIG_VALUE_3": "normal",
}


class CantLook(Exception):
    """The script couldn't look: exit 2."""


class Refused(Exception):
    """The script looked and refuses, or found something: exit 1."""


def shown(text: object) -> str:
    """Show any path under the home folder as ~/..., never in full."""
    home = str(Path.home())
    text = str(text)
    return text.replace(home, "~") if home and home != "/" else text


def git(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    env = {**os.environ, **GIT_CONFIG}
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(name, None)
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          check=False, env=env)


def git_out(*args: str, cwd: Path, what: str) -> str:
    result = git(*args, cwd=cwd)
    if result.returncode != 0:
        raise CantLook(f"git couldn't {what}")
    return result.stdout


# --- finding the main checkout (R4) --------------------------------------------


def main_checkout(cwd: Path) -> Path:
    common = git_out("rev-parse", "--path-format=absolute", "--git-common-dir",
                     cwd=cwd, what="find the main checkout").strip()
    path = Path(common)
    if not path.is_absolute() or path.name != ".git":
        raise CantLook("can't find the main checkout")
    return path.parent


def state_root_path(main: Path) -> Path:
    """Where the state root is: beside the main checkout (R4). Whether it is there isn't asked."""
    return main.parent / f"{main.name}-state"


def state_dir(cwd: Path) -> Path:
    """The state root, which must be there and usable; never made here (F33)."""
    path = state_root_path(main_checkout(cwd))
    try:
        mode = os.stat(path).st_mode
    except (FileNotFoundError, NotADirectoryError):
        # Making one is advice only for the first set-up: a state root gone
        # missing later is reported, never replaced by an empty one (F33).
        raise CantLook(f"no state root at {shown(path)}: if this is the first set-up after "
                       "T184's build, the coordinating session makes it with python3 "
                       "scripts/pr-state.py make-state-root; otherwise the checkout or the "
                       "state root has moved, or this is another clone: stop and tell the "
                       "maintainer; don't make a new one") from None
    except OSError as error:
        raise CantLook(f"can't use the state root {shown(path)} ({type(error).__name__})") from None
    if not stat.S_ISDIR(mode):
        raise CantLook(f"{shown(path)} isn't a folder")
    try:
        os.listdir(path)
    except OSError as error:
        raise CantLook(f"can't use the state root {shown(path)} ({type(error).__name__})") from None
    return path


def make_state_root(cwd: Path) -> list[str]:
    path = state_root_path(main_checkout(cwd))
    try:
        os.mkdir(path)
    except FileExistsError:
        raise Refused(f"refused: the state root {shown(path)} is already there; nothing changed") from None
    except OSError as error:
        raise CantLook(f"can't make the state root {shown(path)} ({type(error).__name__})") from None
    write_table(path / "pull-requests.tsv", [])
    return [f"made the state root {shown(path)}, with pull-requests.tsv's header"]


def delete_stale_copies(cwd: Path) -> list[str]:
    git_dir = Path(git_out("rev-parse", "--path-format=absolute", "--git-dir",
                           cwd=cwd, what="find this checkout's git folder").strip())
    common = Path(git_out("rev-parse", "--path-format=absolute", "--git-common-dir",
                          cwd=cwd, what="find the main checkout").strip())
    top = Path(git_out("rev-parse", "--show-toplevel", cwd=cwd,
                       what="find this checkout's top").strip())
    main_top = common.parent
    if git_dir.resolve() == common.resolve():
        raise Refused("refused: this is the main checkout, not a linked worktree; nothing deleted")
    if top.resolve() == main_top.resolve():
        raise Refused("refused: this worktree's top is the main checkout's; nothing deleted")
    lines = []
    targets = [top / ".claude" / "state", top / ".claude" / "tools"]
    for target in targets:
        # Each folder must be the worktree's own: not a link, and inside its top.
        try:
            os.lstat(target)
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError as error:
            raise CantLook(f"can't look at {shown(target)} ({type(error).__name__})") from None
        if os.path.islink(target) or not os.path.isdir(target):
            raise Refused(f"refused: {shown(target)} isn't a folder of this worktree's own; nothing deleted")
        resolved = target.resolve()
        main_copies = [(main_top / ".claude" / name).resolve() for name in ("state", "tools")]
        if not resolved.is_relative_to(top.resolve()) or \
                any(resolved.is_relative_to(copy) or copy.is_relative_to(resolved)
                    for copy in main_copies):
            raise Refused(f"refused: {shown(target)} resolves outside this worktree; nothing deleted")
    for target in targets:
        if not os.path.lexists(target):
            lines.append(f"no copy at {shown(target)}")
            continue

        def failed(function, path, error) -> None:  # noqa: ARG001
            kind = type(error).__name__ if isinstance(error, BaseException) else type(error[1]).__name__
            raise CantLook(f"couldn't delete all of {shown(target)} ({kind})")

        if sys.version_info >= (3, 12):
            shutil.rmtree(target, onexc=failed)
        else:
            shutil.rmtree(target, onerror=failed)
        lines.append(f"deleted the stale copy {shown(target)}")
    return lines


# --- locks ------------------------------------------------------------------------


class FolderLock:
    """A lock made with mkdir, held across a read, a write and a move into place."""

    def __init__(self, path: Path, wait: float = LOCK_WAIT) -> None:
        self.path = path
        self.wait = wait

    def __enter__(self) -> "FolderLock":
        deadline = time.monotonic() + self.wait
        while True:
            try:
                os.mkdir(self.path)
                return self
            except FileExistsError:
                if time.monotonic() >= deadline:
                    raise Refused(f"refused: {self.path.name} has been held for over "
                                  f"{self.wait:g} s; tell the maintainer") from None
                time.sleep(0.02)
            except OSError as error:
                raise CantLook(f"can't take {self.path.name} ({type(error).__name__})") from None

    def __exit__(self, *exc: object) -> None:
        try:
            os.rmdir(self.path)
        except OSError:
            pass


def replace_file(path: Path, text: str) -> None:
    """Write the whole new text to a file of its own, then move it into place."""
    handle, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as stream:
            stream.write(text)
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


# --- pull-requests.tsv (R5, R12) --------------------------------------------------


def stage_ok(stage: str) -> bool:
    return stage in STAGES_FIXED or ROUND.fullmatch(stage) is not None


def field_problem(fields: list[str]) -> str | None:
    if len(fields) != len(HEADER):
        return f"{len(fields)} fields, not {len(HEADER)}"
    branch, worktree, state, pr, session, stage = fields
    for name, value in zip(HEADER, fields):
        if value == "":
            return f"{name} is empty"
        if any(c in value for c in "\t\r\n"):
            return f"{name} holds a tab or a line break"
    if not Path(worktree).is_absolute():
        return "worktree isn't an absolute path"
    if "/" in state or state in (".", ".."):
        return "state isn't a bare folder name"
    if pr != "-" and not re.fullmatch(r"[1-9][0-9]*", pr):
        return "pr is neither - nor a number"
    if any(c.isspace() for c in session):
        return "session holds a space"
    if not stage_ok(stage):
        return f"stage {stage} isn't one of {', '.join(STAGES_FIXED)} or round-<N>"
    del branch
    return None


def read_table(path: Path) -> tuple[list[list[str]], list[str]]:
    """The valid lines' fields, and a message for each invalid line."""
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return [], []
    except OSError as error:
        raise CantLook(f"can't read pull-requests.tsv ({type(error).__name__})") from None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise CantLook("pull-requests.tsv isn't UTF-8 text") from None
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    rows, problems = [], []
    for number, line in enumerate(lines, start=1):
        if number == 1:
            if line != "\t".join(HEADER):
                problems.append("line 1: not the header (" + ", ".join(HEADER) + ")")
            continue
        if line.strip() == "":
            problems.append(f"line {number}: a blank line")
            continue
        if line.startswith("#"):
            problems.append(f"line {number}: a comment")
            continue
        fields = line.split("\t")
        problem = field_problem(fields)
        if problem:
            problems.append(f"line {number}: {problem}")
        else:
            rows.append(fields)
    return rows, problems


def write_table(path: Path, rows: list[list[str]]) -> None:
    text = "\t".join(HEADER) + "\n" + "".join("\t".join(row) + "\n" for row in rows)
    replace_file(path, text)


def check_value(name: str, value: str) -> None:
    if any(c in value for c in "\t\r\n"):
        raise Refused(f"refused: {name} holds a tab or a line break; file unchanged")


def change_table(cwd: Path, change) -> list[str]:
    state = state_dir(cwd)
    path = state / "pull-requests.tsv"
    with FolderLock(state / "pull-requests.lock"):
        rows, problems = read_table(path)
        if problems:
            raise Refused("refused: pull-requests.tsv has lines that aren't valid; file unchanged\n"
                          + "\n".join(problems))
        message = change(rows)
        for row in rows:
            problem = field_problem(row)
            if problem:
                raise Refused(f"refused: {problem}; file unchanged")
        write_table(path, rows)
    return [message]


def description(branch: str) -> str:
    """A branch's description: exactly the part after its last `/`, or the whole name (spec 0014, R15)."""
    return branch.rsplit("/", 1)[-1]


def work_file_branch(folder: Path) -> str | None:
    """The branch a state folder's work.md names on its `Branch: ` line; None when it has no work.md.

    A work.md without that line gives "" (spec 0014, R15).
    """
    try:
        text = (folder / "work.md").read_text(encoding="utf-8")
    except (FileNotFoundError, NotADirectoryError):
        return None
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't read {shown(folder / 'work.md')} ({type(error).__name__})") from None
    for line in text.splitlines():
        if line.startswith("Branch: "):
            return line[len("Branch: "):]
    return ""


def prs_add(cwd: Path, a: argparse.Namespace) -> list[str]:
    values = [a.branch, a.worktree, a.state, a.pr, a.session, a.stage]
    for name, value in zip(HEADER, values):
        check_value(name, value)
    if a.state != description(a.branch):
        raise Refused(f"refused: the state folder {a.state} isn't named for the branch's description, "
                      f"{description(a.branch)} (the part after its last '/'); file unchanged")

    def change(rows: list[list[str]]) -> str:
        if any(row[0] == a.branch for row in rows):
            raise Refused(f"refused: {a.branch} already has a line; file unchanged")
        named = work_file_branch(state_dir(cwd) / a.state)
        if named == "":
            raise Refused(f"refused: {a.state}/work.md has no 'Branch: ' line; file unchanged")
        if named is not None and named != a.branch:
            raise Refused(f"refused: {a.state}/work.md names the branch {named}, not {a.branch}; "
                          "file unchanged")
        rows.append(values)
        return f"added {a.branch}"

    return change_table(cwd, change)


def watched_lines(folder: Path) -> list[str]:
    """The lines of a state folder's watching.txt that aren't blank; none when it has none."""
    try:
        text = (folder / "watching.txt").read_text(encoding="utf-8")
    except (FileNotFoundError, NotADirectoryError):
        return []
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't read {shown(folder / 'watching.txt')} ({type(error).__name__})") from None
    return [line for line in text.splitlines() if line.strip()]


def prs_rename(cwd: Path, a: argparse.Namespace) -> list[str]:
    """Give a line the branch its worktree has, its state folder renamed to match (spec 0014, R15, F16)."""
    check_value("branch", a.to)
    if not a.to:
        raise Refused("refused: --to is empty; file unchanged")
    new_work = description(a.to)
    if new_work in (".", "..") or new_work == "":
        raise Refused(f"refused: {a.to} has no description to name a state folder by; file unchanged")
    state = state_dir(cwd)
    path = state / "pull-requests.tsv"
    with FolderLock(state / "pull-requests.lock"):
        rows, problems = read_table(path)
        if problems:
            raise Refused("refused: pull-requests.tsv has lines that aren't valid; file unchanged\n"
                          + "\n".join(problems))
        matches = [row for row in rows if row[0] == a.branch]
        if not matches:
            raise Refused(f"refused: {a.branch} has no line; file unchanged")
        if any(row[0] == a.to for row in rows):
            raise Refused(f"refused: {a.to} already has a line; file unchanged")
        row = matches[0]
        old_folder, new_folder = state / row[2], state / new_work
        if new_work != row[2]:
            try:
                os.lstat(new_folder)
                raise Refused(f"refused: the state folder {new_work} is already taken; nothing changed")
            except FileNotFoundError:
                pass
            except OSError as error:
                raise CantLook(f"can't look at {shown(new_folder)} ({type(error).__name__})") from None
            if not old_folder.is_dir():
                raise Refused(f"refused: {a.branch}'s state folder {row[2]} isn't there; nothing changed")
        listed = watched_lines(old_folder)
        if listed:
            raise Refused(f"refused: {row[2]}/watching.txt lists {len(listed)} piece(s) of work; "
                          "take them off first; nothing changed")
        moved = new_work != row[2]
        if moved:
            try:
                os.rename(old_folder, new_folder)
            except OSError as error:
                raise CantLook(f"can't rename {row[2]} to {new_work} ({type(error).__name__}); "
                               "nothing changed") from None
        row[0], row[2] = a.to, new_work
        try:
            write_table(path, rows)
        except BaseException as error:
            if moved:
                try:
                    os.rename(new_folder, old_folder)
                except OSError:
                    raise CantLook(f"couldn't write pull-requests.tsv, and couldn't put {new_work} "
                                   f"back as {old_folder.name}: tell the maintainer") from None
            if isinstance(error, Exception):
                raise CantLook(f"couldn't write pull-requests.tsv ({type(error).__name__}); "
                               f"put the state folder back as {old_folder.name}; nothing changed") from None
            raise
    return [f"renamed {a.branch} to {a.to}" + (f", its state folder now {new_work}" if moved else "")]


def prs_set(cwd: Path, a: argparse.Namespace) -> list[str]:
    updates = {"pr": a.pr, "session": a.session, "stage": a.stage}
    if all(value is None for value in updates.values()):
        raise Refused("refused: give --pr, --session or --stage")
    for name, value in updates.items():
        if value is not None:
            check_value(name, value)

    def change(rows: list[list[str]]) -> str:
        for row in rows:
            if row[0] == a.branch:
                for name, value in updates.items():
                    if value is not None:
                        row[HEADER.index(name)] = value
                return f"set {a.branch}"
        raise Refused(f"refused: {a.branch} has no line; file unchanged")

    return change_table(cwd, change)


def prs_remove(cwd: Path, a: argparse.Namespace) -> list[str]:
    def change(rows: list[list[str]]) -> str:
        for index, row in enumerate(rows):
            if row[0] == a.branch:
                del rows[index]
                return f"removed {a.branch}"
        raise Refused(f"refused: {a.branch} has no line; file unchanged")

    return change_table(cwd, change)


def find_row(cwd: Path, branch: str) -> list[str]:
    rows, problems = read_table(state_dir(cwd) / "pull-requests.tsv")
    if problems:
        raise Refused("refused: pull-requests.tsv has lines that aren't valid\n" + "\n".join(problems))
    for row in rows:
        if row[0] == branch:
            return row
    raise Refused(f"refused: {branch} has no line in pull-requests.tsv")


# --- the TODO.md ID counter (R7) ----------------------------------------------------


def highest_on_main(main: Path) -> int:
    fetch = git("fetch", "--quiet", "origin", "+refs/heads/main:refs/remotes/origin/main", cwd=main)
    if fetch.returncode != 0:
        raise CantLook("git couldn't fetch origin/main")
    highest = 0
    for name in ("TODO.md", "CHANGELOG.md"):
        text = git_out("show", f"origin/main:{name}", cwd=main, what=f"read {name} on origin/main")
        for match in TODO_ID.finditer(text):
            highest = max(highest, int(match.group(1)))
    return highest


def next_id(cwd: Path) -> list[str]:
    main = main_checkout(cwd)
    state = state_dir(cwd)
    counter = state / "todo-id-next"
    with FolderLock(state / "todo-id.lock"):
        highest = highest_on_main(main)
        stored = 0
        try:
            text = counter.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            text = ""
        except OSError as error:
            raise CantLook(f"can't read the ID counter ({type(error).__name__})") from None
        if text:
            if not text.isdigit():
                raise Refused("refused: the ID counter holds something other than a number")
            stored = int(text)
        given = max(stored, highest + 1)
        replace_file(counter, f"{given + 1}\n")
    return [f"T{given}"]


# --- removing a worktree (R10) --------------------------------------------------------


def worktrees(main: Path) -> dict[str, str]:
    """Each worktree's path, resolved, and its branch (or "" when detached)."""
    out = git_out("worktree", "list", "--porcelain", cwd=main, what="list the worktrees")
    found: dict[str, str] = {}
    path = None
    for line in out.split("\n"):
        if line.startswith("worktree "):
            path = str(Path(line[len("worktree "):]).resolve())
            found[path] = ""
        elif line.startswith("branch refs/heads/") and path is not None:
            found[path] = line[len("branch refs/heads/"):]
    return found


def branch_head(main: Path, branch: str) -> str:
    result = git("rev-parse", "--verify", "--quiet", f"refs/heads/{branch}^{{commit}}", cwd=main)
    if result.returncode != 0:
        raise Refused(f"refused: no local branch {branch}")
    return result.stdout.strip()


def worktree_head(worktree: Path) -> str:
    return git_out("rev-parse", "--verify", "HEAD^{commit}", cwd=worktree,
                   what="read the worktree's HEAD").strip()


def gh_pr(main: Path, number: str) -> tuple[str, str]:
    env = {**os.environ}
    result = subprocess.run(["gh", "pr", "view", number, "--json", "state,headRefOid",
                             "--jq", '.state + " " + .headRefOid'],
                            cwd=main, capture_output=True, text=True, check=False, env=env)
    parts = result.stdout.split()
    if result.returncode != 0 or len(parts) != 2:
        raise CantLook(f"gh couldn't read pull request #{number}")
    return parts[0], parts[1]


def status_entries(worktree: Path, *extra: str) -> list[str]:
    out = git_out("status", "--porcelain=v1", "-z", *extra, cwd=worktree,
                  what="read the worktree's status")
    entries = []
    parts = out.split("\0")
    index = 0
    while index < len(parts):
        part = parts[index]
        index += 1
        if not part:
            continue
        entries.append(part)
        if part[:1] in "RC":  # a rename or copy names its source in the next field
            index += 1
    return entries


def ignored_allowed(path: str) -> bool:
    if path in ALLOWED_IGNORED_EXACT:
        return True
    if path.endswith("__pycache__/") and (path == "__pycache__/" or path.endswith("/__pycache__/")):
        return True
    return path == ".DS_Store" or path.endswith("/.DS_Store")


def unsent_notes(work_file: Path) -> list[str]:
    try:
        text = work_file.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise Refused(f"refused: no work file at {shown(work_file)}") from None
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't read the work file ({type(error).__name__})") from None
    # Every line under the heading is a note, whatever its form, unless it
    # starts with the sent marker: a form the check didn't know would
    # otherwise pass unread. With no heading there is nothing to read, so
    # that is refused rather than passed.
    unsent, inside, found = [], False, False
    for line in text.split("\n"):
        if line.startswith("## "):
            inside = line.rstrip() == CARRY_OVER
            found = found or inside
            continue
        if inside and line.strip() and not line.startswith(SENT):
            unsent.append(line)
    if not found:
        raise Refused(f"refused: the work file {shown(work_file)} has no '{CARRY_OVER}' heading")
    return unsent


def removal_check(cwd: Path, branch: str) -> tuple[str, list[str]]:
    """Refuse with what it found, or say how the branch is to be deleted: -d or -D."""
    main = main_checkout(cwd)
    _, worktree_field, state, pr, _, _ = find_row(cwd, branch)
    worktree = Path(worktree_field)
    listed = worktrees(main)
    if str(worktree.resolve()) not in listed or not os.path.isdir(worktree):
        raise Refused(f"refused: the worktree {shown(worktree)} is already gone; record it (F17)")
    head = branch_head(main, branch)
    checked_out = listed[str(worktree.resolve())]
    # Archiving the session detaches the worktree's HEAD (F24): accept it at the branch's head.
    if checked_out != branch and not (checked_out == "" and worktree_head(worktree) == head):
        raise Refused(f"refused: {shown(worktree)} doesn't have {branch} checked out")
    lines = []
    if pr == "-":
        unpushed = git_out("rev-list", f"refs/heads/{branch}", "--not", "--remotes=origin",
                           cwd=main, what="list the branch's commits")
        if unpushed.strip():
            raise Refused(f"refused: {branch} has commits on no remote-tracking branch of origin")
        flag = "-d"
        lines.append(f"{branch} has no pull request and every commit is on origin")
    else:
        state_name, head_ref = gh_pr(main, pr)
        if state_name == "MERGED":
            if head != head_ref:
                raise Refused(f"refused: {branch}'s head isn't #{pr}'s merged headRefOid")
            merged = git("merge-base", "--is-ancestor", f"refs/heads/{branch}",
                         "refs/remotes/origin/main", cwd=main)
            flag = "-d" if merged.returncode == 0 else "-D"
            lines.append(f"#{pr} merged; {branch}'s head is its headRefOid")
        elif state_name == "CLOSED":
            unpushed = git_out("rev-list", f"refs/heads/{branch}", "--not", "--remotes=origin",
                               cwd=main, what="list the branch's commits")
            if unpushed.strip():
                raise Refused(f"refused: closed #{pr}'s branch {branch} has commits not on origin")
            flag = "-d"
            lines.append(f"#{pr} closed; {branch} is on origin")
        else:
            raise Refused(f"refused: #{pr} is {state_name.lower()}, not merged or closed")
    changed = status_entries(worktree)
    if changed:
        raise Refused("refused: the worktree has changes or untracked files: "
                      + ", ".join(changed[:5]))
    for name in ("state", "tools"):
        copy = worktree / ".claude" / name
        try:
            os.lstat(copy)
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError as error:
            raise CantLook(f"can't look at {shown(copy)} ({type(error).__name__})") from None
        if name == "state":
            clear = (f"move any of this pull request's own files into "
                     f"{shown(state_dir(cwd) / state)}/, then delete the copy with python3 "
                     "scripts/pr-state.py delete-stale-copies (F23)")
        else:
            clear = "delete the stale copy with python3 scripts/pr-state.py delete-stale-copies (F23)"
        raise Refused(f"refused: a copy of .claude/{name}/ is still in the worktree; {clear}")
    ignored = [entry[3:] for entry in status_entries(worktree, "--ignored=matching")
               if entry.startswith("!! ")]
    others = [path for path in ignored if not ignored_allowed(path)]
    if others:
        raise Refused("refused: the worktree holds ignored paths not on the list: "
                      + ", ".join(others[:5]))
    notes = unsent_notes(state_dir(cwd) / state / "work.md")
    if notes:
        raise Refused(f"refused: the work file has {len(notes)} carry-over note(s) not marked sent")
    lines.append(f"clean: delete the branch with git branch {flag}")
    return flag, lines


def remove(cwd: Path, branch: str) -> list[str]:
    main = main_checkout(cwd)
    flag, lines = removal_check(cwd, branch)
    worktree = Path(find_row(cwd, branch)[1])
    result = git("worktree", "remove", str(worktree), cwd=main)  # never --force
    if result.returncode != 0:
        raise Refused(f"refused: git worktree remove failed for {shown(worktree)}")
    lines.append(f"removed the worktree {shown(worktree)}")
    deleted = git("branch", flag, branch, cwd=main)
    left = False
    if deleted.returncode != 0:
        if flag == "-D":
            raise Refused(f"refused: git branch -D {branch} failed")
        left = True
        lines.append(f"left the branch {branch}: git branch -d refused it; report it")
    else:
        lines.append(f"deleted the branch {branch} with git branch {flag}")
    if str(worktree.resolve()) in worktrees(main):
        raise Refused(f"refused: {shown(worktree)} is still listed by git worktree list")
    still = git("rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", cwd=main)
    if not left and still.returncode == 0:
        raise Refused(f"refused: {branch} is still a local branch")
    lines.extend(prs_remove(cwd, argparse.Namespace(branch=branch)))
    return lines


# --- the merge lock (R15) ---------------------------------------------------------------


def merge_lock(cwd: Path) -> Path:
    return state_dir(cwd) / "merge.lock"


def lock_holder(lock: Path) -> tuple[str, str] | None:
    try:
        text = (lock / "holder").read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        if os.path.isdir(lock):
            return ("?", "?")
        return None
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't read the merge lock ({type(error).__name__})") from None
    parts = text.split("\t")
    return (parts[0], parts[1]) if len(parts) == 2 else ("?", "?")


def check_pr(number: str) -> None:
    if not re.fullmatch(r"[1-9][0-9]*", number):
        raise Refused("refused: --pr takes a pull request's number")


def lock_take(cwd: Path, number: str) -> list[str]:
    check_pr(number)
    lock = merge_lock(cwd)
    try:
        os.mkdir(lock)
    except FileExistsError:
        holder = lock_holder(lock) or ("?", "?")
        raise Refused(f"refused: the merge lock is held by #{holder[0]} since {holder[1]}; "
                      "wait for its release, or, if no merge of that pull request is under way, "
                      "tell the maintainer") from None
    except OSError as error:
        raise CantLook(f"can't take the merge lock ({type(error).__name__})") from None
    taken = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    try:
        (lock / "holder").write_text(f"{number}\t{taken}\n", encoding="utf-8")
    except OSError as error:
        shutil.rmtree(lock, ignore_errors=True)
        raise CantLook(f"can't write the merge lock's holder ({type(error).__name__})") from None
    return [f"merge lock taken by #{number} at {taken}"]


def lock_release(cwd: Path, number: str) -> list[str]:
    check_pr(number)
    lock = merge_lock(cwd)
    holder = lock_holder(lock)
    if holder is None:
        raise Refused("refused: the merge lock isn't held")
    if holder[0] != number:
        raise Refused(f"refused: the merge lock is held by #{holder[0]} since {holder[1]}, "
                      f"not #{number}; left in place")
    try:
        os.unlink(lock / "holder")
        os.rmdir(lock)
    except OSError as error:
        raise CantLook(f"can't release the merge lock ({type(error).__name__})") from None
    return [f"merge lock released by #{number}"]


def lock_status(cwd: Path) -> list[str]:
    holder = lock_holder(merge_lock(cwd))
    if holder is None:
        return ["merge lock free"]
    return [f"merge lock held by #{holder[0]} since {holder[1]}"]


def check_worktree_is_the_prs(cwd: Path, number: str, worktree: Path) -> None:
    """Refuse unless the worktree is the one pull-requests.tsv gives the pull request, on its branch."""
    rows, problems = read_table(state_dir(cwd) / "pull-requests.tsv")
    if problems:
        raise Refused("refused: pull-requests.tsv has lines that aren't valid\n" + "\n".join(problems))
    matches = [row for row in rows if row[3] == number]
    if not matches:
        raise Refused(f"refused: #{number} has no line in pull-requests.tsv")
    branch, recorded = matches[0][0], Path(matches[0][1])
    if recorded.resolve() != worktree.resolve():
        raise Refused(f"refused: {shown(worktree)} isn't #{number}'s worktree, "
                      f"{shown(recorded)} (pull-requests.tsv)")
    if worktrees(main_checkout(cwd)).get(str(worktree.resolve())) != branch:
        raise Refused(f"refused: {shown(worktree)} doesn't have {branch} checked out")


def merge_prepare(cwd: Path, number: str, worktree_arg: str) -> list[str]:
    lines = lock_take(cwd, number)
    try:
        worktree = Path(worktree_arg)
        if not worktree.is_absolute() or not os.path.isdir(worktree):
            raise Refused(f"refused: no worktree at {shown(worktree)}")
        check_worktree_is_the_prs(cwd, number, worktree)
        fetch = git("fetch", "--quiet", "origin", "+refs/heads/main:refs/remotes/origin/main",
                    cwd=worktree)
        if fetch.returncode != 0:
            raise CantLook("git couldn't fetch origin/main")
        behind = git("merge-base", "--is-ancestor", "refs/remotes/origin/main", "HEAD", cwd=worktree)
        if behind.returncode == 0:
            lines.append("up-to-date: the branch has origin/main; merge no main, "
                         "and go on under the lock")
        elif behind.returncode == 1:
            lines.append("behind: take out the assembled fragments (python3 scripts/fragments.py "
                         "take-out), merge main into the branch, then assemble again, under the lock")
        else:
            raise CantLook("git couldn't compare the branch with origin/main")
    except BaseException:
        lock_release(cwd, number)
        raise
    return lines


# --- the one-time move into the state root (R4, Rollout) ------------------------------------

MOVED = ("pull-requests.tsv", "todo-id-next", "memory", "specs")
OLD_LOCKS = ("pull-requests.lock", "todo-id.lock")


def nothing_moved(message: str) -> Refused:
    return Refused(f"refused: {message}; nothing moved")


def read_all(name: str, path: Path) -> bool:
    """Whether the old `name` is there; refuse unless every file in it can be read."""
    def unreadable(error: OSError) -> Refused:
        return nothing_moved(f"can't read the old {name} ({type(error).__name__})")

    try:
        mode = os.lstat(path).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return False
    except OSError as error:
        raise unreadable(error) from None

    def fail(error: OSError) -> None:
        raise unreadable(error)

    try:
        if stat.S_ISDIR(mode):
            for top, _, files in os.walk(path, onerror=fail):
                for file in files:
                    with open(os.path.join(top, file), "rb") as stream:
                        stream.read(1)
        else:
            with open(path, "rb") as stream:
                stream.read(1)
    except OSError as error:
        raise unreadable(error) from None
    return True


def target_free(name: str, target: Path) -> None:
    """Refuse unless the state root's `name` is absent, the bare header, or an empty folder."""
    try:
        mode = os.lstat(target).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return
    except OSError as error:
        raise CantLook(f"can't look at the state root's {name} ({type(error).__name__})") from None
    try:
        if name == "pull-requests.tsv" and stat.S_ISREG(mode):
            if target.read_text(encoding="utf-8") == "\t".join(HEADER) + "\n":
                return
        elif name in ("memory", "specs") and stat.S_ISDIR(mode) and not os.listdir(target):
            return
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't look at the state root's {name} ({type(error).__name__})") from None
    raise nothing_moved(f"{name} is already in the state root, with something in it")


def move_state(cwd: Path) -> list[str]:
    root = state_dir(cwd)
    old = main_checkout(cwd) / ".claude" / "state"
    present = {name: read_all(name, old / name) for name in MOVED}
    if present["pull-requests.tsv"]:
        rows, problems = read_table(old / "pull-requests.tsv")
        if problems:
            raise nothing_moved("the old pull-requests.tsv has lines that aren't valid: "
                                + "; ".join(problems))
        if rows:
            raise nothing_moved(f"a pull request is open in the old pull-requests.tsv "
                                f"({len(rows)} line(s))")
    holder = lock_holder(old / "merge.lock")
    if holder is not None:
        raise nothing_moved(f"the merge lock is held by #{holder[0]} since {holder[1]} in the old place")
    for name in OLD_LOCKS:
        if os.path.lexists(old / name):
            raise nothing_moved(f"{name} is held in the old place")
    for name in MOVED:
        if present[name]:
            target_free(name, root / name)
    lines = []
    for name in MOVED:
        if not present[name]:
            lines.append(f"no {name} to move")
            continue
        target = root / name
        try:
            if os.path.isdir(target) and not os.path.islink(target):
                os.rmdir(target)  # an empty folder, as target_free found it
            os.replace(old / name, target)
        except OSError as error:
            raise CantLook(f"can't move {name} ({type(error).__name__}); moved so far: "
                           + (", ".join(lines) or "nothing")) from None
        lines.append(f"moved {name} to the state root")
    return lines


# --- the command line -----------------------------------------------------------------


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = top.add_subparsers(dest="command", required=True)
    for name in ("main-checkout", "state-root", "make-state-root", "move-state",
                 "delete-stale-copies"):
        commands.add_parser(name)
    prs = commands.add_parser("prs").add_subparsers(dest="action", required=True)
    add = prs.add_parser("add")
    add.add_argument("--branch", required=True)
    add.add_argument("--worktree", required=True)
    add.add_argument("--state", required=True)
    add.add_argument("--pr", default="-")
    add.add_argument("--session", default="-")
    add.add_argument("--stage", default="building")
    change = prs.add_parser("set")
    change.add_argument("--branch", required=True)
    change.add_argument("--pr")
    change.add_argument("--session")
    change.add_argument("--stage")
    gone = prs.add_parser("remove")
    gone.add_argument("--branch", required=True)
    rename = prs.add_parser("rename")
    rename.add_argument("--branch", required=True)
    rename.add_argument("--to", required=True)
    prs.add_parser("list")
    prs.add_parser("count")
    commands.add_parser("next-id")
    for name in ("removal-check", "remove"):
        command = commands.add_parser(name)
        command.add_argument("--branch", required=True)
    lock = commands.add_parser("lock").add_subparsers(dest="action", required=True)
    for name in ("take", "release"):
        lock.add_parser(name).add_argument("--pr", required=True)
    lock.add_parser("status")
    prepare = commands.add_parser("merge-prepare")
    prepare.add_argument("--pr", required=True)
    prepare.add_argument("--worktree", required=True)
    return top


def run(a: argparse.Namespace, cwd: Path) -> tuple[list[str], list[str]]:
    """Standard output lines and standard error lines."""
    if a.command == "main-checkout":
        return [str(main_checkout(cwd))], []
    if a.command == "state-root":
        return [str(state_dir(cwd))], []
    if a.command == "make-state-root":
        return make_state_root(cwd), []
    if a.command == "move-state":
        return move_state(cwd), []
    if a.command == "delete-stale-copies":
        return delete_stale_copies(cwd), []
    if a.command == "prs":
        if a.action in ("list", "count"):
            rows, problems = read_table(state_dir(cwd) / "pull-requests.tsv")
            if a.action == "count":
                # R9 counts every line below the header: one that can't be
                # read can't be left out of the count, so the count can't look.
                if problems:
                    raise CantLook(f"pull-requests.tsv has {len(problems)} line(s) not in R5's form: "
                                   + "; ".join(problems))
                return [str(len(rows))], problems
            return ["\t".join(row) for row in rows], problems
        return {"add": prs_add, "set": prs_set, "remove": prs_remove,
                "rename": prs_rename}[a.action](cwd, a), []
    if a.command == "next-id":
        return next_id(cwd), []
    if a.command == "removal-check":
        return removal_check(cwd, a.branch)[1], []
    if a.command == "remove":
        return remove(cwd, a.branch), []
    if a.command == "lock":
        if a.action == "take":
            return lock_take(cwd, a.pr), []
        if a.action == "release":
            return lock_release(cwd, a.pr), []
        return lock_status(cwd), []
    if a.command == "merge-prepare":
        return merge_prepare(cwd, a.pr, a.worktree), []
    raise CantLook("unknown command")


def main() -> int:
    arguments = parser().parse_args()
    try:
        out, err = run(arguments, Path.cwd())
    except Refused as error:
        print(shown(error), file=sys.stderr)
        return 1
    except CantLook as error:
        print(f"can't look: {shown(error)}", file=sys.stderr)
        return 2
    except Exception as error:  # any other failure means the script didn't look
        # Only the error's type: its text can hold a path with the user name.
        print(f"can't look: the script failed unexpectedly ({type(error).__name__})", file=sys.stderr)
        return 2
    for line in out:
        print(line)
    for line in err:
        print(shown(line), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
