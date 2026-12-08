#!/usr/bin/env python3
"""Compare what Claude Code has installed and uses with what this repository records.

    python3 scripts/check-claude-setup.py           # compare, report differences
    python3 scripts/check-claude-setup.py --list    # print what was found, as table rows

Run it at the start of every pull request, on the maintainer's computer
(spec 0002, R5 and R6). It is read-only. It checks:

- each pinned copy in `.claude/skills/` and `vendor/claude/` against its
  record's git blob SHAs (`.claude/skills/SENIORGATE.md` and each
  `vendor/claude/<SOURCE>.md`); the record files themselves aren't copies;
- every plugin installed in the desktop app's two plugin places, in Claude
  Code's own install record and in its `synced/` folder, against the tables
  in `docs/claude-code-setup.md`; a plugin with hooks is compared by a
  SHA-256 hash of its whole folder as well, since a hook can run or read any
  file in it;
- each skill in `~/.claude/skills/` (`synced/` included), and each skill
  used here, by a hash of its own folder; a used skill found in more than
  one place is a difference, since a transcript can't say which one loaded;
- the desktop app's and Claude Code's versions;
- the ids of the plugins built into the app (`~/.claude.json`'s
  `pluginUsage`, read for that key only);
- the skills, agents, MCP servers and tools used in this repository's
  sessions, from Claude Code's transcripts for this checkout and each of
  its worktrees, subagents' included;
- `autoMemoryDirectory` in the main checkout's `.claude/settings.local.json`.

Exit status: 0 when it has looked at all of the above and found no
difference; 1 when it finds one; 2 when it can't look, with a message
saying why. Its output holds no absolute path (a home path is shown as
~/...), no user name, no email address, none of the app's account
identifiers (shown as <id> and plugin_<id>), and nothing from a
transcript but the names it counts.

Folder hashes leave out macOS's `.DS_Store` files, which Finder writes and
changes on its own.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import plistlib
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

DOCUMENT = "docs/claude-code-setup.md"
SENIORGATE_RECORD = ".claude/skills/SENIORGATE.md"
VENDOR = "vendor/claude"
NONE_GIVEN = "none given"
IGNORED_NAMES = {".DS_Store"}
UUID = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
EMAIL = re.compile(r"\s*<?[\w.+-]+@[\w.-]+>?")
SOURCE_KINDS = {
    "anthropic_catalog": "Anthropic's catalog",
    "other_catalog": "the plugin directory",
    "account_uploads": "uploaded to the account",
}


class CantLook(Exception):
    """The check can't look at something it must, so it can't pass."""


@dataclass
class Context:
    """Where everything is. The defaults are the real places; tests change them."""

    checkout: Path
    home: Path
    app_bundle: Path = Path("/Applications/Claude.app")
    platform: str = sys.platform
    plugin_root: Path | None = None  # CLAUDE_CODE_PLUGIN_CACHE_DIR, if set

    @property
    def app_support(self) -> Path:
        return self.home / "Library" / "Application Support" / "Claude"

    @property
    def sessions(self) -> Path:
        return self.app_support / "local-agent-mode-sessions"

    @property
    def claude_dir(self) -> Path:
        return self.home / ".claude"


@dataclass
class Plugin:
    name: str
    where: str
    version: str
    source: str
    author: str
    hooks: str
    folder: Path
    mcp_servers: str = "none"
    folder_hash: str = ""
    used: str = "no"

    def row(self) -> list[str]:
        return [self.name, self.where, self.version, self.source, self.author, self.used,
                self.hooks, self.mcp_servers, self.folder_hash or "—"]


@dataclass
class Found:
    """Everything the check found, keyed as the document's tables are."""

    plugins: dict[tuple[str, str], Plugin] = field(default_factory=dict)
    plugin_skills: dict[str, list[tuple[str, Path, str]]] = field(default_factory=dict)
    user_skills: dict[str, Path] = field(default_factory=dict)
    versions: dict[str, str] = field(default_factory=dict)
    builtin: set[str] = field(default_factory=set)
    used: set[tuple[str, str]] = field(default_factory=set)
    folders_read: list[str] = field(default_factory=list)
    identifiers: set[str] = field(default_factory=set)
    duplicates: list[str] = field(default_factory=list)
    # Second and later installs of a plugin already found in the same place.
    extra_plugins: list["Plugin"] = field(default_factory=list)
    # The tools called on each MCP server named by an id, by that id.
    id_servers: dict[str, set[str]] = field(default_factory=dict)

    def add_plugin(self, plugin: "Plugin") -> None:
        """Keep a plugin; one already found under its name in its place is reported."""
        key = (plugin.where, plugin.name)
        if key in self.plugins:
            message = f"plugin installed more than once: {plugin.name} ({plugin.where})"
            if message not in self.duplicates:
                self.duplicates.append(message)
            self.extra_plugins.append(plugin)
            return
        self.plugins[key] = plugin

    def all_plugins(self) -> list["Plugin"]:
        return [p for _, p in sorted(self.plugins.items())] + self.extra_plugins


# ---------------------------------------------------------------- helpers


def shown(path: Path, context: Context) -> str:
    """A path as it may be printed: under the home folder as ~/..., ids masked."""
    try:
        text = str(path.relative_to(context.checkout))
    except ValueError:
        try:
            text = "~/" + str(path.relative_to(context.home))
        except ValueError:
            text = path.name
    text = UUID.sub("<id>", text)
    return re.sub(r"plugin_[A-Za-z0-9]+", "plugin_<id>", text)


def blob_shas(paths: list[Path], context: Context) -> list[str]:
    """The blob SHA git gives each file's contents, as recorded in a pin.

    Git computes them itself (`git hash-object --no-filters`), so they match
    what `git ls-tree` shows upstream, whatever hash the repository uses.
    """
    if not paths:
        return []
    if any("\n" in str(path) for path in paths):
        raise CantLook("a copied file's name holds a line break")
    result = subprocess.run(
        ["git", "hash-object", "--no-filters", "--stdin-paths"],
        input="".join(f"{path}\n" for path in paths),
        cwd=context.checkout, capture_output=True, text=True, check=False,
    )
    shas = result.stdout.split()
    if result.returncode != 0 or len(shas) != len(paths):
        raise CantLook("git couldn't hash the copied files")
    return shas


def folder_hash(folder: Path) -> str:
    """SHA-256 over every file's path and contents, in a fixed order.

    A symbolic link counts by where it points, and is never followed, so a
    link out of the folder can't pull other files in.
    """
    digest = hashlib.sha256()
    entries = []
    for dirpath, dirnames, filenames in os.walk(folder, followlinks=False):
        dirnames.sort()
        for name in filenames + [d for d in dirnames if (Path(dirpath) / d).is_symlink()]:
            if name in IGNORED_NAMES:
                continue
            entries.append(Path(dirpath) / name)
    for path in sorted(entries, key=lambda p: p.relative_to(folder).as_posix()):
        relative = path.relative_to(folder).as_posix()
        try:
            if path.is_symlink():
                content = b"link:" + os.readlink(path).encode()
            else:
                content = hashlib.sha256(path.read_bytes()).digest()
        except OSError as error:
            raise CantLook(f"can't read a file in a folder it hashes ({relative})") from error
        digest.update(relative.encode() + b"\0" + content + b"\n")
    return digest.hexdigest()


def load_json(path: Path, what: str, context: Context):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise CantLook(f"can't parse {what} ({shown(path, context)}): {type(error).__name__}") from error


def author_name(manifest: dict) -> str:
    """The author's name only: never an email address or other contact."""
    author = manifest.get("author")
    if isinstance(author, dict):
        author = author.get("name")
    if not isinstance(author, str) or not author.strip():
        return NONE_GIVEN
    name = EMAIL.sub("", author).strip(" ,;()")
    return name or NONE_GIVEN


def describe_hooks(hooks: object) -> list[str]:
    """`Event: command` for each command hook in a hooks.json-shaped object."""
    described = []
    if isinstance(hooks, dict) and isinstance(hooks.get("hooks"), dict):
        hooks = hooks["hooks"]
    if not isinstance(hooks, dict):
        return described
    for event, groups in hooks.items():
        for group in groups if isinstance(groups, list) else []:
            for hook in group.get("hooks", []) if isinstance(group, dict) else []:
                if isinstance(hook, dict):
                    described.append(f"{event}: {hook.get('command') or hook.get('type', '?')}")
    return sorted(described)


def describe_mcp_servers(servers: object) -> list[str]:
    """`name: command args` (or its address) for each server in an mcpServers-shaped object."""
    if isinstance(servers, dict) and isinstance(servers.get("mcpServers"), dict):
        servers = servers["mcpServers"]
    if not isinstance(servers, dict):
        return []
    described = []
    for name, server in servers.items():
        if isinstance(server, dict):
            run = server.get("command") or server.get("url") or server.get("type") or "?"
            args = server.get("args") if isinstance(server.get("args"), list) else []
            described.append(" ".join([f"{name}: {run}", *map(str, args)]))
        else:
            described.append(f"{name}: ?")
    return sorted(described)


def read_plugin(folder: Path, where: str, source: str, context: Context) -> Plugin:
    manifest_path = folder / ".claude-plugin" / "plugin.json"
    manifest = load_json(manifest_path, "a plugin manifest", context)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("name"), str):
        raise CantLook(f"a plugin manifest has no name ({shown(manifest_path, context)})")
    hooks: list[str] = []
    hooks_file = folder / "hooks" / "hooks.json"
    if hooks_file.is_file():
        hooks += describe_hooks(load_json(hooks_file, "a plugin's hooks.json", context))
    declared = manifest.get("hooks")
    if isinstance(declared, dict):
        hooks += describe_hooks(declared)
    elif declared:
        hooks.append(f"named in the manifest: {declared}")
    servers: list[str] = []
    servers_file = folder / ".mcp.json"
    if servers_file.is_file():
        servers += describe_mcp_servers(load_json(servers_file, "a plugin's .mcp.json", context))
    declared = manifest.get("mcpServers")
    if isinstance(declared, dict):
        servers += describe_mcp_servers(declared)
    elif declared:
        servers.append(f"named in the manifest: {declared}")
    repository = manifest.get("repository")
    if isinstance(repository, dict):
        repository = repository.get("url")
    plugin = Plugin(
        name=manifest["name"],
        where=where,
        version=str(manifest.get("version") or NONE_GIVEN),
        source=repository if isinstance(repository, str) and repository else source,
        author=author_name(manifest),
        hooks="; ".join(sorted(set(hooks))) or "none",
        folder=folder,
        mcp_servers="; ".join(sorted(set(servers))) or "none",
    )
    # Hooks and MCP servers run code from anywhere in the folder.
    if plugin.hooks != "none" or plugin.mcp_servers != "none":
        plugin.folder_hash = folder_hash(folder)
    return plugin


# ---------------------------------------------------------------- what is installed


def one_account_folder(parent: Path, context: Context) -> Path:
    """The single `<id>/<id>/` folder under `parent`; more or fewer can't be read."""
    if not parent.is_dir():
        raise CantLook(f"the desktop app's plugin place is missing ({shown(parent, context)})")
    found = [
        inner
        for outer in parent.iterdir()
        if outer.is_dir() and UUID.fullmatch(outer.name)
        for inner in outer.iterdir()
        if inner.is_dir() and UUID.fullmatch(inner.name)
    ]
    if len(found) != 1:
        raise CantLook(
            f"{shown(parent, context)} holds {len(found)} <id>/<id>/ folders, not one "
            "(signed in to more than one account?)"
        )
    return found[0]


def desktop_plugins(context: Context, found: Found) -> None:
    skills_account = one_account_folder(context.sessions / "skills-plugin", context)
    found.identifiers.update({skills_account.name, skills_account.parent.name})
    anthropic = read_plugin(skills_account, "desktop app", "built into the app", context)
    found.plugins[(anthropic.where, anthropic.name)] = anthropic
    skills_manifest = load_json(skills_account / "manifest.json", "the app's skills manifest", context)
    updated = {
        entry.get("name"): entry.get("updatedAt", "")
        for entry in (skills_manifest.get("skills", []) if isinstance(skills_manifest, dict) else [])
        if isinstance(entry, dict)
    }
    for skill in sorted((skills_account / "skills").glob("*/SKILL.md")):
        name = f"{anthropic.name}:{skill.parent.name}"
        stamp = str(updated.get(skill.parent.name) or NONE_GIVEN)[:10]
        found.plugin_skills.setdefault(name, []).append(("desktop app", skill.parent, stamp))

    sessions = context.sessions
    others = [p for p in sessions.iterdir() if p.is_dir() and UUID.fullmatch(p.name)] if sessions.is_dir() else []
    candidates = [inner for outer in others for inner in outer.iterdir()
                  if inner.is_dir() and UUID.fullmatch(inner.name) and (inner / "rpm").is_dir()]
    if len(candidates) != 1:
        raise CantLook(
            f"the desktop app's plugin place {shown(sessions, context)}/<id>/<id>/rpm/ "
            f"was found {len(candidates)} times, not once"
        )
    rpm = candidates[0] / "rpm"
    found.identifiers.update({candidates[0].name, candidates[0].parent.name})
    manifest = load_json(rpm / "manifest.json", "the app's plugin manifest", context)
    entries = {
        entry.get("id"): entry
        for entry in (manifest.get("plugins", []) if isinstance(manifest, dict) else [])
        if isinstance(entry, dict)
    }
    folders = sorted(p for p in rpm.glob("plugin_*") if (p / ".claude-plugin" / "plugin.json").is_file())
    if not folders:
        raise CantLook(f"no plugins in the desktop app's plugin place {shown(rpm, context)}")
    for folder in folders:
        entry = entries.get(folder.name, {})
        found.identifiers.add(folder.name)
        if entry.get("marketplaceId"):
            found.identifiers.add(str(entry["marketplaceId"]))
        source = entry.get("upstreamRepoUrl") or SOURCE_KINDS.get(entry.get("marketplaceKind"), NONE_GIVEN)
        plugin = read_plugin(folder, "desktop app", source, context)
        found.add_plugin(plugin)
        for skill in sorted((folder / "skills").glob("*/SKILL.md")):
            found.plugin_skills.setdefault(f"{plugin.name}:{skill.parent.name}", []).append(
                ("desktop app", skill.parent, str(entry.get("updatedAt") or NONE_GIVEN)[:10])
            )


def claude_code_plugins(context: Context, found: Found) -> None:
    root = context.plugin_root or (context.claude_dir / "plugins")
    record = root / "installed_plugins.json"
    if record.exists():
        data = load_json(record, "Claude Code's install record", context)
        plugins = data.get("plugins") if isinstance(data, dict) else None
        if not isinstance(plugins, dict):
            raise CantLook(f"can't parse Claude Code's install record ({shown(record, context)}): no plugins object")
        for plugin_id, installs in plugins.items():
            for install in installs if isinstance(installs, list) else [installs]:
                path = install.get("installPath") if isinstance(install, dict) else None
                if not isinstance(path, str):
                    raise CantLook(f"can't parse Claude Code's install record: {plugin_id} has no installPath")
                plugin = read_plugin(Path(path), "Claude Code install record", plugin_id.split("@", 1)[-1], context)
                found.add_plugin(plugin)
                for skill in sorted((Path(path) / "skills").glob("*/SKILL.md")):
                    found.plugin_skills.setdefault(f"{plugin.name}:{skill.parent.name}", []).append(
                        ("Claude Code plugin", skill.parent, NONE_GIVEN)
                    )
    # Claude Code's docs put synced plugins in ~/.claude/plugins/synced/
    # whatever CLAUDE_CODE_PLUGIN_CACHE_DIR says; spec 0002 puts them under
    # that folder when it is set. Both places are read, so either is seen.
    places = [context.claude_dir / "plugins" / "synced"]
    if context.plugin_root and (context.plugin_root / "synced").resolve() != places[0].resolve():
        places.append(context.plugin_root / "synced")
    for synced in (place for place in places if place.is_dir()):
        for folder in sorted(p for p in synced.iterdir() if p.is_dir()):
            plugin = read_plugin(folder, "synced", "synced from the account", context)
            found.add_plugin(plugin)
            for skill in sorted((folder / "skills").glob("*/SKILL.md")):
                found.plugin_skills.setdefault(f"{plugin.name}:{skill.parent.name}", []).append(
                    ("synced plugin", skill.parent, NONE_GIVEN)
                )


def user_skills(context: Context, found: Found) -> None:
    skills = context.claude_dir / "skills"
    if not skills.is_dir():
        return
    for skill in sorted(skills.glob("*/SKILL.md")) + sorted((skills / "synced").glob("*/SKILL.md")):
        synced = skill.parent.parent.name == "synced"
        name = skill.parent.name
        key = f"synced/{name}" if synced else name
        found.user_skills[key] = skill.parent
        qualified = f"anthropic-skills:{name}" if synced else name
        found.plugin_skills.setdefault(qualified, []).append(
            ("~/.claude/skills/" + key, skill.parent, NONE_GIVEN)
        )


def versions(context: Context, found: Found) -> None:
    plist = context.app_bundle / "Contents" / "Info.plist"
    try:
        with plist.open("rb") as stream:
            found.versions["Claude desktop app"] = str(plistlib.load(stream)["CFBundleShortVersionString"])
    except (OSError, KeyError, plistlib.InvalidFileException) as error:
        raise CantLook(f"can't read the desktop app's version: {type(error).__name__}") from error
    code = context.app_support / "claude-code"
    folders = sorted(p.name for p in code.iterdir() if p.is_dir()) if code.is_dir() else []
    if len(folders) != 1:
        raise CantLook(f"~/Library/Application Support/Claude/claude-code/ holds {len(folders)} version folders, not one")
    found.versions["Claude Code"] = folders[0]


def builtin_ids(context: Context, found: Found) -> None:
    data = load_json(context.home / ".claude.json", "~/.claude.json", context)
    usage = data.get("pluginUsage") if isinstance(data, dict) else None
    if not isinstance(usage, dict):
        raise CantLook("~/.claude.json has no pluginUsage")
    found.builtin = {key for key in usage if key.endswith("@builtin")}


# ---------------------------------------------------------------- what is used


def transcript_folder(path: Path) -> str:
    """The folder Claude Code names after a checkout's path."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(path))


def transcript_shown(path: Path, context: Context) -> str:
    """A transcript, named without its folder: that name spells out the user name."""
    try:
        inside = path.relative_to(context.claude_dir / "projects").parts[1:]
    except ValueError:
        inside = (path.name,)
    return "~/.claude/projects/<this checkout's folder>/" + UUID.sub("<id>", "/".join(inside))


def scrub(message: str, context: Context) -> str:
    """Mask the home folder, in either spelling, and any id, wherever they are."""
    message = message.replace(str(context.home), "~")
    message = message.replace(transcript_folder(context.home), "<home>")
    message = UUID.sub("<id>", message)
    return re.sub(r"plugin_[A-Za-z0-9]+", "plugin_<id>", message)


def worktrees(context: Context) -> list[Path]:
    result = subprocess.run(
        ["git", "worktree", "list", "--porcelain"],
        cwd=context.checkout, capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        raise CantLook("can't list this checkout's worktrees")
    return [Path(line[len("worktree "):]) for line in result.stdout.splitlines() if line.startswith("worktree ")]


# The kinds of name read from tool calls. Models, versions and effort
# levels are read from every entry, so they alone don't show that the
# transcripts' format is still one the check understands.
TOOL_KINDS = ("tool", "skill", "agent", "MCP server")


def names_in(entry: object, used: set[tuple[str, str]], id_servers: dict[str, set[str]]) -> None:
    message = entry.get("message") if isinstance(entry, dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(entry, dict):
        # Spec 0002, R8: the Claude Code version and effort level an entry
        # names, and the model an assistant entry names. `<synthetic>` is
        # what Claude Code writes for an entry no model made. An entry
        # without the field is left out, not an error.
        version = entry.get("version")
        if isinstance(version, str) and version:
            used.add(("Claude Code version", version))
        effort = entry.get("effort")
        if isinstance(effort, str) and effort:
            used.add(("effort level", effort))
        model = message.get("model") if isinstance(message, dict) else None
        if entry.get("type") == "assistant" and isinstance(model, str) and model and model != "<synthetic>":
            used.add(("model", model))
    for block in content if isinstance(content, list) else []:
        if not isinstance(block, dict) or block.get("type") != "tool_use":
            continue
        name = str(block.get("name", ""))
        tool_input = block.get("input") if isinstance(block.get("input"), dict) else {}
        if name.startswith("mcp__"):
            parts = name.split("__")
            server = parts[1]
            if UUID.search(server):
                # A connector can be named by an account's id: keep it out,
                # and tell such servers apart by the tools called on them.
                id_servers.setdefault(server, set()).add("__".join(parts[2:]) or "?")
            else:
                used.add(("MCP server", server))
            continue
        used.add(("tool", name))
        if name == "Skill":
            if isinstance(tool_input.get("skill"), str):
                used.add(("skill", tool_input["skill"]))
            else:
                # What it loaded can't be told: count the call by the shape
                # of its input, so a new shape shows as a new difference.
                keys = ", ".join(sorted(tool_input)) or "none"
                used.add(("skill", f"(a call naming no skill; input: {keys})"))
        if name in ("Agent", "Task"):
            used.add(("agent", str(tool_input.get("subagent_type") or "general-purpose")))


def read_transcript(path: Path, used: set[tuple[str, str]], id_servers: dict[str, set[str]],
                    context: Context) -> None:
    try:
        data = path.read_bytes()
    except OSError as error:
        raise CantLook(f"can't read a transcript ({transcript_shown(path, context)})") from error
    lines = data.split(b"\n")
    # The last piece is empty when the file ends in a line break; otherwise
    # it is a line still being written, maybe cut mid-character: skip it.
    lines.pop()
    for number, raw in enumerate(lines, 1):
        try:
            line = raw.decode("utf-8")
        except UnicodeDecodeError as error:
            raise CantLook(f"a transcript line isn't UTF-8 ({transcript_shown(path, context)}, line {number})") from error
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError as error:
            raise CantLook(f"a transcript line isn't JSON ({transcript_shown(path, context)}, line {number})") from error
        names_in(entry, used, id_servers)


def usage(context: Context, found: Found) -> None:
    projects = context.claude_dir / "projects"
    files = []
    for tree in worktrees(context):
        folder = projects / transcript_folder(tree)
        if folder.is_dir():
            # Named by the checkout it belongs to: the folder's own name
            # spells out the full path, user name and all.
            try:
                place = "~/" + str(tree.relative_to(context.home))
            except ValueError:
                place = tree.name
            found.folders_read.append(f"~/.claude/projects/, for {place}")
            files += sorted(folder.glob("*.jsonl")) + sorted(folder.glob("*/subagents/*.jsonl"))
    if not files:
        raise CantLook("no transcripts found for this checkout or its worktrees")
    for path in files:
        read_transcript(path, found.used, found.id_servers, context)
    for tools in found.id_servers.values():
        found.used.add(("MCP server", f"<id> ({', '.join(sorted(tools))})"))
    if not any(kind in TOOL_KINDS for kind, _ in found.used):
        # Transcripts there, but nothing in them read as a tool use: their
        # format has changed (ADR 0005), so nothing used could be counted.
        raise CantLook("the transcripts hold no tool use the check recognises: their format may have changed")


# ---------------------------------------------------------------- what is recorded


def tables(path: Path, context: Context) -> dict[str, list[list[str]]]:
    """Each table in `path` that follows a `<!-- check: NAME -->` line, by NAME."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't read {shown(path, context)}") from error
    found: dict[str, list[list[str]]] = {}
    marker = re.compile(r"^<!-- check: ([a-z-]+) -->$")
    for index, line in enumerate(lines):
        match = marker.match(line.strip())
        if not match:
            continue
        rows = []
        for row in lines[index + 1:]:
            if not row.startswith("|"):
                if rows or row.strip():
                    break
                continue
            cells = re.split(r"(?<!\\)\|", row.strip()[1:-1] if row.strip().endswith("|") else row.strip()[1:])
            rows.append([cell.strip().strip("`").replace("\\|", "|") for cell in cells])
        if len(rows) < 2:
            raise CantLook(f"the {match.group(1)} table in {shown(path, context)} can't be read")
        found[match.group(1)] = rows[2:]
    return found


def record_rows(record: Path, context: Context) -> dict[str, str]:
    """A pin record's table: copied-to path -> blob SHA."""
    try:
        text = record.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise CantLook(f"a record file is missing ({shown(record, context)})") from error
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't read {shown(record, context)}") from error
    rows = re.findall(r"^\| `[^`]+` \| `([^`]+)` \| `([0-9a-f]{40})` \|$", text, re.M)
    if not rows:
        raise CantLook(f"the table in {shown(record, context)} can't be read")
    if len({path for path, _ in rows}) != len(rows):
        raise CantLook(f"{shown(record, context)} lists a file twice")
    return dict(rows)


def vendor_records(context: Context) -> list[Path]:
    """Every pin record in vendor/claude/: those git tracks, and any others there.

    Taken from the records rather than the folders found, so a deleted
    folder can't take its own record out of the check.
    """
    vendor = context.checkout / VENDOR
    result = subprocess.run(
        ["git", "ls-files", "-z", "--", f"{VENDOR}/*.md"],
        cwd=context.checkout, capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        raise CantLook("git couldn't list the pin records")
    tracked = {context.checkout / name for name in result.stdout.split("\0") if name}
    present = set(vendor.glob("*.md")) if vendor.is_dir() else set()
    records = sorted(path for path in tracked | present if path.parent == vendor)
    if not records:
        raise CantLook(f"no record files in {VENDOR}")
    return records


def check_copies(context: Context, differences: list[str]) -> None:
    groups: list[tuple[Path, list[Path]]] = [
        (context.checkout / ".claude" / "skills", [context.checkout / SENIORGATE_RECORD]),
        (context.checkout / VENDOR, vendor_records(context)),
    ]
    for folder, records in groups:
        recorded: dict[str, str] = {}
        for record in records:
            recorded.update(record_rows(record, context))
        present = {
            p.relative_to(folder).as_posix()
            for p in (folder.rglob("*") if folder.is_dir() else [])
            if p.is_file() and p.name not in IGNORED_NAMES and p not in records
        }
        place = shown(folder, context)
        for name in sorted(set(recorded) - present):
            differences.append(f"copy missing: {place}/{name}")
        for name in sorted(present - set(recorded)):
            differences.append(f"copy not recorded: {place}/{name}")
        both = sorted(present & set(recorded))
        for name, sha in zip(both, blob_shas([folder / n for n in both], context)):
            if sha != recorded[name]:
                differences.append(f"copy changed: {place}/{name}")


def main_checkout(context: Context) -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=context.checkout, capture_output=True, text=True, check=False,
    )
    common = Path(result.stdout.strip())
    if result.returncode != 0 or common.name != ".git":
        raise CantLook("can't find the main checkout")
    return common.parent


def check_memory(context: Context, differences: list[str]) -> None:
    main = main_checkout(context)
    settings_path = main / ".claude" / "settings.local.json"
    wanted = str(main / ".claude" / "state" / "memory")
    settings = load_json(settings_path, "the local settings", context) if settings_path.exists() else {}
    if not isinstance(settings, dict) or settings.get("autoMemoryDirectory") != wanted:
        differences.append(
            "memory setting missing or wrong: run python3 scripts/setup-claude-memory.py"
        )


def compare(found: Found, recorded: dict[str, list[list[str]]], differences: list[str]) -> None:
    def table(name: str) -> list[list[str]]:
        if name not in recorded:
            raise CantLook(f"{DOCUMENT} has no {name} table")
        return recorded[name]

    differences.extend(found.duplicates)
    # A row pasted under the one it should have replaced would otherwise
    # pass unseen: the later one wins below.
    for name, width in (("installed-plugins", 2), ("used-skills", 2), ("user-skills", 1),
                        ("versions", 1), ("builtin-plugins", 1), ("used", 2)):
        keys = [tuple(row[:width]) for row in table(name) if row]
        for key in sorted({k for k in keys if keys.count(k) > 1}):
            differences.append(f"the record lists one row twice in {name}: {' | '.join(key)}")
    listed = {(row[1], row[0]): row for row in table("installed-plugins") if len(row) >= 9}
    for key, plugin in sorted(found.plugins.items()):
        row = listed.get(key)
        if row is None:
            differences.append(f"plugin installed but not recorded: {plugin.name} ({plugin.where})")
        elif row[:9] != plugin.row():
            fields = ["name", "where", "version", "source", "author", "used here", "hooks",
                      "MCP servers", "folder hash"]
            changed = [f for f, a, b in zip(fields, row, plugin.row()) if a != b]
            differences.append(f"plugin changed: {plugin.name} ({plugin.where}): {', '.join(changed)}")
    for key in sorted(set(listed) - set(found.plugins)):
        differences.append(f"plugin recorded but not installed: {key[1]} ({key[0]})")

    used_skill_rows = table("used-skills")
    if any(len(row) < 4 for row in used_skill_rows):
        raise CantLook("the used-skills table has a row with too few cells")
    hashed = {row[0] for row in used_skill_rows}
    for kind, name in sorted(found.used):
        if kind == "skill" and name in found.plugin_skills and name not in hashed:
            differences.append(f"used skill has no folder hash recorded: {name}")
    for name in sorted(hashed):
        places = found.plugin_skills.get(name, [])
        if not places:
            differences.append(f"used skill not found installed: {name}")
        elif len(places) > 1:
            differences.append(f"used skill found in {len(places)} places: {name}")
    for row in used_skill_rows:
        name, _where, stamp, digest = row[:4]
        places = found.plugin_skills.get(name, [])
        if len(places) != 1:
            continue
        if folder_hash(places[0][1]) != digest or places[0][2] != stamp:
            differences.append(f"used skill changed: {name}")

    listed_user = {row[0] for row in table("user-skills") if row}
    for name in sorted(set(found.user_skills) - listed_user):
        differences.append(f"skill in ~/.claude/skills not recorded: {name}")
    for row in table("user-skills"):
        if row and row[0] in found.user_skills and folder_hash(found.user_skills[row[0]]) != row[-1]:
            differences.append(f"skill in ~/.claude/skills changed: {row[0]}")
    for name in sorted(listed_user - set(found.user_skills)):
        differences.append(f"skill in ~/.claude/skills recorded but not there: {name}")

    listed_versions = {row[0]: row[1] for row in table("versions") if len(row) >= 2}
    for program, version in sorted(found.versions.items()):
        if listed_versions.get(program) != version:
            differences.append(f"version changed: {program} is {version}")

    listed_builtin = {row[0] for row in table("builtin-plugins") if row}
    for plugin_id in sorted(found.builtin - listed_builtin):
        differences.append(f"built-in plugin not recorded: {plugin_id}")

    listed_used = {(row[0], row[1]) for row in table("used") if len(row) >= 2}
    for kind, name in sorted(found.used - listed_used):
        differences.append(f"used but not recorded: {kind} {name}")


# ---------------------------------------------------------------- running it


def gather(context: Context) -> Found:
    if context.platform != "darwin":
        raise CantLook("this check reads the Claude desktop app's folders, which it knows only on macOS")
    found = Found()
    desktop_plugins(context, found)
    claude_code_plugins(context, found)
    user_skills(context, found)
    versions(context, found)
    builtin_ids(context, found)
    usage(context, found)
    for plugin in found.all_plugins():
        plugin.used = "yes" if any(
            (kind in ("skill", "agent") and name.startswith(f"{plugin.name}:"))
            or (kind == "MCP server" and name.startswith(f"plugin_{plugin.name}_"))
            for kind, name in found.used
        ) else "no"
    return found


def safe(line: str, found: Found) -> str:
    """Mask any account identifier that reached a line of output."""
    for identifier in found.identifiers:
        line = line.replace(identifier, "<id>")
    return line


def table_row(cells: list[str]) -> str:
    """A table row, each `|` in a cell escaped as `\\|` (GitHub shows it as `|`)."""
    return "| " + " | ".join(cell.replace("|", "\\|") for cell in cells) + " |"


def listing(found: Found) -> list[str]:
    out = ["installed-plugins:"]
    out += [table_row(p.row()) for p in found.all_plugins()]
    out.append("used-skills (each skill used here that loads from an installed plugin):")
    for name, places in sorted(found.plugin_skills.items()):
        if any(kind == "skill" and used == name for kind, used in found.used):
            for where, folder, stamp in places:
                out.append(table_row([name, where, stamp, folder_hash(folder)]))
    out.append("user-skills:")
    out += [table_row([name, folder_hash(path)]) for name, path in sorted(found.user_skills.items())]
    out.append("versions:")
    out += [table_row([program, version]) for program, version in sorted(found.versions.items())]
    out.append("builtin-plugins:")
    out += [table_row([plugin_id]) for plugin_id in sorted(found.builtin)]
    out.append("used:")
    out += [table_row([kind, name]) for kind, name in sorted(found.used)]
    return out


def run(context: Context, list_only: bool = False) -> tuple[int, list[str]]:
    """Run the check; return its exit status and the lines it prints."""
    try:
        found = gather(context)
        if list_only:
            return 0, [safe(line, found) for line in listing(found)]
        differences: list[str] = []
        check_copies(context, differences)
        check_memory(context, differences)
        compare(found, tables(context.checkout / DOCUMENT, context), differences)
    except CantLook as error:
        # Every message names its paths safely; this is a second guard.
        return 2, [scrub(f"can't look: {error}", context)]
    out = [f"read transcripts in {folder}" for folder in found.folders_read]
    out += [f"difference: {line}" for line in differences]
    out.append(f"{len(differences)} difference(s)" if differences else "no differences")
    return (1 if differences else 0), [safe(line, found) for line in out]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true", help="print what was found, as table rows")
    arguments = parser.parse_args()
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False)
    if top.returncode != 0:
        print("can't look: not in a git checkout", file=sys.stderr)
        return 2
    plugin_root = os.environ.get("CLAUDE_CODE_PLUGIN_CACHE_DIR")
    context = Context(
        checkout=Path(top.stdout.strip()),
        home=Path.home(),
        plugin_root=Path(plugin_root).expanduser() if plugin_root else None,
    )
    try:
        status, lines = run(context, list_only=arguments.list)
    except Exception as error:  # any failure at all means the check didn't look
        # Only the error's type: its text can hold a path with the user name.
        print(f"can't look: the check failed unexpectedly ({type(error).__name__})", file=sys.stderr)
        return 2
    stream = sys.stderr if status == 2 else sys.stdout
    for line in lines:
        print(line, file=stream)
    return status


if __name__ == "__main__":
    sys.exit(main())
