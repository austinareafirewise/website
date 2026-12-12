"""Tests for scripts/merge.py (spec 0014, R4, F1, F2 and F3).

Each test builds, in a temporary folder, a throwaway origin, a clone of it
as the main checkout holding copies of the merge script and what it reads
(scripts/text-check.py, scripts/pr-state.py, scripts/fragments.py, the
secrets rule files and gitleaks' pin), the state root beside it with
`pull-requests.tsv`, and a pull request's worktree with a commit of its own.
`gh` is replaced by a stub that answers from a table and logs every call,
so nothing reaches GitHub; git runs for real on the throwaway repositories.
The script is run as the coordinating session or a pull request's session
would run it, and each test checks both its exit status and its output.
The rollup is #54's, as `gh pr view 54 --json headRefOid,statusCheckRollup`
gave it on 2026-12-11, with its head set to the worktree's commit. Step 2
runs the pinned gitleaks, as scripts/tests/test_text_check.py does.
"""

import copy
import json
import os
import secrets
import shutil
import string
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOP = Path(__file__).resolve().parents[2]
COPIED = ("scripts/merge.py", "scripts/text-check.py", "scripts/pr-state.py",
          "scripts/fragments.py", ".gitleaks.toml", ".gitleaks-standard.toml",
          ".github/actions/install-gitleaks/action.yml")
HEADER = "branch\tworktree\tstate\tpr\tsession\tstage\n"
BRANCH = "bknowles/feat/2026-12-11-test"
SUBJECT = "Build of something"
MESSAGE = "Builds something.\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n"
MERGE_OID = "e1ed34bd8ee4823da11b88167441e8c1a48d4c98"

# #54's rollup (gh 2.103.3, 2026-12-11), with its details URLs and times left out.
ROLLUP_54 = [
    {"__typename": "CheckRun", "workflowName": workflow, "name": name,
     "status": "COMPLETED", "conclusion": "SUCCESS"}
    for workflow, name in (
        ("Accessibility check", "accessibility (gate)"),
        ("Check for secrets", "gitleaks"),
        ("Security scan", "actionlint (gate)"),
        ("Security scan", "shellcheck (gate)"),
        ("Security scan", "trufflehog (gate)"),
        ("Security scan", "cfn-lint (gate)"),
        ("Security scan", "bandit (gate)"),
        ("Security scan", "zizmor (gate)"),
        ("Security scan", "exiftool (gate)"),
        ("Security scan", "checkov (report)"),
        ("Security scan", "semgrep (gate)"),
    )
]

GH_STUB = r'''#!/usr/bin/env python3
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
with open(os.path.join(here, "calls.log"), "a") as log:
    log.write(json.dumps(argv) + "\n")
with open(os.path.join(here, "answers.json")) as f:
    answers = json.load(f)
for prefix, status, out, err in answers:
    if argv[:len(prefix)] == prefix:
        sys.stdout.write(out)
        sys.stderr.write(err)
        sys.exit(status)
sys.stderr.write("stub gh: no answer for " + " ".join(argv) + "\n")
sys.exit(99)
'''


class Fixture(unittest.TestCase):
    def setUp(self) -> None:
        if shutil.which("gitleaks") is None:
            self.fail("gitleaks isn't installed: these tests need the pinned gitleaks")
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.stubs = self.root / "stubs"
        self.stubs.mkdir()
        (self.stubs / "gh").write_text(GH_STUB)
        (self.stubs / "gh").chmod(0o755)
        self.env = {**os.environ, "HOME": str(self.home),
                    "PATH": f"{self.stubs}{os.pathsep}{os.environ.get('PATH', '')}",
                    "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.org",
                    "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.org",
                    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            self.env.pop(name, None)
        self.origin = self.root / "origin.git"
        self.run_git("init", "-q", "--bare", "-b", "main", str(self.origin), cwd=self.root)
        self.main = self.home / "src" / "repo"
        self.main.parent.mkdir(parents=True)
        self.run_git("clone", "-q", str(self.origin), str(self.main), cwd=self.root)
        self.git(self.main, "checkout", "-q", "-b", "main")
        (self.main / ".gitignore").write_text(".claude/*\n__pycache__/\n")
        for name in COPIED:
            (self.main / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(TOP / name, self.main / name)
        self.git(self.main, "add", "-A")
        self.git(self.main, "commit", "-q", "-m", "the scripts")
        self.git(self.main, "push", "-q", "-u", "origin", "main")
        self.worktree = self.main / ".claude" / "worktrees" / "test"
        self.git(self.main, "worktree", "add", "-q", "-b", BRANCH, str(self.worktree))
        (self.worktree / "change.txt").write_text("a change\n")
        self.git(self.worktree, "add", "-A")
        self.git(self.worktree, "commit", "-q", "-m", "a change")
        self.sha = self.git(self.worktree, "rev-parse", "HEAD").strip()
        self.state_root = self.home / "src" / "repo-state"
        (self.state_root / "2026-12-11-test").mkdir(parents=True)
        self.write_tsv(self.worktree)
        self.take_lock("54")
        self.files = self.state_root / "2026-12-11-test"
        (self.files / "subject.txt").write_text(SUBJECT + "\n")
        (self.files / "message.txt").write_text(MESSAGE)
        self.rollup = copy.deepcopy(ROLLUP_54)
        self.answers: list = []
        self.answer_merge(0)
        self.answer_state("MERGED", MERGE_OID)
        self.answer_recorded(f"{SUBJECT} (#54)\n\n{MESSAGE}")

    def tearDown(self) -> None:
        self.temporary.cleanup()

    # --- helpers -------------------------------------------------------------

    def run_git(self, *args: str, cwd: Path) -> str:
        result = subprocess.run(["git", *args], cwd=cwd, env=self.env, capture_output=True,
                                text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def git(self, cwd: Path, *args: str) -> str:
        return self.run_git(*args, cwd=cwd)

    def write_tsv(self, worktree: Path) -> None:
        (self.state_root / "pull-requests.tsv").write_text(
            HEADER + f"{BRANCH}\t{worktree}\t2026-12-11-test\t54\tlocal_x\tmerging\n")

    def take_lock(self, number: str) -> None:
        lock = self.state_root / "merge.lock"
        shutil.rmtree(lock, ignore_errors=True)
        lock.mkdir()
        (lock / "holder").write_text(f"{number}\t2026-12-11 16:00:00 CST\n")

    def answer(self, prefix: list, status: int, out: str = "", err: str = "") -> None:
        self.answers = [a for a in self.answers if a[0] != prefix]
        self.answers.append([prefix, status, out, err])

    def answer_merge(self, status: int, err: str = "") -> None:
        self.answer(["pr", "merge"], status, "", err)

    def answer_state(self, state: str, oid: str | None, status: int = 0) -> None:
        out = json.dumps({"state": state, "mergeCommit": {"oid": oid} if oid else None})
        self.answer(["pr", "view", "54", "--json", "state,mergeCommit"], status,
                    out if status == 0 else "", "" if status == 0 else "HTTP 502\n")

    def answer_recorded(self, message: str, status: int = 0) -> None:
        self.answer(["api"], status, message if status == 0 else "",
                    "" if status == 0 else "error connecting to api.github.com\n")

    def calls(self) -> list[list[str]]:
        log = self.stubs / "calls.log"
        if not log.exists():
            return []
        return [json.loads(line) for line in log.read_text().splitlines()]

    def merge_calls(self) -> list[list[str]]:
        return [c for c in self.calls() if c[:2] == ["pr", "merge"]]

    def run_script(self, action: str, copy_in: Path | None = None, sha: str | None = None,
                   worktree: Path | None = None, head: str | None = None,
                   cwd: Path | None = None) -> subprocess.CompletedProcess:
        view = {"headRefOid": head or self.sha, "statusCheckRollup": self.rollup}
        self.answer(["pr", "view", "54", "--json", "headRefOid,statusCheckRollup"], 0,
                    json.dumps(view))
        (self.stubs / "answers.json").write_text(json.dumps(self.answers))
        script = (copy_in or self.main) / "scripts" / "merge.py"
        result = subprocess.run(
            [sys.executable, str(script), action, "--pr", "54", "--sha", sha or self.sha,
             "--worktree", str(worktree or self.worktree),
             "--subject-file", str(self.files / "subject.txt"),
             "--message-file", str(self.files / "message.txt")],
            cwd=cwd or self.root, env=self.env, capture_output=True, text=True, check=False)
        self.assertNotIn(str(self.home), result.stdout + result.stderr)
        return result

    def assert_refused(self, result: subprocess.CompletedProcess, pattern: str,
                       status: int = 1) -> None:
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        self.assertRegex(result.stderr, pattern)
        self.assertNotIn("PASS: #54", result.stdout)

    def set_check(self, check: str, **fields: str) -> None:
        for item in self.rollup:
            if item["name"] == check:
                item.update(fields)
                return
        self.fail(f"no check {check}")


class Check(Fixture):
    def test_check_passes_in_a_worktree_without_the_lock(self) -> None:
        shutil.rmtree(self.state_root / "merge.lock")
        result = self.run_script("check", copy_in=self.worktree, cwd=self.worktree)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ok   step 1: all 11 checks that must pass passed", result.stdout)
        self.assertIn("PASS: the squash subject and message are clean", result.stdout)
        self.assertRegex(result.stdout, r"PASS: #54 at [0-9a-f]{12} is ready to merge")
        self.assertEqual(self.merge_calls(), [])

    def test_each_check_not_passed_is_refused(self) -> None:
        for status, conclusion in (("IN_PROGRESS", ""), ("QUEUED", ""), ("COMPLETED", "FAILURE"),
                                   ("COMPLETED", "CANCELLED"), ("COMPLETED", "SKIPPED"),
                                   ("COMPLETED", "NEUTRAL")):
            with self.subTest(status=status, conclusion=conclusion):
                self.rollup = copy.deepcopy(ROLLUP_54)
                self.set_check("semgrep (gate)", status=status, conclusion=conclusion)
                self.assert_refused(self.run_script("check"),
                                    rf"not passed: Security scan / semgrep \(gate\) "
                                    rf"\({status}, {conclusion}\)")
        self.assertEqual(self.merge_calls(), [])

    def test_a_check_missing(self) -> None:
        self.rollup = [c for c in self.rollup if c["name"] != "gitleaks"]
        self.assert_refused(self.run_script("check"), r"missing: Check for secrets / gitleaks")

    def test_a_check_the_list_doesnt_name(self) -> None:
        self.rollup.append({"__typename": "CheckRun", "workflowName": "Security scan",
                            "name": "ruff (gate)", "status": "COMPLETED", "conclusion": "SUCCESS"})
        self.assert_refused(self.run_script("check"),
                            r"not in the list of checks that must pass: Security scan / ruff \(gate\)")

    def test_a_check_renamed_in_its_workflow(self) -> None:
        self.set_check("checkov (report)", name="checkov (gate)")
        result = self.run_script("check")
        self.assert_refused(result, r"missing: Security scan / checkov \(report\)")
        self.assertIn("not in the list of checks that must pass: Security scan / checkov (gate)",
                      result.stderr)

    def test_a_check_listed_twice(self) -> None:
        self.rollup.append(copy.deepcopy(self.rollup[1]))
        self.assert_refused(self.run_script("check"),
                            r"listed 2 times for the head: Check for secrets / gitleaks")

    def test_other_workflows_are_left_alone(self) -> None:
        self.rollup.append({"__typename": "CheckRun", "workflowName": "Scanner pins",
                            "name": "pins", "status": "COMPLETED", "conclusion": "FAILURE"})
        self.assertEqual(self.run_script("check").returncode, 0)

    def test_a_head_other_than_the_one_given(self) -> None:
        other = secrets.token_hex(20)
        self.assert_refused(self.run_script("check", head=other),
                            rf"refused: #54's head is {other}, not {self.sha}")

    def test_a_short_sha(self) -> None:
        self.assert_refused(self.run_script("check", sha=self.sha[:12]),
                            r"--sha takes the head's full 40-character SHA")
        self.assertEqual(self.calls(), [])

    def test_an_unknown_sha(self) -> None:
        unknown = secrets.token_hex(20)
        self.assert_refused(self.run_script("check", sha=unknown, head=unknown),
                            rf"refused: {unknown} isn't a commit in this repository")

    def test_a_token_in_the_message(self) -> None:
        secret = "ghp_" + "".join(secrets.choice(string.ascii_letters + string.digits)
                                  for _ in range(36))
        (self.files / "message.txt").write_text(f"Text {secret}\n")
        result = self.run_script("merge")
        self.assert_refused(result, r"rule github-pat, line 3")
        self.assertNotIn(secret, result.stdout + result.stderr)
        self.assertEqual(self.merge_calls(), [])


class Merge(Fixture):
    def test_a_merge_passes_and_is_pinned(self) -> None:
        result = self.run_script("merge", cwd=self.worktree)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ok   merge runs from the main checkout's copy", result.stdout)
        self.assertIn("ok   step 3: #54 merged, pinned to", result.stdout)
        self.assertIn("ok   step 4: GitHub recorded the subject and message as checked",
                      result.stdout)
        self.assertEqual(self.merge_calls(), [[
            "pr", "merge", "54", "--squash", "--delete-branch", "--match-head-commit", self.sha,
            "--subject", f"{SUBJECT} (#54)", "--body-file", str(self.files / "message.txt")]])
        self.assertIn(["api", f"repos/{{owner}}/{{repo}}/commits/{MERGE_OID}", "--jq",
                       ".commit.message"], self.calls())

    def test_no_merge_when_step_1_fails(self) -> None:
        self.set_check("gitleaks", conclusion="FAILURE")
        self.assert_refused(self.run_script("merge"), r"not passed: Check for secrets / gitleaks")
        self.assertEqual(self.merge_calls(), [])

    def test_the_lock_free(self) -> None:
        shutil.rmtree(self.state_root / "merge.lock")
        self.assert_refused(self.run_script("merge"),
                            r"the merge lock isn't held for #54 \(merge lock free\)")
        self.assertEqual(self.calls(), [])

    def test_the_lock_held_for_another(self) -> None:
        self.take_lock("55")
        self.assert_refused(self.run_script("merge"),
                            r"the merge lock isn't held for #54 \(merge lock held by #55")
        self.assertEqual(self.calls(), [])

    def test_a_run_outside_the_main_checkout(self) -> None:  # F1
        result = self.run_script("merge", copy_in=self.worktree, cwd=self.main)
        self.assert_refused(result, r"merge runs only from the main checkout's copy, "
                                    r"~/src/repo/scripts/merge\.py, not "
                                    r"~/src/repo/\.claude/worktrees/test/scripts/merge\.py")
        self.assertEqual(self.calls(), [])

    def test_off_main(self) -> None:
        self.git(self.main, "checkout", "-q", "-b", "other")
        self.assert_refused(self.run_script("merge"), r"the main checkout is on other, not main")
        self.assertEqual(self.calls(), [])

    def test_behind_origin_main(self) -> None:
        other = self.root / "other"
        self.run_git("clone", "-q", str(self.origin), str(other), cwd=self.root)
        (other / "later.txt").write_text("later\n")
        self.git(other, "add", "-A")
        self.git(other, "commit", "-q", "-m", "later")
        self.git(other, "push", "-q", "origin", "main")
        self.assert_refused(self.run_script("merge"),
                            r"the main checkout's main is at [0-9a-f]{12}, not at origin/main")
        self.assertEqual(self.calls(), [])

    def test_a_worktree_other_than_the_lines(self) -> None:
        elsewhere = self.root / "elsewhere"
        self.git(self.main, "worktree", "add", "-q", "--detach", str(elsewhere))
        self.assert_refused(self.run_script("merge", worktree=elsewhere),
                            r"isn't #54's worktree, ~/src/repo/\.claude/worktrees/test")
        self.assertEqual(self.calls(), [])

    def test_merge_command_failed_but_merged(self) -> None:
        self.answer_merge(1, "! failed to delete local branch\n")
        result = self.run_script("merge")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("the merge command failed after merging", result.stdout)
        self.assertIn("ok   step 4", result.stdout)

    def test_merge_command_failed_and_nothing_merged(self) -> None:  # F2
        self.answer_merge(1, "X Pull request #54 is not mergeable: the head branch is not "
                             "up to date with the base branch.\n")
        self.answer_state("OPEN", None)
        result = self.run_script("merge")
        self.assert_refused(result, r"gh pr merge exit 1, #54 is OPEN and nothing merged: "
                                    r"X Pull request #54 is not mergeable")
        self.assertNotIn(["api"], [c[:1] for c in self.calls()])

    def test_merge_command_failed_and_cant_tell(self) -> None:
        self.answer_merge(1, "connection reset\n")
        self.answer_state("", None, status=1)
        self.assert_refused(self.run_script("merge"),
                            r"can't look: gh pr merge exit 1 \(connection reset\), and couldn't "
                            r"tell whether #54 merged", status=2)

    def test_a_difference_in_what_was_recorded(self) -> None:
        self.answer_recorded(f"{SUBJECT} (#54)\n\n{MESSAGE}\nCo-authored-by: Someone "
                             "<someone@example.org>\n")
        result = self.run_script("merge")
        self.assert_refused(result, r"after the merge: what GitHub recorded for #54 "
                                    r"\(e1ed34bd8ee4\) differs from what was checked")
        self.assertIn("+Co-authored-by: Someone", result.stderr)
        self.assertIn("ok   step 3", result.stdout)

    def test_trailing_newlines_dont_count(self) -> None:
        self.answer_recorded(f"{SUBJECT} (#54)\n\n{MESSAGE.rstrip()}")
        self.assertEqual(self.run_script("merge").returncode, 0)

    def test_the_read_back_fails(self) -> None:  # F3
        self.answer_recorded("", status=1)
        result = self.run_script("merge")
        self.assert_refused(result, r"can't look: the merge is done, but what GitHub recorded "
                                    r"couldn't be read back .*compare it by hand", status=2)
        self.assertIn("ok   step 3", result.stdout)


if __name__ == "__main__":
    unittest.main()
