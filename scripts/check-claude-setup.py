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
  used here, by a hash of its own folder, with a row for each place it is
  found; a used skill found in more than one place counts as one when every
  copy is identical, and is a difference when they differ, since a
  transcript can't say which one loaded (until 2026-12-10 it was a
  difference either way);
- each place Claude Code reads commands from for a session in the main
  checkout (`~/.claude/commands/`, the checkout's `.claude/commands/`, the
  managed settings folder's, and each added directory's), whether it is
  there, and each command in it, named as Claude Code names it, by the
  SHA-256 of its file;
- the desktop app's version, and Claude Code's: the version the newest
  transcript entry names;
- the ids of the plugins built into the app (`~/.claude.json`'s
  `pluginUsage`, read for that key only);
- the skills, agents, MCP servers and tools used in this repository's
  sessions, from Claude Code's transcripts for this checkout and each of
  its worktrees, subagents' included, and the skills and commands a user
  started by typing their names;
- `autoMemoryDirectory` in the main checkout's `.claude/settings.local.json`,
  which names the state root's `memory/` (spec 0013, R4); a state root that
  isn't there is "can't look";
- every script under the main checkout's `.claude/` and in the state root
  (a file named `*.sh`, `*.py` and the like, or starting `#!`), against the
  record's table of local scripts, outside `.claude/skills/`,
  `.claude/worktrees/` and any `samples/` folder; and each row's reason:
  a TODO.md item still in TODO.md, a pull request still in the state
  root's `pull-requests.tsv`, or `spec 0014, Rollout step 3` (spec 0014,
  R12). Until 2026-12-11 scripts kept locally weren't looked for, and the
  work ran about a hundred no review had read (ADR 0024).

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
import datetime
import hashlib
import json
import os
import plistlib
import re
import stat
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

DOCUMENT = "docs/claude-code-setup.md"
SENIORGATE_RECORD = ".claude/skills/SENIORGATE.md"
VENDOR = "vendor/claude"
NONE_GIVEN = "none given"
IGNORED_NAMES = {".DS_Store"}
# What counts as a script when looking for local ones (spec 0014, R1 and R12):
# a file whose name ends so, or whose first bytes are `#!`.
SCRIPT_SUFFIXES = (".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1")
# The reasons a row of the local-scripts table may give (spec 0014, R12).
ROLLOUT_STEP_3 = "spec 0014, Rollout step 3"
OPEN_PR = re.compile(r"open pull request #([1-9][0-9]*)")
TODO_ITEM = re.compile(r"T[1-9][0-9]*")
UUID = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
EMAIL = re.compile(r"\s*<?[\w.+-]+@[\w.-]+>?")
# Where Claude Code 2.1.337 keeps managed settings on macOS; its commands
# are in `.claude/commands/` below it.
MANAGED_FOLDER = Path("/Library/Application Support/ClaudeCode")
# A typed name: what Claude Code records in the user's entry when a user
# types `/name`. Its own commands begin with the `command-name` tag; a
# skill or a plugin's command begins with `command-message`, then that tag.
TYPED = re.compile(
    r"^(?:<command-message>[^<]*</command-message>\s*)?<command-name>/([^<]+)</command-name>"
)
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
    managed: Path = MANAGED_FOLDER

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
    # The skills in the repository's own .claude/skills/ (SeniorGate's).
    repo_skills: set[str] = field(default_factory=set)
    # Each place Claude Code reads commands from, by label: there or not.
    command_places: dict[str, bool] = field(default_factory=dict)
    # Each command found: (name, place label, path below the place, SHA-256).
    commands: list[tuple[str, str, str, str]] = field(default_factory=list)
    # The names users typed (`/name`, without the `/`).
    typed: set[str] = field(default_factory=set)
    # Typed names that match nothing installed, for the record to decide.
    typed_unmatched: set[str] = field(default_factory=set)
    # Typed names that match more than one thing, as differences.
    typed_problems: list[str] = field(default_factory=list)
    # The latest transcript entry naming a version: (its time, versions named then).
    latest_version: tuple[datetime.datetime, set[str]] | None = None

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


def kind_of(path: Path) -> str | None:
    """What a path is, following links: "folder", "file" or "other"; None when it isn't there.

    Decided by `os.lstat` and `os.stat` and the exception each raises, not
    by `pathlib`'s checks, which from Python 3.14 read a path below a folder
    that can't be entered as not there. Only `FileNotFoundError` and
    `NotADirectoryError` mean the path isn't there; any other `OSError` is
    raised for the caller to report as "couldn't look". A link that points
    nowhere is "other".
    """
    try:
        os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return None
    try:
        mode = os.stat(path).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return "other"
    if stat.S_ISDIR(mode):
        return "folder"
    return "file" if stat.S_ISREG(mode) else "other"


def folder_hash(folder: Path) -> str:
    """SHA-256 over every file's path and contents, in a fixed order.

    A symbolic link counts by where it points, and is never followed, so a
    link out of the folder can't pull other files in. The folder itself may
    be a link to a folder, as Claude Code loads a skill reached that way:
    its target is hashed. A path that isn't a folder can't be hashed this
    way: walking it would find nothing, and the hash of nothing would pass
    whatever the path held. Nor can a folder in it that can't be listed, the
    top one or one below: `os.walk` without an error handler skips it and
    says nothing, so the hash would leave it out (spec 0002, R5).
    """
    try:
        kind = kind_of(folder)
    except OSError as error:
        raise CantLook(f"can't look at {folder.name} to hash it: {type(error).__name__}") from error
    if kind != "folder":
        raise CantLook(f"can't hash {folder.name} as a folder: it isn't one")
    def fail(error: OSError) -> None:
        below = Path(error.filename).relative_to(folder).as_posix() if error.filename else "?"
        raise CantLook(f"can't list a folder in {folder.name} to hash it ({below}): "
                       f"{type(error).__name__}") from error

    digest = hashlib.sha256()
    entries = []
    for dirpath, dirnames, filenames in os.walk(folder, followlinks=False, onerror=fail):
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


def file_hash(path: Path) -> str:
    """The SHA-256 of one file's contents, as `shasum -a 256` gives it."""
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError as error:
        raise CantLook(f"can't read a file it hashes ({path.name})") from error


def item_hash(path: Path) -> str:
    """A skill's folder hash, or, for a command (a single file), its file's SHA-256."""
    return file_hash(path) if path.suffix == ".md" and not path.is_dir() else folder_hash(path)


def load_json(path: Path, what: str, context: Context):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise CantLook(f"can't parse {what} ({shown(path, context)}): {type(error).__name__}") from error


def manifest_entries(path: Path, list_key: str, key: str, what: str, context: Context) -> dict[str, dict]:
    """A manifest's entries, by `key`: the shape the check reads, or it can't look.

    The manifest must be an object whose entries are a list under
    `list_key`, each an object, no two with one `key`. Read any other way, a
    manifest whose shape Claude changed would give no entries, and every
    date taken from it would read "none given" unseen (spec 0002, R1, F30;
    T170). An entry without the key matches nothing and is passed over.
    """
    manifest = load_json(path, what, context)
    entries = manifest.get(list_key) if isinstance(manifest, dict) else None
    if not isinstance(entries, list) or not all(isinstance(entry, dict) for entry in entries):
        raise CantLook(f"{what} isn't the shape the check reads ({shown(path, context)})")
    by_key: dict[str, dict] = {}
    for entry in entries:
        value = entry.get(key)
        if not isinstance(value, str):
            continue
        if value in by_key:
            raise CantLook(f"{what} lists one {key} twice ({shown(path, context)})")
        by_key[value] = entry
    return by_key


def updated(entry: dict | None) -> str:
    """The date an entry of a manifest gives (`updatedAt`), or "none given"."""
    return str((entry or {}).get("updatedAt") or NONE_GIVEN)[:10]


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
        try:
            plugin.folder_hash = folder_hash(folder)
        except CantLook as error:
            raise CantLook(f"can't hash plugin {plugin.name} ({where}): {error}") from error
    return plugin


# ---------------------------------------------------------------- what is installed


def user_skill_hash(key: str, found: Found) -> str:
    """The folder hash of a skill in ~/.claude/skills, named by its key in "can't look"."""
    try:
        return folder_hash(found.user_skills[key])
    except CantLook as error:
        raise CantLook(f"can't hash ~/.claude/skills/{key}: {error}") from error


def kind_here(path: Path, context: Context) -> str | None:
    """`kind_of`, with anything that stops it looking reported as "can't look"."""
    try:
        return kind_of(path)
    except OSError as error:
        raise CantLook(f"can't look at {shown(path, context)}: {type(error).__name__}") from error


def listed(folder: Path, context: Context) -> list[Path]:
    """Every entry in a folder, sorted; none when the folder isn't there.

    Listed with `os.scandir`, never `glob()`, which finds nothing in a
    folder it can't list and says nothing (T171).
    """
    kind = kind_here(folder, context)
    if kind is None:
        return []
    if kind != "folder":
        raise CantLook(f"{shown(folder, context)} isn't a folder")
    try:
        with os.scandir(folder) as entries:
            return sorted(folder / entry.name for entry in entries)
    except OSError as error:
        raise CantLook(f"can't list {shown(folder, context)}/: {type(error).__name__}") from error


def skill_folders(folder: Path, context: Context) -> list[Path]:
    """The folders in `folder` that hold a `SKILL.md`, as `*/SKILL.md` matches them."""
    return [entry for entry in listed(folder, context) if kind_here(entry / "SKILL.md", context) is not None]


def plugin_items(plugin: Plugin, folder: Path, where: str, stamp: str, found: Found,
                 context: Context, skills: bool = True) -> None:
    """A plugin's skills (`skills/<name>/SKILL.md`) and commands (`commands/<name>.md`).

    Both are keyed `<plugin>:<name>`: a session lists a plugin's commands
    among its skills, and a user starts either by typing that name.
    """
    items = skill_folders(folder / "skills", context) if skills else []
    items += [entry for entry in listed(folder / "commands", context)
              if entry.name.endswith(".md") and kind_here(entry, context) == "file"]
    for item in items:
        name = item.name[:-3] if item.suffix == ".md" and item.is_file() else item.name
        found.plugin_skills.setdefault(f"{plugin.name}:{name}", []).append((where, item, stamp))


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
    dates = manifest_entries(skills_account / "manifest.json", "skills", "name",
                             "the app's skills manifest", context)
    for skill in skill_folders(skills_account / "skills", context):
        name = f"{anthropic.name}:{skill.name}"
        found.plugin_skills.setdefault(name, []).append(("desktop app", skill, updated(dates.get(skill.name))))
    plugin_items(anthropic, skills_account, "desktop app", NONE_GIVEN, found, context, skills=False)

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
    entries = manifest_entries(rpm / "manifest.json", "plugins", "id", "the app's plugin manifest", context)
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
        plugin_items(plugin, folder, "desktop app", updated(entry), found, context)


# The folder a Claude Code run apart from the desktop app syncs the account
# into, under each `synced/` folder, and the file it leaves beside it.
SYNCED_ACCOUNT = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
                            r"_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
# The entries in an account folder that are neither plugins nor skills, as
# Claude Code 2.1.341 wrote them on 2026-12-10, and the `.DS_Store` Finder
# leaves in a folder it has shown (left out of folder hashes too).
SYNCED_BOOKKEEPING = {
    "plugins": {".staging", ".last-complete-round", "manifest.json", ".marketplaces.json", ".DS_Store"},
    "skills": {".staging", ".last-complete-round", "manifest.json", ".DS_Store"},
}


def folder_there(folder: Path, context: Context) -> bool:
    """Whether a folder the check reads (`~/.claude/skills/`, a `synced/`) is there.

    Decided by `kind_of`, not `Path.is_dir()`, which reads a folder below
    one that can't be searched as not there. Not there is False; there but
    not a folder, or not to be looked at, can't be looked at.
    """
    try:
        kind = kind_of(folder)
    except OSError as error:
        raise CantLook(f"can't look at {shown(folder, context)}: {type(error).__name__}") from error
    if kind is None:
        return False
    if kind != "folder":
        raise CantLook(f"{shown(folder, context)} isn't a folder")
    return True


def synced_folders(synced: Path, kind: str, context: Context, found: Found) -> list[tuple[Path, Path | None]]:
    """Each plugin or skill folder Claude Code synced from the account into `synced`,
    with the account folder it is in (None in the documented layout).

    Two layouts are read. Claude Code's docs put each plugin or skill
    straight under `synced/`; Claude Code 2.1.341 puts them one level down,
    in a folder named `<account>_<organization>`, with a `.bucket-` file of
    the same name beside it and its own bookkeeping inside. Every account
    folder is read. Any other entry can't be placed, so the check can't look
    rather than pass it unread.
    """
    marker = ".claude-plugin/plugin.json" if kind == "plugins" else "SKILL.md"

    def entries(folder: Path) -> list[Path]:
        try:
            return sorted(folder.iterdir())
        except OSError as error:
            raise CantLook(f"can't list {shown(folder, context)}/: {type(error).__name__}") from error

    folders: list[tuple[Path, Path | None]] = []
    for entry in entries(synced):
        if entry.name == ".DS_Store" and entry.is_file():
            continue
        if entry.name.startswith(".bucket-") and SYNCED_ACCOUNT.fullmatch(entry.name[8:]) and entry.is_file():
            found.identifiers.update(entry.name[8:].split("_"))
            continue
        if entry.is_dir() and SYNCED_ACCOUNT.fullmatch(entry.name):
            found.identifiers.update(entry.name.split("_"))
            siblings = {e.name for e in entries(entry) if e.is_dir()}
            for inner in entries(entry):
                if inner.name in SYNCED_BOOKKEEPING[kind]:
                    continue
                if (kind == "plugins" and inner.is_file() and inner.name.endswith(".meta.json")
                        and inner.name[:-10] in siblings):
                    continue
                if not inner.is_dir():
                    raise CantLook(f"an entry in {shown(entry, context)}/ is neither a {kind[:-1]} "
                                   "nor one Claude Code is known to keep there")
                if kind == "skills" and not (inner / marker).is_file():
                    raise CantLook(f"a folder in {shown(entry, context)}/ holds no SKILL.md")
                folders.append((inner, entry))
            continue
        if entry.is_dir() and (entry / marker).is_file():
            folders.append((entry, None))
            continue
        if kind == "plugins" and entry.is_dir():
            folders.append((entry, None))  # read_plugin says it can't look, naming the manifest
            continue
        raise CantLook(f"an entry in {shown(synced, context)}/ is neither a {kind[:-1]}, an account "
                       "folder nor one Claude Code is known to keep there")
    return folders


def synced_dates(account: Path | None, kind: str, context: Context) -> dict[str, dict]:
    """The entries of an account folder's `manifest.json`, by the folder each names.

    None to read in the documented layout, which has no manifest, or when
    the manifest isn't there: every date there is "none given". A manifest
    that is there is read only in the shape the check knows (spec 0002, R1,
    F30).
    """
    if account is None:
        return {}
    path = account / "manifest.json"
    if kind_here(path, context) is None:
        return {}
    return manifest_entries(path, kind, "name", f"a synced {kind[:-1]}s manifest", context)


def claude_code_plugins(context: Context, found: Found) -> None:
    root = context.plugin_root or (context.claude_dir / "plugins")
    record = root / "installed_plugins.json"
    # kind_here, not Path.exists(), which raises PermissionError below a folder
    # that can't be entered before Python 3.14 and reads it as not there from it.
    if kind_here(record, context) is not None:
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
                plugin_items(plugin, Path(path), "Claude Code plugin", NONE_GIVEN, found, context)
    # Claude Code's docs put synced plugins in ~/.claude/plugins/synced/
    # whatever CLAUDE_CODE_PLUGIN_CACHE_DIR says; spec 0002 puts them under
    # that folder when it is set. Both places are read, so either is seen.
    places = [context.claude_dir / "plugins" / "synced"]
    if context.plugin_root and (context.plugin_root / "synced").resolve() != places[0].resolve():
        places.append(context.plugin_root / "synced")
    for synced in (place for place in places if folder_there(place, context)):
        dates: dict[Path | None, dict[str, dict]] = {}
        for folder, account in synced_folders(synced, "plugins", context, found):
            if account not in dates:
                dates[account] = synced_dates(account, "plugins", context)
            plugin = read_plugin(folder, "synced", "synced from the account", context)
            found.add_plugin(plugin)
            plugin_items(plugin, folder, "synced plugin", updated(dates[account].get(folder.name)), found, context)


def user_skills(context: Context, found: Found) -> None:
    skills = context.claude_dir / "skills"
    if not folder_there(skills, context):
        return
    # Listed with os.scandir, not glob(), which finds nothing and says
    # nothing in a folder that can be entered but not listed.
    try:
        with os.scandir(skills) as listing:
            names = sorted(entry.name for entry in listing)
    except OSError as error:
        raise CantLook(f"can't list {shown(skills, context)}/: {type(error).__name__}") from error
    # Each skill: its folder, whether it is synced, and its date.
    own: list[tuple[Path, bool, str]] = []
    for name in names:
        try:
            if kind_of(skills / name / "SKILL.md") is not None:
                own.append((skills / name, False, NONE_GIVEN))
        except OSError as error:
            raise CantLook(f"can't look in {shown(skills / name, context)}/: {type(error).__name__}") from error
    synced = skills / "synced"
    if folder_there(synced, context):
        dates: dict[Path | None, dict[str, dict]] = {}
        for folder, account in synced_folders(synced, "skills", context, found):
            if account not in dates:
                dates[account] = synced_dates(account, "skills", context)
            own.append((folder, True, updated(dates[account].get(folder.name))))
    for folder, is_synced, stamp in own:
        name = folder.name
        key = f"synced/{name}" if is_synced else name
        if key in found.user_skills:
            # Synced into two places: keep both apart, never merge.
            if folder.parent == synced or found.user_skills[key].parent == synced:
                message = f"skill synced both straight under synced/ and in an account folder: {key}"
            else:
                message = f"skill synced into more than one account folder: {key}"
            if message not in found.duplicates:
                found.duplicates.append(message)
            continue
        found.user_skills[key] = folder
        qualified = f"anthropic-skills:{name}" if is_synced else name
        found.plugin_skills.setdefault(qualified, []).append(("~/.claude/skills/" + key, folder, stamp))


def repo_skills(context: Context, found: Found) -> None:
    """The skills in the repository's own `.claude/skills/`, which a user can type."""
    folder = context.checkout / ".claude" / "skills"
    # skill_folders, not glob() and is_dir(), which raise or say nothing for a
    # folder that can't be entered, depending on the Python version.
    found.repo_skills = {s.name for s in skill_folders(folder, context)}


def managed_drop_ins(context: Context) -> list[Path]:
    """The managed settings drop-ins, in the order Claude Code 2.1.337 reads them.

    Read in its binary: after `managed-settings.json`, each entry of the
    managed folder's `managed-settings.d/` that is a file or a link, whose
    name ends `.json` and doesn't start with `.`, sorted by name; a folder
    that isn't there (or isn't a folder) holds none.
    """
    folder = context.managed / "managed-settings.d"
    try:
        entries = list(os.scandir(folder))
    except (FileNotFoundError, NotADirectoryError):
        return []
    except OSError as error:
        raise CantLook(f"can't list the managed settings drop-ins: {type(error).__name__}") from error
    names = sorted(entry.name for entry in entries
                   if (entry.is_file(follow_symlinks=False) or entry.is_symlink())
                   and entry.name.endswith(".json") and not entry.name.startswith("."))
    return [folder / name for name in names]


def added_directories(context: Context, main: Path) -> list[Path]:
    """The folders `permissions.additionalDirectories` adds, in the settings a session here reads."""
    settings = [
        context.claude_dir / "settings.json",
        main / ".claude" / "settings.json",
        main / ".claude" / "settings.local.json",
        context.managed / "managed-settings.json",
        *managed_drop_ins(context),
    ]
    added: list[Path] = []
    for path in settings:
        try:
            kind = kind_of(path)
        except OSError as error:
            raise CantLook(f"can't look at a settings file ({shown(path, context)}): "
                           f"{type(error).__name__}") from error
        if kind != "file":
            continue
        data = load_json(path, "a settings file", context)
        permissions = data.get("permissions") if isinstance(data, dict) else None
        listed = permissions.get("additionalDirectories") if isinstance(permissions, dict) else None
        if listed is None:
            continue
        if not isinstance(listed, list) or not all(isinstance(entry, str) for entry in listed):
            raise CantLook(f"can't parse a settings file ({shown(path, context)}): additionalDirectories")
        for entry in listed:
            folder = Path(entry)
            if entry == "~" or entry.startswith("~/"):
                folder = context.home / entry[2:]
            elif not folder.is_absolute():
                folder = main / folder
            if folder not in added:
                added.append(folder)
    return added


def command_places(context: Context) -> list[tuple[str, Path]]:
    """Each place Claude Code 2.1.337 reads commands from for a session in the main checkout.

    Read in its binary (spec 0002, What it relies on): `~/.claude/commands/`;
    the `.claude/commands/` of the session's folder and each folder above
    it, stopping before the home folder and after the git top level, which
    for the main checkout is the checkout itself; its managed settings
    folder's; and each added directory's. Each is labelled, never named by
    an absolute path.
    """
    main = main_checkout(context)
    places = [
        ("user", context.claude_dir / "commands"),
        ("project", main / ".claude" / "commands"),
        ("managed", context.managed / ".claude" / "commands"),
    ]
    places += [(f"added: {shown(folder, context)}", folder / ".claude" / "commands")
               for folder in added_directories(context, main)]
    return places


def commands_in(label: str, folder: Path) -> list[tuple[str, str, Path]]:
    """Each command in one place: (its name, its path below the place, the file).

    Named as Claude Code 2.1.337 names them: every `.md` file below the
    folder, folders joined with `:` (`sub/x.md` is `sub:x`), except that a
    folder holding a `SKILL.md` (in any case) gives that file in place of
    its other `.md` files, named after the folder. The rule is per folder:
    its subfolders still load (`foo/deeper/x.md` beside `foo/SKILL.md` is
    `foo:deeper:x`), and a `SKILL.md` at the top of the place is named
    after the place's own folder, as Claude Code's loader groups files by
    their own folder. Links are followed, as Claude Code follows them.
    """
    def fail(error: OSError) -> None:
        raise CantLook(f"can't read the {label} commands folder") from error

    found: list[tuple[str, str, Path]] = []
    seen: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(folder, followlinks=True, onerror=fail):
        here = Path(dirpath)
        real = os.path.realpath(here)
        if real in seen:
            dirnames[:] = []
            continue
        seen.add(real)
        dirnames.sort()
        parts = here.relative_to(folder).parts
        skill = sorted(name for name in filenames if name.lower() == "skill.md")
        if skill:
            found.append((":".join(parts) if parts else folder.name,
                          (here / skill[0]).relative_to(folder).as_posix(), here / skill[0]))
            continue
        for name in sorted(filenames):
            if name.endswith(".md"):
                found.append((":".join([*parts, name[:-3]]), (here / name).relative_to(folder).as_posix(),
                              here / name))
    return found


def commands(context: Context, found: Found) -> None:
    for label, folder in command_places(context):
        if label in found.command_places:
            # Two folders shown alike (an added folder outside the home folder
            # and the checkout is shown by its last name only): one would hide
            # the other, and naming either in full would print a path.
            raise CantLook(f"two command places are both shown as \"{label}\"")
        try:
            kind = kind_of(folder)
        except OSError as error:
            raise CantLook(f"can't look at the {label} commands folder: {type(error).__name__}") from error
        present = kind is not None
        if present and kind != "folder":
            raise CantLook(f"the {label} commands folder isn't a folder")
        found.command_places[label] = present
        for name, relative, path in commands_in(label, folder) if present else []:
            try:
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
            except OSError as error:
                raise CantLook(f"can't read a command in the {label} commands folder") from error
            found.commands.append((name, label, relative, digest))


def resolve_typed(found: Found, bundled: set[str]) -> None:
    """Count each typed name as the skill, command or MCP server it starts (T98, T140)."""
    # Each skill a typed name could start, with where it comes from: the same
    # name in two places (the repository's and a user copy, or a bundled skill
    # and a user copy) is two skills, since a transcript can't tell which ran.
    pool = [(name, "installed") for name in found.plugin_skills]
    pool += [(name, "repository") for name in found.repo_skills]
    pool += [(name, "bundled") for name in bundled]
    for typed in sorted(found.typed):
        if typed.startswith("mcp__"):
            continue  # counted with the tool calls, in usage()
        matches = [(name, source) for name, source in pool if name == typed]
        if not matches:
            matches = [(name, source) for name, source in pool if name.rsplit(":", 1)[-1] == typed]
        skills = [name for name, _ in matches]
        named = sorted({label for name, label, _, _ in found.commands if name == typed})
        if skills and named:
            found.typed_problems.append(f"typed name matches a command and a skill: /{typed}")
        elif len(skills) > 1:
            shown_as = sorted(f"{name} ({source})" if skills.count(name) > 1 else name for name, source in matches)
            found.typed_problems.append(f"typed name matches {len(skills)} skills: /{typed} ({', '.join(shown_as)})")
        elif skills:
            found.used.add(("skill", skills[0]))
        elif named:
            found.used.add(("command", typed))
        else:
            found.typed_unmatched.add(typed)


def versions(context: Context, found: Found) -> None:
    plist = context.app_bundle / "Contents" / "Info.plist"
    try:
        with plist.open("rb") as stream:
            found.versions["Claude desktop app"] = str(plistlib.load(stream)["CFBundleShortVersionString"])
    except (OSError, KeyError, plistlib.InvalidFileException) as error:
        raise CantLook(f"can't read the desktop app's version: {type(error).__name__}") from error


def claude_code_version(found: Found) -> None:
    """The version the newest transcript entry naming one names (spec 0002, R5, T99).

    The app keeps more than one Claude Code folder (`claude-code/`,
    `claude-code-vm/`, `claude-code-fixed/`), and `claude-code/` holds two
    version folders for a while after an update, so no folder says which
    Claude Code sessions ran; the transcripts do.
    """
    if found.latest_version is None:
        raise CantLook("no transcript entry names both a version and a timestamp")
    _, named = found.latest_version
    if len(named) != 1:
        raise CantLook("the newest transcript entries share one timestamp but name different Claude Code versions")
    found.versions["Claude Code"] = next(iter(named))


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


def typed_name(entry: dict) -> str | None:
    """The name a user typed (`/name`), when this entry records one, without its `/`.

    Claude Code 2.1.337 records it in an entry of type `user`, marked
    neither `isMeta` nor `isCompactSummary`, whose content begins with the
    `command-name` tag, or with the `command-message` tag and then that
    one. Its own reader also takes a list whose first text block begins so.
    Other `user` entries (task notifications, compaction summaries, a
    subagent's prompt, pasted text) and other kinds of entry can quote the
    tag; none of those is read.
    """
    if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isCompactSummary"):
        return None
    message = entry.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, list):
        texts = [b for b in content if isinstance(b, dict) and b.get("type") == "text"]
        content = texts[0].get("text") if texts else None
    match = TYPED.match(content) if isinstance(content, str) else None
    return match.group(1).strip() if match else None


def entry_time(entry: dict, version: str) -> datetime.datetime | None:
    stamp = entry.get("timestamp")
    if not isinstance(stamp, str) or not stamp:
        return None
    try:
        when = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError as error:
        raise CantLook(f"a transcript entry naming version {version} has a timestamp that can't be read") from error
    return when if when.tzinfo else when.replace(tzinfo=datetime.timezone.utc)


def names_in(entry: object, found: Found) -> None:
    used, id_servers = found.used, found.id_servers
    message = entry.get("message") if isinstance(entry, dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(entry, dict):
        typed = typed_name(entry)
        if typed:
            found.typed.add(typed)
        # Spec 0002, R8: the Claude Code version and effort level an entry
        # names, and the model an assistant entry names. `<synthetic>` is
        # what Claude Code writes for an entry no model made. An entry
        # without the field is left out, not an error.
        version = entry.get("version")
        if isinstance(version, str) and version:
            used.add(("Claude Code version", version))
            # Spec 0002, R5 (T99): the newest entry naming a version and a
            # time names the Claude Code the newest session ran.
            when = entry_time(entry, version)
            latest = found.latest_version
            if when is not None and (latest is None or when > latest[0]):
                found.latest_version = (when, {version})
            elif when is not None and when == latest[0]:
                latest[1].add(version)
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


def read_transcript(path: Path, found: Found, context: Context) -> None:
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
        names_in(entry, found)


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
        read_transcript(path, found, context)
    for typed in found.typed:
        if typed.startswith("mcp__"):
            # A typed MCP prompt, `/mcp__<server>__<prompt>`: that server
            # used, told apart by the prompt's name as by a tool's.
            parts = typed.split("__")
            server = parts[1] if len(parts) > 1 else ""
            if UUID.search(server):
                found.id_servers.setdefault(server, set()).add("__".join(parts[2:]) or "?")
            else:
                found.used.add(("MCP server", server))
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


def files_below(folder: Path, context: Context) -> list[Path]:
    """Every file in a folder and the folders below it; none when it isn't there.

    Walked with an error handler, never `rglob()`, which skips a folder it
    can't list and says nothing, so its recorded files would read as
    missing and its others go unseen (T171). Links to folders aren't
    followed, as `rglob()` didn't follow them.
    """
    def fail(error: OSError) -> None:
        where = shown(Path(error.filename), context) if error.filename else shown(folder, context)
        raise CantLook(f"can't list {where}/: {type(error).__name__}") from error

    if not folder_there(folder, context):
        return []
    files = []
    for dirpath, _, filenames in os.walk(folder, followlinks=False, onerror=fail):
        # kind_here, not Path.is_file(), which reads a file in a folder that
        # can be listed but not entered as no file, and says nothing.
        files += [Path(dirpath) / name for name in filenames
                  if kind_here(Path(dirpath) / name, context) == "file"]
    return files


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
            for p in files_below(folder, context)
            if p.name not in IGNORED_NAMES and p not in records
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


def state_root(context: Context) -> Path:
    """The state root beside the main checkout; "can't look" when it isn't a folder there.

    The state root, `<parent>/<name>-state/`, holds the memory folder since
    2026-12-11 (spec 0013, R4); until then it was the main checkout's
    `.claude/state/memory/`. Nothing is made here: a missing state root
    is "can't look" (spec 0013, F33).
    """
    main = main_checkout(context)
    root = main.parent / f"{main.name}-state"
    kind = kind_here(root, context)
    if kind is None:
        raise CantLook(f"the state root isn't there ({shown(root, context)})")
    if kind != "folder":
        raise CantLook(f"the state root isn't a folder ({shown(root, context)})")
    return root


def check_memory(context: Context, differences: list[str]) -> None:
    main = main_checkout(context)
    settings_path = main / ".claude" / "settings.local.json"
    wanted = str(state_root(context) / "memory")
    settings = load_json(settings_path, "the local settings", context) if kind_here(settings_path, context) is not None else {}
    if not isinstance(settings, dict) or settings.get("autoMemoryDirectory") != wanted:
        differences.append(
            "memory setting missing or wrong: run python3 scripts/setup-claude-memory.py"
        )


def is_script(path: Path, context: Context) -> bool:
    """A script as spec 0014's R1 means one: named as one, or starting `#!`."""
    if path.name.endswith(SCRIPT_SUFFIXES):
        return True
    try:
        with open(path, "rb") as handle:
            return handle.read(2) == b"#!"
    except OSError as error:
        raise CantLook(f"can't read the first bytes of {shown(path, context)}: "
                       f"{type(error).__name__}") from error


def local_scripts(context: Context) -> dict[str, Path]:
    """Every script under the main checkout's `.claude/` and in the state root, by its shown name.

    `.claude/skills/` (tracked, and checked as copies), `.claude/worktrees/`
    (checkouts) and any folder named `samples/` (evidence, which is data
    even when it holds a sample of a script) aren't looked in. Every other
    folder is listed or the check can't look: `os.walk` with an error
    handler, never `rglob()`, which skips a folder it can't list and says
    nothing (CLAUDE.md's lessons on `os.walk` and `pathlib`). A link to a
    folder isn't followed, and the check can't look past it, so it stops
    with "couldn't look" (CLAUDE.md's lesson "Every file is either read or
    refused"); a link to a file is read as the file. A script in the main checkout is named by its
    path there (`.claude/tools/x.sh`); one in the state root as
    `<state root>/<path>`.
    """
    main = main_checkout(context)
    root = state_root(context)
    places = (
        (main / ".claude", main, "", {main / ".claude" / "skills", main / ".claude" / "worktrees"}),
        (root, root, "<state root>/", set()),
    )
    found: dict[str, Path] = {}
    for top, base, prefix, skipped in places:
        def fail(error: OSError) -> None:
            where = Path(error.filename) if error.filename else top
            raise CantLook(f"can't list {shown(where, context)}/: {type(error).__name__}") from error

        if not folder_there(top, context):
            continue
        for dirpath, dirnames, filenames in os.walk(top, followlinks=False, onerror=fail):
            here = Path(dirpath)
            dirnames[:] = sorted(name for name in dirnames
                                 if name != "samples" and here / name not in skipped)
            for name in dirnames:   # os.walk lists a link to a folder here, and never enters it
                if os.path.islink(here / name):
                    raise CantLook(f"{shown(here / name, context)} is a link to a folder, which isn't followed:"
                                   " replace it with the folder itself, or remove it")
            for name in sorted(filenames):
                path = here / name
                if name in IGNORED_NAMES or kind_here(path, context) != "file":
                    continue
                if is_script(path, context):
                    found[prefix + path.relative_to(base).as_posix()] = path
    return found


def todo_items(context: Context) -> set[str]:
    """The IDs of TODO.md's rows (`| T<n> | ...`) in the checkout checked."""
    path = context.checkout / "TODO.md"
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't read {shown(path, context)}") from error
    return set(re.findall(r"^\| (T[1-9][0-9]*) \|", text, re.M))


def open_pull_requests(context: Context) -> set[str]:
    """The numbers in the state root's `pull-requests.tsv` (spec 0013, R5): the open pull requests."""
    path = state_root(context) / "pull-requests.tsv"
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        raise CantLook(f"can't read {shown(path, context)}") from error
    if not lines or lines[0].split("\t")[:4] != ["branch", "worktree", "state", "pr"]:
        raise CantLook(f"{shown(path, context)} doesn't start with its header")
    return {fields[3] for fields in (line.split("\t") for line in lines[1:])
            if len(fields) >= 4 and fields[3].isdigit()}


def check_local_scripts(context: Context, recorded: dict[str, list[list[str]]],
                        differences: list[str]) -> None:
    """Compare the local scripts found with the record's table of them, from both sides (spec 0014, R12)."""
    if "local-scripts" not in recorded:
        raise CantLook(f"{DOCUMENT} has no local-scripts table")
    rows = [row for row in recorded["local-scripts"] if row and row[0]]
    if any(len(row) < 2 for row in rows):
        raise CantLook("the local-scripts table has a row with too few cells")
    names = [row[0] for row in rows]
    for name in sorted({n for n in names if names.count(n) > 1}):
        differences.append(f"the record lists one row twice in local-scripts: {name}")
    found = local_scripts(context)
    listed = {row[0]: row[1] for row in rows}
    for name in sorted(set(found) - set(listed)):
        differences.append(f"local script not recorded: {name}")
    for name in sorted(set(listed) - set(found)):
        differences.append(f"local script recorded but not there: {name}")
    items: set[str] | None = None
    open_prs: set[str] | None = None
    for name, reason in sorted(listed.items()):
        pr = OPEN_PR.fullmatch(reason)
        if reason == ROLLOUT_STEP_3:
            continue
        if TODO_ITEM.fullmatch(reason):
            items = todo_items(context) if items is None else items
            if reason not in items:
                differences.append(f"local script's TODO.md item is gone: {name} ({reason})")
        elif pr:
            open_prs = open_pull_requests(context) if open_prs is None else open_prs
            if pr.group(1) not in open_prs:
                differences.append(f"local script's pull request is no longer open: {name} (#{pr.group(1)})")
        else:
            differences.append(f"local script's row gives no reason the check knows: {name} ({reason})")


def compare(found: Found, recorded: dict[str, list[list[str]]], differences: list[str]) -> None:
    def table(name: str) -> list[list[str]]:
        if name not in recorded:
            raise CantLook(f"{DOCUMENT} has no {name} table")
        return recorded[name]

    differences.extend(found.duplicates)
    # A row pasted under the one it should have replaced would otherwise
    # pass unseen: the later one wins below.
    for name, width in (("installed-plugins", 2), ("used-skills", 2), ("user-skills", 1),
                        ("versions", 1), ("builtin-plugins", 1), ("used", 2),
                        ("own-commands", 1), ("bundled-skills", 1), ("command-places", 1),
                        ("commands", 2)):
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
    rows_by_place: dict[str, dict[str, list[str]]] = {}
    for row in used_skill_rows:
        rows_by_place.setdefault(row[0], {})[row[1]] = row

    def copy_hash(name: str, where: str, path: Path) -> str:
        try:
            return item_hash(path)
        except CantLook as error:
            raise CantLook(f"can't hash the copy of {name} ({where}): {error}") from error

    # A used skill found in more than one place counts as one when every
    # copy is identical and each place can be told apart; each copy is then
    # compared with the row for its own place (spec 0002, R5).
    for name in sorted(hashed):
        places = found.plugin_skills.get(name, [])
        if not places:
            differences.append(f"used skill not found installed: {name}")
            continue
        digests = [copy_hash(name, where, path) for where, path, _ in places]
        labels = [where for where, _, _ in places]
        if len(set(digests)) > 1 or len(set(labels)) < len(labels):
            differences.append(f"used skill found in {len(places)} places: {name}")
            continue
        rows = rows_by_place.get(name, {})
        for (where, _, stamp), digest in zip(places, digests):
            row = rows.get(where)
            if row is None:
                differences.append(f"used skill found where the record has no row: {name} ({where})")
            elif row[3] != digest or row[2] != stamp:
                differences.append(f"used skill changed: {name} ({where})")
        for where in sorted(set(rows) - set(labels)):
            differences.append(f"used skill recorded where it isn't found: {name} ({where})")

    listed_user = {row[0] for row in table("user-skills") if row}
    for name in sorted(set(found.user_skills) - listed_user):
        differences.append(f"skill in ~/.claude/skills not recorded: {name}")
    for row in table("user-skills"):
        if row and row[0] in found.user_skills and user_skill_hash(row[0], found) != row[-1]:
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

    compare_commands(found, table("command-places"), table("commands"), differences)

    # Typed names (T98): one that matches nothing installed is cleared by
    # recording it as a bundled skill (counted when matched, in gather) or
    # as one of Claude Code's own commands.
    differences.extend(found.typed_problems)
    own = {row[0].lstrip("/") for row in table("own-commands") if row}
    table("bundled-skills")
    for typed in sorted(found.typed_unmatched - own):
        differences.append(
            f"typed name matches nothing installed: /{typed} (record it as a bundled skill "
            "or as one of Claude Code's own commands)"
        )

    listed_used = {(row[0], row[1]) for row in table("used") if len(row) >= 2}
    for kind, name in sorted(found.used - listed_used):
        differences.append(f"used but not recorded: {kind} {name}")


def compare_commands(found: Found, places: list[list[str]], rows: list[list[str]],
                     differences: list[str]) -> None:
    """The places commands are read from, and the commands in them (T140)."""
    recorded = {row[0]: row[1] for row in places if len(row) >= 2}
    for label, present in sorted(found.command_places.items()):
        state = "present" if present else "absent"
        if label not in recorded:
            differences.append(f"command place not recorded: {label} ({state})")
        elif recorded[label] != state:
            differences.append(
                f"command place recorded as {recorded[label]} is {state}: {label}"
            )
    for label in sorted(set(recorded) - set(found.command_places)):
        differences.append(f"command place recorded but no longer read: {label}")

    by_name: dict[str, list[str]] = {}
    here: dict[tuple[str, str], tuple[str, str]] = {}
    for name, label, relative, digest in found.commands:
        by_name.setdefault(name, []).append(label)
        here.setdefault((label, name), (relative, digest))
    for name, labels in sorted(by_name.items()):
        if len(labels) > 1:
            differences.append(f"{len(labels)} commands named {name}: {', '.join(labels)}")
    listed = {(row[1], row[0]): (row[2], row[3]) for row in rows if len(row) >= 4}
    for (label, name), item in sorted(here.items()):
        if (label, name) not in listed:
            differences.append(f"command not recorded: {name} ({label})")
        elif listed[(label, name)] != item:
            differences.append(f"command changed: {name} ({label})")
    for label, name in sorted(set(listed) - set(here)):
        differences.append(f"command recorded but not there: {name} ({label})")


# ---------------------------------------------------------------- running it


def gather(context: Context, bundled: set[str] = frozenset()) -> Found:
    """Everything installed and used; `bundled` names the bundled skills the record lists."""
    if context.platform != "darwin":
        raise CantLook("this check reads the Claude desktop app's folders, which it knows only on macOS")
    found = Found()
    desktop_plugins(context, found)
    claude_code_plugins(context, found)
    user_skills(context, found)
    repo_skills(context, found)
    commands(context, found)
    versions(context, found)
    builtin_ids(context, found)
    usage(context, found)
    claude_code_version(found)
    resolve_typed(found, bundled)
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
                out.append(table_row([name, where, stamp, item_hash(folder)]))
    out.append("user-skills:")
    out += [table_row([name, user_skill_hash(name, found)]) for name in sorted(found.user_skills)]
    out.append("versions:")
    out += [table_row([program, version]) for program, version in sorted(found.versions.items())]
    out.append("builtin-plugins:")
    out += [table_row([plugin_id]) for plugin_id in sorted(found.builtin)]
    out.append("command-places:")
    out += [table_row([label, "present" if present else "absent"])
            for label, present in sorted(found.command_places.items())]
    out.append("commands:")
    out += [table_row([name, label, relative, digest])
            for name, label, relative, digest in sorted(found.commands, key=lambda c: (c[1], c[0]))]
    out.append("used:")
    out += [table_row([kind, name]) for kind, name in sorted(found.used)]
    out.append("typed names that match nothing installed (record each as a bundled skill or "
               "as one of Claude Code's own commands):")
    out += [table_row(["/" + typed]) for typed in sorted(found.typed_unmatched)]
    return out


def run(context: Context, list_only: bool = False) -> tuple[int, list[str]]:
    """Run the check; return its exit status and the lines it prints."""
    try:
        document = context.checkout / DOCUMENT
        if list_only:
            # The listing prints what is there even when the record can't be
            # read; only the bundled skills it lists are taken from it.
            try:
                recorded = tables(document, context)
            except CantLook:
                recorded = {}
        else:
            recorded = tables(document, context)
        bundled = {row[0] for row in recorded.get("bundled-skills", []) if row}
        found = gather(context, bundled)
        if list_only:
            return 0, [safe(line, found) for line in listing(found)]
        differences: list[str] = []
        check_copies(context, differences)
        check_memory(context, differences)
        check_local_scripts(context, recorded, differences)
        compare(found, recorded, differences)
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
