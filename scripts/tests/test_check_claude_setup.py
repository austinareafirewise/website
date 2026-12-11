"""Tests for scripts/check-claude-setup.py.

    python3 -m unittest discover -s scripts/tests

Each test builds a made-up home folder (the desktop app's plugin places,
Claude Code's folders, transcripts) and a throwaway git checkout with pinned
copies and a setup document that matches, then changes one thing and checks
the exit status and the message (spec 0002, R5).
"""

import importlib.util
import json
import shutil
import os
import plistlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "check-claude-setup.py"
SPEC = importlib.util.spec_from_file_location("check_claude_setup", SCRIPT)
check = importlib.util.module_from_spec(SPEC)
sys.modules["check_claude_setup"] = check
SPEC.loader.exec_module(check)

ACCOUNT = ("11111111-2222-3333-4444-555555555555", "66666666-7777-8888-9999-000000000000")
SKILLS_ACCOUNT = ("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", "ffffffff-0000-1111-2222-333333333333")
PLUGIN_ID = "plugin_01TestPluginIdentifier"
HOOKED_ID = "plugin_01HookedPluginIdent"
MARKETPLACE_ID = "mkt_01TestMarketplaceId"
# The folder a Claude Code run apart from the desktop app syncs the account
# into: `<account>_<organization>` under each `synced/` folder.
SYNCED = "12121212-3434-5656-7878-909090909090_abababab-cdcd-efef-0101-232323232323"
OTHER_SYNCED = "34343434-5656-7878-9090-121212121212_cdcdcdcd-efef-0101-2323-454545454545"
SYNCED_PLUGIN_ID = "56565656-7878-9090-1212-343434343434"


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def blob(text: str) -> str:
    """The blob SHA git gives this text, as a pin record holds it."""
    result = subprocess.run(["git", "hash-object", "--stdin"], input=text,
                            capture_output=True, text=True, check=True)
    return result.stdout.strip()


def git(*args: str, cwd: Path) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def typed_entry(name: str, shape: str = "skill", **extra: object) -> dict:
    """A user's entry recording a typed `/name`, in either shape Claude Code writes.

    "own" is the shape of the maintainer's sample of 2026-12-08 (`/model`,
    Claude Code 2.1.335); "skill" that of the samples of 2026-12-09 (a
    plugin's skill and a plugin's command, 2.1.337); "list" and
    "own-list" those shapes with the content as a list of text blocks.
    """
    if shape in ("own", "own-list"):
        content: object = (f"<command-name>/{name}</command-name>\n            "
                           f"<command-message>{name}</command-message>\n            "
                           "<command-args>x</command-args>")
    else:
        content = f"<command-message>{name}</command-message>\n<command-name>/{name}</command-name>"
        if shape == "list":
            content = [{"type": "text", "text": content}]
    if shape == "own-list":
        content = [{"type": "text", "text": content}]
    return {"type": "user", "message": {"role": "user", "content": content}, **extra}


class Fixture:
    """A made-up home and checkout that match each other."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.home = root / "home"
        self.checkout = self.home / "src" / "repo"
        self.app = root / "Applications" / "Claude.app"
        self.build_home()
        self.build_checkout()
        self.context = check.Context(
            checkout=self.checkout, home=self.home, app_bundle=self.app, platform="darwin",
            managed=root / "managed",
        )
        # Claude Code's own commands and the bundled skills the record lists.
        self.own_commands = ["/model"]
        self.bundled = ["claude-api"]
        # The local-scripts table's rows: (script as shown, reason) (spec 0014, R12).
        self.local_scripts: list[tuple[str, str]] = []
        self.write_document()
        git("add", "-A", cwd=self.checkout)
        git("commit", "-q", "-m", "document", cwd=self.checkout)

    # -- the home folder

    @property
    def sessions(self) -> Path:
        return self.home / "Library" / "Application Support" / "Claude" / "local-agent-mode-sessions"

    @property
    def skills_plugin(self) -> Path:
        return self.sessions / "skills-plugin" / SKILLS_ACCOUNT[0] / SKILLS_ACCOUNT[1]

    @property
    def rpm(self) -> Path:
        return self.sessions / ACCOUNT[0] / ACCOUNT[1] / "rpm"

    def plugin(self, folder: Path, manifest: dict) -> None:
        write(folder / ".claude-plugin" / "plugin.json", json.dumps(manifest))

    def build_home(self) -> None:
        self.plugin(self.skills_plugin, {"name": "anthropic-skills", "version": "1.0.0"})
        write(self.skills_plugin / "skills" / "pdf" / "SKILL.md", "pdf skill\n")
        write(self.skills_plugin / "manifest.json", json.dumps(
            {"skills": [{"name": "pdf", "updatedAt": "2026-12-01T00:00:00Z"}]}))
        self.plugin(self.rpm / PLUGIN_ID, {"name": "plain", "version": "1.0.0",
                                           "author": {"name": "Ann Author"}})
        self.plugin(self.rpm / HOOKED_ID, {"name": "hooked", "version": "2.0.0",
                                           "repository": "https://example.org/hooked"})
        write(self.rpm / HOOKED_ID / "hooks" / "hooks.json", json.dumps(
            {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "run start"}]}]}}))
        write(self.rpm / HOOKED_ID / "skills" / "guide" / "SKILL.md", "guide\n")
        write(self.rpm / "manifest.json", json.dumps({"plugins": [
            {"id": PLUGIN_ID, "name": "plain", "marketplaceKind": "anthropic_catalog",
             "marketplaceId": MARKETPLACE_ID, "updatedAt": "2026-11-01T00:00:00Z"},
            {"id": HOOKED_ID, "name": "hooked", "marketplaceKind": "other_catalog",
             "marketplaceId": MARKETPLACE_ID},
        ]}))
        # A plugin in a session's working folder doesn't count as installed.
        self.plugin(self.sessions / ACCOUNT[0] / ACCOUNT[1] / "local_session" / "plugin",
                    {"name": "in-a-session"})
        (self.home / ".claude" / "plugins").mkdir(parents=True)
        write(self.home / ".claude.json", json.dumps(
            {"pluginUsage": {"cc-plugin-diff@builtin": {}, "plain@inline": {}}, "other": "x"}))
        code = self.home / "Library" / "Application Support" / "Claude" / "claude-code" / "2.1.335"
        code.mkdir(parents=True)
        plist = self.app / "Contents" / "Info.plist"
        plist.parent.mkdir(parents=True)
        plist.write_bytes(plistlib.dumps({"CFBundleShortVersionString": "18.1.0"}))

    def transcript(self, folder: Path, name: str, tool_uses: list[dict]) -> Path:
        lines = [json.dumps({"type": "user", "message": {"content": "hello"}})]
        lines += [json.dumps({"type": "assistant", "message": {"content": [
            dict(type="tool_use", **use)]}}) for use in tool_uses]
        return write(folder / name, "\n".join(lines) + "\n")

    def entries(self, folder: Path, name: str, entries: list[dict]) -> Path:
        """A transcript of the given entries, one JSON object a line."""
        return write(folder / name, "".join(json.dumps(e) + "\n" for e in entries))

    def projects(self, checkout: Path) -> Path:
        return self.home / ".claude" / "projects" / check.transcript_folder(checkout)

    # -- the checkout

    def build_checkout(self) -> None:
        self.checkout.mkdir(parents=True)
        git("init", "-q", "-b", "main", cwd=self.checkout)
        git("config", "user.email", "test@example.org", cwd=self.checkout)
        git("config", "user.name", "Test", cwd=self.checkout)
        write(self.checkout / ".gitignore", ".claude/*\n!.claude/skills/\n")
        skill = "copied skill\n"
        write(self.checkout / ".claude" / "skills" / "core" / "SKILL.md", skill)
        write(self.checkout / ".claude" / "skills" / "SENIORGATE.md",
              f"| Copied from | Copied to | Git blob SHA |\n| --- | --- | --- |\n"
              f"| `skills/core/SKILL.md` | `core/SKILL.md` | `{blob(skill)}` |\n")
        pdf = "pdf copy\n"
        write(self.checkout / "vendor" / "claude" / "anthropic-skills" / "pdf" / "SKILL.md", pdf)
        write(self.checkout / "vendor" / "claude" / "ANTHROPIC-SKILLS.md",
              f"| Copied from | Copied to | Git blob SHA |\n| --- | --- | --- |\n"
              f"| `skills/pdf/SKILL.md` | `anthropic-skills/pdf/SKILL.md` | `{blob(pdf)}` |\n")
        git("add", "-A", cwd=self.checkout)
        git("commit", "-q", "-m", "start", cwd=self.checkout)
        # The memory folder is in the state root beside the main checkout
        # (spec 0013, R4).
        memory = self.home / "src" / "repo-state" / "memory"
        memory.mkdir(parents=True)
        write(self.checkout / ".claude" / "settings.local.json",
              json.dumps({"autoMemoryDirectory": str(memory)}))
        self.transcript(self.projects(self.checkout), "session.jsonl", [
            {"name": "Read", "input": {}},
            {"name": "Skill", "input": {"skill": "anthropic-skills:pdf"}},
            {"name": "Agent", "input": {"subagent_type": "general-purpose"}},
            {"name": "mcp__terminal__run_in_terminal", "input": {}},
        ])
        # The model, Claude Code version and effort level a session used
        # (spec 0002, R8).
        self.entries(self.projects(self.checkout), "models.jsonl", [
            {"type": "assistant", "version": "2.1.335", "effort": "medium",
             "timestamp": "2026-12-01T00:00:00.000Z",
             "message": {"model": "claude-test-1", "content": [
                 {"type": "tool_use", "name": "Read", "input": {}}]}},
        ])
        # A typed command of Claude Code's own, in the shape the maintainer's
        # sample of 2026-12-08 has (spec 0002, R5).
        self.entries(self.projects(self.checkout), "typed.jsonl", [typed_entry("model", "own")])

    def place(self, label: str) -> Path:
        """The folder a command place reads."""
        return {
            "user": self.home / ".claude" / "commands",
            "project": self.checkout / ".claude" / "commands",
            "managed": self.root / "managed" / ".claude" / "commands",
        }[label]

    def write_document(self) -> None:
        """A setup document whose tables match the made-up home exactly."""
        found = check.gather(self.context, set(self.bundled))
        rows = check.listing(found)

        def section(title: str, header: str, start: str, end: str | None) -> str:
            i = rows.index(start) + 1
            j = rows.index(end) if end else len(rows)
            body = "\n".join(rows[i:j])
            separator = "|" + " --- |" * header.count(" | ")
            separator = "| --- " * (header.count("|") - 1) + "|"
            return f"## {title}\n\n<!-- check: {title} -->\n{header}\n{separator}\n{body}\n"

        names = ["installed-plugins:", next(r for r in rows if r.startswith("used-skills")),
                 "user-skills:", "versions:", "builtin-plugins:", "command-places:", "commands:",
                 "used:", next(r for r in rows if r.startswith("typed names"))]
        headers = [
            "| Plugin | Where | Version | Source | Author | Used here | Hooks | MCP servers | Folder hash |",
            "| Skill | Loads from | Updated | Folder hash |",
            "| Skill | Folder hash |",
            "| Program | Version |",
            "| Id |",
            "| Place | State |",
            "| Command | Place | Path | SHA-256 |",
            "| Kind | Name |",
        ]
        titles = ["installed-plugins", "used-skills", "user-skills", "versions", "builtin-plugins",
                  "command-places", "commands", "used"]
        parts = ["# Setup\n"]
        for k, title in enumerate(titles):
            parts.append(section(title, headers[k], names[k], names[k + 1]))
        for title, header, listed in (("own-commands", "| Command |", self.own_commands),
                                      ("bundled-skills", "| Skill |", self.bundled)):
            body = "\n".join(f"| {name} |" for name in listed)
            parts.append(f"## {title}\n\n<!-- check: {title} -->\n{header}\n| --- |\n{body}\n")
        body = "\n".join(f"| `{name}` | {reason} |" for name, reason in self.local_scripts)
        parts.append("## local-scripts\n\n<!-- check: local-scripts -->\n"
                     f"| Script | Until |\n| --- | --- |\n{body}\n")
        write(self.checkout / "docs" / "claude-code-setup.md", "\n".join(parts))


class CheckClaudeSetupTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.f = Fixture(Path(self.temporary.name).resolve())
        self.locked: list[Path] = []

    def tearDown(self) -> None:
        for folder in self.locked:
            folder.chmod(0o755)
        self.temporary.cleanup()

    def run_check(self) -> tuple[int, str]:
        status, lines = check.run(self.f.context)
        return status, "\n".join(lines)

    def assertDifference(self, message: str) -> None:
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn(message, output)

    def assertCantLook(self, message: str) -> None:
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn(message, output)

    # -- everything matching

    def test_everything_matching(self) -> None:
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)
        self.assertIn("read transcripts in ~/.claude/projects/, for ~/src/repo", output)

    def test_output_holds_no_path_or_identifier(self) -> None:
        self.f.transcript(self.f.projects(self.f.checkout), "more.jsonl", [{"name": "NewTool", "input": {}}])
        for list_only in (False, True):
            _, lines = check.run(self.f.context, list_only=list_only)
            output = "\n".join(lines)
            self.assertNotIn(str(self.f.root), output)
            self.assertNotIn(check.transcript_folder(self.f.home), output)
            for identifier in (*ACCOUNT, *SKILLS_ACCOUNT, PLUGIN_ID, HOOKED_ID, MARKETPLACE_ID):
                self.assertNotIn(identifier, output)

    # -- copies

    def test_copy_changed(self) -> None:
        write(self.f.checkout / "vendor" / "claude" / "anthropic-skills" / "pdf" / "SKILL.md", "edited\n")
        self.assertDifference("copy changed: vendor/claude/anthropic-skills/pdf/SKILL.md")

    def test_copy_name_with_a_line_break_cant_be_hashed(self) -> None:
        with self.assertRaisesRegex(check.CantLook, "holds a line break"):
            check.blob_shas([self.f.checkout / "a\nb.md"], self.f.context)

    def test_copy_missing(self) -> None:
        (self.f.checkout / ".claude" / "skills" / "core" / "SKILL.md").unlink()
        self.assertDifference("copy missing: .claude/skills/core/SKILL.md")

    def test_copy_not_recorded(self) -> None:
        write(self.f.checkout / "vendor" / "claude" / "anthropic-skills" / "pdf" / "extra.md", "x\n")
        self.assertDifference("copy not recorded: vendor/claude/anthropic-skills/pdf/extra.md")

    def test_record_files_are_not_copies(self) -> None:
        status, output = self.run_check()
        self.assertNotIn("SENIORGATE.md", output)
        self.assertNotIn("ANTHROPIC-SKILLS.md", output)

    def test_record_file_missing(self) -> None:
        (self.f.checkout / "vendor" / "claude" / "ANTHROPIC-SKILLS.md").unlink()
        self.assertCantLook("a record file is missing (vendor/claude/ANTHROPIC-SKILLS.md)")

    def test_vendor_folder_deleted(self) -> None:
        import shutil
        shutil.rmtree(self.f.checkout / "vendor")
        self.assertCantLook("a record file is missing (vendor/claude/ANTHROPIC-SKILLS.md)")

    def test_vendor_folder_deleted_and_staged(self) -> None:
        git("rm", "-r", "-q", "vendor", cwd=self.f.checkout)
        self.assertCantLook("no record files in vendor/claude")

    def test_skills_folder_deleted(self) -> None:
        import shutil
        shutil.rmtree(self.f.checkout / ".claude" / "skills")
        self.assertCantLook("a record file is missing (.claude/skills/SENIORGATE.md)")

    def test_one_source_folder_deleted(self) -> None:
        import shutil
        shutil.rmtree(self.f.checkout / "vendor" / "claude" / "anthropic-skills")
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("copy missing: vendor/claude/anthropic-skills/pdf/SKILL.md", output)
        self.assertNotIn("ANTHROPIC-SKILLS.md", output)

    def test_pin_record_lists_a_file_twice(self) -> None:
        record = self.f.checkout / "vendor" / "claude" / "ANTHROPIC-SKILLS.md"
        row = record.read_text().splitlines()[-1]
        record.write_text(record.read_text() + row.replace("`skills/pdf", "`old/pdf") + "\n")
        self.assertCantLook("lists a file twice")

    def test_record_table_unreadable(self) -> None:
        write(self.f.checkout / ".claude" / "skills" / "SENIORGATE.md", "no table here\n")
        self.assertCantLook("the table in .claude/skills/SENIORGATE.md can't be read")

    # -- installed plugins

    def test_plugin_added(self) -> None:
        self.f.plugin(self.f.rpm / "plugin_01Another", {"name": "another", "version": "1.0"})
        self.assertDifference("plugin installed but not recorded: another (desktop app)")

    def test_plugin_removed(self) -> None:
        for path in sorted((self.f.rpm / PLUGIN_ID).rglob("*"), reverse=True):
            path.unlink() if path.is_file() else path.rmdir()
        (self.f.rpm / PLUGIN_ID).rmdir()
        self.assertDifference("plugin recorded but not installed: plain (desktop app)")

    def test_plugin_version_changed(self) -> None:
        self.f.plugin(self.f.rpm / PLUGIN_ID, {"name": "plain", "version": "1.1.0",
                                               "author": {"name": "Ann Author"}})
        self.assertDifference("plugin changed: plain (desktop app): version")

    def test_hook_added(self) -> None:
        write(self.f.rpm / PLUGIN_ID / "hooks" / "hooks.json", json.dumps(
            {"hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": "block"}]}]}}))
        self.assertDifference("plugin changed: plain (desktop app): hooks, folder hash")

    def test_hook_changed(self) -> None:
        write(self.f.rpm / HOOKED_ID / "hooks" / "hooks.json", json.dumps(
            {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "run other"}]}]}}))
        self.assertDifference("plugin changed: hooked (desktop app): hooks, folder hash")

    def test_hook_command_with_a_pipe_can_be_recorded(self) -> None:
        write(self.f.rpm / HOOKED_ID / "hooks" / "hooks.json", json.dumps(
            {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "run start | tee log"}]}]}}))
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_plugin_mcp_server_added(self) -> None:
        write(self.f.rpm / PLUGIN_ID / ".mcp.json", json.dumps(
            {"mcpServers": {"db": {"command": "node", "args": ["server.js"]}}}))
        self.assertDifference("plugin changed: plain (desktop app): MCP servers, folder hash")

    def test_plugin_mcp_server_in_the_manifest(self) -> None:
        self.f.plugin(self.f.rpm / PLUGIN_ID, {"name": "plain", "version": "1.0.0",
                                               "author": {"name": "Ann Author"},
                                               "mcpServers": {"db": {"command": "node"}}})
        _, lines = check.run(self.f.context, list_only=True)
        self.assertIn("| db: node |", "\n".join(lines))

    def test_used_here_column(self) -> None:
        _, lines = check.run(self.f.context, list_only=True)
        text = "\n".join(lines)
        self.assertRegex(text, r"\| anthropic-skills \| desktop app \| 1\.0\.0 \| [^|]+ \| [^|]+ \| yes \|")
        self.assertRegex(text, r"\| plain \| desktop app \| 1\.0\.0 \| [^|]+ \| [^|]+ \| no \|")

    def test_plugin_newly_used(self) -> None:
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"skill": "hooked:guide"}}])
        self.assertDifference("plugin changed: hooked (desktop app): used here")

    def test_file_outside_hooks_changed_in_a_hooked_plugin(self) -> None:
        write(self.f.rpm / HOOKED_ID / "skills" / "guide" / "SKILL.md", "changed guide\n")
        self.assertDifference("plugin changed: hooked (desktop app): folder hash")

    def test_ds_store_is_left_out_of_a_folder_hash(self) -> None:
        write(self.f.rpm / HOOKED_ID / ".DS_Store", "finder\n")
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_used_skill_changed_without_version_moving(self) -> None:
        write(self.f.skills_plugin / "skills" / "pdf" / "SKILL.md", "pdf skill, updated\n")
        self.assertDifference("used skill changed: anthropic-skills:pdf")

    def test_used_plugin_skill_without_a_folder_hash(self) -> None:
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"skill": "hooked:guide"}}])
        document = self.f.checkout / "docs" / "claude-code-setup.md"
        document.write_text(document.read_text() + "| skill | hooked:guide |\n")
        self.assertDifference("used skill has no folder hash recorded: hooked:guide")

    def test_used_skills_row_too_short(self) -> None:
        document = self.f.checkout / "docs" / "claude-code-setup.md"
        text = document.read_text()
        row = next(line for line in text.splitlines() if line.startswith("| anthropic-skills:pdf |"))
        document.write_text(text.replace(row, "| anthropic-skills:pdf | desktop app |"))
        self.assertCantLook("the used-skills table has a row with too few cells")

    def test_used_skill_of_an_install_record_plugin_changed(self) -> None:
        folder = self.f.root / "cache" / "mkt" / "cc" / "1.0.0"
        self.f.plugin(folder, {"name": "cc", "version": "1.0.0"})
        write(folder / "skills" / "helper" / "SKILL.md", "helper\n")
        write(self.f.home / ".claude" / "plugins" / "installed_plugins.json", json.dumps(
            {"plugins": {"cc@mkt": [{"scope": "user", "installPath": str(folder)}]}}))
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"skill": "cc:helper"}}])
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        write(folder / "skills" / "helper" / "SKILL.md", "helper, edited\n")
        self.assertDifference("used skill changed: cc:helper")

    def test_record_row_repeated_with_a_stale_version(self) -> None:
        document = self.f.checkout / "docs" / "claude-code-setup.md"
        text = document.read_text()
        row = next(line for line in text.splitlines() if line.startswith("| plain | desktop app |"))
        document.write_text(text.replace(row, row.replace("| 1.0.0 |", "| 0.9.0 |") + "\n" + row))
        self.assertDifference("the record lists one row twice in installed-plugins: plain | desktop app")

    def test_version_row_repeated(self) -> None:
        document = self.f.checkout / "docs" / "claude-code-setup.md"
        text = document.read_text()
        row = next(line for line in text.splitlines() if line.startswith("| Claude Code |"))
        document.write_text(text.replace(row, "| Claude Code | 2.1.300 |\n" + row))
        self.assertDifference("the record lists one row twice in versions: Claude Code")

    def test_plugin_in_a_session_folder_is_ignored(self) -> None:
        _, lines = check.run(self.f.context, list_only=True)
        self.assertNotIn("in-a-session", "\n".join(lines))

    def test_manifest_without_version_or_author(self) -> None:
        self.f.plugin(self.f.rpm / PLUGIN_ID, {"name": "plain"})
        _, lines = check.run(self.f.context, list_only=True)
        row = next(line for line in lines if line.startswith("| plain |"))
        self.assertIn("| none given | Anthropic's catalog | none given |", row)

    def test_author_email_not_printed(self) -> None:
        self.f.plugin(self.f.rpm / PLUGIN_ID, {"name": "plain", "version": "1.0.0",
                                               "author": "Ann Author <ann@example.org>"})
        for list_only in (False, True):
            _, lines = check.run(self.f.context, list_only=list_only)
            self.assertNotIn("ann@example.org", "\n".join(lines))
        _, lines = check.run(self.f.context, list_only=True)
        self.assertIn("| Ann Author |", next(l for l in lines if l.startswith("| plain |")))

    def test_unparsable_manifest(self) -> None:
        write(self.f.rpm / PLUGIN_ID / ".claude-plugin" / "plugin.json", "{")
        self.assertCantLook("can't parse a plugin manifest")

    def test_plugin_place_empty(self) -> None:
        for path in sorted(self.f.rpm.rglob("*"), reverse=True):
            path.unlink() if path.is_file() else path.rmdir()
        write(self.f.rpm / "manifest.json", json.dumps({"plugins": []}))
        self.assertCantLook("no plugins in the desktop app's plugin place")

    def test_skills_plugin_place_missing(self) -> None:
        import shutil
        shutil.rmtree(self.f.sessions / "skills-plugin")
        self.assertCantLook("the desktop app's plugin place is missing")

    def test_two_account_folders(self) -> None:
        self.f.plugin(self.f.sessions / "skills-plugin" / ACCOUNT[0] / ACCOUNT[1], {"name": "x"})
        self.assertCantLook("holds 2 <id>/<id>/ folders, not one")

    def test_install_record_plugin_not_recorded(self) -> None:
        folder = self.f.root / "cache" / "mkt" / "extra" / "1.0.0"
        self.f.plugin(folder, {"name": "extra", "version": "1.0.0"})
        write(self.f.home / ".claude" / "plugins" / "installed_plugins.json", json.dumps(
            {"version": 2, "plugins": {"extra@mkt": [{"scope": "user", "installPath": str(folder),
                                                      "version": "1.0.0"}]}}))
        self.assertDifference("plugin installed but not recorded: extra (Claude Code install record)")

    def test_one_plugin_installed_twice_in_the_install_record(self) -> None:
        folders = []
        for version in ("1.0.0", "1.1.0"):
            folder = self.f.root / "cache" / "mkt" / "tool" / version
            self.f.plugin(folder, {"name": "tool", "version": version})
            folders.append(folder)
        write(self.f.home / ".claude" / "plugins" / "installed_plugins.json", json.dumps(
            {"plugins": {"tool@mkt": [{"scope": "user", "installPath": str(folders[0])},
                                      {"scope": "project", "installPath": str(folders[1])}]}}))
        self.assertDifference("plugin installed more than once: tool (Claude Code install record)")

    def test_both_installs_listed(self) -> None:
        self.f.plugin(self.f.rpm / "plugin_second", {"name": "plain", "version": "9.0.0"})
        _, lines = check.run(self.f.context, list_only=True)
        rows = [line for line in lines if line.startswith("| plain | desktop app |")]
        self.assertEqual(len(rows), 2, lines)

    def test_installed_twice_still_reported_after_recording(self) -> None:
        self.f.plugin(self.f.rpm / "plugin_second", {"name": "plain", "version": "9.0.0"})
        self.f.write_document()
        self.assertDifference("plugin installed more than once: plain (desktop app)")

    def test_two_desktop_plugins_with_one_name(self) -> None:
        self.f.plugin(self.f.rpm / "plugin_second", {"name": "plain", "version": "9.0.0"})
        self.assertDifference("plugin installed more than once: plain (desktop app)")

    def test_install_record_under_the_cache_dir_setting(self) -> None:
        root = self.f.root / "elsewhere"
        folder = root / "cache" / "mkt" / "extra" / "1.0.0"
        self.f.plugin(folder, {"name": "extra", "version": "1.0.0"})
        write(root / "installed_plugins.json", json.dumps(
            {"plugins": {"extra@mkt": [{"installPath": str(folder)}]}}))
        self.f.context.plugin_root = root
        self.assertDifference("plugin installed but not recorded: extra (Claude Code install record)")

    def test_no_install_record_counts_none(self) -> None:
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_install_record_unparsable(self) -> None:
        write(self.f.home / ".claude" / "plugins" / "installed_plugins.json", "not json")
        self.assertCantLook("can't parse Claude Code's install record")

    def test_synced_plugin_not_recorded(self) -> None:
        self.f.plugin(self.f.home / ".claude" / "plugins" / "synced" / "team", {"name": "team"})
        self.assertDifference("plugin installed but not recorded: team (synced)")

    def test_synced_plugin_under_the_cache_dir_setting(self) -> None:
        root = self.f.root / "elsewhere"
        self.f.plugin(root / "synced" / "team", {"name": "team"})
        self.f.context.plugin_root = root
        self.assertDifference("plugin installed but not recorded: team (synced)")

    def test_synced_folder_read_once_when_the_setting_names_the_default(self) -> None:
        self.f.context.plugin_root = self.f.home / ".claude" / "plugins"
        self.f.plugin(self.f.home / ".claude" / "plugins" / "synced" / "team", {"name": "team"})
        status, output = self.run_check()
        self.assertNotIn("more than once", output)

    def test_synced_plugin_manifest_unparsable(self) -> None:
        write(self.f.home / ".claude" / "plugins" / "synced" / "team" / ".claude-plugin" / "plugin.json", "{")
        self.assertCantLook("can't parse a plugin manifest")

    # -- the account folders a terminal Claude Code syncs into (T165)

    def synced_account(self, kind: str, account: str = SYNCED) -> Path:
        """An account folder as Claude Code 2.1.341 lays it out, with its bookkeeping entries."""
        synced = self.f.home / ".claude" / kind / "synced"
        write(synced / f".bucket-{account}", "")
        folder = synced / account
        write(folder / "manifest.json", json.dumps({kind: []}))
        write(folder / ".last-complete-round", "{}")
        (folder / ".staging").mkdir(parents=True)
        if kind == "plugins":
            write(folder / ".marketplaces.json", "{}")
        return folder

    def synced_plugin(self, account: Path, folder: str, name: str) -> None:
        self.f.plugin(account / folder, {"name": name, "version": "1.0.0"})
        write(account / f"{folder}.meta.json", "{}")

    def assertNoSyncedIds(self, output: str) -> None:
        for identifier in (*SYNCED.split("_"), *OTHER_SYNCED.split("_"), SYNCED_PLUGIN_ID):
            self.assertNotIn(identifier, output)

    def test_synced_account_folder_read_when_recorded(self) -> None:
        account = self.synced_account("plugins")
        self.synced_plugin(account, SYNCED_PLUGIN_ID, "team")
        self.synced_plugin(account, "design", "design")
        write(self.synced_account("skills") / "notes" / "SKILL.md", "notes\n")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)
        _, lines = check.run(self.f.context, list_only=True)
        listed = "\n".join(lines)
        self.assertIn("| team | synced | 1.0.0 |", listed)
        self.assertIn("| design | synced | 1.0.0 |", listed)
        self.assertIn("| synced/notes |", listed)
        self.assertNoSyncedIds(output + listed)

    def test_synced_account_plugin_not_recorded(self) -> None:
        self.synced_plugin(self.synced_account("plugins"), SYNCED_PLUGIN_ID, "team")
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("plugin installed but not recorded: team (synced)", output)
        self.assertNoSyncedIds(output)

    def test_synced_account_plugin_without_a_manifest(self) -> None:
        account = self.synced_account("plugins")
        (account / SYNCED_PLUGIN_ID).mkdir()
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn("can't parse a plugin manifest (~/.claude/plugins/synced/<id>_<id>/<id>/", output)
        self.assertNoSyncedIds(output)

    def test_synced_bookkeeping_entries_are_skipped(self) -> None:
        for kind in ("plugins", "skills"):
            write(self.synced_account(kind) / ".DS_Store", "finder")
            write(self.f.home / ".claude" / kind / "synced" / ".DS_Store", "finder")
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)

    def test_synced_unexpected_entries_cant_be_looked_at(self) -> None:
        cases = [
            ("plugins", "notes.txt"), ("plugins", "stray.meta.json"),
            ("skills", ".marketplaces.json"), ("skills", "notes.txt"),
        ]
        for kind, name in cases:
            with self.subTest(kind=kind, name=name):
                self.tearDown()
                self.setUp()
                write(self.synced_account(kind) / name, "x")
                status, output = self.run_check()
                self.assertEqual(status, 2, output)
                self.assertIn(f"can't look: an entry in ~/.claude/{kind}/synced/<id>_<id>/ is neither", output)
                self.assertNoSyncedIds(output)

    def test_synced_unexpected_entry_beside_the_account_folders(self) -> None:
        for kind in ("plugins", "skills"):
            with self.subTest(kind=kind):
                self.tearDown()
                self.setUp()
                self.synced_account(kind)
                write(self.f.home / ".claude" / kind / "synced" / "notes.txt", "x")
                self.assertCantLook(f"an entry in ~/.claude/{kind}/synced/ is neither")

    def test_synced_skill_folder_without_a_skill(self) -> None:
        (self.synced_account("skills") / "empty").mkdir()
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn("a folder in ~/.claude/skills/synced/<id>_<id>/ holds no SKILL.md", output)
        self.assertNoSyncedIds(output)

    def test_synced_skill_folder_straight_under_synced_without_a_skill(self) -> None:
        # The old `*/SKILL.md` glob skipped such a folder without a word, and passed.
        self.synced_account("skills")
        (self.f.home / ".claude" / "skills" / "synced" / "empty").mkdir()
        self.assertCantLook("an entry in ~/.claude/skills/synced/ is neither a skill, an account folder")

    def test_synced_skill_both_straight_under_synced_and_in_an_account_folder(self) -> None:
        write(self.synced_account("skills") / "notes" / "SKILL.md", "notes\n")
        write(self.f.home / ".claude" / "skills" / "synced" / "notes" / "SKILL.md", "notes\n")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("skill synced both straight under synced/ and in an account folder: synced/notes",
                      output)
        self.assertNotIn("more than one account folder", output)
        self.assertNoSyncedIds(output)

    def test_synced_in_two_account_folders(self) -> None:
        for account in (SYNCED, OTHER_SYNCED):
            self.synced_plugin(self.synced_account("plugins", account), "design", "design")
            write(self.synced_account("skills", account) / "notes" / "SKILL.md", "notes\n")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("plugin installed more than once: design (synced)", output)
        self.assertIn("skill synced into more than one account folder: synced/notes", output)
        self.assertNoSyncedIds(output)

    # -- skills in ~/.claude/skills

    def test_user_skill_not_recorded(self) -> None:
        write(self.f.home / ".claude" / "skills" / "mine" / "SKILL.md", "mine\n")
        self.assertDifference("skill in ~/.claude/skills not recorded: mine")

    def test_synced_skill_not_recorded(self) -> None:
        write(self.f.home / ".claude" / "skills" / "synced" / "notes" / "SKILL.md", "notes\n")
        self.assertDifference("skill in ~/.claude/skills not recorded: synced/notes")

    def test_used_skill_in_two_places(self) -> None:
        write(self.f.home / ".claude" / "skills" / "synced" / "pdf" / "SKILL.md", "another pdf skill\n")
        self.assertDifference("used skill found in 2 places: anthropic-skills:pdf")

    def test_skill_in_two_places_reported_once_after_recording(self) -> None:
        write(self.f.home / ".claude" / "skills" / "synced" / "pdf" / "SKILL.md", "another pdf skill\n")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertEqual(output.count("used skill found in 2 places: anthropic-skills:pdf"), 1, output)

    def test_synced_account_skill_not_recorded(self) -> None:
        # Globbed one level too shallow, this skill went unseen and the check passed.
        write(self.synced_account("skills") / "notes" / "SKILL.md", "notes\n")
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("skill in ~/.claude/skills not recorded: synced/notes", output)
        self.assertNoSyncedIds(output)

    def test_synced_folder_below_an_unsearchable_folder(self) -> None:
        # pathlib's is_dir() read the synced/ folder below a folder that
        # can't be searched as not there, and the check passed unread.
        for kind in ("skills", "plugins"):
            with self.subTest(kind=kind):
                self.tearDown()
                self.setUp()
                account = self.synced_account(kind)
                if kind == "skills":
                    write(account / "notes" / "SKILL.md", "notes\n")
                else:
                    self.synced_plugin(account, SYNCED_PLUGIN_ID, "team")
                folder = self.f.home / ".claude" / kind
                folder.chmod(0o600)
                self.locked.append(folder)
                status, output = self.run_check()
                self.assertEqual(status, 2, output)
                # The plugins folder's install record is read first, and is
                # "can't look" too since it stopped being read with pathlib.
                self.assertIn(f"~/.claude/{kind}/synced" if kind == "skills"
                              else "~/.claude/plugins/installed_plugins.json: PermissionError", output)
                self.assertNoSyncedIds(output)

    def test_own_skills_folder_that_cant_be_listed(self) -> None:
        # glob() on a folder that can be entered but not listed found
        # nothing and raised nothing, and the check passed unread.
        skills = self.f.home / ".claude" / "skills"
        write(skills / "mine" / "SKILL.md", "mine\n")
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("skill in ~/.claude/skills not recorded: mine", output)
        skills.chmod(0o311)
        self.locked.append(skills)
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn("~/.claude/skills", output)
        self.assertIn("PermissionError", output)

    def test_synced_is_a_file(self) -> None:
        for kind in ("skills", "plugins"):
            with self.subTest(kind=kind):
                self.tearDown()
                self.setUp()
                write(self.f.home / ".claude" / kind / "synced", "not a folder\n")
                status, output = self.run_check()
                self.assertEqual(status, 2, output)
                self.assertIn(f"~/.claude/{kind}/synced", output)

    def test_synced_account_skill_shares_a_used_skills_name(self) -> None:
        write(self.synced_account("skills") / "pdf" / "SKILL.md", "another pdf skill\n")
        self.assertDifference("used skill found in 2 places: anthropic-skills:pdf")

    # -- identical copies of a used skill (spec 0002, R5, amended 2026-12-10)

    def synced_pdf(self, text: str = "pdf skill\n") -> Path:
        """A synced copy of the used skill anthropic-skills:pdf, by default identical to the app's."""
        return write(self.f.home / ".claude" / "skills" / "synced" / "pdf" / "SKILL.md", text).parent

    def drop_row(self, start: str) -> None:
        document = self.f.checkout / "docs" / "claude-code-setup.md"
        lines = document.read_text().splitlines(keepends=True)
        kept = [line for line in lines if not line.startswith(start)]
        self.assertEqual(len(kept), len(lines) - 1)
        document.write_text("".join(kept))

    def test_used_skill_identical_copies_each_place_recorded(self) -> None:  # F17
        self.synced_pdf()
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)
        _, lines = check.run(self.f.context, list_only=True)
        listed = "\n".join(lines)
        self.assertIn("| anthropic-skills:pdf | desktop app | 2026-12-01 |", listed)
        self.assertIn("| anthropic-skills:pdf | ~/.claude/skills/synced/pdf | none given |", listed)

    def test_used_skill_identical_copy_without_a_row(self) -> None:  # F18
        self.synced_pdf()
        self.f.write_document()
        self.drop_row("| anthropic-skills:pdf | ~/.claude/skills/synced/pdf |")
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("used skill found where the record has no row: anthropic-skills:pdf "
                      "(~/.claude/skills/synced/pdf)", output)
        self.assertNotIn("found in 2 places", output)

    def test_used_skill_row_for_a_place_where_it_isnt(self) -> None:  # F18
        import shutil
        shutil.rmtree(self.synced_pdf())
        self.synced_pdf()
        self.f.write_document()
        shutil.rmtree(self.f.home / ".claude" / "skills" / "synced" / "pdf")
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("used skill recorded where it isn't found: anthropic-skills:pdf "
                      "(~/.claude/skills/synced/pdf)", output)
        self.assertNotIn("used skill changed", output)

    def test_used_skill_copies_differ(self) -> None:  # F19
        self.synced_pdf("pdf skill, synced before the app updated\n")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("used skill found in 2 places: anthropic-skills:pdf", output)

    def test_used_skill_copy_cant_be_read(self) -> None:  # F20
        skill = self.synced_pdf() / "SKILL.md"
        self.f.write_document()
        skill.chmod(0)
        self.locked.append(skill)
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn("anthropic-skills:pdf (~/.claude/skills/synced/pdf)", output)
        self.assertNotIn(str(self.f.root), output)

    def test_used_skill_twice_in_one_place_stays_a_difference(self) -> None:
        # A plugin installed more than once in one place: its two copies
        # can't be told apart by place, identical or not.
        for account in (SYNCED, OTHER_SYNCED):
            folder = self.synced_account("plugins", account)
            self.synced_plugin(folder, "design", "design")
            write(folder / "design" / "skills" / "draw" / "SKILL.md", "draw\n")
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"skill": "design:draw"}}])
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("used skill found in 2 places: design:draw", output)

    def test_used_plugin_command_in_two_places(self) -> None:  # F27
        write(self.f.rpm / PLUGIN_ID / "commands" / "tidy.md", "tidy up\n")
        account = self.synced_account("plugins")
        self.synced_plugin(account, SYNCED_PLUGIN_ID, "plain")
        write(account / SYNCED_PLUGIN_ID / "commands" / "tidy.md", "tidy up\n")
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"skill": "plain:tidy"}}])
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        write(account / SYNCED_PLUGIN_ID / "commands" / "tidy.md", "tidy up, synced earlier\n")
        self.assertDifference("used skill found in 2 places: plain:tidy")

    def test_uploaded_skill_synced_twice(self) -> None:  # F28
        account = self.synced_account("plugins")
        self.synced_plugin(account, "notes", "notes")
        write(account / "notes" / "skills" / "notes" / "SKILL.md", "notes\n")
        write(self.synced_account("skills") / "notes" / "SKILL.md", "notes\n")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.type_names(typed_entry("notes"))
        self.assertDifference("typed name matches 2 skills: /notes (anthropic-skills:notes, notes:notes)")

    def test_typed_name_matching_a_repository_skill_and_an_identical_user_copy(self) -> None:
        write(self.f.home / ".claude" / "skills" / "core" / "SKILL.md", "copied skill\n")
        self.f.write_document()
        self.type_names(typed_entry("core"))
        self.assertDifference("typed name matches 2 skills: /core (core (installed), core (repository))")

    # -- the folder hash and folders that can't be listed (F26, T171)

    def test_folder_hash_folder_that_cant_be_listed(self) -> None:
        # os.walk skipped such a folder without a word: the hash came out as
        # the folder's without it, and the check reported a change, or passed.
        for label in ("used skill", "plugin with hooks", "skill in ~/.claude/skills"):
            for where in ("top", "below"):
                with self.subTest(label=label, where=where):
                    self.tearDown()
                    self.setUp()
                    folder = {
                        "used skill": self.f.skills_plugin / "skills" / "pdf",
                        "plugin with hooks": self.f.rpm / HOOKED_ID,
                        "skill in ~/.claude/skills": self.f.home / ".claude" / "skills" / "mine",
                    }[label]
                    write(folder / "SKILL.md" if label != "plugin with hooks" else folder / "x.txt", "x\n")
                    write(folder / "data" / "inner.txt", "inner\n")
                    self.f.write_document()
                    locked = folder if where == "top" else folder / "data"
                    locked.chmod(0o311 if where == "top" else 0)
                    self.locked.append(locked)
                    status, output = self.run_check()
                    self.assertEqual(status, 2, output)
                    self.assertNotIn(str(self.f.root), output)
                    # Named by what it is and where, never only by its
                    # folder's name (plugin_<id>, or a name two places share).
                    self.assertIn({
                        "used skill": "anthropic-skills:pdf (desktop app)",
                        "plugin with hooks": "plugin hooked (desktop app)",
                        "skill in ~/.claude/skills": "~/.claude/skills/mine",
                    }[label], output)

    def test_copies_file_in_a_folder_that_cant_be_entered(self) -> None:
        # Path.is_file() reads a file in a folder that can be listed but not
        # entered as no file: an unrecorded copy went unseen and passed.
        folder = self.f.checkout / ".claude" / "skills" / "newskill"
        write(folder / "SKILL.md", "new\n")
        folder.chmod(0o444)
        self.locked.append(folder)
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn(".claude/skills/newskill", output)
        self.assertNotIn(str(self.f.root), output)

    def test_copies_folder_that_cant_be_listed(self) -> None:
        # rglob() skipped it without a word: its files read as missing.
        folder = self.f.checkout / "vendor" / "claude" / "anthropic-skills" / "pdf"
        folder.chmod(0o311)
        self.locked.append(folder)
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn("vendor/claude/anthropic-skills/pdf", output)
        self.assertNotIn("copy missing", output)

    def test_plugin_skills_or_commands_folder_that_cant_be_listed(self) -> None:
        # glob() found nothing in it and said nothing: an unused skill or
        # command went unseen and the check passed.
        for label in ("skills", "commands", "app skills"):
            with self.subTest(label=label):
                self.tearDown()
                self.setUp()
                path = {
                    "skills": self.f.rpm / PLUGIN_ID / "skills" / "tidy" / "SKILL.md",
                    "commands": self.f.rpm / PLUGIN_ID / "commands" / "tidy.md",
                    "app skills": self.f.skills_plugin / "skills" / "pdf" / "SKILL.md",
                }[label]
                write(path, path.read_text() if path.exists() else "tidy\n")
                self.f.write_document()
                folder = path.parent.parent if label != "commands" else path.parent
                folder.chmod(0o311)
                self.locked.append(folder)
                status, output = self.run_check()
                self.assertEqual(status, 2, output)
                self.assertIn("can't list", output)
                self.assertNotIn(str(self.f.root), output)

    # -- a synced copy's date, from its account folder's manifest (F30)

    def synced_dates(self) -> tuple[Path, Path]:
        """A used synced plugin skill (its folder named by an id) and a used synced skill."""
        plugins = self.synced_account("plugins")
        self.synced_plugin(plugins, SYNCED_PLUGIN_ID, "team")
        write(plugins / SYNCED_PLUGIN_ID / "skills" / "helper" / "SKILL.md", "helper\n")
        write(plugins / "manifest.json", json.dumps({"plugins": [
            {"name": SYNCED_PLUGIN_ID, "updatedAt": "2026-12-07T10:00:00Z"}]}))
        skills = self.synced_account("skills")
        write(skills / "notes" / "SKILL.md", "notes\n")
        write(skills / "manifest.json", json.dumps({"skills": [
            {"name": "notes", "updatedAt": "2026-12-08T11:00:00Z"}]}))
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"skill": "team:helper"}},
            {"name": "Skill", "input": {"skill": "anthropic-skills:notes"}}])
        return plugins, skills

    def listed(self) -> str:
        status, lines = check.run(self.f.context, list_only=True)
        self.assertEqual(status, 0, lines)
        return "\n".join(lines)

    def test_synced_dates_from_the_account_manifest(self) -> None:
        plugins, _ = self.synced_dates()
        self.f.write_document()
        listed = self.listed()
        self.assertIn("| team:helper | synced plugin | 2026-12-07 |", listed)
        self.assertIn("| anthropic-skills:notes | ~/.claude/skills/synced/notes | 2026-12-08 |", listed)
        self.assertNoSyncedIds(listed)
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        write(plugins / "manifest.json", json.dumps({"plugins": [
            {"name": SYNCED_PLUGIN_ID, "updatedAt": "2026-12-09T10:00:00Z"}]}))
        self.assertDifference("used skill changed: team:helper (synced plugin)")

    def test_synced_dates_none_given(self) -> None:
        cases = {
            "no manifest": lambda p, s: ((p / "manifest.json").unlink(), (s / "manifest.json").unlink()),
            "no entry": lambda p, s: (write(p / "manifest.json", '{"plugins": []}'),
                                      write(s / "manifest.json", '{"skills": []}')),
            "no updatedAt": lambda p, s: (
                write(p / "manifest.json", json.dumps({"plugins": [{"name": SYNCED_PLUGIN_ID}]})),
                write(s / "manifest.json", json.dumps({"skills": [{"name": "notes"}]}))),
        }
        for label, change in cases.items():
            with self.subTest(label=label):
                self.tearDown()
                self.setUp()
                plugins, skills = self.synced_dates()
                change(plugins, skills)
                listed = self.listed()
                self.assertIn("| team:helper | synced plugin | none given |", listed)
                self.assertIn("| anthropic-skills:notes | ~/.claude/skills/synced/notes | none given |", listed)

    def test_synced_dates_in_the_documented_layout(self) -> None:
        self.f.plugin(self.f.home / ".claude" / "plugins" / "synced" / "team", {"name": "team"})
        write(self.f.home / ".claude" / "plugins" / "synced" / "team" / "skills" / "helper" / "SKILL.md", "h\n")
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"skill": "team:helper"}}])
        self.assertIn("| team:helper | synced plugin | none given |", self.listed())

    def test_synced_manifest_wrong_shape(self) -> None:
        shapes = {
            "not parseable": "{",
            "top level not an object": "[]",
            "list missing": "{}",
            "list not a list": json.dumps({"plugins": {}, "skills": {}}),
            "entry not an object": json.dumps({"plugins": [1], "skills": [1]}),
            "two entries with one name": json.dumps({
                "plugins": [{"name": SYNCED_PLUGIN_ID}, {"name": SYNCED_PLUGIN_ID}],
                "skills": [{"name": "notes"}, {"name": "notes"}]}),
        }
        for kind in ("plugins", "skills"):
            for label, text in shapes.items():
                with self.subTest(kind=kind, shape=label):
                    self.tearDown()
                    self.setUp()
                    plugins, skills = self.synced_dates()
                    self.f.write_document()
                    write((plugins if kind == "plugins" else skills) / "manifest.json", text)
                    status, output = self.run_check()
                    self.assertEqual(status, 2, output)
                    self.assertIn(f"~/.claude/{kind}/synced/<id>_<id>/manifest.json", output)
                    self.assertNoSyncedIds(output)

    def test_desktop_manifest_wrong_shape(self) -> None:  # T170
        cases = {
            ("skills", "top level not an object"): "[]",
            ("skills", "list not a list"): json.dumps({"skills": {"pdf": {}}}),
            ("skills", "entry not an object"): json.dumps({"skills": ["pdf"]}),
            ("skills", "two entries with one name"): json.dumps({"skills": [
                {"name": "pdf", "updatedAt": "2026-12-01T00:00:00Z"},
                {"name": "pdf", "updatedAt": "2026-12-02T00:00:00Z"}]}),
            ("plugins", "top level not an object"): "[]",
            ("plugins", "entry not an object"): json.dumps({"plugins": ["x"]}),
            ("plugins", "two entries with one id"): json.dumps({"plugins": [
                {"id": PLUGIN_ID, "name": "plain", "marketplaceKind": "anthropic_catalog"},
                {"id": PLUGIN_ID, "name": "plain", "marketplaceKind": "other_catalog"},
                {"id": HOOKED_ID, "name": "hooked"}]}),
        }
        for (kind, label), text in cases.items():
            with self.subTest(kind=kind, shape=label):
                self.tearDown()
                self.setUp()
                path = self.f.skills_plugin / "manifest.json" if kind == "skills" else self.f.rpm / "manifest.json"
                write(path, text)
                status, output = self.run_check()
                self.assertEqual(status, 2, output)
                self.assertIn("manifest", output)
                self.assertNotIn(str(self.f.root), output)

    def test_mcp_server_named_by_an_id_is_masked(self) -> None:
        server = "1a59c906-04da-521d-bda7-7f71b9f9e01c"
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": f"mcp__{server}__batch", "input": {}}])
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("used but not recorded: MCP server <id>", output)
        self.assertNotIn(server, output)
        _, lines = check.run(self.f.context, list_only=True)
        self.assertNotIn(server, "\n".join(lines))

    # -- versions and built-in plugins

    def test_app_version_changed(self) -> None:
        (self.f.app / "Contents" / "Info.plist").write_bytes(
            plistlib.dumps({"CFBundleShortVersionString": "18.2.0"}))
        self.assertDifference("version changed: Claude desktop app is 18.2.0")

    # -- Claude Code's version, from the transcripts (spec 0002, R5, T99)

    def versioned(self, name: str, *pairs: tuple[str, str | None]) -> None:
        """A transcript of user entries, each naming a version (or none) and a time."""
        entries = []
        for version, stamp in pairs:
            entry = {"type": "user", "message": {"content": "hello"}, "timestamp": stamp}
            if version is not None:
                entry["version"] = version
            entries.append(entry)
        self.f.entries(self.f.projects(self.f.checkout), name, entries)

    def record_version_used(self, version: str) -> None:
        document = self.f.checkout / "docs" / "claude-code-setup.md"
        document.write_text(document.read_text().replace(
            "| Claude Code version | 2.1.335 |", f"| Claude Code version | 2.1.335 |\n| Claude Code version | {version} |"))

    def test_claude_code_version_changed(self) -> None:
        self.versioned("newer.jsonl", ("2.1.340", "2026-12-05T00:00:00Z"))
        self.record_version_used("2.1.340")
        self.assertDifference("version changed: Claude Code is 2.1.340")

    def test_claude_code_version_taken_from_the_latest_entry(self) -> None:
        # An older transcript naming another version doesn't count ...
        self.versioned("older.jsonl", ("2.1.300", "2026-11-01T00:00:00Z"))
        self.record_version_used("2.1.300")
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        # ... and when only an older one names the recorded version, it differs.
        self.versioned("newer.jsonl", ("2.1.340", "2026-12-05T00:00:00Z"))
        self.record_version_used("2.1.340")
        self.assertDifference("version changed: Claude Code is 2.1.340")

    def test_claude_code_version_from_an_older_entry_of_the_same_transcript(self) -> None:
        self.versioned("one.jsonl", ("2.1.340", "2026-12-05T00:00:00Z"), ("2.1.300", "2026-11-01T00:00:00Z"))
        self.record_version_used("2.1.300")
        self.record_version_used("2.1.340")
        self.assertDifference("version changed: Claude Code is 2.1.340")

    def test_newest_entry_without_a_version_is_passed_over(self) -> None:
        self.versioned("later.jsonl", (None, "2026-12-30T00:00:00Z"))
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.versioned("later.jsonl", (None, "2026-12-30T00:00:00Z"), ("2.1.340", "2026-12-02T00:00:00Z"))
        self.record_version_used("2.1.340")
        self.assertDifference("version changed: Claude Code is 2.1.340")

    def test_the_apps_claude_code_folders_have_no_effect(self) -> None:
        code = self.f.home / "Library" / "Application Support" / "Claude" / "claude-code"
        (code / "2.1.340").mkdir()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        import shutil
        shutil.rmtree(code)
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_no_entry_naming_a_version_and_a_time(self) -> None:
        models = self.f.projects(self.f.checkout) / "models.jsonl"
        entry = json.loads(models.read_text())
        del entry["timestamp"]
        models.write_text(json.dumps(entry) + "\n")
        self.assertCantLook("no transcript entry names both a version and a timestamp")

    def test_two_latest_entries_naming_different_versions(self) -> None:
        self.versioned("tie.jsonl", ("2.1.340", "2026-12-05T00:00:00Z"), ("2.1.341", "2026-12-05T00:00:00.000Z"))
        self.assertCantLook("share one timestamp but name different Claude Code versions")

    def test_two_latest_entries_naming_the_same_version(self) -> None:
        self.versioned("tie.jsonl", ("2.1.335", "2026-12-05T00:00:00Z"), ("2.1.335", "2026-12-05T00:00:00Z"))
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_timestamp_that_cant_be_read(self) -> None:
        self.versioned("bad.jsonl", ("2.1.335", "yesterday"))
        self.assertCantLook("has a timestamp that can't be read")

    def test_app_version_unreadable(self) -> None:
        (self.f.app / "Contents" / "Info.plist").unlink()
        self.assertCantLook("can't read the desktop app's version")

    def test_builtin_plugin_not_recorded(self) -> None:
        write(self.f.home / ".claude.json", json.dumps(
            {"pluginUsage": {"cc-plugin-diff@builtin": {}, "cc-plugin-new@builtin": {}}}))
        self.assertDifference("built-in plugin not recorded: cc-plugin-new@builtin")

    # -- usage

    def test_used_but_not_recorded(self) -> None:
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"skill": "newskill"}}])
        self.assertDifference("used but not recorded: skill newskill")

    def test_model_used_but_not_recorded(self) -> None:
        self.f.entries(self.f.projects(self.f.checkout), "two.jsonl", [
            {"type": "assistant", "message": {"model": "claude-test-2", "content": []}}])
        self.assertDifference("used but not recorded: model claude-test-2")

    def test_claude_code_version_used_but_not_recorded(self) -> None:
        self.f.entries(self.f.projects(self.f.checkout), "two.jsonl", [
            {"type": "user", "version": "2.1.400", "message": {"content": "hello"}}])
        self.assertDifference("used but not recorded: Claude Code version 2.1.400")

    def test_effort_level_used_but_not_recorded(self) -> None:
        self.f.entries(self.f.projects(self.f.checkout), "two.jsonl", [
            {"type": "user", "effort": "high", "message": {"content": "hello"}}])
        self.assertDifference("used but not recorded: effort level high")

    def test_models_versions_and_effort_levels_listed(self) -> None:
        status, lines = check.run(self.f.context, list_only=True)
        self.assertEqual(status, 0, lines)
        for row in ("| model | claude-test-1 |", "| Claude Code version | 2.1.335 |",
                    "| effort level | medium |"):
            self.assertIn(row, lines)

    def test_synthetic_model_not_counted(self) -> None:
        self.f.entries(self.f.projects(self.f.checkout), "two.jsonl", [
            {"type": "assistant", "message": {"model": "<synthetic>", "content": []}}])
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)

    def test_entry_without_model_version_or_effort_not_counted(self) -> None:
        self.f.entries(self.f.projects(self.f.checkout), "two.jsonl", [
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Read", "input": {}}]}},
            {"type": "assistant", "version": None, "effort": 3, "message": "not a dict"}])
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)

    def test_models_alone_dont_show_the_transcripts_are_understood(self) -> None:
        folder = self.f.projects(self.f.checkout)
        for path in folder.glob("*.jsonl"):
            path.unlink()
        self.f.entries(folder, "reshaped.jsonl", [
            {"type": "assistant", "version": "2.1.335", "effort": "medium",
             "message": {"model": "claude-test-1", "content": "no tool use here"}}])
        self.assertCantLook("no tool use the check recognises")

    def test_tool_used_only_in_a_subagent_transcript(self) -> None:
        self.f.transcript(self.f.projects(self.f.checkout) / "session" / "subagents", "agent-1.jsonl",
                          [{"name": "Grep", "input": {}}])
        self.assertDifference("used but not recorded: tool Grep")

    def test_transcripts_in_a_worktree_folder(self) -> None:
        worktree = self.f.home / "src" / "repo-feature"
        git("worktree", "add", "-q", "-b", "feature", str(worktree), cwd=self.f.checkout)
        self.f.transcript(self.f.projects(worktree), "w.jsonl", [{"name": "Glob", "input": {}}])
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("used but not recorded: tool Glob", output)
        self.assertIn("read transcripts in ~/.claude/projects/, for ~/src/repo-feature", output)

    def test_transcript_line_not_json(self) -> None:
        write(self.f.projects(self.f.checkout) / "bad.jsonl", "{not json\n{}\n")
        self.assertCantLook("a transcript line isn't JSON (~/.claude/projects/<this checkout's folder>/bad.jsonl, line 1)")

    def test_cant_look_message_holds_no_transcript_folder_name(self) -> None:
        # The folder's name spells out the checkout's path, user name and all.
        write(self.f.projects(self.f.checkout) / "bad.jsonl", "{not json\n")
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertNotIn(check.transcript_folder(self.f.home), output)
        self.assertNotIn(str(self.f.home), output)

    def test_cant_look_message_masks_the_home_folder_anywhere(self) -> None:
        message = f"x {self.f.home}/y {check.transcript_folder(self.f.home)}-src z"
        cleaned = check.scrub(message, self.f.context)
        self.assertNotIn(str(self.f.home), cleaned)
        self.assertNotIn(check.transcript_folder(self.f.home), cleaned)

    def test_last_line_still_being_written_is_skipped(self) -> None:
        write(self.f.projects(self.f.checkout) / "live.jsonl", '{"type": "user"}\n{"type": "assi')
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_last_line_cut_mid_character_is_skipped(self) -> None:
        path = self.f.projects(self.f.checkout) / "live.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'{"type": "user"}\n{"type": "assistant", "x": "caf\xc3')
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_transcript_line_not_utf8(self) -> None:
        path = self.f.projects(self.f.checkout) / "bad.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'{"x": "\xff"}\n')
        self.assertCantLook("a transcript line isn't UTF-8")

    def test_document_not_utf8(self) -> None:
        (self.f.checkout / "docs" / "claude-code-setup.md").write_bytes(b"\xff\n")
        self.assertCantLook("can't read docs/claude-code-setup.md")

    def test_record_file_not_utf8(self) -> None:
        (self.f.checkout / "vendor" / "claude" / "ANTHROPIC-SKILLS.md").write_bytes(b"\xff\n")
        self.assertCantLook("can't read vendor/claude/ANTHROPIC-SKILLS.md")

    def test_unreadable_file_in_a_hashed_folder(self) -> None:
        secret = self.f.rpm / HOOKED_ID / "unreadable.txt"
        write(secret, "x\n")
        secret.chmod(0)
        try:
            self.assertCantLook("can't read a file in")
        finally:
            secret.chmod(0o600)

    def test_unexpected_error_exits_2_without_a_traceback(self) -> None:
        import contextlib
        import io
        from unittest import mock
        stderr = io.StringIO()
        # main() finds the checkout before it runs the check: run it in the
        # fixture's, so the test passes wherever it is run from.
        with contextlib.chdir(self.f.checkout), \
                mock.patch.object(check, "run", side_effect=RuntimeError("/Users/someone/x")), \
                mock.patch.object(sys, "argv", ["check-claude-setup.py"]), \
                contextlib.redirect_stderr(stderr):
            status = check.main()
        self.assertEqual(status, 2)
        self.assertIn("can't look: the check failed unexpectedly (RuntimeError)", stderr.getvalue())
        self.assertNotIn("/Users/someone", stderr.getvalue())

    def test_transcripts_with_no_tool_use_recognised(self) -> None:
        folder = self.f.projects(self.f.checkout)
        for path in folder.glob("*.jsonl"):
            path.unlink()
        write(folder / "reshaped.jsonl", json.dumps(
            {"type": "assistant", "content": [{"type": "tool_use", "name": "Read"}]}) + "\n")
        self.assertCantLook("no tool use the check recognises")

    def test_skill_call_without_a_skill_name(self) -> None:
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"name": "brand-new-skill"}}])
        self.assertDifference("used but not recorded: skill (a call naming no skill; input: name)")

    def test_skill_call_without_a_skill_name_can_be_recorded(self) -> None:
        self.f.transcript(self.f.projects(self.f.checkout), "two.jsonl", [
            {"name": "Skill", "input": {"name": "brand-new-skill"}}])
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_two_mcp_servers_named_by_ids_are_told_apart(self) -> None:
        folder = self.f.projects(self.f.checkout)
        self.f.transcript(folder, "two.jsonl", [
            {"name": "mcp__1a59c906-04da-521d-bda7-7f71b9f9e01c__read", "input": {}}])
        self.f.write_document()
        self.f.transcript(folder, "three.jsonl", [
            {"name": "mcp__99999999-04da-521d-bda7-7f71b9f9e01c__send", "input": {}}])
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("used but not recorded: MCP server <id> (send)", output)
        self.assertNotIn("99999999", output)

    def test_no_transcripts(self) -> None:
        import shutil
        shutil.rmtree(self.f.home / ".claude" / "projects")
        self.assertCantLook("no transcripts found")

    # -- folder hashes (T138)

    def test_folder_hash_refuses_a_file_and_a_missing_path(self) -> None:
        for path in (self.f.checkout / ".gitignore", self.f.root / "missing"):
            with self.assertRaisesRegex(check.CantLook, "isn't one") as caught:
                check.folder_hash(path)
            self.assertNotIn(str(self.f.root), str(caught.exception))

    def test_user_skill_reached_through_a_link(self) -> None:
        # Claude Code loads a skill folder reached through a symbolic link, so
        # the check hashes the link's target rather than refusing it.
        real = self.f.root / "skills-elsewhere" / "mine"
        write(real / "SKILL.md", "mine\n")
        (self.f.home / ".claude" / "skills").mkdir(parents=True, exist_ok=True)
        os.symlink(real, self.f.home / ".claude" / "skills" / "mine")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)
        write(real / "SKILL.md", "mine, changed\n")
        self.assertDifference("skill in ~/.claude/skills changed: mine")

    # -- typed names (spec 0002, R5, T98)

    def type_names(self, *entries: dict, name: str = "typed-more.jsonl") -> None:
        self.f.entries(self.f.projects(self.f.checkout), name, list(entries))

    def test_typed_plugin_skill_not_recorded_then_recorded(self) -> None:
        self.type_names(typed_entry("hooked:guide"))
        self.assertDifference("used but not recorded: skill hooked:guide")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_typed_user_skill_not_recorded_then_recorded(self) -> None:
        write(self.f.home / ".claude" / "skills" / "mine" / "SKILL.md", "mine\n")
        self.f.write_document()
        self.type_names(typed_entry("mine"))
        self.assertDifference("used but not recorded: skill mine")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_typed_bundled_skill_the_record_lists(self) -> None:
        self.type_names(typed_entry("claude-api"))
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("| skill | claude-api |", (self.f.checkout / "docs" / "claude-code-setup.md").read_text())

    def test_typed_own_command_the_record_lists(self) -> None:
        # The fixture holds a typed /model, in the sample's own shape.
        self.f.own_commands = []
        self.f.write_document()
        self.assertDifference("typed name matches nothing installed: /model")

    def test_typed_name_matching_nothing(self) -> None:
        self.type_names(typed_entry("nothing-here"))
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("typed name matches nothing installed: /nothing-here (record it as a bundled "
                      "skill or as one of Claude Code's own commands)", output)
        self.f.own_commands.append("/nothing-here")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.f.own_commands.pop()
        self.f.bundled.append("nothing-here")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_typed_repository_skill(self) -> None:
        self.type_names(typed_entry("core"))
        self.assertDifference("used but not recorded: skill core")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_typed_unqualified_name_matching_one_plugin_skill(self) -> None:
        self.type_names(typed_entry("guide"))
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("| skill | hooked:guide |", (self.f.checkout / "docs" / "claude-code-setup.md").read_text())
        write(self.f.rpm / HOOKED_ID / "skills" / "guide" / "SKILL.md", "changed guide\n")
        self.assertDifference("used skill changed: hooked:guide")

    def test_typed_unqualified_name_matching_two_skills(self) -> None:
        write(self.f.rpm / PLUGIN_ID / "skills" / "guide" / "SKILL.md", "another guide\n")
        self.f.write_document()
        self.type_names(typed_entry("guide"))
        self.assertDifference("typed name matches 2 skills: /guide (hooked:guide, plain:guide)")

    def test_typed_name_matching_a_repository_skill_and_a_user_copy(self) -> None:
        write(self.f.home / ".claude" / "skills" / "core" / "SKILL.md", "user core\n")
        self.f.write_document()
        self.type_names(typed_entry("core"))
        self.assertDifference("typed name matches 2 skills: /core (core (installed), core (repository))")

    def test_typed_name_matching_a_bundled_skill_and_a_user_copy(self) -> None:
        write(self.f.home / ".claude" / "skills" / "claude-api" / "SKILL.md", "user copy\n")
        self.f.write_document()
        self.type_names(typed_entry("claude-api"))
        self.assertDifference("typed name matches 2 skills: /claude-api (claude-api (bundled), claude-api (installed))")

    def test_typed_entries_of_both_shapes_are_read(self) -> None:
        for shape in ("own", "skill", "list", "own-list"):
            with self.subTest(shape=shape):
                self.type_names(typed_entry("hooked:guide", shape))
                self.assertDifference("used but not recorded: skill hooked:guide")

    def test_typed_plugin_command(self) -> None:
        write(self.f.rpm / PLUGIN_ID / "commands" / "tidy.md", "tidy up\n")
        self.type_names(typed_entry("plain:tidy"))
        self.assertDifference("used but not recorded: skill plain:tidy")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("| plain:tidy | desktop app |", (self.f.checkout / "docs" / "claude-code-setup.md").read_text())
        write(self.f.rpm / PLUGIN_ID / "commands" / "tidy.md", "tidy up, edited\n")
        self.assertDifference("used skill changed: plain:tidy")

    def test_typed_mcp_prompt(self) -> None:
        self.type_names(typed_entry("mcp__terminal__summary"))
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.type_names(typed_entry("mcp__newserver__summary"))
        self.assertDifference("used but not recorded: MCP server newserver")

    def test_typed_mcp_prompt_on_a_server_named_by_an_id(self) -> None:
        server = "1a59c906-04da-521d-bda7-7f71b9f9e01c"
        self.type_names(typed_entry(f"mcp__{server}__brief"))
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("used but not recorded: MCP server <id> (brief)", output)
        self.assertNotIn(server, output)

    def test_tag_outside_a_typed_entry_is_not_counted(self) -> None:
        quoted = "<command-message>x</command-message>\n<command-name>/nothing-here</command-name>"
        self.type_names(
            {"type": "assistant", "message": {"content": [{"type": "text", "text": quoted}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "content": quoted}]}},
            {"type": "attachment", "message": {"content": quoted}},
            {"type": "user", "message": {"content": "<task-notification>" + quoted}},
            {"type": "user", "isCompactSummary": True, "message": {"content": quoted}},
            {"type": "user", "isMeta": True, "message": {"content": quoted}},
            {"type": "user", "message": {"content": "Please look at " + quoted}},
        )
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)

    # -- command places and commands (spec 0002, R1 and R5, T140)

    def test_places_recorded_as_absent_and_not_there(self) -> None:
        text = (self.f.checkout / "docs" / "claude-code-setup.md").read_text()
        for label in ("user", "project", "managed"):
            self.assertIn(f"| {label} | absent |", text)
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_command_in_each_kind_of_place(self) -> None:
        added = self.f.root / "shared"
        write(self.f.checkout / ".claude" / "settings.json", json.dumps(
            {"permissions": {"additionalDirectories": [str(added)]}}))
        places = {**{label: self.f.place(label) for label in ("user", "project", "managed")},
                  "added: shared": added / ".claude" / "commands"}
        for label, folder in places.items():
            with self.subTest(place=label):
                write(folder / "x.md", "a command\n")
                self.assertDifference(f"command not recorded: x ({label})")
                self.f.write_document()
                status, output = self.run_check()
                self.assertEqual(status, 0, output)
                write(folder / "x.md", "a command, edited\n")
                self.assertDifference(f"command changed: x ({label})")
                (folder / "x.md").unlink()
                self.assertDifference(f"command recorded but not there: x ({label})")
                self.f.write_document()

    def test_command_in_a_subfolder(self) -> None:
        write(self.f.place("user") / "sub" / "x.md", "x\n")
        self.f.write_document()
        text = (self.f.checkout / "docs" / "claude-code-setup.md").read_text()
        self.assertIn("| sub:x | user | sub/x.md |", text)
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_folder_holding_a_skill_md(self) -> None:
        write(self.f.place("user") / "foo" / "Skill.md", "foo\n")
        write(self.f.place("user") / "foo" / "other.md", "other\n")
        write(self.f.place("user") / "foo" / "deeper" / "x.md", "deeper\n")
        _, lines = check.run(self.f.context, list_only=True)
        rows = [line for line in lines if "| user |" in line and not line.startswith("| user |")]
        # Per folder, as Claude Code's loader groups files: the SKILL.md hides
        # foo/other.md, but foo/deeper/x.md still loads.
        self.assertEqual([row.split(" | ")[0] for row in rows], ["| foo", "| foo:deeper:x"], lines)
        self.assertIn("| foo | user | foo/Skill.md |", "\n".join(lines))
        self.assertIn("| foo:deeper:x | user | foo/deeper/x.md |", "\n".join(lines))

    def test_skill_md_at_the_top_of_a_place(self) -> None:
        write(self.f.place("user") / "SKILL.md", "top\n")
        write(self.f.place("user") / "a.md", "a\n")
        write(self.f.place("user") / "sub" / "x.md", "x\n")
        _, lines = check.run(self.f.context, list_only=True)
        rows = [line for line in lines if "| user |" in line and not line.startswith("| user |")]
        name = self.f.place("user").name
        self.assertEqual([row.split(" | ")[0] for row in rows], [f"| {name}", "| sub:x"], lines)
        self.assertIn(f"| {name} | user | SKILL.md |", "\n".join(lines))

    def test_two_commands_with_one_name_in_one_place(self) -> None:
        write(self.f.place("user") / "x.md", "x\n")
        write(self.f.place("user") / "x" / "SKILL.md", "x skill\n")
        self.f.write_document()
        self.assertDifference("2 commands named x: user, user")

    def test_two_commands_with_one_name_in_two_places(self) -> None:
        write(self.f.place("user") / "x.md", "x\n")
        write(self.f.place("project") / "x.md", "x\n")
        self.f.write_document()
        self.assertDifference("2 commands named x: user, project")

    def test_place_recorded_as_absent_that_is_there(self) -> None:
        self.f.place("managed").mkdir(parents=True)
        self.assertDifference("command place recorded as absent is present: managed")

    def test_place_recorded_as_present_that_is_gone(self) -> None:
        self.f.place("user").mkdir(parents=True)
        self.f.write_document()
        self.f.place("user").rmdir()
        self.assertDifference("command place recorded as present is absent: user")

    def test_place_the_record_doesnt_mention(self) -> None:
        document = self.f.checkout / "docs" / "claude-code-setup.md"
        text = document.read_text()
        for there in (False, True):
            with self.subTest(there=there):
                if there:
                    self.f.place("project").mkdir(parents=True)
                document.write_text(text.replace("| project | absent |\n", ""))
                self.assertDifference(f"command place not recorded: project ({'present' if there else 'absent'})")
                self.f.write_document()
                status, output = self.run_check()
                self.assertEqual(status, 0, output)

    def test_place_recorded_but_no_longer_read(self) -> None:
        settings = self.f.checkout / ".claude" / "settings.json"
        write(settings, json.dumps({"permissions": {"additionalDirectories": ["~/shared"]}}))
        self.f.write_document()
        self.assertIn("| added: ~/shared | absent |", (self.f.checkout / "docs" / "claude-code-setup.md").read_text())
        settings.unlink()
        self.assertDifference("command place recorded but no longer read: added: ~/shared")

    def test_two_added_folders_shown_alike(self) -> None:
        # Outside the home folder and the checkout, an added folder is shown
        # by its last name only: two such folders must not hide each other.
        first, second = self.f.root / "a" / "shared", self.f.root / "b" / "shared"
        write(first / ".claude" / "commands" / "x.md", "x\n")
        write(second / ".claude" / "commands" / "y.md", "y\n")
        write(self.f.checkout / ".claude" / "settings.json", json.dumps(
            {"permissions": {"additionalDirectories": [str(first), str(second)]}}))
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn('two command places are both shown as "added: shared"', output)
        self.assertNotIn(str(self.f.root), output)

    def lock(self, folder: Path) -> None:
        """Make a folder one the check can't enter, and open it again afterwards."""
        if os.geteuid() == 0:
            self.skipTest("a folder at mode 000 can still be entered as root")
        folder.chmod(0)
        # Opened again before tearDown removes the temporary folder (a cleanup
        # would run after it, on a folder already gone).
        self.locked.append(folder)

    def test_added_folder_under_a_folder_that_cant_be_entered(self) -> None:
        # From Python 3.14, pathlib reads such a path as not there: the place
        # would be recorded as absent, the check passing having looked at
        # nothing (spec 0002, F5).
        added = self.f.root / "locked" / "shared"
        write(added / ".claude" / "commands" / "x.md", "x\n")
        write(self.f.checkout / ".claude" / "settings.json", json.dumps(
            {"permissions": {"additionalDirectories": [str(added)]}}))
        self.f.write_document()
        self.lock(self.f.root / "locked")
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn("can't look at the added: shared commands folder: PermissionError", output)
        self.assertNotIn(str(self.f.root), output)

    def test_settings_file_under_a_folder_that_cant_be_entered(self) -> None:
        write(self.f.checkout / ".claude" / "settings.json", json.dumps(
            {"permissions": {"additionalDirectories": [str(self.f.root / "elsewhere")]}}))
        self.lock(self.f.checkout / ".claude")
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        # The repository's own skills folder, below the same folder, is
        # looked at first, and is "can't look" in every Python version since
        # it stopped being read with glob() and is_dir().
        self.assertRegex(output, r"can't look at (a settings file \(\.claude/settings\.json\)|\.claude/skills): "
                                 r"PermissionError")
        self.assertNotIn(str(self.f.root), output)

    def test_added_folder_from_a_managed_drop_in(self) -> None:
        added = self.f.root / "dropped"
        write(self.f.root / "managed" / "managed-settings.d" / "10-folders.json", json.dumps(
            {"permissions": {"additionalDirectories": [str(added)]}}))
        # Not drop-ins, as Claude Code reads them: a hidden file, another kind.
        write(self.f.root / "managed" / "managed-settings.d" / ".20-hidden.json", json.dumps(
            {"permissions": {"additionalDirectories": [str(self.f.root / "hidden")]}}))
        write(self.f.root / "managed" / "managed-settings.d" / "30-notes.txt", "{}")
        write(added / ".claude" / "commands" / "x.md", "x\n")
        self.assertDifference("command not recorded: x (added: dropped)")
        self.f.write_document()
        text = (self.f.checkout / "docs" / "claude-code-setup.md").read_text()
        self.assertNotIn("added: hidden", text)
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)

    def test_managed_drop_in_that_cant_be_parsed(self) -> None:
        write(self.f.root / "managed" / "managed-settings.d" / "10-folders.json", "{not json")
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn("can't parse a settings file (10-folders.json)", output)
        self.assertNotIn(str(self.f.root), output)

    def test_typed_command_from_a_place(self) -> None:
        write(self.f.place("user") / "sub" / "x.md", "x\n")
        self.f.write_document()
        self.type_names(typed_entry("sub:x"))
        self.assertDifference("used but not recorded: command sub:x")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_typed_user_command_as_the_maintainers_sample_records_it(self) -> None:
        # The entry the maintainer's throwaway `~/.claude/commands/aafa-sample.md`
        # gave when typed in a session on Claude Code 2.1.337 (2026-12-09;
        # .claude/state/spec0002-build/samples/typed-user-command.jsonl, masked),
        # cut to the fields the check reads, and the isMeta entry that follows
        # it with the command's text.
        write(self.f.place("user") / "aafa-sample.md", "Reply with OK.\n")
        self.f.write_document()
        self.type_names(
            {"type": "user", "message": {"role": "user", "content":
                "<command-message>aafa-sample</command-message>\n<command-name>/aafa-sample</command-name>"},
             "timestamp": "2026-12-01T00:00:00.000Z", "version": "2.1.335"},
            {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "Reply with OK.\n"}]},
             "isMeta": True, "timestamp": "2026-12-01T00:00:00.000Z", "version": "2.1.335"},
        )
        self.assertDifference("used but not recorded: command aafa-sample")
        self.f.write_document()
        status, output = self.run_check()
        self.assertEqual(status, 0, output)

    def test_unknown_typed_command_is_not_counted(self) -> None:
        # A typed name Claude Code doesn't know is kept as plain text, with an
        # attachment saying so (seen 2026-12-09): no command was started.
        self.type_names(
            {"type": "user", "message": {"role": "user", "content": "/aafa-sample"}},
            {"type": "attachment", "attachment": {"type": "unknown_command_fallback"}},
        )
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)

    def test_typed_name_matching_a_command_and_a_plugin_skill(self) -> None:
        write(self.f.place("project") / "hooked" / "guide.md", "x\n")
        self.f.write_document()
        self.type_names(typed_entry("hooked:guide"))
        self.assertDifference("typed name matches a command and a skill: /hooked:guide")

    def test_commands_folder_that_cant_be_read(self) -> None:
        folder = self.f.place("user")
        write(folder / "x.md", "x\n")
        folder.chmod(0)
        try:
            status, output = self.run_check()
        finally:
            folder.chmod(0o700)
        self.assertEqual(status, 2, output)
        self.assertIn("can't read the user commands folder", output)
        self.assertNotIn(str(self.f.root), output)

    def test_command_place_output_holds_no_path(self) -> None:
        write(self.f.root / "shared" / ".claude" / "commands" / "x.md", "x\n")
        write(self.f.checkout / ".claude" / "settings.json", json.dumps(
            {"permissions": {"additionalDirectories": [str(self.f.root / "shared")]}}))
        write(self.f.place("user") / "y.md", "y\n")
        for list_only in (False, True):
            _, lines = check.run(self.f.context, list_only=list_only)
            self.assertNotIn(str(self.f.root), "\n".join(lines))

    # -- memory

    def test_memory_setting_missing(self) -> None:
        (self.f.checkout / ".claude" / "settings.local.json").unlink()
        self.assertDifference("memory setting missing or wrong")

    def test_memory_from_a_worktree_reads_the_main_checkout(self) -> None:
        worktree = self.f.home / "src" / "repo-feature"
        git("worktree", "add", "-q", "-b", "feature", str(worktree), cwd=self.f.checkout)
        self.f.context.checkout = worktree
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        (self.f.home / "src" / "repo-feature-state").mkdir()
        (self.f.checkout / ".claude" / "settings.local.json").write_text(
            json.dumps({"autoMemoryDirectory": str(self.f.home / "src" / "repo-feature-state" / "memory")}))
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("memory setting missing or wrong", output)

    def test_memory_in_the_old_place_is_a_difference(self) -> None:
        # Until 2026-12-11 the memory folder was the main checkout's
        # `.claude/state/memory/` (spec 0013, R4).
        (self.f.checkout / ".claude" / "settings.local.json").write_text(
            json.dumps({"autoMemoryDirectory": str(self.f.checkout / ".claude" / "state" / "memory")}))
        self.assertDifference("memory setting missing or wrong")

    def test_memory_with_no_state_root_is_cant_look(self) -> None:
        shutil.rmtree(self.f.home / "src" / "repo-state")
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn("the state root", output)
        self.assertIn("~/src/repo-state", output)
        self.assertNotIn(str(self.f.root), output)

    def test_memory_with_a_state_root_that_is_not_a_folder_is_cant_look(self) -> None:
        shutil.rmtree(self.f.home / "src" / "repo-state")
        write(self.f.home / "src" / "repo-state", "not a folder\n")
        self.assertCantLook("the state root")

    # -- not macOS

    def test_not_macos(self) -> None:
        self.f.context.platform = "linux"
        self.assertCantLook("only on macOS")

    # -- the script as a whole

    def test_script_runs_and_reports_cant_look_outside_a_checkout(self) -> None:
        outside = self.f.root / "outside"
        outside.mkdir()
        env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(self.f.root)}
        result = subprocess.run([sys.executable, "-I", str(SCRIPT)], cwd=outside, env=env,
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn("can't look: not in a git checkout", result.stderr)


class LocalScriptsTest(unittest.TestCase):
    """The local scripts under the main checkout's `.claude/` and in the state root (spec 0014, R12)."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.f = Fixture(Path(self.temporary.name).resolve())
        self.state = self.f.home / "src" / "repo-state"
        self.claude = self.f.checkout / ".claude"
        self.locked: list[Path] = []

    def tearDown(self) -> None:
        for path in self.locked:
            path.chmod(0o755)
        self.temporary.cleanup()

    def record(self, *rows: tuple[str, str]) -> None:
        self.f.local_scripts = list(rows)
        self.f.write_document()

    def run_check(self) -> tuple[int, str]:
        status, lines = check.run(self.f.context)
        output = "\n".join(lines)
        self.assertNotIn(str(self.f.root), output)
        return status, output

    def assertClean(self) -> str:
        status, output = self.run_check()
        self.assertEqual(status, 0, output)
        self.assertIn("no differences", output)
        return output

    def assertDifferences(self, *messages: str) -> str:
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        for message in messages:
            self.assertIn(f"difference: {message}", output)
        return output

    def assertCantLook(self, message: str) -> None:
        status, output = self.run_check()
        self.assertEqual(status, 2, output)
        self.assertIn(message, output)

    def lock(self, path: Path) -> None:
        if os.geteuid() == 0:
            self.skipTest("root reads any folder")
        path.chmod(0)
        self.locked.append(path)

    def test_nothing_local_and_an_empty_table_is_clean(self) -> None:
        self.assertClean()

    def test_script_by_name_is_reported(self) -> None:
        write(self.claude / "tools" / "merge-check.sh", "echo\n")
        self.assertDifferences("local script not recorded: .claude/tools/merge-check.sh")

    def test_each_named_kind_is_a_script(self) -> None:
        for suffix in check.SCRIPT_SUFFIXES:
            write(self.claude / "state" / "w" / f"x{suffix}", "text\n")
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertEqual(output.count("local script not recorded"), len(check.SCRIPT_SUFFIXES), output)

    def test_script_by_hash_bang_is_reported(self) -> None:
        write(self.claude / "state" / "work" / "runner", "#!/bin/sh\necho\n")
        self.assertDifferences("local script not recorded: .claude/state/work/runner")

    def test_script_in_the_state_root_is_reported(self) -> None:
        write(self.state / "2026-12-11-x" / "fill.py", "print()\n")
        self.assertDifferences("local script not recorded: <state root>/2026-12-11-x/fill.py")

    def test_a_file_that_is_not_a_script_is_ignored(self) -> None:
        write(self.claude / "state" / "notes.md", "# notes\n")
        write(self.claude / "state" / "data.txt", "#not a hash bang\n")
        write(self.state / "pull-requests.tsv", "branch\tworktree\tstate\tpr\tsession\tstage\n")
        (self.claude / "state" / "empty").write_bytes(b"")
        self.assertClean()

    def test_skipped_folders_are_skipped(self) -> None:
        write(self.claude / "worktrees" / "wt" / "scripts" / "x.py", "print()\n")
        write(self.claude / "state" / "work" / "samples" / "sample.sh", "echo\n")
        write(self.state / "work" / "samples" / "deeper" / "s.sh", "echo\n")
        self.assertClean()

    def test_skills_folder_is_left_to_the_copies_check(self) -> None:
        write(self.claude / "skills" / "extra.sh", "echo\n")
        status, output = self.run_check()
        self.assertEqual(status, 1, output)
        self.assertIn("copy not recorded", output)
        self.assertNotIn("local script", output)

    def test_row_for_rollout_step_3_is_accepted(self) -> None:
        write(self.claude / "tools" / "merge-check.sh", "echo\n")
        write(self.claude / "tools" / "pr-view.py", "print()\n")
        self.record((".claude/tools/merge-check.sh", "spec 0014, Rollout step 3"),
                    (".claude/tools/pr-view.py", "spec 0014, Rollout step 3"))
        self.assertClean()

    def test_row_whose_todo_item_is_there_is_accepted_and_one_gone_reported(self) -> None:
        write(self.f.checkout / "TODO.md", "| ID | What |\n| --- | --- |\n| T5 | an item |\n")
        write(self.claude / "tools" / "helper.py", "print()\n")
        self.record((".claude/tools/helper.py", "T5"))
        self.assertClean()
        self.record((".claude/tools/helper.py", "T6"))
        self.assertDifferences("local script's TODO.md item is gone: .claude/tools/helper.py (T6)")

    def test_row_whose_pull_request_is_open_is_accepted_and_one_closed_reported(self) -> None:
        write(self.state / "pull-requests.tsv",
              "branch\tworktree\tstate\tpr\tsession\tstage\n"
              "u/feat/2026-12-11-x\t/w\t2026-12-11-x\t57\tlocal_1\tbuilding\n"
              "u/docs/2026-12-11-y\t/w2\t2026-12-11-y\t-\tlocal_2\tbuilding\n")
        write(self.state / "2026-12-11-x" / "fill.py", "print()\n")
        self.record(("<state root>/2026-12-11-x/fill.py", "open pull request #57"))
        self.assertClean()
        self.record(("<state root>/2026-12-11-x/fill.py", "open pull request #58"))
        self.assertDifferences("local script's pull request is no longer open: "
                               "<state root>/2026-12-11-x/fill.py (#58)")

    def test_open_pull_request_row_without_the_list_is_cant_look(self) -> None:
        write(self.state / "2026-12-11-x" / "fill.py", "print()\n")
        self.record(("<state root>/2026-12-11-x/fill.py", "open pull request #57"))
        self.assertCantLook("can't read ~/src/repo-state/pull-requests.tsv")

    def test_row_recorded_but_not_there_is_reported(self) -> None:
        self.record((".claude/tools/gone.sh", "spec 0014, Rollout step 3"))
        self.assertDifferences("local script recorded but not there: .claude/tools/gone.sh")

    def test_row_with_an_unknown_reason_is_reported(self) -> None:
        write(self.claude / "tools" / "helper.py", "print()\n")
        self.record((".claude/tools/helper.py", "soon"))
        self.assertDifferences("local script's row gives no reason the check knows: "
                               ".claude/tools/helper.py (soon)")

    def test_row_listed_twice_is_reported(self) -> None:
        write(self.claude / "tools" / "helper.py", "print()\n")
        self.record((".claude/tools/helper.py", "spec 0014, Rollout step 3"),
                    (".claude/tools/helper.py", "spec 0014, Rollout step 3"))
        self.assertDifferences("the record lists one row twice in local-scripts: .claude/tools/helper.py")

    def test_no_table_is_cant_look(self) -> None:
        path = self.f.checkout / "docs" / "claude-code-setup.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("<!-- check: local-scripts -->", ""), encoding="utf-8")
        self.assertCantLook("has no local-scripts table")

    def test_folder_it_cannot_list_is_cant_look(self) -> None:
        for folder, shown in ((self.claude / "state" / "locked", ".claude/state/locked/"),
                              (self.state / "locked", "~/src/repo-state/locked/")):
            with self.subTest(folder=shown):
                folder.mkdir(parents=True)
                self.lock(folder)
                self.assertCantLook(f"can't list {shown}")
                folder.chmod(0o755)
                self.locked.remove(folder)
                folder.rmdir()

    def test_linked_folder_is_cant_look(self) -> None:
        elsewhere = self.f.root / "elsewhere"
        write(elsewhere / "helper.sh", "echo\n")
        for link, shown in ((self.claude / "tools", ".claude/tools"),
                            (self.state / "linked", "~/src/repo-state/linked")):
            with self.subTest(link=shown):
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(elsewhere, target_is_directory=True)
                self.assertCantLook(f"{shown} is a link to a folder")
                link.unlink()

    def test_linked_folder_in_a_skipped_place_is_left_alone(self) -> None:
        elsewhere = self.f.root / "elsewhere"
        write(elsewhere / "helper.sh", "echo\n")
        (self.claude / "state" / "work").mkdir(parents=True)
        (self.claude / "state" / "work" / "samples").symlink_to(elsewhere, target_is_directory=True)
        self.assertClean()

    def test_file_it_cannot_read_is_cant_look(self) -> None:
        path = write(self.claude / "state" / "work" / "runner", "#!/bin/sh\n")
        self.lock(path)
        self.assertCantLook("can't read the first bytes of .claude/state/work/runner")


if __name__ == "__main__":
    unittest.main()
