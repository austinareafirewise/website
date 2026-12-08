#!/usr/bin/env python3
"""Point Claude Code's auto-memory at this repository's ignored state folder.

    python3 scripts/setup-claude-memory.py

Run it once in each clone, from the main checkout or any of its worktrees
(spec 0002, R4). It finds the main checkout -- the folder holding the git
directory every worktree shares -- and writes the absolute path of that
checkout's `.claude/state/memory/` into the main checkout's
`.claude/settings.local.json` as `autoMemoryDirectory`, creating the folder
if it isn't there. Every other key in the settings file is kept as it is.

Why a script: Claude Code takes only an absolute path, or one starting
`~/`, for `autoMemoryDirectory`, so a tracked settings file can't name a
folder inside whichever checkout is in use. From Claude Code v2.1.211 a
worktree reads its local settings from the main checkout's file, so one run
covers every worktree; an older Claude Code reads each worktree's own file,
and a worktree there keeps Claude Code's default memory folder.

Both the settings file and the memory folder must be ignored by git, so
nothing personal can be committed by mistake; the script refuses to write
otherwise.

Exit status: 0 when the setting is in place (written now, or already
right); 2 when it can't be set (not in a git checkout, a layout it doesn't
recognise, a settings file that isn't a JSON object, or a path git doesn't
ignore), with a message saying which.
"""

import json
import os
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
    check_ignored(checkout, ".claude/state/memory/note.md")

    memory = checkout / ".claude" / "state" / "memory"
    settings_path = checkout / ".claude" / "settings.local.json"
    settings = read_settings(settings_path)
    wanted = str(memory)

    memory.mkdir(parents=True, exist_ok=True)
    if settings.get(KEY) == wanted:
        return f"already set: {KEY} is {shown(memory)}"
    settings[KEY] = wanted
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
