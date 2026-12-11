"""Tests for scripts/fragments.py (spec 0013, R6, R7's refusal and R14).

    python3 -m unittest discover -s scripts/tests -p 'test_fragments.py'

Each test builds a throwaway bare `origin`, a clone that stands for `main`'s
side (other pull requests merging), and a clone with a pull request's
branch, never this checkout, and runs the script as the session would, with
`python3 -I`, checking its exit status and its message.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "fragments.py"

CHANGELOG = """# Changelog

Intro.

## 2026-12-09

- **Old entry** ([#1](x)). Closes T3.

## 2026-12-08

- **Older entry** ([#0](x)).
"""


def row(number: int, item: str, importance: str = "Medium", difficulty: str = "Easy", depends: str = "—") -> str:
    return f"| T{number} | {item} | x | {importance} | {difficulty} | — | {depends} |"


TODO = f"""# To do

Intro prose line.

## Open

| ID | Item | From | Importance | Difficulty | Needs | Depends on |
| --- | --- | --- | --- | --- | --- | --- |
{row(1, "High one", "High")}
{row(5, "Medium a")}
{row(6, "Medium b")}
{row(7, "Low one", "Low", "Medium")}

## Notes

Notes prose.
"""

ENTRY = "- **Our change** ([#9](x)). Closes nothing."


class Repo:
    """A throwaway origin, a clone for main's side, and a clone with a branch."""

    def __init__(self, root: Path) -> None:
        self.root = root
        config = root / "gitconfig"
        config.write_text("[user]\n\tname = Test\n\temail = test@example.invalid\n"
                          "[init]\n\tdefaultBranch = main\n[advice]\n\tdetachedHead = false\n")
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"}
        self.origin = root / "origin.git"
        self.git(root, "init", "-q", "--bare", str(self.origin))
        self.main = root / "main-side"
        self.git(root, "clone", "-q", str(self.origin), str(self.main))
        self.write(self.main, "CHANGELOG.md", CHANGELOG)
        self.write(self.main, "TODO.md", TODO)
        self.write(self.main, "other.txt", "one\n")
        self.git(self.main, "add", "-A")
        self.git(self.main, "commit", "-q", "-m", "Start")
        self.git(self.main, "push", "-q", "origin", "HEAD:main")
        self.work = self.clone("work", "feature")

    def clone(self, name: str, branch: str) -> Path:
        path = self.root / name
        self.git(self.root, "clone", "-q", str(self.origin), str(path))
        self.git(path, "switch", "-q", "-c", branch)
        return path

    def git(self, cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
        result = subprocess.run(["git", *args], cwd=cwd, env=self.env, capture_output=True, text=True)
        if check and result.returncode != 0:
            raise AssertionError(f"git {' '.join(args)}: {result.stderr}")
        return result

    @staticmethod
    def write(cwd: Path, name: str, text: str) -> None:
        path = cwd / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    @staticmethod
    def read(cwd: Path, name: str) -> str:
        return (cwd / name).read_text(encoding="utf-8")

    def commit(self, cwd: Path, message: str, **files: str) -> None:
        for name, text in files.items():
            self.write(cwd, name.replace("__", "/"), text)
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-q", "-m", message)

    def fragments(self, cwd: Path, changelog: str | None = None, todo: str | None = None,
                  folder: str = "feature") -> None:
        if changelog is not None:
            self.write(cwd, f"changes/{folder}/changelog.md", changelog)
        if todo is not None:
            self.write(cwd, f"changes/{folder}/todo.md", todo)
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-q", "-m", "Fragments")

    def on_main(self, message: str, **files: str) -> None:
        """Another pull request merges: main moves."""
        self.git(self.main, "pull", "-q", "origin", "main")
        self.commit(self.main, message, **files)
        self.git(self.main, "push", "-q", "origin", "HEAD:main")

    def squash_into_main(self, cwd: Path, branch: str) -> None:
        self.git(cwd, "push", "-q", "origin", branch)
        self.git(self.main, "pull", "-q", "origin", "main")
        self.git(self.main, "fetch", "-q", "origin")
        self.git(self.main, "merge", "-q", "--squash", f"origin/{branch}")
        self.git(self.main, "commit", "-q", "-m", f"Squash {branch}")
        self.git(self.main, "push", "-q", "origin", "HEAD:main")

    def merge_main(self, cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
        self.git(cwd, "fetch", "-q", "origin")
        return self.git(cwd, "merge", "-q", "--no-edit", "origin/main", check=check)

    def run(self, cwd: Path, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=cwd, env=self.env,
                              capture_output=True, text=True)

    def head(self, cwd: Path) -> str:
        return self.git(cwd, "rev-parse", "HEAD").stdout.strip()

    def main_file(self, cwd: Path, name: str) -> str:
        self.git(cwd, "fetch", "-q", "origin")
        return self.git(cwd, "show", f"origin/main:{name}").stdout


class FragmentsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Repo(Path(self.tmp.name))
        self.work = self.repo.work

    # helpers ---------------------------------------------------------

    def ok(self, cwd: Path, *args: str) -> str:
        result = self.repo.run(cwd, *args)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        return result.stdout

    def refused(self, cwd: Path, *args: str) -> str:
        before = self.repo.head(cwd)
        result = self.repo.run(cwd, *args)
        self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
        self.assertEqual(self.repo.head(cwd), before, "a refusal must not commit")
        self.assertEqual(self.repo.git(cwd, "status", "--porcelain").stdout, "", "a refusal must change no file")
        return result.stderr

    def table(self, cwd: Path) -> list[str]:
        return [line.split(" | ")[0][2:] for line in self.repo.read(cwd, "TODO.md").split("\n")
                if line.startswith("| T")]

    def changelog_fragment(self, date: str = "2026-12-10", entry: str = ENTRY) -> str:
        return f"## {date}\n\n{entry}\n"

    def assemble_basic(self) -> None:
        self.repo.fragments(self.work, self.changelog_fragment(), f"add: {row(8, 'Ours', 'Low')}\n")
        self.ok(self.work, "assemble")

    # R6 --------------------------------------------------------------

    def test_assembly_applies_entry_and_row_and_commits_only_those_files(self) -> None:
        self.assemble_basic()
        changelog = self.repo.read(self.work, "CHANGELOG.md")
        self.assertIn(f"Intro.\n\n## 2026-12-10\n\n{ENTRY}\n\n## 2026-12-09\n", changelog)
        self.assertEqual(self.table(self.work), ["T1", "T5", "T6", "T8", "T7"])
        self.assertFalse((self.work / "changes").exists())
        files = self.repo.git(self.work, "show", "--name-only", "--format=%s", "HEAD").stdout.split()
        self.assertEqual(sorted(files[3:]), ["CHANGELOG.md", "TODO.md", "changes/feature/changelog.md",
                                             "changes/feature/todo.md"])
        self.assertEqual(" ".join(files[:3]), "Assembly of fragments")

    def test_two_branches_merged_one_after_the_other_need_no_hand_edit(self) -> None:
        other = self.repo.clone("other", "second")
        self.repo.fragments(self.work, self.changelog_fragment(entry="- **First** (#10)."),
                            f"add: {row(8, 'First row', 'Low')}\n")
        self.repo.fragments(other, self.changelog_fragment(entry="- **Second** (#11)."),
                            f"add: {row(9, 'Second row', 'Low')}\n", folder="second")
        self.ok(self.work, "assemble")
        self.ok(other, "assemble")
        self.repo.squash_into_main(self.work, "feature")
        self.ok(other, "take-out")
        self.repo.merge_main(other)
        self.ok(other, "assemble")
        changelog = self.repo.read(other, "CHANGELOG.md")
        self.assertIn("## 2026-12-10\n\n- **Second** (#11).\n\n- **First** (#10).\n\n## 2026-12-09", changelog)
        self.assertEqual(changelog.count("## 2026-12-10"), 1)
        self.assertEqual(self.table(other), ["T1", "T5", "T6", "T8", "T9", "T7"])

    def test_changed_row_whose_base_differs_from_main_is_refused_naming_it(self) -> None:
        self.repo.fragments(self.work, todo=f"found: {row(5, 'Medium a, as it once was')}\n"
                                            f"to: {row(5, 'Medium a, changed')}\n")
        message = self.refused(self.work, "assemble")
        self.assertIn("T5", message)
        self.assertIn("isn't the one the fragment found", message)

    def test_a_row_removed_by_another_pull_request_is_refused_naming_it(self) -> None:
        self.repo.fragments(self.work, todo=f"remove: {row(6, 'Medium b')}\n")
        self.repo.on_main("Another removes T6", **{"TODO.md": TODO.replace(row(6, "Medium b") + "\n", "")})
        self.repo.merge_main(self.work)
        message = self.refused(self.work, "assemble")
        self.assertIn("T6", message)

    def test_an_added_row_is_sorted_into_place(self) -> None:
        self.repo.fragments(self.work, todo=f"add: {row(8, 'New medium', 'Medium', 'Easy')}\n"
                                            f"add: {row(9, 'New high hard', 'High', 'Hard')}\n")
        self.ok(self.work, "assemble")
        self.assertEqual(self.table(self.work), ["T1", "T9", "T5", "T6", "T8", "T7"])

    def test_a_fix_assembled_after_the_first_survives_take_out_merge_and_rerun(self) -> None:  # F25
        self.repo.fragments(self.work, self.changelog_fragment(), f"add: {row(8, 'Wrong text', 'Low')}\n")
        self.ok(self.work, "assemble")
        self.repo.fragments(self.work, todo=f"add: {row(8, 'Fixed text', 'Low')}\n")
        self.ok(self.work, "assemble")
        self.assertIn(row(8, "Fixed text", "Low"), self.repo.read(self.work, "TODO.md"))
        self.repo.on_main("Unrelated", **{"other.txt": "two\n"})
        self.ok(self.work, "take-out")
        self.repo.merge_main(self.work)
        self.ok(self.work, "assemble")
        todo = self.repo.read(self.work, "TODO.md")
        self.assertIn(row(8, "Fixed text", "Low"), todo)
        self.assertNotIn("Wrong text", todo)
        self.assertEqual(self.table(self.work).count("T8"), 1)

    def test_a_row_changed_again_gives_found_as_main_has_it(self) -> None:  # F25
        self.repo.fragments(self.work, todo=f"found: {row(5, 'Medium a')}\nto: {row(5, 'First fix')}\n")
        self.ok(self.work, "assemble")
        self.repo.fragments(self.work, todo=f"found: {row(5, 'First fix')}\nto: {row(5, 'Second fix')}\n")
        message = self.refused(self.work, "assemble")
        self.assertIn("gives as found the row an earlier assembly left", message)
        self.assertIn("as main has it", message)
        self.assertNotIn("another pull request", message)
        self.repo.fragments(self.work, todo=f"found: {row(5, 'Medium a')}\nto: {row(5, 'Second fix')}\n")
        self.ok(self.work, "assemble")
        todo = self.repo.read(self.work, "TODO.md")
        self.assertIn(row(5, "Second fix"), todo)
        self.assertNotIn("First fix", todo)

    def test_main_gains_and_direct_edits_survive_take_out_merge_and_rerun(self) -> None:  # F26
        self.repo.commit(self.work, "Direct edit before",
                         **{"TODO.md": TODO.replace("Intro prose line.", "Intro prose line, edited.")})
        self.assemble_basic()
        todo = self.repo.read(self.work, "TODO.md").replace("Notes prose.", "Notes prose, edited.")
        self.repo.commit(self.work, "Direct edit after", **{"TODO.md": todo})
        main_changelog = CHANGELOG.replace("- **Old entry**", "- **Main's entry** (#12).\n\n- **Old entry**")
        main_todo = TODO.replace(row(7, "Low one", "Low", "Medium"),
                                 row(7, "Low one", "Low", "Medium") + "\n" + row(10, "Main's row", "Low", "Hard"))
        self.repo.on_main("Another merges", **{"CHANGELOG.md": main_changelog, "TODO.md": main_todo})
        self.ok(self.work, "take-out")
        self.repo.merge_main(self.work)
        self.ok(self.work, "assemble")
        todo, changelog = self.repo.read(self.work, "TODO.md"), self.repo.read(self.work, "CHANGELOG.md")
        for kept in ("Intro prose line, edited.", "Notes prose, edited.", row(10, "Main's row", "Low", "Hard"),
                     row(8, "Ours", "Low")):
            self.assertIn(kept, todo)
        self.assertIn(ENTRY, changelog)
        self.assertIn("- **Main's entry** (#12).", changelog)

    def test_a_direct_edit_main_also_changed_stops_the_merge(self) -> None:  # F26, F5
        self.repo.commit(self.work, "Direct edit",
                         **{"TODO.md": TODO.replace("Intro prose line.", "Intro, ours.")})
        self.assemble_basic()
        self.repo.on_main("Another edits the same line",
                          **{"TODO.md": TODO.replace("Intro prose line.", "Intro, theirs.")})
        self.ok(self.work, "take-out")
        merge = self.repo.merge_main(self.work, check=False)
        self.assertNotEqual(merge.returncode, 0)
        conflicted = self.repo.git(self.work, "diff", "--name-only", "--diff-filter=U").stdout.split()
        self.assertEqual(conflicted, ["TODO.md"])

    def test_assembly_refuses_on_a_branch_behind_origin_main(self) -> None:
        self.repo.fragments(self.work, self.changelog_fragment())
        self.repo.on_main("Main moves", **{"other.txt": "two\n"})
        message = self.refused(self.work, "assemble")
        self.assertIn("behind origin/main", message)

    def test_take_out_refuses_an_assembled_entry_edited_by_hand(self) -> None:
        self.assemble_basic()
        changelog = self.repo.read(self.work, "CHANGELOG.md").replace("Our change", "Our edited change")
        self.repo.commit(self.work, "Hand edit", **{"CHANGELOG.md": changelog})
        message = self.refused(self.work, "take-out")
        self.assertIn("2026-12-10", message)
        self.assertIn("edited by hand", message)

    def test_take_out_refuses_an_assembled_row_edited_by_hand(self) -> None:
        self.assemble_basic()
        todo = self.repo.read(self.work, "TODO.md").replace("| Ours |", "| Ours, edited |")
        self.repo.commit(self.work, "Hand edit", **{"TODO.md": todo})
        self.assertIn("T8", self.refused(self.work, "take-out"))

    def test_a_new_dates_heading_is_taken_out_so_main_bringing_it_does_not_conflict(self) -> None:
        self.repo.fragments(self.work, self.changelog_fragment())
        self.ok(self.work, "assemble")
        self.assertIn("\n## 2026-12-10\n", self.repo.read(self.work, "CHANGELOG.md"))
        self.ok(self.work, "take-out")
        self.assertEqual(self.repo.read(self.work, "CHANGELOG.md"), self.repo.main_file(self.work, "CHANGELOG.md"))
        main_changelog = CHANGELOG.replace("## 2026-12-09", "## 2026-12-10\n\n- **Theirs** (#13).\n\n## 2026-12-09")
        self.repo.on_main("Another brings the date", **{"CHANGELOG.md": main_changelog})
        self.repo.merge_main(self.work)
        self.ok(self.work, "assemble")
        self.assertIn(f"## 2026-12-10\n\n{ENTRY}\n\n- **Theirs** (#13).\n\n## 2026-12-09",
                      self.repo.read(self.work, "CHANGELOG.md"))

    def test_take_out_merge_and_two_assemblies_give_the_first_assemblys_result(self) -> None:
        self.assemble_basic()
        first = (self.repo.read(self.work, "CHANGELOG.md"), self.repo.read(self.work, "TODO.md"))
        self.repo.on_main("Unrelated", **{"other.txt": "two\n"})
        self.ok(self.work, "take-out")
        self.repo.merge_main(self.work)
        self.ok(self.work, "assemble")
        second = (self.repo.read(self.work, "CHANGELOG.md"), self.repo.read(self.work, "TODO.md"))
        out = self.ok(self.work, "assemble")
        self.assertIn("already assembled", out)
        third = (self.repo.read(self.work, "CHANGELOG.md"), self.repo.read(self.work, "TODO.md"))
        self.assertEqual(first, second)
        self.assertEqual(second, third)

    def test_a_row_moved_by_the_sort_is_put_back_byte_for_byte(self) -> None:
        self.repo.fragments(self.work, todo=f"add: {row(8, 'Needs T6', 'Low', 'Easy', 'T6')}\n")
        self.ok(self.work, "assemble")
        self.assertEqual(self.table(self.work), ["T1", "T6", "T5", "T8", "T7"])
        self.ok(self.work, "take-out")
        self.assertEqual(self.repo.read(self.work, "TODO.md"), self.repo.main_file(self.work, "TODO.md"))

    def test_take_out_with_no_assembly_does_nothing(self) -> None:
        before = self.repo.head(self.work)
        self.assertIn("nothing to take out", self.ok(self.work, "take-out"))
        self.assertEqual(self.repo.head(self.work), before)

    def test_a_fragment_deleted_by_hand_is_not_applied_again(self) -> None:
        self.repo.fragments(self.work, todo=f"add: {row(8, 'Kept', 'Low')}\n"
                                            f"add: {row(9, 'Dropped', 'Low')}\n")
        self.repo.fragments(self.work, todo=f"add: {row(8, 'Kept', 'Low')}\n")
        self.repo.git(self.work, "rm", "-q", "changes/feature/todo.md")
        self.repo.git(self.work, "commit", "-q", "-m", "Delete the fragment by hand")
        self.repo.fragments(self.work, self.changelog_fragment())
        self.ok(self.work, "assemble")
        self.assertEqual(self.table(self.work), ["T1", "T5", "T6", "T7"])

    def test_a_later_fragment_of_another_kind_replaces_the_earlier_one(self) -> None:
        self.repo.fragments(self.work, todo=f"found: {row(5, 'Medium a')}\nto: {row(5, 'Medium a, changed')}\n")
        self.ok(self.work, "assemble")
        self.repo.fragments(self.work, todo=f"remove: {row(5, 'Medium a')}\n")
        self.ok(self.work, "assemble")
        self.assertEqual(self.table(self.work), ["T1", "T6", "T7"])

    def test_a_withdrawn_row_cancels_earlier_addition_change_and_removal(self) -> None:
        self.repo.fragments(self.work, self.changelog_fragment(),
                            f"add: {row(8, 'Ours', 'Low')}\n"
                            f"found: {row(5, 'Medium a')}\nto: {row(5, 'Medium a, changed')}\n"
                            f"remove: {row(6, 'Medium b')}\n")
        self.ok(self.work, "assemble")
        self.repo.fragments(self.work, todo="withdraw: T8\nwithdraw: T5\nwithdraw: T6\n")
        self.ok(self.work, "assemble")
        self.assertEqual(self.table(self.work), ["T1", "T5", "T6", "T7"])
        self.ok(self.work, "take-out")
        self.assertEqual(self.repo.read(self.work, "TODO.md"), self.repo.main_file(self.work, "TODO.md"))

    def test_a_withdrawn_row_with_nothing_to_cancel_is_refused_and_cleared_by_deleting_it(self) -> None:  # F31
        self.repo.fragments(self.work, self.changelog_fragment(), "withdraw: T42\n")
        message = self.refused(self.work, "assemble")
        self.assertIn("T42", message)
        self.assertIn("no earlier fragment", message)
        self.repo.git(self.work, "rm", "-q", "changes/feature/todo.md")
        self.repo.git(self.work, "commit", "-q", "-m", "Delete the stray withdrawal")
        self.ok(self.work, "assemble")

    # F30 and the drop ------------------------------------------------

    def drop(self, commit: str) -> str:
        out = self.ok(self.work, "drop", commit)
        self.assertEqual(self.repo.git(self.work, "status", "--porcelain").stdout, "")
        return out

    def files(self, cwd: Path) -> tuple[str, str]:
        return self.repo.read(cwd, "CHANGELOG.md"), self.repo.read(cwd, "TODO.md")

    def test_a_commit_given_the_assembly_subject_by_hand_is_refused_and_dropped(self) -> None:  # F30
        self.repo.fragments(self.work, self.changelog_fragment(), f"add: {row(8, 'Ours', 'Low')}\n")
        self.repo.commit(self.work, "Assembly of fragments", **{"other.txt": "two\n"})
        bad = self.repo.head(self.work)
        message = self.refused(self.work, "assemble")
        self.assertIn(bad[:12], message)
        self.assertIn(f"fragments.py drop {bad[:12]}", message)
        self.assertIn(bad[:12], self.drop(bad))
        self.assertEqual(self.repo.read(self.work, "other.txt"), "one\n")
        self.repo.commit(self.work, "Other work", **{"other.txt": "two\n"})  # made again
        self.ok(self.work, "assemble")
        self.assertIn(ENTRY, self.repo.read(self.work, "CHANGELOG.md"))
        self.assertEqual(self.repo.read(self.work, "other.txt"), "two\n")

    def test_a_commit_given_the_take_out_subject_by_hand_is_refused(self) -> None:  # F30
        self.repo.commit(self.work, "Take-out of assembled fragments", **{"other.txt": "two\n"})
        bad = self.repo.head(self.work)
        self.assertIn(f"fragments.py drop {bad[:12]}", self.refused(self.work, "take-out"))
        self.drop(bad)
        self.repo.fragments(self.work, self.changelog_fragment())
        self.ok(self.work, "assemble")

    def test_a_merge_given_either_subject_is_refused_and_dropped(self) -> None:  # F30
        for subject in ("Assembly of fragments", "Take-out of assembled fragments"):
            with self.subTest(subject=subject):
                self.repo.fragments(self.work, self.changelog_fragment(entry=f"- **{subject[:4]}** (#9)."))
                # main changes only CHANGELOG.md, a file an assembly may touch, so
                # only the rule on parents can tell this merge from an assembly
                main_changelog = self.repo.main_file(self.work, "CHANGELOG.md").replace(
                    "Intro", f"Intro {subject[:4]}", 1)
                self.repo.on_main(f"Main moves for {subject[:4]}", **{"CHANGELOG.md": main_changelog})
                self.repo.git(self.work, "fetch", "-q", "origin")
                self.repo.git(self.work, "merge", "-q", "--no-ff", "-m", subject, "origin/main")
                bad = self.repo.head(self.work)
                self.assertIn(f"fragments.py drop {bad[:12]}", self.refused(self.work, "assemble"))
                self.drop(bad)
                self.repo.merge_main(self.work)
                self.ok(self.work, "assemble")
                self.ok(self.work, "take-out")

    def test_an_amended_assembly_is_refused_and_the_drop_gives_what_it_gave(self) -> None:  # F30
        self.assemble_basic()
        before = self.files(self.work)
        self.repo.write(self.work, "other.txt", "two\n")
        self.repo.git(self.work, "commit", "-q", "-a", "--amend", "--no-edit")
        bad = self.repo.head(self.work)
        self.assertIn(f"fragments.py drop {bad[:12]}", self.refused(self.work, "take-out"))
        self.drop(bad)
        self.repo.commit(self.work, "Other work", **{"other.txt": "two\n"})
        self.ok(self.work, "assemble")
        self.assertEqual(self.files(self.work), before)

    def test_an_amended_take_out_with_a_merge_of_main_after_it_is_cleared_by_the_drop(self) -> None:  # F30
        self.assemble_basic()
        self.repo.git(self.work, "push", "-q", "origin", "feature")
        clean = self.repo.root / "clean"
        self.repo.git(self.repo.root, "clone", "-q", "-b", "feature", str(self.repo.origin), str(clean))
        self.ok(self.work, "take-out")
        self.repo.write(self.work, "other.txt", "ours\n")
        self.repo.git(self.work, "commit", "-q", "-a", "--amend", "--no-edit")
        bad = self.repo.head(self.work)
        main_changelog = CHANGELOG.replace("## 2026-12-09", "## 2026-12-10\n\n- **Theirs** (#13).\n\n## 2026-12-09")
        main_todo = TODO.replace(row(7, "Low one", "Low", "Medium"),
                                 row(7, "Low one", "Low", "Medium") + "\n" + row(10, "Main's row", "Low", "Hard"))
        self.repo.on_main("Another merges", **{"CHANGELOG.md": main_changelog, "TODO.md": main_todo,
                                               "other.txt": "one\n"})
        self.repo.merge_main(self.work)
        self.assertIn(f"fragments.py drop {bad[:12]}", self.refused(self.work, "assemble"))
        out = self.drop(bad)
        self.assertIn(bad[:12], out)
        self.assertNotIn("Merge", out)
        self.repo.commit(self.work, "Other work", **{"other.txt": "ours\n"})
        self.ok(self.work, "take-out")
        self.repo.merge_main(self.work)
        self.ok(self.work, "assemble")
        self.ok(clean, "take-out")
        self.repo.merge_main(clean)
        self.ok(clean, "assemble")
        self.assertEqual(self.files(self.work), self.files(clean))
        self.assertEqual(self.repo.read(self.work, "other.txt"), "ours\n")

    def test_a_take_out_reverted_by_hand_is_refused_and_cleared_by_the_drop(self) -> None:
        for name, fragments in (("entry", (self.changelog_fragment(), None)),
                                ("row", (None, f"add: {row(8, 'Ours', 'Low')}\n"))):
            with self.subTest(name=name):
                self.repo.git(self.work, "reset", "-q", "--hard", "origin/main")
                self.repo.fragments(self.work, *fragments)
                self.ok(self.work, "assemble")
                assembled = self.files(self.work)
                self.ok(self.work, "take-out")
                self.repo.git(self.work, "revert", "--no-edit", "HEAD")
                revert = self.repo.head(self.work)
                message = self.refused(self.work, "assemble")
                self.assertIn("already in", message)
                self.assertIn("fragments.py drop", message)
                self.drop(revert)
                self.ok(self.work, "assemble")
                self.assertEqual(self.files(self.work), assembled)

    def test_an_assembled_entry_edited_by_hand_is_cleared_by_the_drop(self) -> None:
        self.assemble_basic()
        assembled = self.files(self.work)
        changelog = self.repo.read(self.work, "CHANGELOG.md").replace("Our change", "Our edited change")
        self.repo.commit(self.work, "Hand edit", **{"CHANGELOG.md": changelog})
        edit = self.repo.head(self.work)
        self.assertIn("fragments.py drop", self.refused(self.work, "take-out"))
        self.drop(edit)
        self.assertEqual(self.files(self.work), assembled)
        self.ok(self.work, "take-out")
        self.assertEqual(self.repo.read(self.work, "TODO.md"), self.repo.main_file(self.work, "TODO.md"))

    def test_drop_refuses_a_commit_off_the_branch_and_uncommitted_changes(self) -> None:
        self.repo.fragments(self.work, self.changelog_fragment())
        head = self.repo.head(self.work)
        on_main = self.repo.git(self.work, "rev-parse", "origin/main").stdout.strip()
        self.assertIn("first-parent history", self.refused(self.work, "drop", on_main))
        self.repo.write(self.work, "other.txt", "dirty\n")
        result = self.repo.run(self.work, "drop", head)
        self.assertEqual(result.returncode, 1)
        self.assertIn("uncommitted changes", result.stderr)
        self.assertEqual(self.repo.head(self.work), head)

    def test_drop_prints_the_commits_to_make_again_and_both_come_back(self) -> None:
        self.repo.fragments(self.work, self.changelog_fragment())
        self.repo.commit(self.work, "Assembly of fragments", **{"other.txt": "two\n"})
        bad = self.repo.head(self.work)
        self.repo.commit(self.work, "Later hand work", **{"later.txt": "later\n"})
        later = self.repo.head(self.work)
        out = self.drop(bad)
        self.assertIn(f"{bad[:12]} Assembly of fragments", out)
        self.assertIn(f"{later[:12]} Later hand work", out)
        self.assertFalse((self.work / "later.txt").exists())
        self.repo.commit(self.work, "Other work", **{"other.txt": "two\n"})
        self.repo.commit(self.work, "Later hand work", **{"later.txt": "later\n"})
        self.ok(self.work, "assemble")
        self.assertEqual(self.repo.read(self.work, "other.txt"), "two\n")
        self.assertEqual(self.repo.read(self.work, "later.txt"), "later\n")

    # R7's refusal ----------------------------------------------------

    def test_an_added_row_whose_id_main_has_is_refused(self) -> None:
        self.repo.fragments(self.work, todo=f"add: {row(3, 'Reuses an ID main has', 'Low')}\n")
        message = self.refused(self.work, "assemble")
        self.assertIn("T3 is already used on main", message)
        self.assertIn("rewrite", message)
        self.repo.fragments(self.work, todo=f"add: {row(8, 'Takes a new ID', 'Low')}\n")
        self.ok(self.work, "assemble")

    def test_an_assembled_row_whose_id_main_gained_is_withdrawn_and_added_anew(self) -> None:
        self.assemble_basic()
        main_todo = TODO.replace(row(7, "Low one", "Low", "Medium"),
                                 row(7, "Low one", "Low", "Medium") + "\n" + row(8, "Main's T8", "Low", "Hard"))
        self.repo.on_main("Another takes T8", **{"TODO.md": main_todo})
        self.ok(self.work, "take-out")
        self.repo.merge_main(self.work)
        message = self.refused(self.work, "assemble")
        self.assertIn("T8 is already used on main", message)
        self.assertIn("withdraw", message)
        self.repo.fragments(self.work, todo=f"withdraw: T8\nadd: {row(11, 'Ours', 'Low')}\n")
        self.ok(self.work, "assemble")
        todo = self.repo.read(self.work, "TODO.md")
        self.assertIn(row(8, "Main's T8", "Low", "Hard"), todo)
        self.assertIn(row(11, "Ours", "Low"), todo)

    def test_an_added_row_already_in_the_table_names_the_drop(self) -> None:
        self.repo.commit(self.work, "Hand row", **{"TODO.md": TODO.replace(
            row(7, "Low one", "Low", "Medium"), row(7, "Low one", "Low", "Medium") + "\n" + row(8, "Ours", "Low"))})
        self.repo.fragments(self.work, todo=f"add: {row(8, 'Ours', 'Low')}\n")
        message = self.refused(self.work, "assemble")
        self.assertIn("T8 is already in TODO.md", message)
        self.assertIn("fragments.py drop", message)

    # verify (F18) ----------------------------------------------------

    def test_verify_fails_with_a_tracked_fragment_and_passes_without(self) -> None:
        self.repo.fragments(self.work, self.changelog_fragment())
        result = self.repo.run(self.work, "verify")
        self.assertEqual(result.returncode, 1, msg=result.stderr)
        self.assertIn("found: changes/feature/changelog.md", result.stdout)
        self.ok(self.work, "assemble")
        self.assertIn("no file under changes/", self.ok(self.work, "verify"))
        self.assertIn("no file under changes/", self.ok(self.work, "verify", "HEAD~2"))

    def test_verify_cant_look_at_an_unknown_commit(self) -> None:
        result = self.repo.run(self.work, "verify", "no-such-commit")
        self.assertEqual(result.returncode, 2)
        self.assertIn("can't look", result.stderr)

    # R14 (F6, F19, F25, F26) -----------------------------------------

    def approved_then_main_moves(self, **main_files: str) -> str:
        self.repo.commit(self.work, "Direct edit", **{"TODO.md": TODO.replace("Notes prose.", "Notes, ours.")})
        self.assemble_basic()
        approved = self.repo.head(self.work)
        self.repo.on_main("Another merges", **main_files)
        self.ok(self.work, "take-out")
        self.repo.merge_main(self.work)
        self.ok(self.work, "assemble")
        return approved

    def approval(self, approved: str) -> subprocess.CompletedProcess:
        return self.repo.run(self.work, "approval-check", approved, self.repo.head(self.work))

    def test_approval_stands_when_main_changed_nothing_of_ours(self) -> None:
        approved = self.approved_then_main_moves(**{"other.txt": "two\n"})
        result = self.approval(approved)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        self.assertIn("as approved (2 file(s) compared)", result.stdout)

    def test_approval_stands_when_main_changed_another_part_of_our_files(self) -> None:
        main_changelog = CHANGELOG.replace("- **Old entry**", "- **Main's entry** (#12).\n\n- **Old entry**")
        approved = self.approved_then_main_moves(**{"CHANGELOG.md": main_changelog})
        self.assertEqual(self.approval(approved).returncode, 0)

    def test_approval_stands_when_another_entry_brought_our_dates_heading(self) -> None:
        main_changelog = CHANGELOG.replace("## 2026-12-09", "## 2026-12-10\n\n- **Theirs** (#13).\n\n## 2026-12-09")
        approved = self.approved_then_main_moves(**{"CHANGELOG.md": main_changelog})
        result = self.approval(approved)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_approval_fails_when_a_line_of_ours_changed(self) -> None:
        approved = self.approved_then_main_moves(**{"other.txt": "two\n"})
        changelog = self.repo.read(self.work, "CHANGELOG.md").replace("Our change", "Our changed change")
        self.repo.commit(self.work, "Changes our entry", **{"CHANGELOG.md": changelog})
        result = self.approval(approved)
        self.assertEqual(result.returncode, 1)
        self.assertIn("differs: CHANGELOG.md", result.stdout)

    def test_approval_fails_when_an_assembled_row_changed(self) -> None:
        approved = self.approved_then_main_moves(**{"other.txt": "two\n"})
        todo = self.repo.read(self.work, "TODO.md").replace("| Ours |", "| Ours, lost fix |")
        self.repo.commit(self.work, "Changes our row", **{"TODO.md": todo})
        result = self.approval(approved)
        self.assertEqual(result.returncode, 1)
        self.assertIn("differs: TODO.md", result.stdout)

    def test_approval_fails_when_a_direct_edit_is_lost(self) -> None:
        approved = self.approved_then_main_moves(**{"other.txt": "two\n"})
        todo = self.repo.read(self.work, "TODO.md").replace("Notes, ours.", "Notes prose.")
        self.repo.commit(self.work, "Loses the direct edit", **{"TODO.md": todo})
        result = self.approval(approved)
        self.assertEqual(result.returncode, 1)
        self.assertIn("differs: TODO.md", result.stdout)

    # refusals and "can't look" ---------------------------------------

    def test_refuses_on_main(self) -> None:
        self.repo.git(self.work, "switch", "-q", "main")
        self.assertIn("this is main", self.refused(self.work, "assemble"))

    def test_refuses_with_uncommitted_changes(self) -> None:
        self.repo.write(self.work, "TODO.md", TODO + "\nmore\n")
        result = self.repo.run(self.work, "assemble")
        self.assertEqual(result.returncode, 1)
        self.assertIn("uncommitted changes", result.stderr)

    def test_refuses_a_file_that_is_not_a_fragment(self) -> None:
        self.repo.write(self.work, "changes/feature/notes.md", "x\n")
        self.repo.commit(self.work, "Stray file")
        self.assertIn("changelog.md or todo.md", self.refused(self.work, "assemble"))

    def test_refuses_a_todo_line_it_cannot_read(self) -> None:
        self.repo.fragments(self.work, todo=f"{row(8, 'No word before it', 'Low')}\n")
        self.assertIn("can't read this line", self.refused(self.work, "assemble"))

    def test_refuses_a_row_whose_importance_the_order_does_not_know(self) -> None:
        self.repo.fragments(self.work, todo=f"add: {row(8, 'Odd', 'Urgent')}\n")
        self.assertIn("T8", self.refused(self.work, "assemble"))

    def test_cant_look_outside_a_git_checkout(self) -> None:
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        result = self.repo.run(outside, "verify")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr.strip(), "can't look: not in a git checkout")

    # R4: from a linked worktree --------------------------------------

    def test_assembles_in_a_linked_worktree(self) -> None:
        worktree = Path(self.tmp.name) / "worktree"
        self.repo.git(self.work, "worktree", "add", "-q", "-b", "in-worktree", str(worktree), "origin/main")
        self.repo.fragments(worktree, self.changelog_fragment(), f"add: {row(8, 'Ours', 'Low')}\n",
                            folder="in-worktree")
        self.ok(worktree, "assemble")
        self.assertIn(ENTRY, self.repo.read(worktree, "CHANGELOG.md"))
        self.assertNotIn(ENTRY, self.repo.read(self.work, "CHANGELOG.md"))
        self.assertEqual(self.repo.git(worktree, "log", "-1", "--format=%s").stdout.strip(), "Assembly of fragments")


if __name__ == "__main__":
    unittest.main()
