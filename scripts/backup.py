#!/usr/bin/env python3
"""Back up the main checkout, and the state root beside it, one way.

    python3 scripts/backup.py [--dry-run]

Run by the coordinating session in the main checkout each time it reaches
a clean state (after a merge, and `main` fast-forwarded), as
`docs/this-repository.md`'s "The local backup" says (spec 0014, R6). It
copies the state root, `<parent>/<name>-state/` beside the main checkout
(spec 0013, R4), and then the checkout itself, each with `rsync -a
--delete --delete-excluded` into a destination folder of its own, so
neither copy's deletions reach the other, and files gone here are removed
there. Nothing is ever read back from the backup.

It runs only from a clean state, and refuses otherwise, with exit 1:

- run anywhere but the main checkout (a worktree, a folder below the top);
- anything uncommitted or untracked (ignored files aside), shown whatever
  the user's `status.showUntrackedFiles` says (CLAUDE.md's git lesson);
- a branch with no upstream, or commits not on it;
- `git fsck` failing (a damaged repository isn't backed up);
- a destination folder that isn't there, or that is the folder it would
  copy. It never makes a destination.

The two destinations are read from the settings particular to this
computer, `<state root>/local-settings.json` (spec 0014, R3), keys
`backup_checkout_destination` and `backup_state_destination`, each an
absolute path. `scripts/local-settings.example.json` shows the form. The
file is outside every checkout, so no commit can take it, and the backup
copies it to the destination with the rest of the state root. This
script never makes or changes the file.

It leaves out what can be rebuilt, or isn't a copy's to keep:
`.claude/worktrees/` (each worktree's work is on GitHub once pushed, and
its state is in the state root), `.github/a11y/node_modules/`,
`.github/eslint/node_modules/` and `.github/eslint/known-bad/` (spec 0016), macOS's
`.DS_Store` files, and, until Rollout's step 2 of spec 0014 deletes them,
the old scanner cache `.claude/state/tools/` and `.claude/state/t47/clones/`.

rsync's own exit status is checked, and its statistics are read from a
file afterwards, so a filter can't hide a failure. Exit 23 or 24 can mean
only that a file changed or vanished during the copy, which other
sessions writing their state cause now and then (macOS's rsync gives 23
for a vanished file: CLAUDE.md's lesson), so such a copy is tried up to
three times before the backup fails. A finished run adds a line to the
main checkout's `.claude/state/logs/backup.log`; `--dry-run` copies
nothing and writes no line.

Until 2026-12-11 the backup was the maintainer's local tool,
`.claude/tools/backup-to-icloud.sh`, which git ignored, with the
maintainer's own folders written into it; spec 0014 tracked it here, with
tests, and moved the folders into the settings file (ADR 0024).

Exit status: 0 backed up (or, with `--dry-run`, checked and shown); 1
refused, or a copy failed, with a message saying why; 2 couldn't look
(the main checkout or the state root not found, the settings file
missing, unreadable, not a JSON object, or a key missing or not an
absolute path, git failing), with a message saying which. A message shows
a path under the home folder as ~/..., and an unexpected error by its
type only.
"""

from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location("pr_state", HERE / "pr-state.py")
pr_state = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(pr_state)

CantLook = pr_state.CantLook
Refused = pr_state.Refused
shown = pr_state.shown

SETTINGS = "local-settings.json"
# The keys this script reads from the settings file (spec 0014, R3).
KEYS = ("backup_checkout_destination", "backup_state_destination")
TRIES = 3
STATE_EXCLUDES = (".DS_Store",)
CHECKOUT_EXCLUDES = (
    "/.github/a11y/node_modules/",
    "/.github/eslint/node_modules/",
    "/.github/eslint/known-bad/",
    # Until spec 0014's Rollout step 2 deletes them (R2).
    "/.claude/state/tools/",
    "/.claude/state/t47/clones/",
    "/.claude/worktrees/",
    ".DS_Store",
)
STATS = ("Number of files", "Number of regular files", "transferred", "deleted", "Total file size")


def read_settings(state_root: Path, keys: tuple[str, ...]) -> dict[str, Path]:
    """The keys asked for, each an absolute path; "couldn't look" naming the key otherwise."""
    path = state_root / SETTINGS
    wanted = ", ".join(keys)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise CantLook(f"no settings file at {shown(path)}: make it from "
                       f"scripts/local-settings.example.json, with {wanted}") from None
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't read {shown(path)} ({type(error).__name__}), which holds {wanted}") from None
    try:
        settings = json.loads(text)
    except json.JSONDecodeError:
        raise CantLook(f"{shown(path)} isn't JSON; it must hold {wanted}") from None
    if not isinstance(settings, dict):
        raise CantLook(f"{shown(path)} isn't a JSON object; it must hold {wanted}")
    values = {}
    for key in keys:
        if key not in settings:
            raise CantLook(f"{shown(path)} has no {key}")
        value = settings[key]
        if not isinstance(value, str):
            raise CantLook(f"{key} in {shown(path)} isn't a string naming a folder")
        if value.startswith("~"):
            raise CantLook(f"{key} in {shown(path)} starts with ~, which isn't expanded: "
                           "write the absolute path")
        if not os.path.isabs(value):
            raise CantLook(f"{key} in {shown(path)} isn't an absolute path")
        values[key] = Path(value)
    return values


def folder_there(path: Path, what: str) -> None:
    """A destination must be a folder already there; it is never made."""
    try:
        is_folder = os.stat(path).st_mode & 0o170000 == 0o040000
    except (FileNotFoundError, NotADirectoryError):
        raise Refused(f"{what} missing: {shown(path)}; make it, or correct the settings file "
                      "(this script never makes one)") from None
    except OSError as error:
        raise CantLook(f"can't look at {what} {shown(path)} ({type(error).__name__})") from None
    if not is_folder:
        raise Refused(f"{what} isn't a folder: {shown(path)}")


def same_or_inside(a: Path, b: Path) -> bool:
    a, b = a.resolve(), b.resolve()
    return a == b or b in a.parents


def check_clean(main: Path) -> None:
    status = pr_state.git("-c", "status.showUntrackedFiles=normal", "status", "--porcelain",
                          "--untracked-files=all", cwd=main)
    if status.returncode != 0:
        raise CantLook("git status failed")
    if status.stdout.strip():
        raise Refused("not clean: commit first\n" + status.stdout.rstrip())
    if pr_state.git("fetch", "-q", "origin", cwd=main).returncode != 0:
        raise CantLook("git couldn't fetch origin")
    branch = pr_state.git("branch", "--show-current", cwd=main).stdout.strip() or "(detached)"
    upstream = pr_state.git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}", cwd=main)
    if upstream.returncode != 0:
        raise Refused(f"branch {branch} has no upstream: push it first")
    ahead = pr_state.git_out("rev-list", "--count", f"{upstream.stdout.strip()}..HEAD",
                             cwd=main, what="count unpushed commits").strip()
    if ahead != "0":
        raise Refused(f"unpushed commits on {branch}: push first")
    if pr_state.git("fsck", "--no-dangling", cwd=main).returncode != 0:
        raise Refused("git fsck fails here: not backing up a damaged repository")


def copy(source: Path, destination: Path, excludes: tuple[str, ...], dry: bool, out: list[str]) -> None:
    """One rsync, tried up to three times on exit 23 or 24; any other failure stops the backup."""
    what = shown(source)
    arguments = ["rsync", "-a", "--delete", "--delete-excluded"]
    arguments += ["--dry-run"] if dry else []
    for pattern in excludes:
        arguments += ["--exclude", pattern]
    arguments += ["--stats", f"{source}/", f"{destination}/"]
    status = 0
    for attempt in range(1, TRIES + 1):
        with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as stats:
            try:
                status = subprocess.run(arguments, stdout=stats, check=False).returncode
            except OSError as error:
                raise CantLook(f"can't run rsync ({type(error).__name__})") from None
            if status == 0:
                stats.seek(0)
                out += [line.rstrip() for line in stats if line.startswith(STATS)]
                return
        if status in (23, 24):
            print(f"rsync exit {status} copying {what} (try {attempt} of {TRIES}): "
                  "files changed during the copy", file=sys.stderr)
            continue
        raise Refused(f"rsync failed (exit {status}) copying {what}")
    raise Refused(f"rsync failed three times (exit {status}) copying {what}: exit 23 or 24 is a "
                  "partial copy, most often files changing during it; read rsync's messages "
                  "above, and run the backup again when other sessions are quiet")


def backup(cwd: Path, dry: bool) -> list[str]:
    main = pr_state.main_checkout(cwd)
    top = pr_state.git_out("rev-parse", "--show-toplevel", cwd=cwd, what="find the checkout's top")
    if Path(top.strip()).resolve() != main.resolve() or cwd.resolve() != main.resolve():
        raise Refused(f"run it in the main checkout ({shown(main)}), not {shown(cwd)}")
    state = pr_state.state_dir(main)
    settings = read_settings(state, KEYS)
    destination = settings["backup_checkout_destination"]
    state_destination = settings["backup_state_destination"]
    for source, target, key in ((main, destination, KEYS[0]), (state, state_destination, KEYS[1])):
        if same_or_inside(target, source) or same_or_inside(source, target):
            raise Refused(f"{key} ({shown(target)}) is the folder it would copy, or holds it, "
                          "or is inside it")
    # Nor may a destination be, hold or sit inside the other destination or the
    # other source: the checkout's copy runs with --delete, and would remove a
    # state copy made inside it moments before, after it was reported done.
    if same_or_inside(destination, state_destination) or same_or_inside(state_destination, destination):
        raise Refused(f"{KEYS[0]} ({shown(destination)}) and {KEYS[1]} ({shown(state_destination)}): "
                      "one is, holds or is inside the other destination; give the two copies "
                      "folders apart")
    for target, key, other in ((destination, KEYS[0], state), (state_destination, KEYS[1], main)):
        if same_or_inside(target, other) or same_or_inside(other, target):
            raise Refused(f"{key} ({shown(target)}) is, holds or is inside the other source "
                          f"({shown(other)}): give the two copies folders apart")
    folder_there(destination, "backup folder")
    folder_there(state_destination, "state backup folder")
    check_clean(main)

    out: list[str] = []
    head = (pr_state.git_out("rev-parse", "--short", "HEAD", cwd=main, what="read HEAD").strip()
            + " " + pr_state.git("branch", "--show-current", cwd=main).stdout.strip())
    # The state root first, so a failure in the checkout's copy can't skip it.
    copy(state, state_destination, STATE_EXCLUDES, dry, out)
    copy(main, destination, CHECKOUT_EXCLUDES, dry, out)
    if dry:
        return out + ["dry run: nothing copied"]
    logs = main / ".claude" / "state" / "logs"
    stamp = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    try:
        logs.mkdir(parents=True, exist_ok=True)
        with (logs / "backup.log").open("a", encoding="utf-8") as log:
            log.write(f"{stamp}  {head}  -> {destination} and {state_destination}\n")
    except OSError as error:
        raise CantLook(f"backed up, but couldn't write the log line ({type(error).__name__})") from None
    done = (f"backed up {head} to {shown(destination)}, "
            f"and the state root to {shown(state_destination)}")
    return out + [done]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="show what would be copied; copy nothing")
    arguments = parser.parse_args()
    try:
        lines = backup(Path.cwd(), arguments.dry_run)
    except Refused as error:
        print(shown(error), file=sys.stderr)
        return 1
    except CantLook as error:
        print(f"can't look: {shown(error)}", file=sys.stderr)
        return 2
    except Exception as error:  # any other failure means the backup didn't look
        # Only the error's type: its text can hold a path with the user name.
        print(f"can't look: the backup failed unexpectedly ({type(error).__name__})", file=sys.stderr)
        return 2
    for line in lines:
        print(shown(line))
    return 0


if __name__ == "__main__":
    sys.exit(main())
