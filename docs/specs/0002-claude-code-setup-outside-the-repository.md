# Spec 0002: Record what Claude Code loads from outside the repository, and put this repository's rules first

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-07
- **Decisions** (all by the maintainer, 2026-12-07):
  - document what the maintainer's sessions load from outside the
    repository, and add a rule that this repository's own rules win over
    it; don't switch any plugin off for this repository;
  - the list lives in a document of its own, linked from CLAUDE.md and
    from docs/08 §1, so it can change without touching either;
  - the building pull request reads every plugin hook that runs code, in
    full, and the document says what each does;
  - a read-only script in `scripts/` lists the installed plugins, and the
    document names it; a change to the list is recorded as [Nothing waits
    outside the
    repository](../../CLAUDE.md#tracking-work-todomd-and-changelogmd) says;
  - plugins are listed one by one; the desktop app's own tools, Claude
    Code's built-in skills and the auto-memory folder get a line each;
  - after review round 1: code that comes with an outside plugin and runs
    only when a session chooses to run it isn't read in advance; instead,
    a session here reads it in full before running it (R3).

## Problem

A Claude Code session in this repository loads more than the repository
provides. On the maintainer's computer, on 2026-12-07, that was:

- 13 plugins installed through the maintainer's Claude account in the
  Claude desktop app, bringing 108 skills, 7 agents, 1 command and 11
  MCP servers. Two of them, superpowers and research-superpowers, run a
  script at every session start, and what those print is added to the
  session as instructions; one MCP server, research-desk's reference
  lookup, is a program run on the maintainer's computer, and the other ten
  are outside services (two of them with no address set). The plugins
  also hold scripts that their skills tell a session to run, such as 78
  under their `skills/` folders (70 of them in Anthropic's own skills) and
  others elsewhere in a plugin (research-superpowers' `scripts/`); these
  run only when a session chooses to run one;
- the desktop app's own tools (its browser, terminal, artifacts, Chrome
  and computer-use tools and others);
- Claude Code's built-in skills (such as `/code-review` and
  `/security-review`);
- an auto-memory folder that Claude Code keeps for this checkout outside
  it, under `~/.claude/projects/`, holding notes from earlier sessions.

None of it is named anywhere in the repository. The only skills the
repository records are SeniorGate's, copied into `.claude/skills/` (ADR
0004). So no one reading the repository can tell what shaped a session's
work, a contributor's sessions may behave differently with nothing to say
why, and nothing says what happens when an outside skill's instructions
differ from CLAUDE.md. Some do: superpowers' session-start text, for one,
tells the session that its skills must be used whenever one might apply,
and that they override default behaviour. And the two session-start
scripts, and the locally run MCP server, run on the maintainer's computer
without anyone here having read them, though ADR 0004 takes as a driver
that no third-party code should run on the maintainer's computer unless it
has been read in full and earns its place.

## Goals

- **G1.** Anyone reading the repository can find what the maintainer's
  sessions load from outside it, and what each piece is for.
- **G2.** Where anything loaded from outside the repository differs from
  this repository's rules, the rules that win are written down.
- **G3.** Every plugin hook, and every plugin MCP server, that runs code
  on the maintainer's computer has been read, and what it does is written
  down.
- **G4.** The list stays current when the maintainer's plugins change,
  with a tool to show what changed.

## Non-goals

- Switching any plugin off, or making every contributor's session load
  the same things. A tracked `.claude/settings.json` that did either was
  considered and turned down (ADR 0005).
- Reading the skill text of the outside plugins, or the code they hold
  that runs only when a session chooses to run it, in advance. Their
  skills are loaded on demand and are subordinate to this repository's
  rules (R3), and such code is read when a session is about to run it
  (R3); only the code that runs unasked is read in advance (R2).
- Listing a contributor's own plugins: the document lists the
  maintainer's, and says that others' may differ.
- Listing plugins on Windows or Linux. The script reads the Claude desktop
  app's folder on macOS, which is what the maintainer uses.
- Running the script's tests in GitHub Actions. No test of a script runs
  there yet; that is TODO.md, T93.

## Requirements

- **R1. The document.** `docs/claude-code-setup.md` lists, as of a date it
  states:
  - every plugin installed in the maintainer's Claude account: its name,
    version, author's name (never an email address or other contact),
    source (a public repository, or "Anthropic" or "the Claude app" where
    it has none), how many skills, agents and commands it brings, whether
    it has hooks or MCP servers, the hash R4 prints, and in a phrase what
    it is for; a field the plugin's manifest doesn't give is shown as
    "none given";
  - for each MCP server a plugin brings, whether it runs on the
    maintainer's computer or is an outside service, and for an outside
    service its address, or "none set";
  - in a line each: the desktop app's own tools, Claude Code's built-in
    skills, and the auto-memory folder (where it is, what it holds, that it
    is never pushed to GitHub, and that CLAUDE.md, not it, is the record);
  - a pointer to `.claude/skills/SENIORGATE.md` for the skills the
    repository itself provides;
  - that a contributor's sessions load whatever their own account and
    computer provide, which may differ.

  It holds no personal data: no account details, no user name, no path
  under a person's home folder other than in the form `~/...`.
  - *Check:* run the R4 script and compare its output with the document's
    list: every plugin it prints is listed, with the same version and hash,
    and the document lists no plugin it doesn't print; and the maintainer
    compares the number of plugins with the plugins the desktop app shows
    as installed. Read the document
    for the other items above, and search it for the maintainer's user name
    and for any email address (an `@` followed by a domain): none found.

- **R2. Code that runs, read.** Every hook a listed plugin defines that
  runs a command, and every MCP server it defines that runs as a program on
  the maintainer's computer, is read in full at the version listed, with
  every file it runs. The document says, for each: when it runs, what it
  reads and writes, whether it reaches the network, and what it adds to the
  session. Anything beyond adding text to the session or answering the
  session's requests (writing files, reaching the network, running other
  programs) is put to the maintainer in the conversation before the
  building pull request asks for approval, as is whether each piece of
  code earns its place; the maintainer's decisions are recorded in that
  pull request's description, and, for code read later under R5, in the
  description of the pull request whose first commit updates the
  document.
  - *Check:* for each plugin the R4 script reports as having hooks or a
    locally run MCP server, the document has an entry for each; the pull
    request's description records each file read and the maintainer's
    decision on anything reported.

- **R3. This repository's rules come first.** CLAUDE.md says that anything
  a session loads that the repository doesn't provide — plugins, and their
  skills, agents, hooks and MCP servers; Claude Code's and the desktop
  app's built-in skills and tools; user-level settings; the auto-memory
  folder — is guidance at most: where it differs from CLAUDE.md, an
  accepted ADR or an approved spec, those win. This covers what a session
  reads as instructions (skills, agents, commands, the text hooks add, the
  memory folder). A setting or hook that Claude Code enforces, such as a
  permission rule or a hook that blocks a tool, is never worked around:
  where it stops something CLAUDE.md asks for, the session tells the
  maintainer and waits. It names
  `docs/claude-code-setup.md` for the list. It also says that a session
  here doesn't run code that comes with an outside plugin (in its skills,
  agents, commands or any other file it holds), at a skill's, agent's or
  command's direction, until it has read it in full, and that it tells the
  maintainer what the code does before running it. The skills copied into `.claude/skills/`
  stay governed by ADR 0004.
  - *Check:* read CLAUDE.md for the rule, the rule on enforced settings
    and hooks, the rule on plugins' code, and the link; the rule covers
    each kind listed here.

- **R4. A script that lists the plugins.**
  `scripts/list-claude-plugins.py`, read-only, prints one line for each
  installed plugin: the same fields as R1's list (name, version, author's
  name, source, counts of skills, agents and commands, hooks, and MCP
  servers, each marked local or remote, with an outside service's
  address), and a SHA-256 hash of the plugin's files, so a change shows
  even when the version doesn't. The hash leaves out only the `manifest.json`
  the app keeps at the top of a plugin's folder, which holds a
  `lastUpdated` date the app sets, not the plugin's own content. Hooks are read from
  the manifest's `hooks` field and the plugin's top-level
  `hooks/hooks.json`; MCP servers from the manifest's `mcpServers` field
  and the plugin's top-level `.mcp.json`; files of those names further down
  (such as a plugin's examples or templates) are ignored. A field the
  manifest leaves out is printed as "none given". By default it reads the
  two places the desktop app installs plugins, under
  `~/Library/Application Support/Claude/local-agent-mode-sessions/`:
  `skills-plugin/<id>/<id>/` (Anthropic's own skills) and
  `<id>/<id>/rpm/plugin_*/` (every other plugin), each a plugin folder
  holding `.claude-plugin/plugin.json`; nothing else under that folder,
  such as a session's working folders, counts as installed. A folder given
  on its command line is read the same way. It fails, with a message and a non-zero exit code, when it finds no
  plugin, or a manifest it can't parse or that has no name. Its output
  holds no absolute path, no user name and no email address. It has tests,
  using Python's standard library only, covering: a folder with two plugins
  (one with hooks and a local MCP server in its top-level files, one
  declaring them in its manifest and holding a nested `.mcp.json` that is
  ignored), one in each of the two places; a `.claude-plugin/plugin.json`
  in a session's working folder (not listed); a manifest with no version or author (printed as "none
  given"); an author with an email address (not printed); an empty folder
  (fails); an unparsable manifest (fails); a changed file (changed hash);
  and a changed top-level `manifest.json` alone (same hash).
  - *Check:* run the tests: each passes, and each failing case fails with
    its own message; run the script on the maintainer's computer and read
    its output for absolute paths, the user name and email addresses
    (none).

- **R5. Keeping it current.** The document names the script and says when
  to run it and what a difference means. CLAUDE.md's check at the start of
  every pull request ([Nothing waits outside the
  repository](../../CLAUDE.md#tracking-work-todomd-and-changelogmd)), and
  the same step in `docs/08-making-changes.md` §2.3, add running the script
  and comparing its output with the document, on the maintainer's computer
  only: the document records the maintainer's setup, so on anyone else's
  computer a difference is expected and isn't recorded. A difference goes in that
  pull request's first commit, as a carry-over: the document updated, with
  the hooks and locally run MCP servers of any new or changed plugin read
  as R2 says first. CLAUDE.md's list of the files that commit may touch
  (TODO.md, CHANGELOG.md and its lessons) gains `docs/claude-code-setup.md`.
  - *Check:* read CLAUDE.md's start-of-pull-request check, its list of the
    files a carry-over commit may touch, docs/08 §2.3 and the document for
    the steps; in the building pull request, the script's output matches
    the document.

- **R6. Links and records.** `docs/08-making-changes.md` §1 and
  `docs/README.md` link the document. CHANGELOG.md has the building pull
  request's entry.
  - *Check:* read each file.

## Threat model

Honest mistakes: a session following an outside skill's or hook's
instruction where it differs from this repository's rules (committing or
merging when CLAUDE.md says not to, skipping review, writing where it
shouldn't), and a plugin update that changes what its code does without
anyone noticing. Not a plugin author who sets out to do harm: reading the
code once, and seeing when its hash changes, shows what it does today and
when it changes, but doesn't stop it from running. Turning a plugin
off is the defence against that, and the maintainer's to choose.

## Principles and rules touched

- None of the principles in "How the website is run": nothing here changes
  the site.
- "Treat the repository as public": R1 and R4 keep personal data out.
- "Keeping the documents right": the listing is a script the document
  names (R4, R5), not commands in the document; every document that
  describes Claude Code sessions is checked (R3, R6).
- "Nothing waits outside the repository": R5 adds to the check it
  describes.
- "Recording decisions": ADR 0005.
- ADR 0004's drivers, that third-party text every session loads is
  pinned and read, and that no third-party code runs unread: ADR 0005 says
  how far this spec meets them for what the repository doesn't provide (R2
  reads the code that runs unasked, late, as it has already run; R3 has a
  plugin's other code read before a session runs it; the skill text isn't read
  or pinned).

## Design

ADR 0005 records the choice to document what is loaded and put this
repository's rules first, rather than doing nothing, switching plugins off
with a tracked `.claude/settings.json`, or copying the plugins into the
repository. It relies on ADR 0004 for the skills the repository does copy.

The desktop app keeps installed plugins in the two places R4 names, each
with a `.claude-plugin/plugin.json` manifest and, where it has them,
`skills/`, `agents/`, `commands/`, `hooks/hooks.json` and `.mcp.json`; a
manifest may also declare hooks and MCP servers itself. Where the app puts
plugins is its own, not documented by Anthropic, so the script fails
rather than printing an empty list when it finds nothing (R4).

## Files and documents affected

- New: `docs/claude-code-setup.md`, `scripts/list-claude-plugins.py` and
  its tests.
- Changed: CLAUDE.md (R3, R5), `docs/08-making-changes.md` §1 and §2.3,
  `docs/README.md`, TODO.md, CHANGELOG.md, and this spec's status line and
  `docs/specs/README.md` (to *implemented*).
- Searched, changed only if they describe Claude Code sessions:
  README.md, `.claude/skills/SENIORGATE.md` (copied text is never edited;
  this file is ours), `docs/reviewing/`.

## Test plan

- R4's tests, run locally, each checked by exit code and message; the
  failing cases seen to fail for their own reason, and the two-plugin case
  seen to pass.
- The script run on the maintainer's computer, its output compared with
  the document (R1, R5).
- Each hook file read; the list of files in the pull request's description
  (R2).
- A search of the changed files and the script's output for the
  maintainer's user name and for any email address.

## Rollout and rollback

Documents and a local script only: no site publish, no AWS, no setting
changed. Undone by reverting the pull request.

## Open questions

None.

## Follow-ups

- Running the tests of `scripts/` in GitHub Actions: T93.
