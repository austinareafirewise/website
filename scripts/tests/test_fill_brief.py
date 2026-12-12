"""Tests for scripts/fill-brief.py (spec 0014, R8 and F10).

    python3 -m unittest scripts.tests.test_fill_brief

Each test builds a throwaway main checkout, with `docs/reviewing/` and
`docs/sessions/`, and the state root beside it, in a temporary folder that
stands in for the home folder, and runs the script there as a session
would, checking both its exit status and what it printed or wrote. One set
of tests copies the repository's real templates in, fills each, and checks
that its leading comment names exactly the placeholders and blocks its body
holds, and that R14's retired phrases are gone from them.
"""

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "fill-brief.py"
REPO = SCRIPT.parent.parent
TEMPLATE_DIRS = ("docs/reviewing", "docs/sessions")

SIMPLE = """<!--
A test template.

Values:
- `pr`: the number.
- `text`: some text.
-->
# Brief for #{{pr}}

Body: {{text}}. Again #{{pr}}.
"""


def load_module():
    spec = importlib.util.spec_from_file_location("fill_brief", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def real_templates() -> list[Path]:
    found = []
    for folder in TEMPLATE_DIRS:
        found += sorted(p for p in (REPO / folder).glob("*.md") if p.name != "README.md")
    return found


def comment_lists(text: str) -> tuple[list[str], list[str]]:
    """The names listed under "Values:" and "Blocks:" in a leading comment."""
    comment = text[:text.index("-->")]
    values: list[str] = []
    blocks: list[str] = []
    current = None
    for line in comment.splitlines():
        if line.startswith("Values:"):
            current = values
        elif line.startswith("Blocks:"):
            current = blocks
        elif current is not None:
            match = re.match(r"^- `([a-z0-9-]+)`:", line)
            if match:
                current.append(match.group(1))
    return values, blocks


class Fixture(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.home = self.root / "home"
        self.main = self.home / "src" / "repo"
        self.state = self.home / "src" / "repo-state"
        for folder in TEMPLATE_DIRS:
            (self.main / folder).mkdir(parents=True)
        (self.main / ".claude" / "state").mkdir(parents=True)
        self.state.mkdir()
        self.env = {**os.environ, "HOME": str(self.home)}
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            self.env.pop(name, None)
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.main)], check=True,
                       env=self.env, capture_output=True)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def template(self, name: str, text: str, folder: str = "docs/reviewing") -> Path:
        path = self.main / folder / name
        path.write_text(text)
        return path

    def run_script(self, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=cwd or self.main,
                              capture_output=True, text=True, env=self.env)

    def assert_refused(self, result: subprocess.CompletedProcess, words: str,
                       output: Path | None = None) -> None:
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("refused:", result.stderr)
        self.assertIn(words, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertNotIn(str(self.home), result.stderr)
        if output is not None:
            self.assertFalse(output.exists())


class Fill(Fixture):
    def test_fills_values_and_value_files(self) -> None:
        self.template("t.md", SIMPLE)
        value = self.state / "text.md"
        value.write_text("line one\nline two\n\n")
        out = self.state / "work" / "brief.md"
        out.parent.mkdir()
        result = self.run_script("docs/reviewing/t.md", str(out), "--value", "pr=55",
                                 "--value-file", f"text={value}")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "wrote ~/src/repo-state/work/brief.md\n")
        self.assertEqual(out.read_text(), "# Brief for #55\n\nBody: line one\nline two. Again #55.\n")

    def test_output_under_main_checkouts_state(self) -> None:
        self.template("t.md", SIMPLE)
        out = self.main / ".claude" / "state" / "brief.md"
        result = self.run_script("docs/reviewing/t.md", str(out), "--value", "pr=1",
                                 "--value", "text=x")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(out.read_text().startswith("# Brief for #1\n"))

    def test_value_holding_braces_left_as_is(self) -> None:
        self.template("t.md", SIMPLE)
        out = self.state / "b.md"
        result = self.run_script("docs/reviewing/t.md", str(out), "--value", "pr={{text}}",
                                 "--value", "text={{pr}} and {{> x y}}")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out.read_text(),
                         "# Brief for #{{text}}\n\nBody: {{pr}} and {{> x y}}. Again #{{text}}.\n")

    def test_empty_value_only_when_given(self) -> None:
        self.template("t.md", SIMPLE)
        out = self.state / "b.md"
        result = self.run_script("docs/reviewing/t.md", str(out), "--value", "pr=2",
                                 "--value", "text=")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Body: . Again #2.", out.read_text())

    def test_an_empty_value_file_is_refused(self) -> None:
        self.template("t.md", SIMPLE)
        for text in ("", "\n\n"):
            with self.subTest(text=repr(text)):
                empty = self.state / "empty.txt"
                empty.write_text(text)
                out = self.state / "b.md"
                result = self.run_script("docs/reviewing/t.md", str(out), "--value", "pr=2",
                                         "--value-file", f"text={empty}")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("text", result.stdout + result.stderr)
                self.assertIn("empty", result.stdout + result.stderr)
                self.assertFalse(out.exists())

    def test_blocks_kept_and_dropped(self) -> None:
        self.template("t.md", """<!--
Values:
- `a`: a.
- `b`: b, in the block.
Blocks:
- `extra`: the extra part.
- `inline`: an inline part.
-->
Start {{a}}{{#inline}}, and more{{/inline}}.
{{#extra}}
Extra: {{b}}
{{/extra}}
End.
""")
        kept = self.state / "kept.md"
        result = self.run_script("docs/reviewing/t.md", str(kept), "--value", "a=A",
                                 "--value", "b=B", "--keep", "extra", "--keep", "inline")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(kept.read_text(), "Start A, and more.\nExtra: B\nEnd.\n")
        dropped = self.state / "dropped.md"
        result = self.run_script("docs/reviewing/t.md", str(dropped), "--value", "a=A")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(dropped.read_text(), "Start A.\nEnd.\n")

    def test_include_taken_in_whole(self) -> None:
        self.template("other.md", "<!--\nc\n-->\n# Other\n\n## Part\n\nline 1\n\nline 2\n\n## Next\n\nnot this\n")
        self.template("t.md", "<!--\nValues:\n-->\n## Here\n\n{{> other.md Part}}\n\nAfter.\n")
        out = self.state / "b.md"
        result = self.run_script("docs/reviewing/t.md", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out.read_text(), "## Here\n\nline 1\n\nline 2\n\nAfter.\n")

    def test_runs_from_a_linked_worktree(self) -> None:
        self.template("t.md", SIMPLE)
        git = ["git", "-C", str(self.main)]
        subprocess.run(git + ["add", "-A"], check=True, env=self.env, capture_output=True)
        subprocess.run(git + ["-c", "user.name=T", "-c", "user.email=t@example.org", "commit",
                              "-q", "-m", "t"], check=True, env=self.env, capture_output=True)
        worktree = self.main / ".claude" / "worktrees" / "w"
        subprocess.run(git + ["worktree", "add", "-q", "-b", "w", str(worktree)], check=True,
                       env=self.env, capture_output=True)
        out = self.state / "w-brief.md"
        result = self.run_script("docs/reviewing/t.md", str(out), "--value", "pr=3",
                                 "--value", "text=x", cwd=worktree)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("#3", out.read_text())
        # The worktree's own .claude/state/ isn't a place for output.
        (worktree / ".claude" / "state").mkdir(parents=True)
        bad = worktree / ".claude" / "state" / "b.md"
        result = self.run_script("docs/reviewing/t.md", str(bad), "--value", "pr=3",
                                 "--value", "text=x", cwd=worktree)
        self.assert_refused(result, "must be under the state root", bad)


class Refusals(Fixture):
    def setUp(self) -> None:
        super().setUp()
        self.template("t.md", SIMPLE)
        self.out = self.state / "b.md"

    def fill(self, *args: str, template: str = "docs/reviewing/t.md") -> subprocess.CompletedProcess:
        return self.run_script(template, str(self.out), *args)

    def test_name_not_in_template(self) -> None:
        result = self.fill("--value", "pr=1", "--value", "text=x", "--value", "other=y")
        self.assert_refused(result, "other: the template holds no such name", self.out)

    def test_name_with_no_value(self) -> None:
        result = self.fill("--value", "pr=1")
        self.assert_refused(result, "no value given for text", self.out)

    def test_name_given_twice(self) -> None:
        value = self.state / "v.txt"
        value.write_text("x\n")
        result = self.fill("--value", "pr=1", "--value", "text=x", "--value-file", f"text={value}")
        self.assert_refused(result, "text: given twice", self.out)

    def test_value_file_missing(self) -> None:
        result = self.fill("--value", "pr=1", "--value-file", f"text={self.state / 'none.txt'}")
        self.assert_refused(result, "can't read it (FileNotFoundError)", self.out)

    def test_value_file_unreadable(self) -> None:
        value = self.state / "v.txt"
        value.write_text("x")
        value.chmod(0)
        try:
            if os.access(value, os.R_OK):
                self.skipTest("running as a user who can read any file")
            result = self.fill("--value", "pr=1", "--value-file", f"text={value}")
        finally:
            value.chmod(0o644)
        self.assert_refused(result, "can't read it (PermissionError)", self.out)

    def test_value_not_in_form(self) -> None:
        result = self.fill("--value", "pr")
        self.assert_refused(result, "not in the form <name>=", self.out)

    def test_output_exists(self) -> None:
        self.out.write_text("old\n")
        result = self.fill("--value", "pr=1", "--value", "text=x")
        self.assert_refused(result, "exists already (each round gets a fresh brief)")
        self.assertEqual(self.out.read_text(), "old\n")

    def test_output_elsewhere(self) -> None:
        for place in (self.home / "b.md", self.main / "docs" / "b.md", self.state):
            with self.subTest(place=place):
                result = self.run_script("docs/reviewing/t.md", str(place), "--value", "pr=1",
                                         "--value", "text=x")
                self.assert_refused(result, "must be under the state root")
                self.assertIn("~/src/repo-state", result.stderr)
        self.assertFalse((self.home / "b.md").exists())

    def test_keep_naming_no_block(self) -> None:
        result = self.fill("--value", "pr=1", "--value", "text=x", "--keep", "nothing")
        self.assert_refused(result, "--keep nothing: the template has no block", self.out)

    def test_name_only_in_dropped_block(self) -> None:
        self.template("b.md", "<!--\nValues:\n- `x`: x.\nBlocks:\n- `blk`: b.\n-->\nA{{#blk}} {{x}}{{/blk}}.\n")
        result = self.fill("--value", "x=1", template="docs/reviewing/b.md")
        self.assert_refused(result, "x: only in a block dropped", self.out)

    def test_name_in_kept_block_needs_value(self) -> None:
        self.template("b.md", "<!--\nValues:\n- `x`: x.\nBlocks:\n- `blk`: b.\n-->\nA{{#blk}} {{x}}{{/blk}}.\n")
        result = self.fill("--keep", "blk", template="docs/reviewing/b.md")
        self.assert_refused(result, "no value given for x", self.out)

    def test_include_file_missing(self) -> None:
        self.template("i.md", "<!--\nc\n-->\n{{> gone.md Part}}\n")
        result = self.fill(template="docs/reviewing/i.md")
        self.assert_refused(result, "no file gone.md beside the template", self.out)

    def test_include_heading_missing(self) -> None:
        self.template("other.md", "<!--\nc\n-->\n## Part\n\nx\n")
        self.template("i.md", "<!--\nc\n-->\n{{> other.md Gone}}\n")
        result = self.fill(template="docs/reviewing/i.md")
        self.assert_refused(result, "other.md has no section `## Gone`", self.out)

    def test_include_outside_folder(self) -> None:
        self.template("i.md", "<!--\nc\n-->\n{{> ../sessions/x.md Part}}\n")
        result = self.fill(template="docs/reviewing/i.md")
        self.assert_refused(result, "names a file outside the template's folder", self.out)

    def test_template_elsewhere(self) -> None:
        (self.main / "docs" / "t.md").write_text(SIMPLE)
        result = self.fill("--value", "pr=1", "--value", "text=x", template="docs/t.md")
        self.assert_refused(result, "not a template in docs/reviewing/ or docs/sessions/", self.out)

    def test_template_in_another_checkout(self) -> None:
        other = self.root / "other"
        (other / "docs" / "reviewing").mkdir(parents=True)
        (other / "docs" / "reviewing" / "t.md").write_text(SIMPLE)
        result = self.fill("--value", "pr=1", "--value", "text=x",
                           template=str(other / "docs" / "reviewing" / "t.md"))
        self.assert_refused(result, "not a template in docs/reviewing/ or docs/sessions/", self.out)

    def test_template_without_leading_comment(self) -> None:
        self.template("n.md", "# Brief for #{{pr}}\n<!--\nlate\n-->\n")
        result = self.fill("--value", "pr=1", template="docs/reviewing/n.md")
        self.assert_refused(result, "no leading comment", self.out)

    def test_comment_never_closed(self) -> None:
        self.template("n.md", "<!--\nopen\n# Brief for #{{pr}}\n")
        result = self.fill("--value", "pr=1", template="docs/reviewing/n.md")
        self.assert_refused(result, "never closed", self.out)

    def test_stray_braces_in_template(self) -> None:  # F10
        for body in ("Show {{ this }}.\n", "Show {{Upper}}.\n", "Close }} alone.\n"):
            with self.subTest(body=body):
                self.template("s.md", "<!--\nc\n-->\n" + body)
                result = self.fill(template="docs/reviewing/s.md")
                self.assert_refused(result, "isn't a placeholder or a block marker", self.out)

    def test_unpaired_block_marker(self) -> None:
        self.template("u.md", "<!--\nc\n-->\n{{#blk}}\nnever closed\n")
        result = self.fill(template="docs/reviewing/u.md")
        self.assert_refused(result, "block marker without its other half", self.out)

    def test_not_in_a_checkout(self) -> None:
        outside = self.root / "outside"
        outside.mkdir()
        result = self.run_script(str(self.main / "docs/reviewing/t.md"), str(self.out),
                                 "--value", "pr=1", "--value", "text=x", cwd=outside)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("can't look: not in a git checkout", result.stderr)
        self.assertFalse(self.out.exists())


class RealTemplates(Fixture):
    """The repository's own templates (R8's check, F10, and R14 for the templates)."""

    def setUp(self) -> None:
        super().setUp()
        self.templates = real_templates()
        self.assertGreaterEqual(len(self.templates), 7)
        for path in self.templates:
            shutil.copy(path, self.main / path.parent.relative_to(REPO) / path.name)
        self.module = load_module()

    def body(self, path: Path) -> str:
        text = self.module.split_comment(path.read_text(), path.name)
        return self.module.expand_includes(text, path.parent)

    def test_comment_names_exactly_the_body(self) -> None:
        for path in self.templates:
            with self.subTest(template=path.name):
                values, blocks = comment_lists(path.read_text())
                body = self.body(path)
                self.assertEqual(len(values), len(set(values)), "a value listed twice")
                self.assertEqual(len(blocks), len(set(blocks)), "a block listed twice")
                self.assertEqual(set(values), set(re.findall(r"\{\{([a-z0-9-]+)\}\}", body)))
                self.assertEqual(set(blocks), set(re.findall(r"\{\{#([a-z0-9-]+)\}\}", body)))

    def fill_all(self, path: Path, keep_blocks: bool) -> tuple[subprocess.CompletedProcess, Path]:
        values, blocks = comment_lists(path.read_text())
        body = self.body(path)
        if keep_blocks:
            names = values
        else:
            names = set(re.findall(r"\{\{([a-z0-9-]+)\}\}", self.module.apply_blocks(body, set())[0]))
        args = []
        for name in sorted(names):
            args += ["--value", f"{name}=VALUE-{name}"]
        for block in blocks if keep_blocks else []:
            args += ["--keep", block]
        out = self.state / f"{path.stem}-{keep_blocks}.md"
        relative = path.parent.relative_to(REPO) / path.name
        return self.run_script(str(relative), str(out), *args), out

    def test_every_template_fills_with_nothing_left(self) -> None:
        for path in self.templates:
            for keep in (True, False):
                with self.subTest(template=path.name, keep=keep):
                    result, out = self.fill_all(path, keep)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertTrue(result.stdout.startswith("wrote ~/src/repo-state/"))
                    text = out.read_text()
                    self.assertNotIn("{{", text)
                    self.assertNotIn("}}", text)
                    self.assertNotIn("<!--", text)
                    self.assertTrue(text.startswith("# Brief"), text[:80])

    def test_spec_review_with_and_without_adr_section(self) -> None:
        path = REPO / "docs/reviewing/spec-review.md"
        section = self.module.section(REPO / "docs/reviewing", "adr-review.md",
                                      "What to check in an ADR")
        self.assertIn("MADR 4.0.0", section)
        with_adrs, out_with = self.fill_all(path, True)
        without, out_without = self.fill_all(path, False)
        self.assertEqual(with_adrs.returncode, 0, with_adrs.stderr)
        self.assertEqual(without.returncode, 0, without.stderr)
        self.assertIn("## The ADRs\n\n" + section + "\n", out_with.read_text())
        self.assertNotIn("## The ADRs", out_without.read_text())
        self.assertNotIn("MADR", out_without.read_text())

    def test_reviewing_briefs_ask_for_the_end_marker(self) -> None:  # R13
        for path in self.templates:
            if path.parent.name != "reviewing":
                continue
            with self.subTest(template=path.name):
                self.assertRegex(self.body(path), r"\n    WORK COMPLETE: agent-\S+\.md exit 0\n")

    def test_each_run_of_a_reviewing_brief_gets_its_own_state_file(self) -> None:
        # CLAUDE.md's lesson "Give each run its own state file": a second
        # run of the same kind in one pull request must not be given the
        # first run's file, which already ends with the marker (R13).
        for path in self.templates:
            if path.parent.name != "reviewing":
                continue
            with self.subTest(template=path.name):
                marker = re.search(r"\n    WORK COMPLETE: (agent-\S+\.md) exit 0\n", self.body(path))
                self.assertIsNotNone(marker)
                self.assertRegex(marker.group(1), r"\{\{(round|run-suffix)\}\}")

    def test_retired_phrases_gone(self) -> None:  # R14, lines joined
        for path in self.templates:
            joined = " ".join(path.read_text().split())
            for phrase in ("merge-check.sh", "backup-to-icloud", "fill in every", "<placeholder>"):
                with self.subTest(template=path.name, phrase=phrase):
                    self.assertNotIn(phrase, joined)

    def test_session_template_names_steps_and_rename(self) -> None:  # R15, R16
        text = " ".join((REPO / "docs/sessions/pull-request-session.md").read_text().split())
        self.assertIn("scripts/progress.py --dir {{branch-description}} step <text>", text)
        self.assertIn("prs rename --branch <old> --to <new>", text)
        self.assertNotIn("`prs remove`, then `prs add`)", text)


if __name__ == "__main__":
    unittest.main()
