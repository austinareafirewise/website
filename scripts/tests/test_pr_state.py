"""Tests for scripts/pr-state.py.

    python3 -m unittest discover -s scripts/tests

Each test builds a throwaway origin, a clone of it as the main checkout and,
where it needs one, a linked worktree, all in a temporary folder, and runs the
script there as a session would, checking both its exit status and what it
printed or wrote (spec 0013, R4, R5, R7, R10, R12, R15). `gh` is replaced by a
stub that answers with a pull request's state and head.
"""

import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "pr-state.py"
HEADER = "branch\tworktree\tstate\tpr\tsession\tstage\n"
GITIGNORE = ".claude/*\n!.claude/skills/\n__pycache__/\n.DS_Store\n.env\n.github/a11y/node_modules/\nsrc/content/\n"


def load_module():
    spec = importlib.util.spec_from_file_location("pr_state", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Fixture(unittest.TestCase):
    """An origin, a main checkout cloned from it, and a gh stub."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.stubs = self.root / "stubs"
        self.stubs.mkdir()
        self.env = {**os.environ, "HOME": str(self.home),
                    "PATH": f"{self.stubs}{os.pathsep}{os.environ.get('PATH', '')}"}
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            self.env.pop(name, None)
        self.origin = self.root / "origin.git"
        self.run_git("init", "-q", "--bare", "-b", "main", str(self.origin), cwd=self.root)
        self.main = self.home / "src" / "repo"
        self.main.parent.mkdir(parents=True)
        self.run_git("clone", "-q", str(self.origin), str(self.main), cwd=self.root)
        self.git("config", "user.email", "test@example.org")
        self.git("config", "user.name", "Test")
        self.git("checkout", "-q", "-b", "main")
        (self.main / ".gitignore").write_text(GITIGNORE)
        (self.main / "TODO.md").write_text("| T1 | first |\n| T174 | last |\n")
        (self.main / "CHANGELOG.md").write_text("Closes T12.\n")
        (self.main / "docs").mkdir()
        (self.main / "docs" / "a.md").write_text("a\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "start")
        self.git("push", "-q", "-u", "origin", "main")
        self.state = self.main / ".claude" / "state"
        self.tsv = self.state / "pull-requests.tsv"
        self.gh("MERGED", "0" * 40)

    def tearDown(self) -> None:
        for path in self.root.rglob("*"):
            try:
                if path.is_dir() and not path.is_symlink():
                    path.chmod(0o755)
            except OSError:
                pass
        self.temporary.cleanup()

    # helpers ---------------------------------------------------------------------

    def run_git(self, *args: str, cwd: Path) -> subprocess.CompletedProcess:
        result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                                check=False, env=self.env)
        self.assertEqual(result.returncode, 0, f"git {args}: {result.stderr}")
        return result

    def git(self, *args: str, cwd: Path | None = None) -> str:
        return self.run_git(*args, cwd=cwd or self.main).stdout

    def script(self, *args: str, cwd: Path | None = None,
               env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=cwd or self.main,
                              capture_output=True, text=True, check=False, env=env or self.env)

    def gh(self, state: str, head: str, code: int = 0) -> None:
        stub = self.stubs / "gh"
        stub.write_text(f"#!/bin/sh\necho '{state} {head}'\nexit {code}\n")
        stub.chmod(0o755)

    def worktree(self, branch: str = "feat", name: str = "wt") -> Path:
        path = self.main / ".claude" / "worktrees" / name
        self.git("worktree", "add", "-q", "-b", branch, str(path), "origin/main")
        return path

    def commit(self, where: Path, name: str = "f.txt", text: str = "x\n") -> str:
        (where / name).write_text(text)
        self.git("add", name, cwd=where)
        self.git("commit", "-q", "-m", f"add {name}", cwd=where)
        return self.git("rev-parse", "HEAD", cwd=where).strip()

    def add_line(self, branch: str, worktree: Path, pr: str = "12", state: str = "w") -> None:
        result = self.script("prs", "add", "--branch", branch, "--worktree", str(worktree),
                             "--state", state, "--pr", pr)
        self.assertEqual(result.returncode, 0, result.stderr)
        work = self.state / state
        work.mkdir(parents=True, exist_ok=True)
        if not (work / "work.md").exists():
            (work / "work.md").write_text("# work\n\n## Carry-over\n")

    def lines(self) -> list[str]:
        return self.tsv.read_text().splitlines()[1:] if self.tsv.exists() else []


# R4: the main checkout, and the stale copies ------------------------------------------


class MainCheckoutTest(Fixture):
    def test_found_from_main_top_subfolder_and_worktree(self) -> None:
        worktree = self.worktree()
        for where in (self.main, self.main / "docs", worktree, worktree / "docs"):
            result = self.script("main-checkout", cwd=where)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), str(self.main))

    def test_outside_a_checkout_cant_look(self) -> None:  # F10
        outside = self.root / "outside"
        outside.mkdir()
        for args in (["main-checkout"], ["prs", "list"], ["next-id"], ["lock", "status"],
                     ["delete-stale-copies"]):
            result = self.script(*args, cwd=outside)
            self.assertEqual(result.returncode, 2, args)
            self.assertIn("can't look", result.stderr)
            self.assertNotIn(str(self.home), result.stderr)

    def test_git_failing_cant_look(self) -> None:  # F10
        fake = self.root / "fakegit"
        fake.mkdir()
        (fake / "git").write_text("#!/bin/sh\nexit 1\n")
        (fake / "git").chmod(0o755)
        env = {**self.env, "PATH": f"{fake}{os.pathsep}{self.env['PATH']}"}
        result = self.script("prs", "list", env=env)
        self.assertEqual(result.returncode, 2)
        self.assertIn("can't look: git couldn't find the main checkout", result.stderr)

    def test_state_files_go_to_the_main_checkout_from_a_worktree(self) -> None:
        worktree = self.worktree()
        result = self.script("prs", "add", "--branch", "feat", "--worktree", str(worktree),
                             "--state", "w", cwd=worktree)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.tsv.is_file())
        self.assertFalse((worktree / ".claude" / "state").exists())


class DeleteStaleCopiesTest(Fixture):
    def fill(self, top: Path) -> None:
        for name in ("state", "tools"):
            folder = top / ".claude" / name / "sub"
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "f.md").write_text("x\n")

    def test_deletes_a_worktrees_copies(self) -> None:
        worktree = self.worktree()
        self.fill(worktree)
        self.fill(self.main)
        result = self.script("delete-stale-copies", cwd=worktree / "docs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("deleted the stale copy ~/src/repo/.claude/worktrees/wt/.claude/state", result.stdout)
        self.assertFalse((worktree / ".claude" / "state").exists())
        self.assertFalse((worktree / ".claude" / "tools").exists())
        self.assertTrue((self.main / ".claude" / "state" / "sub" / "f.md").is_file())
        self.assertTrue((self.main / ".claude" / "tools" / "sub" / "f.md").is_file())

    def test_nothing_to_delete_passes(self) -> None:
        worktree = self.worktree()
        result = self.script("delete-stale-copies", cwd=worktree)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no copy at", result.stdout)

    def test_refuses_in_the_main_checkout_and_below_its_top(self) -> None:  # F28
        self.fill(self.main)
        for where in (self.main, self.main / "docs"):
            result = self.script("delete-stale-copies", cwd=where)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("not a linked worktree; nothing deleted", result.stderr)
            self.assertTrue((self.main / ".claude" / "state" / "sub" / "f.md").is_file())
            self.assertTrue((self.main / ".claude" / "tools" / "sub" / "f.md").is_file())

    def test_refuses_a_copy_that_links_to_the_main_checkout(self) -> None:  # F28
        worktree = self.worktree()
        self.fill(self.main)
        (worktree / ".claude").mkdir()
        (worktree / ".claude" / "state").symlink_to(self.main / ".claude" / "state")
        result = self.script("delete-stale-copies", cwd=worktree)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("nothing deleted", result.stderr)
        self.assertTrue((self.main / ".claude" / "state" / "sub" / "f.md").is_file())


# R5 and R12: pull-requests.tsv --------------------------------------------------------------


class PullRequestsTest(Fixture):
    def add(self, branch: str, *extra: str) -> subprocess.CompletedProcess:
        return self.script("prs", "add", "--branch", branch, "--worktree",
                           str(self.main / ".claude" / "worktrees" / branch), "--state", branch, *extra)

    def test_add_writes_header_and_line(self) -> None:
        result = self.add("a")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.tsv.read_text(),
                         HEADER + f"a\t{self.main}/.claude/worktrees/a\ta\t-\t-\tbuilding\n")

    def test_two_writers_keep_every_line(self) -> None:
        code = ("import subprocess, sys\n"
                "for i in range(30):\n"
                "    r = subprocess.run([sys.executable, '-I', sys.argv[1], 'prs', 'add', '--branch',"
                " f'{sys.argv[2]}{i}', '--worktree', '/w', '--state', 's'], capture_output=True)\n"
                "    assert r.returncode == 0, r.stderr\n")
        writers = [subprocess.Popen([sys.executable, "-c", code, str(SCRIPT), prefix],
                                    cwd=self.main, env=self.env, stderr=subprocess.PIPE)
                   for prefix in ("x", "y")]
        for writer in writers:
            _, err = writer.communicate(timeout=120)
            self.assertEqual(writer.returncode, 0, err)
        lines = self.lines()
        self.assertEqual(len(lines), 60)
        self.assertEqual(len({line.split("\t")[0] for line in lines}), 60)

    def test_add_then_remove_leaves_the_file_as_before(self) -> None:
        self.assertEqual(self.add("a").returncode, 0)
        before = self.tsv.read_bytes()
        self.assertEqual(self.add("b").returncode, 0)
        result = self.script("prs", "remove", "--branch", "b")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.tsv.read_bytes(), before)

    def test_refused_values_leave_the_file_unchanged(self) -> None:
        self.assertEqual(self.add("a").returncode, 0)
        before = self.tsv.read_bytes()
        cases = [
            ("a line break", ["prs", "add", "--branch", "b\nc", "--worktree", "/w", "--state", "s"]),
            ("a tab", ["prs", "add", "--branch", "b\tc", "--worktree", "/w", "--state", "s"]),
            ("a stage", ["prs", "add", "--branch", "b", "--worktree", "/w", "--state", "s",
                         "--stage", "review"]),
            ("a relative worktree", ["prs", "add", "--branch", "b", "--worktree", "w", "--state", "s"]),
            ("a state with a slash", ["prs", "add", "--branch", "b", "--worktree", "/w",
                                      "--state", "x/y"]),
            ("a pr", ["prs", "add", "--branch", "b", "--worktree", "/w", "--state", "s", "--pr", "x"]),
            ("a branch already there", ["prs", "add", "--branch", "a", "--worktree", "/w",
                                        "--state", "s"]),
            ("a set of an unknown branch", ["prs", "set", "--branch", "zz", "--stage", "done"]),
            ("a set of a bad stage", ["prs", "set", "--branch", "a", "--stage", "round-0"]),
            ("a remove of an unknown branch", ["prs", "remove", "--branch", "zz"]),
        ]
        for name, args in cases:
            with self.subTest(name):
                result = self.script(*args)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("refused", result.stderr)
                self.assertEqual(self.tsv.read_bytes(), before)

    def test_bad_lines_in_the_file_are_refused_and_listed(self) -> None:
        good = f"a\t/w\ta\t-\t-\tbuilding"
        cases = {
            "5 fields": (HEADER + good + "\nb\t/w\tb\t-\t-\n", "line 3: 5 fields, not 6"),
            "7 fields": (HEADER + good + "\nb\t/w\tb\t-\t-\tdone\tx\n", "line 3: 7 fields, not 6"),
            "bad header": ("branch\tworktree\n" + good + "\n", "line 1: not the header"),
            "comment": (HEADER + "# note\n" + good + "\n", "line 2: a comment"),
            "blank line": (HEADER + "\n" + good + "\n", "line 2: a blank line"),
            "bad stage": (HEADER + "b\t/w\tb\t-\t-\treview\n", "line 2: stage review"),
        }
        self.state.mkdir(parents=True)
        for name, (text, message) in cases.items():
            with self.subTest(name):
                self.tsv.write_text(text)
                listed = self.script("prs", "list")
                self.assertEqual(listed.returncode, 0, listed.stderr)
                self.assertIn(message, listed.stderr)
                added = self.add("new")
                self.assertEqual(added.returncode, 1)
                self.assertIn("aren't valid; file unchanged", added.stderr)
                self.assertEqual(self.tsv.read_text(), text)

    def test_set_number_and_stage(self) -> None:
        self.assertEqual(self.add("a").returncode, 0)
        result = self.script("prs", "set", "--branch", "a", "--pr", "51", "--stage", "round-2",
                             "--session", "local_x")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.lines(), [f"a\t{self.main}/.claude/worktrees/a\ta\t51\tlocal_x\tround-2"])

    def test_each_stage(self) -> None:  # R12
        for stage in ("building", "round-1", "round-12", "fact-check", "approval", "merging", "done"):
            with self.subTest(stage):
                self.assertEqual(self.add(f"b-{stage}", "--stage", stage).returncode, 0)
        for stage in ("round-0", "round-", "round-x", "review", "Done", ""):
            with self.subTest(stage):
                self.assertEqual(self.add(f"c-{stage}", "--stage", stage).returncode, 1)

    def test_list_and_count(self) -> None:
        empty = self.script("prs", "list")
        self.assertEqual((empty.returncode, empty.stdout, empty.stderr), (0, "", ""))
        self.assertEqual(self.script("prs", "count").stdout, "0\n")
        self.assertEqual(self.add("a").returncode, 0)
        self.assertEqual(self.add("b").returncode, 0)
        listed = self.script("prs", "list")
        self.assertEqual(listed.returncode, 0)
        self.assertEqual([line.split("\t")[0] for line in listed.stdout.splitlines()], ["a", "b"])
        count = self.script("prs", "count")  # F20: the header isn't counted
        self.assertEqual((count.returncode, count.stdout), (0, "2\n"))

    def test_count_cant_look_when_a_line_isnt_valid(self) -> None:  # R9: every line below the header counts
        self.assertEqual(self.add("a").returncode, 0)
        with self.tsv.open("a") as stream:
            stream.write("only\tthree\tfields\n")
        count = self.script("prs", "count")
        self.assertEqual((count.returncode, count.stdout), (2, ""))
        self.assertIn("can't look: pull-requests.tsv has 1 line(s) not in R5's form", count.stderr)
        self.assertIn("line 3:", count.stderr)

    def test_unreadable_file_cant_look(self) -> None:
        self.assertEqual(self.add("a").returncode, 0)
        self.tsv.chmod(0o000)
        try:
            result = self.script("prs", "list")
        finally:
            self.tsv.chmod(0o644)
        self.assertEqual(result.returncode, 2)
        self.assertIn("can't look: can't read pull-requests.tsv (PermissionError)", result.stderr)

    def test_a_lock_held_too_long_refuses(self) -> None:
        self.assertEqual(self.add("a").returncode, 0)
        before = self.tsv.read_bytes()
        (self.state / "pull-requests.lock").mkdir()
        result = self.add("b")
        self.assertEqual(result.returncode, 1)
        self.assertIn("pull-requests.lock has been held for over 5 s", result.stderr)
        self.assertEqual(self.tsv.read_bytes(), before)


# R7: TODO.md IDs ------------------------------------------------------------------------------


class NextIdTest(Fixture):
    def test_starts_past_mains_highest_and_counts_on(self) -> None:
        self.assertEqual(self.script("next-id").stdout, "T175\n")
        self.assertEqual(self.script("next-id").stdout, "T176\n")

    def test_a_counter_behind_main_moves_past_it(self) -> None:
        self.state.mkdir(parents=True)
        (self.state / "todo-id-next").write_text("10\n")
        clone = self.root / "other"
        self.run_git("clone", "-q", str(self.origin), str(clone), cwd=self.root)
        self.git("config", "user.email", "t@example.org", cwd=clone)
        self.git("config", "user.name", "T", cwd=clone)
        (clone / "CHANGELOG.md").write_text("Closes T12 and T200.\n")
        self.git("commit", "-q", "-am", "more", cwd=clone)
        self.git("push", "-q", "origin", "main", cwd=clone)
        result = self.script("next-id")
        self.assertEqual((result.returncode, result.stdout), (0, "T201\n"), result.stderr)

    def test_two_requests_at_once_get_two_ids(self) -> None:
        runs = [subprocess.Popen([sys.executable, "-I", str(SCRIPT), "next-id"], cwd=self.main,
                                 env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                for _ in range(4)]
        ids = []
        for run in runs:
            out, err = run.communicate(timeout=60)
            self.assertEqual(run.returncode, 0, err)
            ids.append(out.strip())
        self.assertEqual(sorted(ids), ["T175", "T176", "T177", "T178"])

    def test_fetch_failing_cant_look(self) -> None:
        self.git("remote", "set-url", "origin", str(self.root / "gone.git"))
        result = self.script("next-id")
        self.assertEqual(result.returncode, 2)
        self.assertIn("can't look: git couldn't fetch origin/main", result.stderr)
        self.assertFalse((self.state / "todo-id-next").exists())

    def test_a_counter_that_isnt_a_number_is_refused(self) -> None:
        self.state.mkdir(parents=True)
        (self.state / "todo-id-next").write_text("x\n")
        result = self.script("next-id")
        self.assertEqual(result.returncode, 1)
        self.assertIn("other than a number", result.stderr)


# R10: removing a worktree ----------------------------------------------------------------------


class RemovalTest(Fixture):
    def setUp(self) -> None:
        super().setUp()
        self.wt = self.worktree()
        self.head = self.commit(self.wt)
        self.git("push", "-q", "-u", "origin", "feat", cwd=self.wt)
        self.add_line("feat", self.wt)
        self.gh("MERGED", self.head)

    def check(self) -> subprocess.CompletedProcess:
        return self.script("removal-check", "--branch", "feat")

    def assert_refused(self, message: str) -> None:
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(message, result.stderr)
        self.assertNotIn(str(self.home), result.stderr)

    def test_a_clean_squash_merged_worktree_is_removed_with_D(self) -> None:
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("clean: delete the branch with git branch -D", result.stdout)
        # F13: the merge deleted the branch on GitHub, and its remote-tracking ref with it.
        self.git("push", "-q", "origin", "--delete", "feat")
        removed = self.script("remove", "--branch", "feat")
        self.assertEqual(removed.returncode, 0, removed.stderr)
        self.assertIn("deleted the branch feat with git branch -D", removed.stdout)
        self.assertNotIn(str(self.wt), self.git("worktree", "list"))
        self.assertNotIn("feat", self.git("branch", "--list"))
        self.assertEqual(self.lines(), [])
        self.assertFalse(self.wt.exists())

    def test_a_branch_part_of_main_is_deleted_with_d(self) -> None:
        self.git("merge", "-q", "--ff-only", "feat")
        self.git("push", "-q", "origin", "main")
        result = self.script("remove", "--branch", "feat")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("deleted the branch feat with git branch -d", result.stdout)

    def test_a_head_other_than_headrefoid_is_refused(self) -> None:
        self.gh("MERGED", "1" * 40)
        self.assert_refused("feat's head isn't #12's merged headRefOid")

    def test_an_open_pull_request_is_refused(self) -> None:
        self.gh("OPEN", self.head)
        self.assert_refused("#12 is open, not merged or closed")

    def test_gh_failing_cant_look(self) -> None:
        self.gh("", "", code=1)
        result = self.check()
        self.assertEqual(result.returncode, 2)
        self.assertIn("gh couldn't read pull request #12", result.stderr)

    def test_an_untracked_file_is_refused(self) -> None:  # F1
        (self.wt / "new.txt").write_text("x\n")
        self.assert_refused("has changes or untracked files: ?? new.txt")

    def test_an_untracked_file_is_refused_whatever_the_users_config(self) -> None:  # F1
        # status.showUntrackedFiles = no hides untracked files from git status.
        (self.home / ".gitconfig").write_text("[status]\n\tshowUntrackedFiles = no\n")
        (self.wt / "new.txt").write_text("x\n")
        self.assert_refused("has changes or untracked files: ?? new.txt")

    def test_a_worktree_detached_at_the_branchs_head_is_removed(self) -> None:  # F24
        # Archiving the session leaves the worktree with its HEAD detached.
        self.git("checkout", "-q", "--detach", cwd=self.wt)
        self.git("push", "-q", "origin", "--delete", "feat")
        removed = self.script("remove", "--branch", "feat")
        self.assertEqual(removed.returncode, 0, removed.stderr)
        self.assertIn("deleted the branch feat with git branch -D", removed.stdout)
        self.assertNotIn(str(self.wt), self.git("worktree", "list"))
        self.assertNotIn("feat", self.git("branch", "--list"))

    def test_a_worktree_detached_at_another_commit_is_refused(self) -> None:
        self.git("checkout", "-q", "--detach", "HEAD~1", cwd=self.wt)
        self.assert_refused("doesn't have feat checked out")

    def test_a_modified_file_is_refused(self) -> None:
        (self.wt / "f.txt").write_text("changed\n")
        self.assert_refused("has changes or untracked files")

    def test_an_ignored_path_not_on_the_list_is_refused(self) -> None:  # F2, F22
        for name in (".env", "src/content/preview.json"):
            with self.subTest(name):
                path = self.wt / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("x\n")
                self.assert_refused("ignored paths not on the list")
                path.unlink()

    def test_ignored_paths_on_the_list_pass(self) -> None:
        for name in ("__pycache__/a.pyc", "docs/__pycache__/b.pyc", ".DS_Store", "docs/.DS_Store",
                     ".github/a11y/node_modules/x/index.js", ".claude/settings.local.json"):
            path = self.wt / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_a_leftover_copy_is_refused(self) -> None:  # F23
        for name in ("state", "tools"):
            with self.subTest(name):
                copy = self.wt / ".claude" / name
                copy.mkdir(parents=True)
                (copy / "x.md").write_text("x\n")
                self.assert_refused(f"a copy of .claude/{name}/ is still in the worktree")
                shutil.rmtree(copy)

    def test_an_unsent_carry_over_note_is_refused(self) -> None:  # R8
        work = self.state / "w" / "work.md"
        work.write_text("# w\n\n## Carry-over\n- [sent] T190 added\n- lesson about git\n\n## Next\n- x\n")
        self.assert_refused("1 carry-over note(s) not marked sent")
        work.write_text("# w\n\n## Carry-over\n- [sent] T190 added\n- [sent] lesson about git\n\n## Next\n- x\n")
        self.assertEqual(self.check().returncode, 0)

    def test_a_carry_over_note_in_any_form_is_unsent_unless_marked(self) -> None:  # R8
        work = self.state / "w" / "work.md"
        for note in ("* T190 added", "1. T190 added", "T190 added, as a paragraph",
                     "- sent: T190 added", "  - [sent] T190 added"):
            with self.subTest(note):
                work.write_text(f"# w\n\n## Carry-over\n- [sent] T191 added\n\n{note}\n\n## Next\n- x\n")
                self.assert_refused("1 carry-over note(s) not marked sent")

    def test_a_work_file_without_the_carry_over_heading_is_refused(self) -> None:  # R8
        work = self.state / "w" / "work.md"
        for text in ("# w\n\n## Next\n- x\n", "# w\n\n### Carry-over\n- T190 added\n",
                     "# w\n\n## Carry-over notes\n- T190 added\n"):
            with self.subTest(text):
                work.write_text(text)
                self.assert_refused("has no '## Carry-over' heading")

    def test_no_work_file_is_refused(self) -> None:
        (self.state / "w" / "work.md").unlink()
        self.assert_refused("no work file at ~/src/repo/.claude/state/w/work.md")

    def test_a_worktree_already_gone_is_reported(self) -> None:  # F17
        self.git("worktree", "remove", str(self.wt))
        self.assert_refused("the worktree ~/src/repo/.claude/worktrees/wt is already gone")

    def test_no_line_is_refused(self) -> None:
        self.assertEqual(self.script("prs", "remove", "--branch", "feat").returncode, 0)
        self.assert_refused("feat has no line in pull-requests.tsv")

    def test_a_closed_pull_requests_branch_with_its_upstream_is_deleted_with_d(self) -> None:
        self.gh("CLOSED", self.head)
        result = self.script("remove", "--branch", "feat")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("deleted the branch feat with git branch -d", result.stdout)
        self.assertNotIn("feat", self.git("branch", "--list"))

    def test_a_closed_pull_requests_branch_without_an_upstream_is_left_and_reported(self) -> None:
        self.git("branch", "--unset-upstream", "feat")
        self.gh("CLOSED", self.head)
        result = self.script("remove", "--branch", "feat")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("left the branch feat: git branch -d refused it; report it", result.stdout)
        self.assertIn("feat", self.git("branch", "--list"))
        self.assertNotIn(str(self.wt), self.git("worktree", "list"))
        self.assertEqual(self.lines(), [])

    def test_a_closed_pull_requests_unpushed_commit_is_refused(self) -> None:
        self.commit(self.wt, "g.txt")
        self.gh("CLOSED", self.head)
        self.assert_refused("closed #12's branch feat has commits not on origin")

    def test_a_worktree_with_no_pull_request(self) -> None:  # F3
        other = self.worktree("lost", "wt2")
        self.add_line("lost", other, pr="-", state="w2")
        result = self.script("remove", "--branch", "lost")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("lost has no pull request and every commit is on origin", result.stdout)
        self.assertNotIn("lost", self.git("branch", "--list"))
        third = self.worktree("lost2", "wt3")
        self.commit(third, "h.txt")
        self.add_line("lost2", third, pr="-", state="w3")
        result = self.script("removal-check", "--branch", "lost2")
        self.assertEqual(result.returncode, 1)
        self.assertIn("lost2 has commits on no remote-tracking branch of origin", result.stderr)

    def test_a_worktree_whose_rename_failed_is_removed_once_its_line_is_replaced(self) -> None:  # F3
        self.git("branch", "taken", "origin/main")
        app = self.worktree("claude/app-name", "wt4")
        rename = subprocess.run(["git", "branch", "-m", "taken"], cwd=app, capture_output=True,
                                text=True, check=False, env=self.env)
        self.assertEqual(rename.returncode, 128)
        self.add_line("taken", app, pr="-", state="w4")
        refused = self.script("removal-check", "--branch", "taken")
        self.assertEqual(refused.returncode, 1)
        self.assertIn("doesn't have taken checked out", refused.stderr)
        # As the session brief says: the line is replaced with the branch the worktree has.
        self.assertEqual(self.script("prs", "remove", "--branch", "taken").returncode, 0)
        self.add_line("claude/app-name", app, pr="-", state="w4")
        result = self.script("remove", "--branch", "claude/app-name")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("claude/app-name has no pull request and every commit is on origin", result.stdout)
        self.assertNotIn("claude/app-name", self.git("branch", "--list"))
        self.assertIn("taken", self.git("branch", "--list"))

    def test_remove_never_forces(self) -> None:
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn('git("worktree", "remove", str(worktree), cwd=main)', source)
        self.assertNotIn('"--force"', source)
        self.assertNotIn('"-f"', source)


# R15: the merge lock ---------------------------------------------------------------------------


class MergeLockTest(Fixture):
    def test_a_second_take_fails_naming_the_holder(self) -> None:
        first = self.script("lock", "take", "--pr", "12")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("merge lock taken by #12 at ", first.stdout)
        second = self.script("lock", "take", "--pr", "13")
        self.assertEqual(second.returncode, 1)
        self.assertIn("the merge lock is held by #12 since ", second.stderr)
        self.assertIn("tell the maintainer", second.stderr)
        self.assertIn("#12", self.script("lock", "status").stdout)

    def test_release_by_the_holder_only(self) -> None:
        self.assertEqual(self.script("lock", "take", "--pr", "12").returncode, 0)
        other = self.script("lock", "release", "--pr", "13")
        self.assertEqual(other.returncode, 1)
        self.assertIn("held by #12", other.stderr)
        self.assertTrue((self.state / "merge.lock").is_dir())
        mine = self.script("lock", "release", "--pr", "12")
        self.assertEqual(mine.returncode, 0, mine.stderr)
        self.assertFalse((self.state / "merge.lock").exists())
        self.assertEqual(self.script("lock", "status").stdout, "merge lock free\n")
        again = self.script("lock", "release", "--pr", "12")
        self.assertEqual(again.returncode, 1)
        self.assertIn("isn't held", again.stderr)

    def test_a_lock_left_behind_stays(self) -> None:  # F27
        self.state.mkdir(parents=True)
        lock = self.state / "merge.lock"
        lock.mkdir()
        (lock / "holder").write_text("9\t2026-12-10 01:02:03 CST\n")
        result = self.script("merge-prepare", "--pr", "12", "--worktree", str(self.main))
        self.assertEqual(result.returncode, 1)
        self.assertIn("held by #9 since 2026-12-10 01:02:03 CST", result.stderr)
        self.assertEqual((lock / "holder").read_text(), "9\t2026-12-10 01:02:03 CST\n")

    def test_a_bad_number_is_refused(self) -> None:
        for number in ("x", "0", "-"):
            with self.subTest(number):
                self.assertEqual(self.script("lock", "take", "--pr", number).returncode, 1)
        self.assertFalse((self.state / "merge.lock").exists())

    def test_up_to_date_takes_the_lock_and_merges_no_main(self) -> None:
        worktree = self.worktree()
        self.add_line("feat", worktree)
        self.commit(worktree)
        head = self.git("rev-parse", "HEAD", cwd=worktree)
        result = self.script("merge-prepare", "--pr", "12", "--worktree", str(worktree))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("up-to-date: the branch has origin/main; merge no main", result.stdout)
        self.assertIn("held by #12", self.script("lock", "status").stdout)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=worktree), head)

    def test_behind_says_take_out_then_merge_main(self) -> None:
        worktree = self.worktree()
        self.add_line("feat", worktree)
        self.commit(worktree)
        self.commit(self.main, "m.txt")
        self.git("push", "-q", "origin", "main")
        result = self.script("merge-prepare", "--pr", "12", "--worktree", str(worktree))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("behind: take out the assembled fragments (python3 scripts/fragments.py "
                      "take-out), merge main into the branch, then assemble again", result.stdout)
        self.assertIn("held by #12", self.script("lock", "status").stdout)

    def test_a_failed_attempt_releases_the_lock(self) -> None:
        worktree = self.worktree()
        self.add_line("feat", worktree)
        self.git("remote", "set-url", "origin", str(self.root / "gone.git"))
        result = self.script("merge-prepare", "--pr", "12", "--worktree", str(worktree))
        self.assertEqual(result.returncode, 2)
        self.assertIn("git couldn't fetch origin/main", result.stderr)
        self.assertEqual(self.script("lock", "status").stdout, "merge lock free\n")
        gone = self.script("merge-prepare", "--pr", "12", "--worktree", str(self.root / "nowhere"))
        self.assertEqual(gone.returncode, 1)
        self.assertEqual(self.script("lock", "status").stdout, "merge lock free\n")

    def test_a_known_reason_to_stop_releases_the_lock(self) -> None:
        # The attempt stops (CI fails on the new head, say): the session releases its lock.
        worktree = self.worktree()
        self.add_line("feat", worktree)
        other = self.worktree("other", "wt2")
        self.add_line("other", other, pr="13", state="w2")
        self.assertEqual(self.script("merge-prepare", "--pr", "12", "--worktree",
                                     str(worktree)).returncode, 0)
        self.assertEqual(self.script("lock", "release", "--pr", "12").returncode, 0)
        self.assertEqual(self.script("merge-prepare", "--pr", "13", "--worktree",
                                     str(other)).returncode, 0)

    def test_while_held_a_second_merge_doesnt_start(self) -> None:
        worktree = self.worktree()
        self.add_line("feat", worktree)
        self.assertEqual(self.script("merge-prepare", "--pr", "12", "--worktree",
                                     str(worktree)).returncode, 0)
        second = self.script("merge-prepare", "--pr", "13", "--worktree", str(worktree))
        self.assertEqual(second.returncode, 1)
        self.assertNotIn("up-to-date", second.stdout + second.stderr)
        self.assertIn("held by #12", self.script("lock", "status").stdout)


    def assert_wrong_worktree_refused(self, worktree: Path, message: str) -> None:
        result = self.script("merge-prepare", "--pr", "12", "--worktree", str(worktree))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(message, result.stderr)
        self.assertNotIn("up-to-date", result.stdout)
        self.assertNotIn(str(self.home), result.stderr)
        self.assertEqual(self.script("lock", "status").stdout, "merge lock free\n")

    def test_the_main_checkout_given_as_the_worktree_is_refused(self) -> None:
        worktree = self.worktree()
        self.add_line("feat", worktree)
        self.commit(self.main, "m.txt")
        self.git("push", "-q", "origin", "main")
        self.assert_wrong_worktree_refused(self.main, "isn't #12's worktree")

    def test_another_pull_requests_worktree_is_refused(self) -> None:
        worktree = self.worktree()
        self.add_line("feat", worktree)
        other = self.worktree("other", "wt2")
        self.add_line("other", other, pr="13", state="w2")
        self.assert_wrong_worktree_refused(other, "isn't #12's worktree")

    def test_a_pull_request_with_no_line_is_refused(self) -> None:
        worktree = self.worktree()
        self.assert_wrong_worktree_refused(worktree, "#12 has no line in pull-requests.tsv")

    def test_its_worktree_on_another_branch_is_refused(self) -> None:
        worktree = self.worktree()
        self.add_line("feat", worktree)
        self.git("checkout", "-q", "-b", "elsewhere", cwd=worktree)
        self.assert_wrong_worktree_refused(worktree, "doesn't have feat checked out")


class UnexpectedErrorTest(unittest.TestCase):
    def test_an_unexpected_error_exits_2_naming_only_its_type(self) -> None:
        module = load_module()
        err = io.StringIO()
        with mock.patch.object(module, "run", side_effect=ValueError(str(Path.home()) + "/secret")), \
                mock.patch.object(sys, "argv", ["pr-state.py", "lock", "status"]), \
                redirect_stderr(err), redirect_stdout(io.StringIO()):
            status = module.main()
        self.assertEqual(status, 2)
        self.assertEqual(err.getvalue(), "can't look: the script failed unexpectedly (ValueError)\n")


if __name__ == "__main__":
    unittest.main()
