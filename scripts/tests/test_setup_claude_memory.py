"""Tests for scripts/setup-claude-memory.py.

    python3 -m unittest discover -s scripts/tests

Each test builds a throwaway git repository in a temporary folder, with its
state root beside it (spec 0013, R4), and runs the script there as a user
would, checking both its exit status and what it printed or wrote.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "setup-claude-memory.py"


def run_git(*args: str, cwd: Path, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=False, env=env
    )


def run_script(cwd: Path, env: dict) -> subprocess.CompletedProcess:
    """Run the script under test, with the interpreter running the tests."""
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT)],
        cwd=cwd, capture_output=True, text=True, check=False, env=env,
    )


class SetupClaudeMemoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.env = {**os.environ, "HOME": str(self.home)}
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            self.env.pop(name, None)
        self.repo = self.home / "src" / "repo"
        self.repo.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.org")
        self.git("config", "user.name", "Test")
        (self.repo / ".gitignore").write_text(".claude/*\n!.claude/skills/\n")
        self.git("add", ".gitignore")
        self.git("commit", "-q", "-m", "start")
        self.settings = self.repo / ".claude" / "settings.local.json"
        # The state root sits beside the main checkout (spec 0013, R4).
        self.state_root = self.home / "src" / "repo-state"
        self.state_root.mkdir()
        self.memory = self.state_root / "memory"

    def tearDown(self) -> None:
        # Give a locked state root its mode back before the folder is
        # removed (CLAUDE.md: addCleanup runs after tearDown).
        if self.state_root.is_dir() or self.state_root.exists():
            self.state_root.chmod(0o700)
        self.temporary.cleanup()

    def git(self, *args: str, cwd: Path | None = None) -> None:
        result = run_git(*args, cwd=cwd or self.repo, env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)

    def setup_memory(self, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return run_script(cwd=cwd or self.repo, env=self.env)

    def read_settings(self) -> dict:
        return json.loads(self.settings.read_text(encoding="utf-8"))

    def test_writes_the_setting_and_creates_the_folder(self) -> None:
        result = self.setup_memory()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read_settings(), {"autoMemoryDirectory": str(self.memory)})
        self.assertTrue(self.memory.is_dir())
        self.assertIn("set autoMemoryDirectory to ~/src/repo-state/memory", result.stdout)
        self.assertNotIn(str(self.home), result.stdout)

    def test_keeps_other_keys(self) -> None:
        self.settings.parent.mkdir(parents=True)
        self.settings.write_text(json.dumps({"permissions": {"allow": ["Bash(ls)"]}}))
        result = self.setup_memory()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.read_settings(),
            {"permissions": {"allow": ["Bash(ls)"]}, "autoMemoryDirectory": str(self.memory)},
        )

    def test_replaces_a_wrong_value(self) -> None:
        self.settings.parent.mkdir(parents=True)
        self.settings.write_text(json.dumps({"autoMemoryDirectory": "~/elsewhere"}))
        result = self.setup_memory()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read_settings(), {"autoMemoryDirectory": str(self.memory)})

    def test_second_run_changes_nothing(self) -> None:
        self.assertEqual(self.setup_memory().returncode, 0)
        before = self.settings.read_bytes()
        result = self.setup_memory()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("already set", result.stdout)
        self.assertEqual(self.settings.read_bytes(), before)

    def test_from_a_worktree_writes_the_main_checkout(self) -> None:
        worktree = self.home / "src" / "repo-feature"
        self.git("worktree", "add", "-q", "-b", "feature", str(worktree))
        result = self.setup_memory(cwd=worktree)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read_settings(), {"autoMemoryDirectory": str(self.memory)})
        self.assertFalse((worktree / ".claude").exists())
        self.assertFalse((self.home / "src" / "repo-feature-state").exists())

    def test_from_a_subfolder(self) -> None:
        sub = self.repo / "docs"
        sub.mkdir()
        result = self.setup_memory(cwd=sub)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read_settings(), {"autoMemoryDirectory": str(self.memory)})

    def test_refuses_when_settings_file_is_not_ignored(self) -> None:
        (self.repo / ".gitignore").write_text("")
        result = self.setup_memory()
        self.assertEqual(result.returncode, 2)
        self.assertIn(".claude/settings.local.json isn't ignored by git", result.stderr)
        self.assertFalse(self.settings.exists())
        self.assertFalse(self.memory.exists())

    def test_a_missing_state_root_is_couldnt_look_and_makes_nothing(self) -> None:
        self.state_root.rmdir()
        result = self.setup_memory()
        self.assertEqual(result.returncode, 2)
        self.assertIn("couldn't look", result.stderr)
        self.assertIn("~/src/repo-state", result.stderr)
        # Making one is advice only for the first set-up (F33).
        self.assertIn("if this is the first set-up after T184's build", result.stderr)
        self.assertIn("stop and tell the maintainer; don't make a new one", result.stderr)
        self.assertNotIn(str(self.home), result.stderr)
        self.assertFalse(self.state_root.exists())
        self.assertFalse(self.settings.exists())

    def test_a_state_root_that_is_not_a_folder_is_couldnt_look(self) -> None:
        self.state_root.rmdir()
        self.state_root.write_text("not a folder\n")
        result = self.setup_memory()
        self.assertEqual(result.returncode, 2)
        self.assertIn("couldn't look", result.stderr)
        self.assertFalse(self.settings.exists())

    def test_a_state_root_that_cant_be_entered_is_couldnt_look(self) -> None:
        self.state_root.chmod(0o000)
        result = self.setup_memory()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("couldn't look", result.stderr)
        self.assertIn("~/src/repo-state", result.stderr)
        self.assertIn("PermissionError", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn(str(self.home), result.stderr)
        self.assertFalse(self.settings.exists())

    def test_a_state_root_that_cant_be_written_is_couldnt_look(self) -> None:
        self.state_root.chmod(0o500)
        result = self.setup_memory()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("couldn't look", result.stderr)
        self.assertIn("~/src/repo-state", result.stderr)
        self.assertIn("PermissionError", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn(str(self.home), result.stderr)
        self.assertFalse(self.settings.exists())

    def test_makes_only_memory_inside_an_existing_state_root(self) -> None:
        result = self.setup_memory()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in self.state_root.iterdir()), ["memory"])

    def test_refuses_a_state_root_inside_a_checkout(self) -> None:
        # git check-ignore can't judge a folder outside the repository
        # (CLAUDE.md's lesson), so the memory folder is kept safe by being
        # outside every checkout, which the script checks instead.
        self.git("init", "-q", "-b", "main", cwd=self.home / "src")
        result = self.setup_memory()
        self.assertEqual(result.returncode, 2)
        self.assertIn("is inside a git checkout", result.stderr)
        self.assertFalse(self.memory.exists())
        self.assertFalse(self.settings.exists())

    def test_a_git_failure_is_couldnt_look_not_outside(self) -> None:
        # Only git's own "not a git repository" means outside every
        # checkout; any other failure is couldn't look (CLAUDE.md, "Tell a
        # finding apart from the tool failing").
        stub = self.root / "bin"
        stub.mkdir()
        real = shutil.which("git", path=self.env.get("PATH"))
        (stub / "git").write_text(
            "#!/bin/sh\n"
            'if [ "$1 $2" = "rev-parse --is-inside-work-tree" ]; then\n'
            '  echo "fatal: something else" >&2; exit 1\n'
            "fi\n"
            f'exec "{real}" "$@"\n'
        )
        (stub / "git").chmod(0o755)
        env = {**self.env, "PATH": f"{stub}{os.pathsep}{self.env.get('PATH', '')}"}
        result = run_script(cwd=self.repo, env=env)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("couldn't look", result.stderr)
        self.assertIn("~/src/repo-state", result.stderr)
        self.assertNotIn(str(self.home), result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self.memory.exists())
        self.assertFalse(self.settings.exists())

    def test_refuses_a_settings_file_that_is_not_json(self) -> None:
        self.settings.parent.mkdir(parents=True)
        self.settings.write_text("{not json")
        result = self.setup_memory()
        self.assertEqual(result.returncode, 2)
        self.assertIn("can't read settings.local.json", result.stderr)
        self.assertEqual(self.settings.read_text(), "{not json")

    def test_refuses_a_settings_file_that_is_not_an_object(self) -> None:
        self.settings.parent.mkdir(parents=True)
        self.settings.write_text("[]")
        result = self.setup_memory()
        self.assertEqual(result.returncode, 2)
        self.assertIn("doesn't hold a JSON object", result.stderr)
        self.assertEqual(self.settings.read_text(), "[]")

    def test_refuses_outside_a_git_checkout(self) -> None:
        outside = self.root / "not-a-repo"
        outside.mkdir()
        env = {**self.env, "GIT_CEILING_DIRECTORIES": str(self.root)}
        result = run_script(cwd=outside, env=env)
        self.assertEqual(result.returncode, 2)
        self.assertIn("setup-claude-memory:", result.stderr)
        self.assertIn("not a git repository", result.stderr)


if __name__ == "__main__":
    unittest.main()
