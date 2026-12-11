#!/usr/bin/env python3
"""Point Claude Code's auto-memory at the memory folder in the state root.

    python3 scripts/setup-claude-memory.py

Run it once in each clone, from the main checkout or any of its worktrees
(spec 0002, R4; spec 0013, R4). It finds the main checkout -- the folder
holding the git directory every worktree shares -- and the state root
beside it, `<parent>/<name>-state/`, and writes the absolute path of the
state root's `memory/` into the main checkout's
`.claude/settings.local.json` as `autoMemoryDirectory`, creating `memory/`
if it isn't there. Every other key in the settings file is kept as it is.

It never makes the state root itself (`python3 scripts/pr-state.py
make-state-root` does, once): a missing state root is "couldn't look", so a
moved or lost one is never replaced by an empty one without a word (spec
0013, F33). Until 2026-12-11 the memory folder was the main checkout's
`.claude/state/memory/`; the desktop app refuses a worktree session's
writes there, so it moved to the state root, outside every checkout.

Why a script: Claude Code takes only an absolute path, or one starting
`~/`, for `autoMemoryDirectory`, so a tracked settings file can't name a
folder inside whichever checkout is in use. From Claude Code v2.1.211 a
worktree reads its local settings from the main checkout's file, so one run
covers every worktree; an older Claude Code reads each worktree's own file,
and a worktree there keeps Claude Code's default memory folder.

The settings file must be ignored by git, and the memory folder must be
outside every git checkout, so nothing personal can be committed by
mistake; the script refuses to write otherwise. Being outside is checked by
asking git whether the state root is in a work tree: `git check-ignore`
can't judge a path outside the repository (it exits 128).

Exit status: 0 when the setting is in place (written now, or already
right); 2 when it can't be set (not in a git checkout, a layout it doesn't
recognise, a state root that is missing or can't be looked at, a state root
inside a git checkout, a settings file that isn't a JSON object, or a path
git doesn't ignore), with a message saying which.
"""

import json
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

KEY = "autoMemoryDirectory"


class SetupError(Exception):
    """Something that stops the setting being written safely."""


def git(*args: str, cwd: Path) -> str:
    """Run git in `cwd` and return its output, stripped; raise on failure."""
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or f"git {' '.join(args)} failed"
        raise SetupError(message)
    return result.stdout.strip()


def main_checkout(start: Path) -> Path:
    """Return the main checkout of the repository that `start` is in."""
    common = Path(
        git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=start)
    )
    if common.name != ".git" or not common.is_dir():
        raise SetupError(
            "the shared git directory isn't a .git folder inside a checkout "
            "(a bare repository, or a layout this script doesn't know)"
        )
    return common.parent


def check_ignored(checkout: Path, relative: str) -> None:
    """Refuse unless git ignores `relative` in `checkout`."""
    result = subprocess.run(
        ["git", "check-ignore", "-q", "--no-index", "--", relative],
        cwd=checkout,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 1:
        raise SetupError(f"{relative} isn't ignored by git, so it could be committed")
    if result.returncode != 0:
        raise SetupError(result.stderr.strip() or "git check-ignore failed")


def state_root(checkout: Path) -> Path:
    """Return the state root beside `checkout`, refusing one that isn't there.

    Decided by `os.stat` and the exception it raises, not `pathlib`'s
    checks, which read a folder that can't be looked at as not there
    (CLAUDE.md's lesson). Nothing is made here.
    """
    root = checkout.parent / f"{checkout.name}-state"
    try:
        mode = os.stat(root).st_mode
    except (FileNotFoundError, NotADirectoryError) as error:
        # Making one is advice only for the first set-up: a state root gone
        # missing later is reported, never replaced by an empty one (F33).
        raise SetupError(
            f"couldn't look: the state root {shown(root)} isn't there: if this is the "
            "first set-up after T184's build, the coordinating session makes it with "
            "python3 scripts/pr-state.py make-state-root; otherwise the checkout or the "
            "state root has moved, or this is another clone: stop and tell the "
            "maintainer; don't make a new one"
        ) from error
    except OSError as error:
        raise SetupError(
            f"couldn't look at the state root {shown(root)}: {type(error).__name__}"
        ) from error
    if not stat.S_ISDIR(mode):
        raise SetupError(f"couldn't look: the state root {shown(root)} isn't a folder")
    try:
        os.listdir(root)
    except OSError as error:
        raise SetupError(
            f"couldn't look at the state root {shown(root)}: {type(error).__name__}"
        ) from error
    return root


def check_outside_checkouts(folder: Path) -> None:
    """Refuse unless `folder` is outside every git work tree."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=folder,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as error:
        # A folder that is there but can't be entered raises here, before
        # git runs (CLAUDE.md's lesson on a process's folder).
        raise SetupError(
            f"couldn't look at the state root {shown(folder)}: {type(error).__name__}"
        ) from error
    if result.returncode == 0:
        raise SetupError(
            f"the state root {shown(folder)} is inside a git checkout, so the "
            "memory folder could be committed"
        )
    # Only git's own answer means outside every checkout; any other failure
    # is the tool failing, not a finding (CLAUDE.md, "Tell a finding apart
    # from the tool failing").
    if result.returncode != 128 or "not a git repository" not in result.stderr:
        raise SetupError(
            f"couldn't look whether the state root {shown(folder)} is inside a git "
            f"checkout: git exited {result.returncode}"
        )


def read_settings(path: Path) -> dict:
    """Return the settings file's JSON object, or an empty one if it's absent."""
    if not path.exists():
        return {}
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise SetupError(f"can't read {path.name}: {error}") from error
    if not isinstance(settings, dict):
        raise SetupError(f"{path.name} doesn't hold a JSON object")
    return settings


def write_settings(path: Path, settings: dict) -> None:
    """Write `settings` to `path` in one step, so a failure leaves the old file."""
    text = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".settings.")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(text)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def shown(path: Path) -> str:
    """Show a path under the home folder as ~/..., never in full."""
    home = Path.home()
    try:
        return "~/" + str(path.relative_to(home))
    except ValueError:
        return str(path)


def setup(start: Path) -> str:
    """Put the setting in place; return what was done, for the user."""
    checkout = main_checkout(start)
    check_ignored(checkout, ".claude/settings.local.json")
    root = state_root(checkout)
    check_outside_checkouts(root)

    memory = root / "memory"
    settings_path = checkout / ".claude" / "settings.local.json"
    settings = read_settings(settings_path)
    wanted = str(memory)

    try:
        memory.mkdir(exist_ok=True)
    except OSError as error:
        raise SetupError(
            f"couldn't look: can't make {shown(memory)}: {type(error).__name__}"
        ) from error
    if settings.get(KEY) == wanted:
        return f"already set: {KEY} is {shown(memory)}"
    settings[KEY] = wanted
    # The checkout's own `.claude/` (ignored, checked above); until
    # 2026-12-11 making the memory folder inside it made it too.
    settings_path.parent.mkdir(exist_ok=True)
    write_settings(settings_path, settings)
    return f"set {KEY} to {shown(memory)} in {shown(settings_path)}"


def main() -> int:
    try:
        print(setup(Path.cwd()))
    except SetupError as error:
        print(f"setup-claude-memory: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
