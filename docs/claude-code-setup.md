# What Claude Code uses in our work

As of **2026-12-11**, on the maintainer's computer (macOS, the Claude
desktop app 19.9903.1, Claude Code 2.1.341 in the coordinating
session and 2.1.345 in the worktree sessions started that afternoon).

A Claude Code session in this repository loads more than the repository
provides: plugins installed through the Claude account, plugins and tools
built into the desktop app and Claude Code, and the skills, agents and MCP
servers they bring. This document records which of them our work actually
uses, where each comes from, and how to get it back if it goes missing;
and it lists everything installed, so a change shows. Why we record it,
and keep pinned copies, rather than switching anything off, is in
[spec 0002](specs/SPEC-0002-record-and-copy-what-claude-code-uses.md) and
[ADR 0005](decisions/ADR-0005-record-and-copy-what-claude-code-uses.md).

Nothing from outside the repository outranks it: where a skill, agent,
command, hook's text or memory differs from [CLAUDE.md](../CLAUDE.md), with
[`docs/this-repository.md`](this-repository.md), which it imports, an
accepted ADR or an approved spec, those win (CLAUDE.md, "Claude Code
sessions").

This document holds no personal data: no account details, no user name,
none of the desktop app's account identifiers (its folders are written
`<id>` and `plugin_<id>`, each plugin is named by its name, and an MCP
server named by an id, as a connector can be, is written `<id>` with the
tools called on it, which tell two such servers apart unless both were
called only by the same tools), and no
home-folder path except as `~/...`. Authors are named only.

## Keeping this record right

At the start of every pull request, on the maintainer's computer, run:

    python3 scripts/check-claude-setup.py

It compares what is installed and used with the tables below, and the pinned
copies with their records. **Exit 0** means it looked at everything and found
no difference. **Exit 1** lists each difference; handle each by its kind:

- **A plugin installed, removed or changed; a used skill changed, no longer installed, or with no folder
  hash recorded; a used skill's identical copy found where the record has
  no row, or a row for a place where it isn't found; a skill in `~/.claude/skills/` added, changed or removed;
  a command added, changed or removed; a command place recorded as absent
  that is there, recorded as present that is gone, not recorded at all, or
  recorded but no longer read; a version changed; a built-in plugin not
  listed; something used but not recorded.**
  Update this document in the pull request's first commit, as a carry-over
  (CLAUDE.md, "Nothing waits outside the repository"). `--list` prints what
  the script found in the tables' own format, to copy from. Something newly
  used whose licence allows a copy also gets a TODO.md item in that commit;
  its copy comes in a pull request of its own (see [Reference
  copies](#reference-copies)).
- **A copied file changed, missing or not recorded, in the working tree
  only.** Restore it from what git has committed before the pull request's
  own work starts; nothing is committed.
- **A copied file that differs from its record in what is committed.** The
  carry-over records it in TODO.md, and the copy is restored from its pinned
  commit in a pull request whose spec or scope names that item (CLAUDE.md,
  "Tracking work", under "Clear items together"): a restore is neither a
  new copy nor a new pin. Until 2026-12-08 the restore came in a pull
  request of its own (spec 0002, R6; spec 0005).
- **A typed name that matches nothing installed** (`/name`, typed by a
  user): add it to [Claude Code's own commands](#claude-codes-own-commands)
  if it is one of those, or to [the bundled skills](#bundled-skills) if it
  is a skill that comes with Claude Code, in the carry-over; `--list`
  prints each such name.
- **A used skill found in more than one place whose copies differ**, such
  as the desktop app's `anthropic-skills:pdf` and an older copy a signed-in
  terminal session downloaded into `~/.claude/skills/synced/`, **a skill
  synced into more than one account folder** under
  `~/.claude/skills/synced/`, or both straight under it and in an account
  folder, **or a plugin installed more than once in one place** (`--list`
  shows a row for each install), each of these identical or not. Which
  one a session loaded can't be told, so updating this document doesn't
  clear it: the check reports it until only one is left, or, for a used
  skill in more than one place, until its copies are identical again and
  their rows recorded. A used skill whose copies in different places are
  all identical counts as one, since which one a session loaded makes no
  difference to what it read: it needs a row for each place, as `--list`
  prints them. Until 2026-12-10 a used skill found in more than one place
  was a difference whether or not its copies were identical (spec 0002,
  R5). Two qualified names stay two skills, whatever their files hold: a
  skill uploaded to the account, which a terminal Claude Code syncs both
  as a plugin of its own (`<name>:<name>`) and as
  `anthropic-skills:<name>`, is two, and a typed plain name matching both
  is a difference no known step clears, since Claude Code syncs both
  copies (spec 0002, F28). The session tells
  the maintainer, who decides which copy stays and removes the other from
  their own computer. The same goes for **two commands with one name**, in
  one place or in two, and **a typed name that matches more than one
  skill, or a command and a skill**. A copy Claude Code synced from the
  account is cleared by removing it; whether Claude Code syncs a removed
  copy back hasn't been tried. If one comes back, the difference stands
  until it is understood, and what was seen is recorded as a lesson
  (spec 0002, R6).
- **A row the record lists twice** (a new `--list` row pasted under the
  old one, say): take out the stale row in the carry-over.
- **A local script not recorded**: a script under the main checkout's
  `.claude/` or in the state root that [Local scripts](#local-scripts)
  doesn't list. Every script the work runs is tracked, with tests (spec
  0014, R1; ADR 0024), so it is removed, or moved into the repository by
  a pull request whose spec or scope names it; a temporary helper (spec
  0014, R1) is listed instead, with the TODO.md item of the tracked script
  that replaces it, in the carry-over. **A local script recorded but not
  there**, **a row whose TODO.md item is gone**, **a row whose pull request
  is no longer open** and **a row whose reason the check doesn't know**:
  the helper should have gone with that build or that pull request, so it
  is deleted, if it is still there, and its row taken out in the carry-over
  (spec 0014, R12).
- **The memory setting missing or wrong.** Run
  `python3 scripts/setup-claude-memory.py` again; nothing is committed.

**Exit 2** means the script couldn't look, and says why (a plugin place
empty or holding more than one account's folders, an entry in a `synced/`
folder it can't place, a file it can't read or
parse, a manifest not in the shape it reads (not an object, its list of
entries missing or not a list, an entry not an object, or two entries
with one name or id), a folder it can't list where it looks for skills,
commands, copies or local scripts or in a folder it hashes (until 2026-12-10 such a
folder was skipped without a word), a file under the main checkout's
`.claude/` or in the state root whose first bytes it can't read, a link
to a folder there (which it doesn't follow), no
local-scripts table, TODO.md or the state root's `pull-requests.tsv`
unreadable when a row of that table needs it, a record file missing or listing a file twice, a version it can't
read, no transcript entry naming Claude Code's version and a time, or the
newest naming two, a commands folder or settings file it can't look at or read, no transcripts or
none in a format it recognises, not macOS, or the script itself failing, when it names only the kind of error).
The session stops before the pull request's own work and tells the
maintainer; the work goes on only once it is fixed, or the maintainer says
so in the conversation. A layout that has changed gets a TODO.md item, to
change the script.

On another developer's computer, run it the same way and report its
differences to the maintainer rather than recording them. On a computer
other than a Mac with the Claude desktop app it can't look; check by hand
against this document instead.

What the script reads, and what it can't see:

- The desktop app keeps plugins in two places under
  `~/Library/Application Support/Claude/local-agent-mode-sessions/`:
  `skills-plugin/<id>/<id>/` (Anthropic's own skills) and
  `<id>/<id>/rpm/plugin_<id>/` (every other plugin, with the app's
  `rpm/manifest.json` saying where each came from). Anthropic doesn't
  document this layout; when it changes, the script says it can't look.
- Claude Code's own plugins are listed in `~/.claude/plugins/installed_plugins.json`
  (under the folder `CLAUDE_CODE_PLUGIN_CACHE_DIR` names, when that is set),
  and those synced from the account in `~/.claude/plugins/synced/`. Claude
  Code's docs say that folder stays there whatever that setting says;
  spec 0002 puts it under the setting's folder when it is set; so the
  script reads both. Skills of the developer's own,
  and those synced from the account, are in `~/.claude/skills/`. Claude
  Code's docs put each synced plugin or skill straight under `synced/`;
  the Claude Code installed apart from the desktop app (2.1.341), started
  in a terminal on 2026-12-10, put them one level down instead, in a
  folder named for the account and organization (shown as `<id>_<id>`),
  with an empty `.bucket-<id>_<id>` file beside it. The script reads both
  layouts, and every account folder. Inside an account folder it skips by
  name what is neither a plugin nor a skill: `.staging/`,
  `.last-complete-round` and `manifest.json`, and in the plugins folder
  `.marketplaces.json` and each plugin's `<folder>.meta.json`; and
  Finder's `.DS_Store` anywhere there. Any other entry it can't place,
  and a skill folder with no `SKILL.md`, in an account folder or
  straight under `synced/`, mean it can't look. The same plugin or skill
  in two account folders is a difference, and so is a skill found both
  straight under `synced/` and in an account folder. A synced copy's
  "Updated" date comes from its account folder's `manifest.json`, from
  the entry named by the copy's folder (for a plugin's skill or command,
  its plugin's folder, often named by an id); there is none ("none
  given") in the documented layout, or when the manifest or the entry is
  missing or the entry has no date. On the
  maintainer's computer, `~/.claude/plugins/synced/` holds the twelve
  plugins of the table under "Plugins installed through the Claude
  account" other than `anthropic-skills` (Where: synced), and
  `~/.claude/skills/synced/` holds 18 skills (listed under "Skills in
  `~/.claude/skills/`"): the three uploaded to the account
  (`editorial-standards`, `policy-commentary`, `printable-form-design`)
  and 15 that share their names with skills of the desktop app's
  `anthropic-skills`, `pdf` and `built-in-browser` among them. Until
  2026-12-10 the script read only the documented layout, so it couldn't
  look at the plugins folder, and globbed the skills folder one level too
  shallow, finding none of its skills.
- Usage comes from Claude Code's session transcripts, under
  `~/.claude/projects/`, for this checkout and each of its worktrees,
  subagents' transcripts included. Transcripts of checkouts no longer in
  use aren't read. How far back they go: Claude Code deletes a session's
  transcript, its subagents' with it, once it is older than
  `cleanupPeriodDays` (30 days by default), but keeps one started or last
  continued in the desktop app at any age (from Claude Code v2.1.248,
  unless `desktopSessionCleanupPeriodDays` is set).
- A name a user types (`/name`) is read from the user's own entry that
  records it, which begins with Claude Code's `command-name` tag, or with
  its `command-message` tag and then that one; no other entry is read for
  it, whatever text it quotes. The name counts as the skill it matches,
  by its qualified name (`<plugin>:<skill>`) or, failing that, its own:
  one in an installed plugin (a plugin's `commands/<name>.md` counts as one
  of its skills), in the repository's `.claude/skills/`, in
  `~/.claude/skills/`, or [bundled with Claude Code](#bundled-skills); or
  as a command in one of the places below (`command` in the table); or, for
  `/mcp__<server>__<prompt>`, as that MCP server used. The same name in
  two of those places (the repository's skill and a copy in
  `~/.claude/skills/`, say, or a bundled skill and a copy) is two skills,
  since a transcript can't tell which ran. One of [Claude Code's
  own commands](#claude-codes-own-commands) isn't counted. Since
  2026-12-09 (spec 0002, T98); until then typed names weren't counted at
  all, which left skills started that way unrecorded. A name Claude Code
  doesn't know is kept as plain text, without the tag, and isn't counted.
- A skill call that names no skill is counted by the names of its input's
  fields, so a call of a new shape shows as a difference. The transcripts
  also give the models, Claude Code versions and effort levels sessions
  used (spec 0002, R8): the model each assistant entry names, leaving out
  `<synthetic>`, which Claude Code writes for entries no model made, and
  the `version` and `effort` each entry names; an entry without one of
  these is left out of that count.
- Claude Code's version, compared with [Versions](#versions), is the one
  named by the newest transcript entry that names a version and a time:
  the Claude Code the newest session here ran. If the newest entries share
  one time but name different versions, the script can't look. Until
  2026-12-09 (spec 0002, T99) it was read from the desktop app's
  `claude-code/` folder, but the app keeps other Claude Code folders
  beside it (`claude-code-vm/`, `claude-code-fixed/`), so that folder
  needn't hold the Claude Code sessions ran, and after an update it holds
  two versions for a while, when the script couldn't look.
- Commands are read from every place Claude Code 2.1.337 reads them for a
  session in this checkout (read in its program, 2026-12-09):
  `~/.claude/commands/` (`user`); the checkout's own `.claude/commands/`
  (`project`: Claude Code walks up from the session's folder, but stops at
  the git top level, which is the checkout itself); `.claude/commands/`
  under the managed settings folder, `/Library/Application
  Support/ClaudeCode` on macOS (`managed`); and that of each folder that
  `permissions.additionalDirectories` adds in the settings a session here
  reads (`~/.claude/settings.json`, the checkout's `.claude/settings.json`
  and `.claude/settings.local.json`, the managed `managed-settings.json`,
  and after it each managed drop-in: a file or link in the managed
  folder's `managed-settings.d/` whose name ends `.json` and doesn't start
  with `.`, in order of name), labelled `added: <folder>`. Two added
  folders shown alike (one outside the home folder and the checkout is
  shown by its last name only) are "couldn't look", since one would hide
  the other and naming either in full would print a path. A place, or a
  settings file, below a folder the script can't enter is "couldn't
  look", never "absent": the script decides whether a path is there by
  the error the system gives, not by Python's `pathlib`, which from
  Python 3.14 reads such a path as not there. A folder added
  for one session only (`--add-dir`) can't be known ahead: a command typed
  from one matches nothing recorded. A command is named as Claude Code
  names it: every `.md` file below the place, folders joined with `:`
  (`sub/x.md` is `sub:x`), except that a folder holding a `SKILL.md` gives
  that file in place of its other `.md` files, named after the folder.
  The rule is per folder: its subfolders still load (`foo/deeper/x.md`
  beside `foo/SKILL.md` is `foo:deeper:x`), and a `SKILL.md` at the top
  of a place is named after the place's own folder (`commands`). Each is
  compared by the SHA-256
  of its file. Until 2026-12-09 (spec 0002, T140) no command place was
  read.
- A plugin is *used here* when a skill or agent of its own was called, or
  one of its MCP servers. Its hooks and MCP servers are read from its
  manifest, its `hooks/hooks.json` and its `.mcp.json`.
- A plugin with hooks or MCP servers is compared by a SHA-256 hash of its
  whole folder, since a hook or a local server can run or read any file in
  it; macOS's `.DS_Store` files are
  left out. A hook can also reach outside its folder: research-superpowers'
  `drift-check` runs `scripts/bib-search.py` from the session's working
  folder when there is one (this repository has none), and reads its own
  settings under `~/.config/research-superpowers/`. The hash can't see
  those.

## What our work uses

### Skills

| Skill | What we use it for | Where it comes from | Version or pin | Licence | Reference copy |
| --- | --- | --- | --- | --- | --- |
| SeniorGate's four skills (`seniorgate-core`, `-backend`, `-devops`, `-data-engineer`) | The working procedure for every change and review (ADR 0004) | <https://github.com/moelsaka01/seniorgate>, by Mohamed Elsaka | `acdba32`, skills version 0.4.0 | MIT | Loaded copies in `.claude/skills/`, recorded in [SENIORGATE.md](../.claude/skills/SENIORGATE.md) |
| `anthropic-skills:pdf` | Reading and making PDFs | Anthropic's `anthropic-skills` plugin in the desktop app; published at <https://github.com/anthropics/skills> (`skills/pdf/`) | Plugin 1.0.0, skill updated 2026-12-01 | Apache 2.0 | [`vendor/claude/anthropic-skills/pdf/`](../vendor/claude/anthropic-skills/pdf/), pinned in [ANTHROPIC-SKILLS.md](../vendor/claude/ANTHROPIC-SKILLS.md) |
| `claude-api` | Facts about Claude's API and models | Bundled with Claude Code; published at <https://github.com/anthropics/skills> (`skills/claude-api/`) | Claude Code 2.1.335 | Apache 2.0 | Not yet: its copy comes in a pull request of its own (TODO.md, T95) |
| `anthropic-skills:built-in-browser` | How to use the desktop app's built-in browser pane | Anthropic's `anthropic-skills` plugin in the desktop app | Plugin 1.0.0, skill updated 2026-12-10 | Proprietary | None: its licence doesn't allow a copy, and it isn't published |
| `superpowers:brainstorming` | Typed once by the maintainer, on 2026-12-09, as a sample of how a typed skill is recorded (spec 0002, T98); not otherwise used | The `superpowers` plugin, by Jesse Vincent, in the desktop app; published at <https://github.com/obra/superpowers> (`skills/brainstorming/`) | Plugin 7.1.0 in the desktop app, updated 2026-12-12 (the synced copy is still 7.0.2, 2026-11-12) | MIT | Not yet: its copy comes in a pull request of its own (TODO.md, T143) |
| `claude-md-management:revise-claude-md` | Typed once by the maintainer, on 2026-12-09, as a sample of how a typed plugin command is recorded (spec 0002, T98); not otherwise used. A command (`commands/revise-claude-md.md`), not a skill, though a session lists it with them | Anthropic's `claude-md-management` plugin in the desktop app; published at <https://github.com/anthropics/claude-plugins-official> | Plugin 1.0.0, updated 2026-09-24 | Apache 2.0 | Not yet: its copy comes in a pull request of its own (TODO.md, T144) |

The copy a session loads can differ from the public one. On 2026-12-07 the
desktop app's `pdf` differed from Anthropic's repository in four of its
eight scripts (`convert_pdf_to_images`, `extract_form_field_info`,
`fill_fillable_fields`, `fill_pdf_form_with_annotations`); `claude-api` is
versioned with Claude Code, not with the repository. The reference copies
are the public ones, since anyone can check them against a commit.

`built-in-browser` comes with the desktop app and loads in every desktop
session; a session reads it before it first uses the browser pane. It
explains that the pane is a separate browser with its own persistent
sign-ins, how tabs and `preview_start` work, to read pages as text rather
than screenshots, how site approvals work, and that the pane can't open
`file://` addresses or servers the session starts itself. If it goes
missing, it comes back with the desktop app; nothing in our work depends on
it beyond those notes.

### Agents

| Agent | What we use it for | Where it comes from |
| --- | --- | --- |
| `general-purpose` | Independent review rounds, checks of facts, builder checks of draft specs (spec 0008, R1), reading copies in full | Built into Claude Code |
| `fork` | Doing the work with the session's full context, independent steps in parallel, while the session watches (CLAUDE.md, "Dividing the work") | Built into Claude Code |
| `web-fetch` | Reading a web page when the session has no fetch tool of its own | Built into Claude Code |
| `claude-code-guide` | Questions about Claude Code itself | Built into Claude Code |

They are versioned with Claude Code, and licensed with it, under
Anthropic's terms for Claude Code rather than an open licence, so no
reference copy is kept: they exist only as part of Claude Code. If one goes
missing, a newer or older Claude Code brings it back.

### MCP servers

| Server | What we use it for | Where it comes from |
| --- | --- | --- |
| `Claude_Browser` | The desktop app's browser pane | Built into the desktop app |
| `terminal` | Running long commands where the maintainer can watch | Built into the desktop app |
| `ccd_connectors`, `ccd_directory`, `ccd_pr`, `ccd_session`, `ccd_session_mgmt`, `ccd_settings`, `ccd_turn`, `ccd_view` | The desktop app's own controls: the task list, sessions and the account's usage, pull request status, its panes, its Code settings | Built into the desktop app |

They come with the desktop app and are versioned and licensed with it,
under Anthropic's terms for the app rather than an open licence, so no
reference copy is kept: they exist only as part of the app. If one goes
missing, reinstalling or updating the desktop app brings it back.

### Tools

Claude Code's own built-in tools (reading and editing files, running
commands, searching, fetching web pages and the like) are versioned with
Claude Code. Those used here are listed in the table below, with every other
name the check counts: the skills, agents and MCP servers above, and the
models, Claude Code versions and effort levels this repository's sessions
used. A model, version or effort level used but not listed is a
difference, handled like anything else used but not recorded. Since
2026-12-08 (spec 0002, R8; spec 0005); before, which models and Claude
Code versions our work had used wasn't recorded, only the version installed
now (Versions, below).

<!-- check: used -->
| Kind | Name |
| --- | --- |
| Claude Code version | 2.1.309 |
| Claude Code version | 2.1.335 |
| Claude Code version | 2.1.337 |
| Claude Code version | 2.1.341 |
| Claude Code version | 2.1.345 |
| MCP server | Claude_Browser |
| MCP server | ccd_connectors |
| MCP server | ccd_directory |
| MCP server | ccd_pr |
| MCP server | ccd_session |
| MCP server | ccd_session_mgmt |
| MCP server | ccd_settings |
| MCP server | ccd_turn |
| MCP server | ccd_view |
| MCP server | terminal |
| agent | claude-code-guide |
| agent | fork |
| agent | general-purpose |
| agent | web-fetch |
| effort level | medium |
| model | claude-haiku-5-5 |
| model | claude-opus-5-5 |
| skill | anthropic-skills:built-in-browser |
| skill | anthropic-skills:pdf |
| skill | claude-api |
| skill | claude-md-management:revise-claude-md |
| skill | seniorgate-core |
| skill | superpowers:brainstorming |
| tool | Agent |
| tool | AskUserQuestion |
| tool | Bash |
| tool | Edit |
| tool | Monitor |
| tool | Read |
| tool | SearchPlugins |
| tool | SendMessage |
| tool | SendUserFile |
| tool | Skill |
| tool | SubagentHandback |
| tool | SuggestPluginInstall |
| tool | TaskStop |
| tool | ToolSearch |
| tool | WebFetch |
| tool | WebSearch |
| tool | Write |

## Reference copies

A used plugin or skill whose licence allows it is copied into
`vendor/claude/<source>/<name>/`, from its public source, at a commit
recorded with each file's git blob SHA in `vendor/claude/<SOURCE>.md`
(today, [ANTHROPIC-SKILLS.md](../vendor/claude/ANTHROPIC-SKILLS.md)). The
copies are third-party text, kept exactly as published and never edited
here; they are outside `.claude/`, so Claude Code doesn't load them. A
finding the secrets check or Security scan makes in one is decided by the
maintainer, never by editing the copy (spec 0002, R2).

A pull request that brings in a new copy, or a new pin of one, builds
against spec 0002's R2: it names spec 0002 and R2, reads the new or changed
files in full, and updates the record's commit and SHAs. Its reviewers get
R2 as their yardstick; it needs no spec of its own.

To bring a reference copy into a session that lacks it, install the plugin
from its source; or copy the skill's folder from `vendor/claude/` into your
own `~/.claude/skills/`, where Claude Code loads it as a skill of your own
(and the check then lists it).

## Everything installed

### Plugins installed through the Claude account

Each is installed in the desktop app (Where: desktop app), and all but
`anthropic-skills` also where the Claude Code run apart from it syncs the
account (Where: synced), so most appear twice below.

The maintainer's own uploaded skills have no public home yet:
`printable-form-design` (designing printable forms, logs and trackers to be
filled in by hand), `editorial-standards` (editorial checks for formal
documents meant for print) and `policy-commentary` (making policy
commentary, briefings and testimony as Word documents).

Two plugins run hooks at every session start, before a session can read
anything: superpowers adds its `using-superpowers` skill's text, and
research-superpowers adds its own session text and runs a drift check. That
was accepted with the decision to switch nothing off (ADR 0005); the hash
below shows when either changes.

<!-- check: installed-plugins -->
| Plugin | Where | Version | Source | Author | Used here | Hooks | MCP servers | Folder hash |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| anthropic-skills | desktop app | 1.0.0 | built into the app | none given | yes | none | none | — |
| claude-md-management | desktop app | 1.0.0 | https://github.com/anthropics/claude-plugins-official | Anthropic | yes | none | none | — |
| cowork-plugin-management | desktop app | 0.2.2 | https://github.com/anthropics/knowledge-work-plugins | Anthropic | no | none | none | — |
| design | desktop app | 1.2.0 | https://github.com/anthropics/knowledge-work-plugins | Anthropic | no | none | asana: https://mcp.asana.com/v2/mcp; atlassian: https://mcp.atlassian.com/v1/mcp; figma: https://mcp.figma.com/mcp; gmail: http; google calendar: http; intercom: https://mcp.intercom.com/mcp; linear: https://mcp.linear.app/mcp; notion: https://mcp.notion.com/mcp; slack: https://mcp.slack.com/mcp | f86a9a2f7405598826bd50246056f5406df04bde2585b01787cb250dc24698e2 |
| editorial-standards | desktop app | none given | uploaded to the account | none given | no | none | none | — |
| ghost-writer | desktop app | 1.0.0 | https://github.com/simonediroma/claude-ghost-writer | simone di roma | no | none | none | — |
| policy-commentary | desktop app | none given | uploaded to the account | none given | no | none | none | — |
| printable-form-design | desktop app | none given | uploaded to the account | none given | no | none | none | — |
| research-desk | desktop app | 0.4.1 | https://github.com/najikay/claude-research-skills | Naji Kayal | no | none | reference-lookup-hosted: https://research-desk-checker.fly.dev/mcp; reference-lookup: python3 ${CLAUDE_PLUGIN_ROOT}/servers/reference_lookup/server.py | c333dc9816508452f4534fb07396e99ce61ec51fe77e8d8cf0fce477daae7936 |
| research-integrity | desktop app | 1.5.0 | https://github.com/ChaseHendrick/Research-Integrity | Chase Hendrick | no | none | none | — |
| research-superpowers | desktop app | 0.41.1 | https://github.com/leiverkus/research-superpowers | Patrick Leiverkus | no | SessionStart: "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" drift-check; SessionStart: "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" session-start | none | 9a145eb28cfb65b77bbc0d06ff6b033cf2daa894610957a6196b2578887bcf19 |
| superpowers | desktop app | 7.1.0 | https://github.com/obra/superpowers | Jesse Vincent | yes | SessionStart: "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" session-start | none | bf0272c15caf892cc1034b6007ee251ac63209b77a0ce2ef7295d80d3ef38c76 |
| writing-desk | desktop app | 0.1.0 | https://github.com/najikay/claude-writing-desk | Naji Kayal | no | none | none | — |
| claude-md-management | synced | 1.0.0 | synced from the account | Anthropic | yes | none | none | — |
| cowork-plugin-management | synced | 0.2.2 | synced from the account | Anthropic | no | none | none | — |
| design | synced | 1.2.0 | synced from the account | Anthropic | no | none | asana: https://mcp.asana.com/v2/mcp; atlassian: https://mcp.atlassian.com/v1/mcp; figma: https://mcp.figma.com/mcp; gmail: http; google calendar: http; intercom: https://mcp.intercom.com/mcp; linear: https://mcp.linear.app/mcp; notion: https://mcp.notion.com/mcp; slack: https://mcp.slack.com/mcp | f32439bece7a3499dfb127ddbcb2336e3f4c66ce4bcbde371a3546dbf23b74c5 |
| editorial-standards | synced | none given | synced from the account | none given | no | none | none | — |
| ghost-writer | synced | 1.0.0 | https://github.com/simonediroma/claude-ghost-writer | simone di roma | no | none | none | — |
| policy-commentary | synced | none given | synced from the account | none given | no | none | none | — |
| printable-form-design | synced | none given | synced from the account | none given | no | none | none | — |
| research-desk | synced | 0.4.1 | https://github.com/najikay/claude-research-skills | Naji Kayal | no | none | reference-lookup-hosted: https://research-desk-checker.fly.dev/mcp; reference-lookup: python3 ${CLAUDE_PLUGIN_ROOT}/servers/reference_lookup/server.py | 66d2c9b9ed3a63b78cc9448282eba2df20573d383a87dd4a02393a053872e8f7 |
| research-integrity | synced | 1.5.0 | https://github.com/ChaseHendrick/Research-Integrity | Chase Hendrick | no | none | none | — |
| research-superpowers | synced | 0.41.1 | https://github.com/leiverkus/research-superpowers | Patrick Leiverkus | no | SessionStart: "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" drift-check; SessionStart: "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" session-start | none | d473439a474d9e02a32c37122be3105b126cec0e2300d7c345d947e1677a233e |
| superpowers | synced | 7.1.0 | https://github.com/obra/superpowers | Jesse Vincent | yes | SessionStart: "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" session-start | none | 5820040a05553f84fc93d822e465ae9b4219c5943792aad34cc2ec09ff9a0b69 |
| writing-desk | synced | 0.1.0 | https://github.com/najikay/claude-writing-desk | Naji Kayal | no | none | none | — |

Three are used here: `anthropic-skills` (its `pdf` and `built-in-browser`
skills), and `superpowers` and `claude-md-management`, each only for one
skill or command the maintainer typed as a sample on 2026-12-09. Two plugins bring MCP servers: design's connect to outside services
(Asana, Atlassian and others), and research-desk's reference lookup runs a
local Python server, or uses a hosted one. Neither is used in our work, and
the hash below shows when either changes.

### Skills used here that load from an installed plugin

A plugin's version needn't move when one of its skills changes, so each
used skill's own folder is compared too; for a plugin's command, a single
file, the SHA-256 of that file. A skill found in more than one place,
with identical copies, has a row for each place, compared with its own
copy; a synced copy's date is its account folder's (see above). Each
of the four used here had an identical synced copy on 2026-12-10.

<!-- check: used-skills -->
| Skill | Loads from | Updated | Folder hash |
| --- | --- | --- | --- |
| anthropic-skills:built-in-browser | desktop app | 2026-12-10 | 27ab65f7bab87a9f4c4d2ec2ef2eb6db8d492b19370d69f7bf847505e8ad6fb1 |
| anthropic-skills:built-in-browser | ~/.claude/skills/synced/built-in-browser | 2026-12-10 | 27ab65f7bab87a9f4c4d2ec2ef2eb6db8d492b19370d69f7bf847505e8ad6fb1 |
| anthropic-skills:pdf | desktop app | 2026-12-01 | 09f741b34c59a9659bcf81282d89ea7d7ce28f75e88205e65d81c71766813e9f |
| anthropic-skills:pdf | ~/.claude/skills/synced/pdf | 2026-12-01 | 09f741b34c59a9659bcf81282d89ea7d7ce28f75e88205e65d81c71766813e9f |
| claude-md-management:revise-claude-md | desktop app | 2026-09-24 | d59ffd7ef2b793bdfda0efbeed6bb948cb9a455d1fe6cccb54fe4585788c68e9 |
| claude-md-management:revise-claude-md | synced plugin | 2026-09-24 | d59ffd7ef2b793bdfda0efbeed6bb948cb9a455d1fe6cccb54fe4585788c68e9 |
| superpowers:brainstorming | desktop app | 2026-12-12 | 281ecc64271d58ab2b4bde91e2bfe9d094c045975bd0677316915827addd9af0 |
| superpowers:brainstorming | synced plugin | none given | 281ecc64271d58ab2b4bde91e2bfe9d094c045975bd0677316915827addd9af0 |

### Skills in `~/.claude/skills/`

<!-- check: user-skills -->
| Skill | Folder hash |
| --- | --- |
| synced/built-in-browser | 27ab65f7bab87a9f4c4d2ec2ef2eb6db8d492b19370d69f7bf847505e8ad6fb1 |
| synced/canvas-design | 3e734287fc32af6b43a67bc6c8bc34dc6bff30b8eec55cebed06adba537a079e |
| synced/chrome-browser | c0c17eebd5045d718498a7a81e1e1931db103809a079762ae815fb61ed567cf5 |
| synced/computer-use | d60ca795d14a729620c45bbb24760c4844a878106e8cb4ee853f506e408a1d0d |
| synced/deep-research | 921528baad5b2429c21021529840538141c7f7e854203b2858d48d8bacdce569 |
| synced/doc-coauthoring | d25cc378766faccc1ef912ba08ee277b55c7a7dc7d8161b373e4ff3a3c0199f1 |
| synced/docs | de815eae805ce8b969b47900f6afb9f3c8a343af8c29dda50d9f8fa12e1a9e87 |
| synced/docx | e0ee3c256acf16606c8ef9aa7d908ab361cb002adb2f72992434662075f6fa81 |
| synced/google-workspace | 5fbbac2a5581e881ff4f6f9840acf7a0f3913e9a6df793c590eef9c123c6b804 |
| synced/import-memory | adb8f424200c42818f7ff97201d1cd9164d0618175ff614f7ba77d5090bf2705 |
| synced/morning | 0b62c8ebc2b0ed22b6d560b08eeec01b47b5cec1b9ede3579079acba22523efd |
| synced/pdf | 09f741b34c59a9659bcf81282d89ea7d7ce28f75e88205e65d81c71766813e9f |
| synced/pptx | 40196c480983b0c23afddb7e8f59327c37a80383b565918f21a91d06f11e1631 |
| synced/skill-creator | ecbf49a820964960a3186d8d4414ec1b717c48105372c0919d03467039ba5f13 |
| synced/xlsx | 1944152f313263985dac4db80815d725eee2d112de25a9ac5f38adf9a706525f |

### Bundled skills

Skills that come with Claude Code, used here, by name, so that a typed
`/name` matching one counts as that skill used (spec 0002, R1, T98).
They are versioned with Claude Code ([Versions](#versions)).

<!-- check: bundled-skills -->
| Skill |
| --- |
| claude-api |

### Claude Code's own commands

The commands of Claude Code's own that users have typed here. They aren't
skills, and the check doesn't count them as used; it lists them so that a
typed name it doesn't find installed can be told from one of these (spec
0002, R1, T98).

<!-- check: own-commands -->
| Command |
| --- |
| /autocompact |
| /model |

### Commands

Each place Claude Code reads commands from for a session in this checkout
(see [Keeping this record right](#keeping-this-record-right) for how each
is found), and whether it is there; then each command in a place that is
there, by the name Claude Code gives it, its path below the place, and the
SHA-256 of its file (spec 0002, R1, T140).

<!-- check: command-places -->
| Place | State |
| --- | --- |
| managed | absent |
| project | absent |
| user | absent |

<!-- check: commands -->
| Command | Place | Path | SHA-256 |
| --- | --- | --- | --- |

None today.

### Plugins built into the desktop app

Listed by id only: the app's record of them (`~/.claude.json`'s
`pluginUsage`) keeps ids, not versions, so they are versioned with the
desktop app below. A built-in plugin that is removed may not show.

<!-- check: builtin-plugins -->
| Id |
| --- |
| cc-plugin-agents-md@builtin |
| cc-plugin-diff@builtin |
| cc-plugin-easel@builtin |
| cc-plugin-example-prompts@builtin |
| cc-plugin-keep-awake@builtin |
| cc-plugin-plugin-authoring@builtin |
| cc-plugin-privacy@builtin |
| cc-plugin-promos@builtin |
| cc-plugin-telemetry@builtin |
| cc-plugin-terminal-progress@builtin |
| cc-plugin-tips@builtin |
| cc-plugin-title-mark@builtin |
| cc-plugin-verbs@builtin |

### Versions

<!-- check: versions -->
| Program | Version |
| --- | --- |
| Claude Code | 2.1.345 |
| Claude desktop app | 19.9903.1 |

A second Claude Code, 2.1.341, has been installed on its own since
2026-12-09: `~/.local/bin/claude`, a link to
`~/.local/share/claude/versions/2.1.341`. It appeared, at 23:09 that day,
when the desktop app's own copy (2.1.337) was run by its full path in a
Terminal tab; our work hasn't used it, beyond running it with
`--version` to confirm what it is. On 2026-12-12T04:33Z (22:33 Central on 2026-12-11), the
coordinating session ran it once, to let the account's plugins and
skills sync: it updated itself to 2.1.346 (the link now points to
`~/.local/share/claude/versions/2.1.346`) and completed a sync round at
04:34Z. That round dropped the synced skills `editorial-standards`,
`policy-commentary` and `printable-form-design` from
`~/.claude/skills/synced/` (the account offers each as a plugin, whose
synced folder was already there), brought the synced superpowers to
7.1.0, the version the desktop app has, so its brainstorming skill's two
copies are identical again, and wrote it to a folder named for its id
with `~g2` added, beside a `~g2.meta.json`, which the manifest still
names without the suffix. The check doesn't
read it: the Claude Code version it compares is the one the transcripts
name. The desktop app has since updated itself (to 18.57950.2) and
brought its own copy of 2.1.341, under
`~/Library/Application Support/Claude/claude-code/2.1.341/`, beside
2.1.337; our sessions have run on Claude Code 2.1.341 since
2026-12-10, as the transcripts record. On 2026-12-10 it updated itself
again, to 19.9903.0, and its folder of Claude Code copies then held
only 2.1.341. On 2026-12-11 it updated itself again, to 19.9903.1, and
that folder now holds 2.1.341 and 2.1.345 (added at 03:32 Central).
The coordinating session is on 2.1.341, and the worktree sessions
started that afternoon on 2.1.345, as their transcripts record; the
check compares the version the newest transcript entry names: it read
2.1.341 at 14:42, before the first of those sessions had written one,
and 2.1.345 at 15:08, once they had. While sessions run on both
versions, the one it reads is whichever session wrote last, so the row
above records 2.1.345, the newer, which the worktree sessions run.

## Local scripts

Every script the work runs is tracked, in `scripts/` (with
`.github/scripts/` for what CI runs), with tests in `scripts/tests/`,
and the state holds only data (CLAUDE.md, "Keeping state on local
disk"; spec 0014, R1; ADR 0024). The check looks under the main
checkout's `.claude/` and in the state root for scripts: a file whose
name ends in `.sh`, `.bash`, `.zsh`, `.py`, `.js`, `.mjs`, `.cjs`,
`.ts`, `.rb`, `.pl` or `.ps1`, or whose first bytes are `#!`. It doesn't
look in `.claude/skills/` (tracked, and checked as copies),
`.claude/worktrees/` (checkouts), or any folder named `samples/`
(evidence, which is data even when it holds a sample of a script), and
it reads every other folder or can't look (spec 0014, R12); a link to a
folder is "couldn't look", since it isn't followed: replace it with the
folder itself, or remove it. A script in
the main checkout is named by its path there; one in the state root as
`<state root>/<path>`.

The table lists only temporary helpers, each until the tracked script
that replaces it is built, and its "Until" names one of: the TODO.md item
for that script (`T<n>`), which must still be in TODO.md; `spec 0014,
Rollout step 3`, for the three local tools kept until the new merge
script has made a merge; or `open pull request #<n>`, for a script in
the state folder of a pull request open when spec 0014's build merged,
which must still be in the state root's `pull-requests.tsv` (the list of
open pull requests, spec 0013, R5). The coordinating session deletes a
pull request's listed scripts, and their rows, when it removes that pull
request's worktree. The three rows for the local tools
(`.claude/tools/merge-check.sh`, `backup-to-icloud.sh` and `pr-view.py`)
were removed with Rollout's step 3, once `scripts/merge.py` had made two
merges (#61 and #60) and the coordinating session had deleted the tools,
on 2026-12-12. Until 2026-12-11 scripts kept locally weren't recorded or
looked for, and the work ran about a hundred that no review had read.

<!-- check: local-scripts -->
| Script | Until |
| --- | --- |

## The maintainer's own settings

- **The settings particular to this computer** are kept in
  `<state root>/local-settings.json`, a JSON object, outside every
  checkout so no commit can take it, and copied to the backup with the
  rest of the state root (spec 0014, R3). The maintainer makes it from
  [`scripts/local-settings.example.json`](../scripts/local-settings.example.json),
  which holds every key with a placeholder value. A script reads only the
  keys it needs, never makes or changes the file, and stops with
  "couldn't look" (exit 2) when the file is missing, unreadable, not a
  JSON object, or lacks a key it needs, or when a value isn't a string
  naming an absolute path (one written `~/…` is refused, not expanded).
  Its keys:
  - `backup_checkout_destination`: the folder `scripts/backup.py` copies
    the main checkout into.
  - `backup_state_destination`: the folder it copies the state root
    into.

  A later key is added here, and to the example file, by the pull request
  whose script needs it. Until 2026-12-11 the backup's two folders were
  written into the local backup tool itself.

- **Auto-memory** is kept in the state root beside the main checkout,
  in `<state root>/memory/`, outside every checkout (spec 0013, R4).
  Run `python3 scripts/setup-claude-memory.py` once in each clone, after
  the state root is made: it writes that folder's absolute path into
  the main checkout's untracked `.claude/settings.local.json`, since
  Claude Code takes only an absolute path there; it stops, making
  nothing, when the state root is missing. Until 2026-12-11 the folder
  was in the checkout, `.claude/state/memory/`, which git ignores; it
  moved because the desktop app refuses a worktree session's writes
  there, memory included (CLAUDE.md's lesson on it). From Claude Code
  v2.1.211 every worktree reads the main checkout's local settings, so
  one run covers them all; an older Claude Code reads each worktree's
  own file, and a worktree
  there keeps Claude Code's default memory folder. The memory folder is a
  working aid, not a record: what should last goes into CLAUDE.md or
  `docs/this-repository.md`, TODO.md or `.claude/state/`.
- **A status line**, from the visualmode.dev article "Add a stylish and
  info-dense status line to Claude Code", in `~/.claude/statusline.sh`
  (read in full before it was installed, 2026-12-07; it makes no network
  request) and `~/.claude/settings.json`'s `statusLine`. It changes what is
  shown, not what a session does.
