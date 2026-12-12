#!/usr/bin/env python3
"""Check a pull request for its squash merge, and make it, pinned to the commit checked.

    python3 scripts/merge.py check --pr N --sha SHA --worktree PATH \\
        --subject-file F --message-file F
    python3 scripts/merge.py merge --pr N --sha SHA --worktree PATH \\
        --subject-file F --message-file F

Spec 0014, R4 (with F1, F2 and F3); `docs/this-repository.md`, Merging,
sets the steps. The subject file holds the subject without its ` (#N)`,
which the script adds; both files are in the pull request's state folder.

1. *The checks.* `gh pr view N --json headRefOid,statusCheckRollup`: the
   head is SHA, and every check in REQUIRED below is there for it once,
   completed with success; a check of those workflows that REQUIRED doesn't
   name, or one there twice (a workflow run again by hand), refuses too,
   so the list and the workflows are compared from both sides.
2. *The message.* `scripts/text-check.py`'s squash check (R5), run as a
   module: the subject with its ` (#N)`, a blank line and the message, at
   SHA.
3. *The merge* (`merge` only): `gh pr merge N --squash --delete-branch
   --match-head-commit SHA --subject "<subject> (#N)" --body-file F`, in
   the worktree, only when steps 1 and 2 passed in this run. When it
   fails, GitHub is asked whether the pull request merged: if so the
   script goes on to step 4; if not it refuses with the command's
   message; if it can't tell, it says so (exit 2).
4. *What GitHub recorded* (`merge` only): the merged commit's message,
   read back with `gh api repos/{owner}/{repo}/commits/<oid>`, compared
   with what step 2 checked, trailing newlines stripped; any difference is
   printed, exit 1. When it can't be read, exit 2, saying the merge is
   done and the comparison is to be made by hand.

`check` runs steps 1 and 2 only, and needs neither the merge lock nor the
main checkout's copy: a pull request's session runs it from its own
worktree before it asks for approval. `merge` first refuses unless this
file, its path resolved, is `scripts/merge.py` in the main checkout (so a
branch that changes the script never judges its own merge: its change
takes effect from the next merge, F1), the main checkout is on `main` at
the commit `origin/main` names after a fetch, `scripts/pr-state.py lock
status` names this pull request as the merge lock's holder, and the
worktree is the one `pull-requests.tsv` names for it. The lock is taken
and released by `scripts/pr-state.py`, never here (spec 0013, R15).

Exit status: 0 done; 1 refused, or a difference found, with a message
saying what; 2 couldn't look, with a message saying why. A message shows a
path under the home folder as ~/..., and an unexpected error by its type
only.
"""

from __future__ import annotations

import argparse
import difflib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The checks that must pass on the head at a merge, by workflow and job name
# (docs/this-repository.md, Merging): the gitleaks job of Check for secrets,
# and every job of Security scan and Accessibility check, report jobs
# included. Script tests joins the list only once the maintainer has made it
# required (spec 0014, Rollout step 4).
REQUIRED: dict[str, tuple[str, ...]] = {
    "Check for secrets": ("gitleaks",),
    "Security scan": (
        "actionlint (gate)", "shellcheck (gate)", "trufflehog (gate)", "cfn-lint (gate)",
        "bandit (gate)", "zizmor (gate)", "exiftool (gate)", "checkov (report)",
        "semgrep (gate)",
    ),
    "Accessibility check": ("accessibility (gate)",),
}
SHA = re.compile(r"[0-9a-f]{40}")


def load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


text_check = load("text_check", "text-check.py")
Refused = text_check.Refused
CantLook = text_check.CantLook
shown = text_check.shown


def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess:
    env = {**os.environ, **text_check.GIT_CONFIG}
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(name, None)
    try:
        return subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False,
                              env=env)
    except FileNotFoundError:
        raise CantLook(f"{command[0]} isn't installed") from None


def gh_json(args: list[str], cwd: Path, what: str) -> dict:
    result = run(["gh", *args], cwd)
    if result.returncode != 0:
        raise CantLook(f"gh couldn't {what} (exit {result.returncode}): "
                       f"{shown(result.stderr.strip())}")
    try:
        value = json.loads(result.stdout)
    except json.JSONDecodeError:
        raise CantLook(f"gh's answer to {what} isn't JSON") from None
    if not isinstance(value, dict):
        raise CantLook(f"gh's answer to {what} isn't a JSON object")
    return value


def git_out(cwd: Path, *args: str, what: str) -> str:
    result = run(["git", *args], cwd)
    if result.returncode != 0:
        raise CantLook(f"git couldn't {what}")
    return result.stdout.strip()


# --- before a merge -----------------------------------------------------------------------


def main_checkout() -> Path:
    """The main checkout, found from this file's own folder as spec 0013's R4 finds it."""
    common = Path(git_out(HERE, "rev-parse", "--path-format=absolute", "--git-common-dir",
                          what="find the main checkout"))
    if not common.is_absolute() or common.name != ".git":
        raise CantLook("can't find the main checkout")
    return common.parent.resolve()


def check_merge_may_run(number: str, worktree: Path) -> Path:
    main = main_checkout()
    own = Path(__file__).resolve()
    if own != main / "scripts" / "merge.py":
        raise Refused(f"refused: merge runs only from the main checkout's copy, "
                      f"{shown(main / 'scripts' / 'merge.py')}, not {shown(own)}")
    branch = git_out(main, "branch", "--show-current", what="read the main checkout's branch")
    if branch != "main":
        raise Refused(f"refused: the main checkout is on {branch or 'a detached HEAD'}, not main")
    fetch = run(["git", "fetch", "--quiet", "origin",
                 "+refs/heads/main:refs/remotes/origin/main"], main)
    if fetch.returncode != 0:
        raise CantLook("git couldn't fetch origin/main in the main checkout")
    head = git_out(main, "rev-parse", "HEAD", what="read the main checkout's HEAD")
    upstream = git_out(main, "rev-parse", "refs/remotes/origin/main",
                       what="read origin/main")
    if head != upstream:
        raise Refused(f"refused: the main checkout's main is at {head[:12]}, not at origin/main "
                      f"({upstream[:12]}): fast-forward it first")
    status = run([sys.executable, str(main / "scripts" / "pr-state.py"), "lock", "status"], main)
    if status.returncode != 0:
        raise CantLook(f"pr-state.py lock status exit {status.returncode}: "
                       f"{shown(status.stderr.strip())}")
    said = status.stdout.strip()
    holder = re.fullmatch(r"merge lock held by #([0-9]+) since .*", said)
    if not holder or holder.group(1) != number:
        raise Refused(f"refused: the merge lock isn't held for #{number} ({said}): take it with "
                      f"python3 scripts/pr-state.py merge-prepare first")
    pr_state = load("pr_state", "pr-state.py")
    try:
        pr_state.check_worktree_is_the_prs(main, number, worktree)
    except pr_state.Refused as error:
        raise Refused(str(error)) from None
    except pr_state.CantLook as error:
        raise CantLook(str(error)) from None
    return main


# --- step 1: the checks -----------------------------------------------------------------


def check_checks(number: str, sha: str, worktree: Path) -> list[str]:
    view = gh_json(["pr", "view", number, "--json", "headRefOid,statusCheckRollup"], worktree,
                   f"read #{number}'s checks")
    head = view.get("headRefOid")
    if head != sha:
        raise Refused(f"refused: #{number}'s head is {head}, not {sha}")
    rollup = view.get("statusCheckRollup")
    if not isinstance(rollup, list):
        raise CantLook(f"gh gave no list of #{number}'s checks")
    seen: dict[tuple[str, str], list[dict]] = {}
    for item in rollup:
        if not isinstance(item, dict):
            raise CantLook("a check in gh's answer isn't a JSON object")
        workflow = item.get("workflowName")
        if item.get("__typename") == "CheckRun" and workflow in REQUIRED:
            seen.setdefault((workflow, str(item.get("name"))), []).append(item)
    problems = []
    for workflow, jobs in REQUIRED.items():
        for job in jobs:
            runs = seen.get((workflow, job), [])
            if not runs:
                problems.append(f"missing: {workflow} / {job}")
            elif len(runs) > 1:
                problems.append(f"listed {len(runs)} times for the head: {workflow} / {job}")
            elif (runs[0].get("status"), runs[0].get("conclusion")) != ("COMPLETED", "SUCCESS"):
                problems.append(f"not passed: {workflow} / {job} "
                                f"({runs[0].get('status')}, {runs[0].get('conclusion')})")
    for workflow, job in sorted(seen):
        if job not in REQUIRED[workflow]:
            problems.append(f"not in the list of checks that must pass: {workflow} / {job}; "
                            "bring the list in scripts/merge.py into line with the workflow")
    if problems:
        raise Refused(f"refused: #{number}'s checks on {sha[:12]}:\n  " + "\n  ".join(problems))
    count = sum(len(jobs) for jobs in REQUIRED.values())
    return [f"ok   step 1: all {count} checks that must pass passed on {sha[:12]}"]


# --- steps 3 and 4: the merge and what GitHub recorded ------------------------------------


def merged_commit(number: str, worktree: Path) -> tuple[str, str]:
    view = gh_json(["pr", "view", number, "--json", "state,mergeCommit"], worktree,
                   f"read whether #{number} merged")
    commit = view.get("mergeCommit")
    oid = commit.get("oid") if isinstance(commit, dict) else None
    return str(view.get("state")), oid if isinstance(oid, str) else ""


def do_merge(number: str, sha: str, worktree: Path, subject: str,
             message_file: str) -> list[str]:
    result = run(["gh", "pr", "merge", number, "--squash", "--delete-branch",
                  "--match-head-commit", sha, "--subject", subject,
                  "--body-file", str(Path(message_file).resolve())], worktree)
    if result.returncode == 0:
        return [f"ok   step 3: #{number} merged, pinned to {sha[:12]}"]
    said = shown((result.stderr or result.stdout).strip())
    try:
        state, _ = merged_commit(number, worktree)
    except CantLook:
        raise CantLook(f"gh pr merge exit {result.returncode} ({said}), and couldn't tell "
                       f"whether #{number} merged: look on GitHub") from None
    if state == "MERGED":
        note = (f"NOTE step 3: gh pr merge exit {result.returncode} ({said}), "
                f"but #{number} merged: the merge command failed after merging")
        return [note]
    raise Refused(f"refused: gh pr merge exit {result.returncode}, #{number} is {state} "
                  f"and nothing merged: {said}")


def check_recorded(number: str, worktree: Path, expected: str) -> list[str]:
    try:
        state, oid = merged_commit(number, worktree)
        if state != "MERGED" or not SHA.fullmatch(oid):
            raise CantLook(f"#{number} is {state}, merge commit {oid or 'none'}")
        result = run(["gh", "api", f"repos/{{owner}}/{{repo}}/commits/{oid}",
                      "--jq", ".commit.message"], worktree)
        if result.returncode != 0:
            raise CantLook(f"gh api exit {result.returncode}")
    except CantLook as error:
        raise CantLook(f"the merge is done, but what GitHub recorded couldn't be read back "
                       f"({error}): compare it by hand before releasing the lock") from None
    recorded = result.stdout.rstrip("\n")
    if recorded != expected.rstrip("\n"):
        diff = difflib.unified_diff(expected.rstrip("\n").splitlines(), recorded.splitlines(),
                                    "checked", "recorded", lineterm="")
        raise Refused(f"after the merge: what GitHub recorded for #{number} ({oid[:12]}) "
                      "differs from what was checked; report it:\n" + shown("\n".join(diff)))
    return [f"ok   step 4: GitHub recorded the subject and message as checked ({oid[:12]})"]


# --- the command line ---------------------------------------------------------------------


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # type: ignore[override]
        raise Refused(f"refused: {message}")


def parser() -> argparse.ArgumentParser:
    top = Parser(prog="merge.py", description=__doc__.splitlines()[0], allow_abbrev=False)
    top.add_argument("action", choices=("check", "merge"))
    for name in ("--pr", "--sha", "--worktree", "--subject-file", "--message-file"):
        top.add_argument(name, required=True)
    return top


def run_steps(argv: list[str]) -> list[str]:
    a = parser().parse_args(argv)
    if not re.fullmatch(r"[1-9][0-9]*", a.pr):
        raise Refused("refused: --pr takes a pull request's number")
    if not SHA.fullmatch(a.sha):
        raise Refused("refused: --sha takes the head's full 40-character SHA")
    worktree = Path(a.worktree)
    if not worktree.is_absolute() or not worktree.is_dir():
        raise Refused(f"refused: no worktree at {shown(worktree)} (an absolute path)")
    worktree = worktree.resolve()
    lines = []
    if a.action == "merge":
        check_merge_may_run(a.pr, worktree)
        lines.append(f"ok   merge runs from the main checkout's copy, on an up-to-date main, "
                     f"holding the lock for #{a.pr}, in its worktree")
    lines += check_checks(a.pr, a.sha, worktree)
    text = text_check.squash_text(a.pr, a.subject_file, a.message_file)
    lines += text_check.check_squash(worktree, a.sha, a.pr, a.subject_file, a.message_file)
    if a.action == "check":
        return lines + [f"PASS: #{a.pr} at {a.sha[:12]} is ready to merge (steps 1 and 2)"]
    subject = text.split("\n", 1)[0]
    lines += do_merge(a.pr, a.sha, worktree, subject, a.message_file)
    for line in lines:
        print(line, flush=True)
    try:
        recorded = check_recorded(a.pr, worktree, text)
    except (Refused, CantLook):
        raise
    except Exception as error:  # the merge is done: say so whatever failed
        raise CantLook(f"the merge is done, but checking what GitHub recorded failed "
                       f"({type(error).__name__}): compare it by hand before releasing "
                       "the lock") from None
    return recorded + [f"PASS: #{a.pr} merged and recorded as checked"]


def main(argv: list[str] | None = None) -> int:
    try:
        lines = run_steps(sys.argv[1:] if argv is None else argv)
    except Refused as error:
        print(shown(error), file=sys.stderr)
        return 1
    except CantLook as error:
        print(f"can't look: {shown(error)}", file=sys.stderr)
        return 2
    except Exception as error:  # any other failure means the script didn't look
        # Only the error's type: its text can hold a path with the user name.
        print(f"can't look: the script failed unexpectedly ({type(error).__name__})",
              file=sys.stderr)
        return 2
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
