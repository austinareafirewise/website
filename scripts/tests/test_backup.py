"""Tests for scripts/backup.py (spec 0014, R3 and R6; F6 and F7).

    python3 scripts/run-tests.py

Each test builds a made-up home folder holding a main checkout (with a
bare `origin` it is pushed to), the state root beside it with its
`local-settings.json`, and the two destination folders, then runs the
backup as the coordinating session would, with `HOME` set to the made-up
home, and checks its exit status and its output. rsync is the real one
where a copy is checked, and a stub, on `PATH` first, where its exit
status is.
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "backup.py"
EXAMPLE = Path(__file__).resolve().parent.parent / "local-settings.example.json"
KEYS = ("backup_checkout_destination", "backup_state_destination")

GIT_ENV = {
    "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.org",
    "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.org",
    "GIT_CONFIG_NOSYSTEM": "1",
}

# A stand-in for rsync: each call takes the next exit status from `codes`,
# one a line (0 when the lines run out), and is recorded in `calls`.
RSYNC_STUB = """#!/bin/sh
d=$(dirname "$0")
n=$(cat "$d/count" 2>/dev/null || echo 0)
n=$((n + 1))
echo "$n" > "$d/count"
echo "$*" >> "$d/calls"
code=$(sed -n "${n}p" < "$d/codes")
exit "${code:-0}"
"""


class BackupTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.home = self.root / "home"
        self.main = self.home / "src" / "repo"
        self.state = self.home / "src" / "repo-state"
        self.destination = self.home / "backup" / "repo"
        self.state_destination = self.home / "backup" / "repo-state"
        self.origin = self.root / "origin.git"
        self.stub = self.root / "stub"
        for folder in (self.main, self.state, self.destination, self.state_destination):
            folder.mkdir(parents=True)
        self.git("init", "-q", "--bare", "-b", "main", str(self.origin), cwd=self.root)
        self.git("init", "-q", "-b", "main", cwd=self.main)
        (self.main / ".gitignore").write_text(".claude/\n")
        (self.main / "file.txt").write_text("tracked\n")
        self.git("add", "-A", cwd=self.main)
        self.git("commit", "-q", "-m", "first", cwd=self.main)
        self.git("remote", "add", "origin", str(self.origin), cwd=self.main)
        self.git("push", "-q", "-u", "origin", "main", cwd=self.main)
        (self.state / "pull-requests.tsv").write_text("branch\tworktree\tstate\tpr\tsession\tstage\n")
        self.settings({KEYS[0]: str(self.destination), KEYS[1]: str(self.state_destination)})

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def git(self, *args: str, cwd: Path) -> None:
        subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                       env={**os.environ, **GIT_ENV, "HOME": str(self.home)})

    def settings(self, value: object, raw: str | None = None) -> None:
        text = raw if raw is not None else json.dumps(value)
        (self.state / "local-settings.json").write_text(text)

    def rsync_stub(self, *codes: int) -> None:
        self.stub.mkdir(exist_ok=True)
        rsync = self.stub / "rsync"
        rsync.write_text(RSYNC_STUB)
        rsync.chmod(0o755)
        (self.stub / "codes").write_text("".join(f"{code}\n" for code in codes))

    def calls(self) -> list[str]:
        path = self.stub / "calls"
        return path.read_text().splitlines() if path.exists() else []

    def run_backup(self, *args: str, cwd: Path | None = None) -> tuple[int, str]:
        env = {**os.environ, **GIT_ENV, "HOME": str(self.home)}
        if self.stub.exists():
            env["PATH"] = f"{self.stub}{os.pathsep}{env['PATH']}"
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd or self.main,
                                capture_output=True, text=True, env=env, check=False)
        output = result.stdout + result.stderr
        # No message may print the home folder in full (R3).
        self.assertNotIn(str(self.home), output)
        return result.returncode, output

    def assertStatus(self, want: int, *phrases: str, args: tuple[str, ...] = (),
                     cwd: Path | None = None) -> str:
        status, output = self.run_backup(*args, cwd=cwd)
        self.assertEqual(status, want, output)
        for phrase in phrases:
            self.assertIn(phrase, output)
        return output

    # -- copying

    def test_copies_the_state_root_then_the_checkout(self) -> None:
        (self.state / "work").mkdir()
        (self.state / "work" / "notes.md").write_text("notes\n")
        (self.main / ".claude" / "worktrees" / "wt").mkdir(parents=True)
        (self.main / ".claude" / "worktrees" / "wt" / "x").write_text("left out\n")
        (self.main / ".claude" / "state").mkdir(parents=True)
        (self.main / ".claude" / "state" / "session.md").write_text("kept\n")
        (self.destination / "stale.txt").write_text("gone here\n")
        output = self.assertStatus(0, "backed up", "~/backup/repo")
        self.assertEqual((self.destination / "file.txt").read_text(), "tracked\n")
        self.assertTrue((self.destination / ".git").is_dir())
        self.assertEqual((self.destination / ".claude" / "state" / "session.md").read_text(), "kept\n")
        self.assertFalse((self.destination / ".claude" / "worktrees").exists())
        self.assertFalse((self.destination / "stale.txt").exists())
        self.assertEqual((self.state_destination / "work" / "notes.md").read_text(), "notes\n")
        self.assertTrue((self.state_destination / "local-settings.json").exists())
        log = (self.main / ".claude" / "state" / "logs" / "backup.log").read_text()
        self.assertEqual(len(log.splitlines()), 1)
        self.assertIn("main", log)
        self.assertNotIn("dry run", output)

    def test_state_root_is_copied_first_with_the_exclusions(self) -> None:
        self.rsync_stub(0, 0)
        self.assertStatus(0, "backed up")
        calls = self.calls()
        self.assertEqual(len(calls), 2, calls)
        self.assertTrue(calls[0].endswith(f"{self.state}/ {self.state_destination}/"), calls[0])
        self.assertTrue(calls[1].endswith(f"{self.main}/ {self.destination}/"), calls[1])
        for pattern in ("/.claude/worktrees/", "/.github/a11y/node_modules/", "/.github/eslint/node_modules/",
                        "/.github/eslint/known-bad/", "/.claude/state/tools/",
                        "/.claude/state/t47/clones/", ".DS_Store"):
            self.assertIn(f"--exclude {pattern}", calls[1])
        self.assertIn("--delete --delete-excluded", calls[0])

    def test_dry_run_copies_nothing(self) -> None:
        self.assertStatus(0, "dry run: nothing copied", args=("--dry-run",))
        self.assertEqual(list(self.destination.iterdir()), [])
        self.assertEqual(list(self.state_destination.iterdir()), [])
        self.assertFalse((self.main / ".claude" / "state" / "logs" / "backup.log").exists())

    # -- rsync's exit status (F7)

    def test_rsync_23_is_tried_again_then_passes(self) -> None:
        self.rsync_stub(23, 0, 0)
        self.assertStatus(0, "rsync exit 23 copying ~/src/repo-state (try 1 of 3)", "backed up")
        self.assertEqual(len(self.calls()), 3)

    def test_rsync_24_three_times_fails(self) -> None:
        self.rsync_stub(24, 24, 24)
        self.assertStatus(1, "try 3 of 3", "rsync failed three times (exit 24) copying ~/src/repo-state")
        self.assertEqual(len(self.calls()), 3)
        self.assertFalse((self.main / ".claude" / "state" / "logs" / "backup.log").exists())

    def test_rsync_other_status_fails_at_once(self) -> None:
        self.rsync_stub(0, 12)
        self.assertStatus(1, "rsync failed (exit 12) copying ~/src/repo")
        self.assertEqual(len(self.calls()), 2)
        self.assertFalse((self.main / ".claude" / "state" / "logs" / "backup.log").exists())

    # -- refusals: the clean state (R6)

    def test_refuses_outside_the_main_checkout(self) -> None:
        worktree = self.root / "wt"
        self.git("worktree", "add", "-q", "-b", "other", str(worktree), cwd=self.main)
        self.rsync_stub()
        self.assertStatus(1, "run it in the main checkout", cwd=worktree)
        (self.main / "sub").mkdir()
        self.assertStatus(1, "run it in the main checkout", cwd=self.main / "sub")
        self.assertEqual(self.calls(), [])

    def test_refuses_uncommitted_change(self) -> None:
        self.rsync_stub()
        (self.main / "file.txt").write_text("changed\n")
        self.assertStatus(1, "not clean: commit first", "file.txt")
        self.assertEqual(self.calls(), [])

    def test_refuses_untracked_file_whatever_the_config_says(self) -> None:
        self.rsync_stub()
        self.git("config", "status.showUntrackedFiles", "no", cwd=self.main)
        (self.main / "new.txt").write_text("untracked\n")
        self.assertStatus(1, "not clean: commit first", "new.txt")
        self.assertEqual(self.calls(), [])

    def test_refuses_unpushed_commit(self) -> None:
        self.rsync_stub()
        (self.main / "file.txt").write_text("changed\n")
        self.git("commit", "-q", "-am", "second", cwd=self.main)
        self.assertStatus(1, "unpushed commits on main: push first")
        self.assertEqual(self.calls(), [])

    def test_refuses_no_upstream(self) -> None:
        self.rsync_stub()
        self.git("branch", "--unset-upstream", cwd=self.main)
        self.assertStatus(1, "branch main has no upstream: push it first")
        self.assertEqual(self.calls(), [])

    def test_refuses_damaged_repository(self) -> None:
        self.rsync_stub()
        head = subprocess.run(["git", "rev-parse", "HEAD:file.txt"], cwd=self.main,
                              capture_output=True, text=True, check=True).stdout.strip()
        objects = self.main / ".git" / "objects"
        blob = objects / head[:2] / head[2:]
        blob.chmod(0o644)
        blob.write_bytes(b"not an object")
        self.assertStatus(1, "git fsck fails here")
        self.assertEqual(self.calls(), [])

    # -- refusals: the destinations and the state root

    def test_refuses_missing_destination(self) -> None:
        self.rsync_stub()
        self.destination.rmdir()
        self.assertStatus(1, "backup folder missing: ~/backup/repo", "never makes one")
        self.assertFalse(self.destination.exists())
        self.state_destination.rmdir()
        self.destination.mkdir()
        self.assertStatus(1, "state backup folder missing: ~/backup/repo-state")
        self.assertFalse(self.state_destination.exists())
        self.assertEqual(self.calls(), [])

    def test_refuses_a_destination_that_is_the_source(self) -> None:
        self.rsync_stub()
        self.settings({KEYS[0]: str(self.main), KEYS[1]: str(self.state_destination)})
        self.assertStatus(1, "backup_checkout_destination (~/src/repo) is the folder it would copy")
        self.settings({KEYS[0]: str(self.destination), KEYS[1]: str(self.state / "inside")})
        self.assertStatus(1, "backup_state_destination")
        self.assertEqual(self.calls(), [])

    def test_refuses_destinations_nested_in_each_other_or_in_the_other_source(self) -> None:
        self.rsync_stub()
        cases = (
            # the state copy inside the checkout copy: the checkout's --delete would remove it
            ({KEYS[0]: str(self.destination), KEYS[1]: str(self.destination / "repo-state")},
             "backup_state_destination"),
            # the checkout copy inside the state copy
            ({KEYS[0]: str(self.state_destination / "repo"), KEYS[1]: str(self.state_destination)},
             "backup_checkout_destination"),
            # one folder for both
            ({KEYS[0]: str(self.destination), KEYS[1]: str(self.destination)}, "backup_checkout_destination"),
            # the checkout copy inside the state root, the other source
            ({KEYS[0]: str(self.state / "copy"), KEYS[1]: str(self.state_destination)},
             "backup_checkout_destination"),
        )
        for value, key in cases:
            with self.subTest(key=key, value=value):
                for folder in value.values():
                    Path(folder).mkdir(parents=True, exist_ok=True)
                self.settings(value)
                self.assertStatus(1, key, "the other")
        self.assertEqual(self.calls(), [])

    def test_missing_state_root_is_cant_look(self) -> None:
        self.rsync_stub()
        for path in self.state.iterdir():
            path.unlink()
        self.state.rmdir()
        self.assertStatus(2, "can't look", "no state root at ~/src/repo-state")
        self.assertFalse(self.state.exists())
        self.assertEqual(self.calls(), [])

    # -- the settings file (R3, F6)

    def assertSettingsCantLook(self, *phrases: str) -> None:
        self.rsync_stub()
        self.assertStatus(2, "can't look", *phrases)
        self.assertEqual(self.calls(), [])

    def test_settings_file_missing(self) -> None:
        (self.state / "local-settings.json").unlink()
        self.assertSettingsCantLook("no settings file at ~/src/repo-state/local-settings.json",
                                    KEYS[0], KEYS[1])

    def test_settings_file_unreadable(self) -> None:
        if os.geteuid() == 0:
            self.skipTest("root reads any file")
        path = self.state / "local-settings.json"
        path.chmod(0)
        try:
            self.assertSettingsCantLook("can't read ~/src/repo-state/local-settings.json", KEYS[0])
        finally:
            path.chmod(0o644)

    def test_settings_file_not_json(self) -> None:
        self.settings(None, raw="{not json")
        self.assertSettingsCantLook("isn't JSON", KEYS[0])

    def test_settings_file_not_an_object(self) -> None:
        self.settings([str(self.destination)])
        self.assertSettingsCantLook("isn't a JSON object", KEYS[0])

    def test_settings_key_missing(self) -> None:
        for key, other in ((KEYS[0], KEYS[1]), (KEYS[1], KEYS[0])):
            with self.subTest(key=key):
                self.settings({other: str(self.destination)})
                self.assertSettingsCantLook(f"has no {key}")

    def test_settings_value_not_a_string(self) -> None:
        self.settings({KEYS[0]: 3, KEYS[1]: str(self.state_destination)})
        self.assertSettingsCantLook(f"{KEYS[0]} in ~/src/repo-state/local-settings.json isn't a string")

    def test_settings_value_not_absolute(self) -> None:
        self.settings({KEYS[0]: str(self.destination), KEYS[1]: "backup/repo-state"})
        self.assertSettingsCantLook(f"{KEYS[1]} in ~/src/repo-state/local-settings.json isn't an absolute path")

    def test_settings_value_with_tilde_is_refused_not_expanded(self) -> None:
        self.settings({KEYS[0]: "~/backup/repo", KEYS[1]: str(self.state_destination)})
        self.assertSettingsCantLook(f"{KEYS[0]} in ~/src/repo-state/local-settings.json starts with ~")

    def test_unknown_key_is_ignored(self) -> None:
        self.rsync_stub(0, 0)
        self.settings({KEYS[0]: str(self.destination), KEYS[1]: str(self.state_destination),
                       "something_else": 1})
        self.assertStatus(0, "backed up")

    def test_example_file_holds_the_keys_the_script_reads(self) -> None:
        example = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(sorted(example), sorted(KEYS))
        spec = importlib.util.spec_from_file_location("backup", SCRIPT)
        backup = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(backup)
        self.assertEqual(sorted(backup.KEYS), sorted(example))
        self.assertEqual(KEYS, backup.KEYS)
        for value in example.values():
            self.assertTrue(value.startswith("/"), value)
            self.assertNotIn("Users", value)


if __name__ == "__main__":
    unittest.main()
