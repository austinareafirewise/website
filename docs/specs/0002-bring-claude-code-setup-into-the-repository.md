# Spec 0002: Bring what Claude Code uses here into the repository, and switch off what comes from outside it

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-07
- **Decisions** (all by the maintainer, 2026-12-07):
  - nothing that can affect how development is done here — plugins,
    skills, hooks, memory or other code — comes from outside the
    repository unless there is no other choice; what does is documented in
    full; either way, this repository's rules come first;
  - what is used here is copied into the repository and pinned; what isn't
    used is not copied; the rest is switched off with a tracked settings
    file;
  - of the plugins installed in the maintainer's Claude account, only
    Anthropic's `pdf` skill has been used here (as well as the desktop
    app's `built-in-browser` skill, which is about the app's own browser
    pane), so `pdf` is the one copied in;
  - a copy is brought in as SeniorGate's skills are: its files copied into
    `.claude/skills/`, pinned by commit and file, read in full, nothing
    fetched when a session runs;
  - Claude Code's own bundled skills and agents, and the desktop app's own
    tools, are kept, as they come with the tools themselves, and documented;
  - the auto-memory folder moves into the checkout, in a folder git
    ignores, so it stays with the repository without being published;
  - at the start of every development cycle, what is loaded and in effect
    is checked against what the repository provides and pins, and any
    difference is recorded;
  - the maintainer's own skills, uploaded to the Claude account, may be
    named publicly with what each is for; they have no public home yet,
    and the document says so;
  - what is copied in is checked for newer versions on a schedule (T88);
  - an earlier draft of this spec, reviewed in rounds 1 to 3, kept the
    plugins outside the repository and only documented them; the
    maintainer turned that down after reading its consequences (ADR 0005).

## Problem

A Claude Code session in this repository loads more than the repository
provides. On the maintainer's computer, on 2026-12-07, that was:

- 13 plugins installed through the maintainer's Claude account in the
  Claude desktop app: 108 skills, 7 agents, 1 command and 11 MCP servers
  between them, and scripts that their skills tell a session to run. Two of
  them, superpowers and research-superpowers, run a script at every session
  start that adds instructions to the session; one MCP server runs as a
  program on the maintainer's computer;
- the desktop app's own tools (its browser, terminal, session and other
  tools), and Claude Code's own bundled skills and agents;
- an auto-memory folder that Claude Code keeps for this checkout outside
  it, under `~/.claude/projects/`, which sessions read and write.

None of it is named in the repository, and none of it is pinned or was
read before it ran. Some of it gives instructions that differ from
CLAUDE.md: superpowers' session-start text, for one, tells the session that
its skills must be used whenever one might apply and that they override
default behaviour. Yet this repository's session history shows only three
skills ever used from outside it: Anthropic's `pdf` and `built-in-browser`
skills, and Claude Code's bundled `claude-api` skill. ADR 0004 takes as
drivers that third-party text every session loads is pinned and read, and
that no third-party code runs on the maintainer's computer unless it has
been read in full and earns its place; for everything but SeniorGate's
skills, neither holds today.

## Goals

- **G1.** What can shape development here comes from the repository,
  pinned and read, except where there is no other choice.
- **G2.** What does come from outside the repository is documented in
  full, and this repository's rules come first over all of it.
- **G3.** At the start of every development cycle, a check shows whether
  what is loaded and in effect matches what the repository provides, and a
  difference is recorded.

## Non-goals

- Copying plugins or skills that aren't used here.
- Removing plugins from the maintainer's Claude account: they are switched
  off for this repository only.
- Running the check script's tests in GitHub Actions: TODO.md, T93.
- Checking the pinned copies in GitHub Actions: TODO.md, T86.
- Checking for newer upstream versions: TODO.md, T88.
- Listing plugins on a computer other than macOS with the Claude desktop
  app: there, the check script says it can't list plugins, and the
  contributor checks by hand, as the document says.

## Requirements

- **R1. The pdf skill, copied and pinned.** Anthropic's `pdf` skill is
  copied into `.claude/skills/pdf/` from its public repository
  (<https://github.com/anthropics/skills>, `skills/pdf/`), with its
  `LICENSE.txt` (Apache 2.0), at a commit recorded with each file's git
  blob SHA in `.claude/skills/ANTHROPIC-SKILLS.md`, kept as SeniorGate's
  are (ADR 0004): third-party text, never edited here. Every file,
  including its scripts, is read in full before it is committed.
  - *Check:* each copied file's `git hash-object` equals the blob SHA the
    record gives, which equals the file's blob at the recorded commit in
    the public repository (`gh api`); the pull request's description lists
    the files read.

- **R2. A tracked settings file.** `.claude/settings.json` is tracked
  (`.gitignore` un-ignores it, as it does `.claude/skills/`) and:
  - switches off, for this repository, every plugin installed in the
    maintainer's Claude account, in `enabledPlugins`, each by its plugin
    id: `<manifest name>@<origin>`, where the origin is the one Claude
    Code gives the desktop app's plugins (Design), established by R2's
    test;
  - holds nothing else unless a requirement here needs it.

  Auto-memory points at `.claude/state/memory/` in the checkout, which git
  ignores. Claude Code takes only an absolute path or one starting `~/`
  for `autoMemoryDirectory`, so a path into whichever checkout is in use
  can't go in the tracked file: `scripts/setup-claude-memory.py` writes it,
  as that checkout's absolute path, into the untracked
  `.claude/settings.local.json`, leaving any other key there as it is. The
  document says to run it once in each checkout.

  `.gitignore` tracks `.claude/settings.json` and still ignores
  `.claude/settings.local.json`, `.claude/state/` and the rest of
  `.claude/`. Spec 0001's R13, which says only `.claude/skills/` is
  tracked, is widened accordingly (a note on R13, made in this spec's pull
  request), and `.gitignore`'s comment and CLAUDE.md's note on `.claude/`
  say so.

  Whether each setting takes effect in the desktop app's Code tab is
  tested in a new session after the files are in place (Design).
  - *Check:* in a new session in this checkout, none of the switched-off
    plugins' skills, agents, commands or MCP servers (and their tools)
    appear in what the session shows as loaded; superpowers' and
    research-superpowers' session-start text doesn't appear; and a memory
    written in that session lands in `.claude/state/memory/`. The results
    are quoted in the pull request's description. `git check-ignore`
    reports `.claude/settings.json` as not ignored, and
    `.claude/settings.local.json` and a path under `.claude/state/` as
    ignored.

- **R3. No other choice: what stays outside, documented.**
  `docs/claude-code-setup.md` documents each thing a session here loads
  that the repository doesn't provide, and why there is no other choice:
  Claude Code's bundled skills and agents, the desktop app's own tools,
  skills and built-in plugins, connectors attached to the maintainer's
  Claude account (MCP servers that come with the account rather than a
  plugin), and any plugin R2's test shows can't be switched off from the
  repository. For each: what it is, where it comes from, what it can do (a
  hook or MCP server that runs code is read in full, and what it does is
  described), how its version is known, and that this repository's rules
  come first. A plugin that can't be switched off is also put to the
  maintainer, who decides whether to remove it from the account; the
  decision is recorded in the pull request's description.
  - *Check:* read the document against R2's test results and the check
    script's output: every item loaded from outside has an entry with each
    point above.

- **R4. The record of what is installed.** The same document lists every
  plugin installed in the maintainer's Claude account as of a date it
  states: its name, version, author's name (never an email address or
  other contact), source, and whether it is switched off here, with, in a
  phrase, what it is for. A field the plugin's manifest doesn't give is
  "none given". The source is the manifest's `repository`; failing that,
  the repository the desktop app records for it; failing that, where the
  app says it came from (Anthropic's catalog, the plugin directory, or
  uploaded to the account). The maintainer's own uploaded skills
  (printable-form-design, editorial-standards, policy-commentary) are
  named, and the document says they have no public home yet. It holds no
  personal data: no account details, no user name, and no path under a
  home folder other than in the form `~/...`.
  - *Check:* the check script's listing (R6) and the document agree, plugin
    for plugin; the maintainer compares the count with the plugins the
    desktop app shows as installed; a search of the document finds neither
    the maintainer's user name nor any email address.

- **R5. This repository's rules come first.** CLAUDE.md says:
  - what the repository provides for Claude Code (`.claude/skills/` and
    `.claude/settings.json`), and that nothing else that can shape
    development here is brought in from outside unless there is no other
    choice, in which case it is documented in `docs/claude-code-setup.md`;
  - that anything a session reads as instructions that the repository
    doesn't provide (skills, agents, commands, text a hook adds, memory)
    is guidance at most: where it differs from CLAUDE.md, an accepted ADR
    or an approved spec, those win;
  - that a setting or hook Claude Code enforces, such as a permission rule
    or a hook that blocks a tool, from any settings file (the managed,
    user, project or local one, `.claude/settings.local.json` included), is
    never worked around: where it stops something CLAUDE.md asks for, the
    session tells the maintainer and waits;
  - that a session doesn't run code from outside the repository that a
    skill, agent or command tells it to run until it has read it in full
    and told the maintainer what it does;
  - that the auto-memory folder is a working aid, not a record: what
    should last goes into CLAUDE.md, TODO.md or `.claude/state/`, as now.

  The skills copied into `.claude/skills/` stay governed by ADR 0004 and
  their record files.
  - *Check:* read CLAUDE.md for each point and the link to the document.

- **R6. The check at the start of every development cycle.**
  `scripts/check-claude-setup.py`, read-only, checks and reports:
  - each copy in `.claude/skills/` against its record file's blob SHAs:
    any file changed, missing or not recorded is a difference;
  - every plugin installed in the desktop app's two plugin places (Design),
    listed with R4's fields, and whether `.claude/settings.json` switches
    it off: a plugin counts as switched off only when its exact plugin id
    (R2) is `false`; one installed but not switched off is a difference;
  - `.claude/settings.local.json`: an `autoMemoryDirectory` other than this
    checkout's `.claude/state/memory/`, or one missing, is a difference, as
    is any `enabledPlugins` or `hooks` there;
  - anything at user level that adds skills, agents, commands, hooks,
    plugins or instructions (`~/.claude/skills/`, `~/.claude/agents/`,
    `~/.claude/commands/`, `~/.claude/CLAUDE.md`, and `enabledPlugins`,
    `hooks` or `autoMemoryDirectory` in `~/.claude/settings.json`): any
    such thing is a difference.

  It exits 0 only when it has looked at everything above and found no
  difference; it exits non-zero with a message when it finds a difference,
  and with a different message and exit code when it can't look (no
  plugin found in either place, a manifest it can't parse, not macOS).
  Its output holds no absolute path, no user name and no email address. It
  reads hooks and MCP servers only from a plugin's manifest and its
  top-level `hooks/hooks.json` and `.mcp.json`. It has tests, using
  Python's standard library only, with a made-up home folder and app
  folder, covering: everything matching (exit 0); each kind of difference
  above (its own message); a plugin switched off under the right name but
  the wrong origin (a difference); a changed, a missing and an extra
  copied file;
  a plugin found in a session's working folder (ignored); one of the two
  plugin places empty (can't look); a manifest with no version or author
  ("none given"); an author with an email address (not printed); an
  unparsable manifest (can't look).
  - *Check:* run the tests: each passes, and each failing case fails with
    its own message and exit code; run the script on the maintainer's
    computer after R1 and R2 are in place: exit 0, and its output holds no
    absolute path, user name or email address.

- **R7. Running the check, and recording what it finds.** CLAUDE.md's step
  at the start of every pull request ([Nothing waits outside the
  repository](../../CLAUDE.md#tracking-work-todomd-and-changelogmd)), and
  the same step in `docs/08-making-changes.md` §2.3, add, on the
  maintainer's computer: running the script, and comparing the skills, agents,
  commands and MCP servers the session itself shows as loaded with the
  list in
  `docs/claude-code-setup.md`. A difference is recorded in that pull
  request's first commit, as a carry-over: the document updated (a new
  plugin installed, a version changed) or, where something from outside is
  now in effect that shouldn't be, an item in TODO.md for switching it off.
  CLAUDE.md's list of the files a carry-over commit may touch gains
  `docs/claude-code-setup.md`. On another contributor's computer, the
  script is run and its differences are reported to the maintainer, not
  recorded.
  - *Check:* read CLAUDE.md, docs/08 §2.3 and the document for these
    steps.

- **R8. The memory moved.** `scripts/setup-claude-memory.py` (R2) is run
  in the maintainer's checkout first. The notes in the auto-memory folder under
  `~/.claude/projects/` for this checkout are moved to the folder R2 names,
  and the old folder's notes are removed only with the maintainer's OK.
  - *Check:* the new folder holds every note the old one held (by name and
    content); the pull request's description says what became of the old
    folder.

- **R9. Links and records.** `docs/08-making-changes.md` §1,
  `docs/README.md` and CLAUDE.md link the document; `.claude/skills/`'s
  records are named in it. CHANGELOG.md has the building pull request's
  entry.
  - *Check:* read each file.

## Threat model

Honest mistakes: a session following instructions from outside the
repository that differ from its rules; code from outside running unread; a
plugin installed or updated in the maintainer's account, or a setting
changed, without anyone noticing; personal data reaching the repository;
and a copy in `.claude/skills/` edited by accident. Not a plugin author or
an upstream repository that sets out to do harm: the copies are pinned and
read, but the check shows only what is installed and in effect, and a
plugin that can't be switched off is documented, not contained.

## Principles and rules touched

- None of the principles in "How the website is run": nothing here changes
  the site.
- "Treat the repository as public": R4 and R6 keep personal data out; R2
  keeps the memory folder out of git.
- "Keeping the documents right": the check is a script the documents name
  (R6, R7); every document that describes Claude Code sessions is checked
  (R5, R9).
- "Nothing waits outside the repository": R7 adds to the check it
  describes.
- "Keeping state on local disk": the memory folder joins `.claude/state/`
  (R2, R8).
- "Recording decisions": ADR 0005.
- ADR 0004's drivers, that third-party text every session loads is pinned
  and read, and that no third-party code runs unread: met for everything
  the repository provides (R1) and for what is switched off (R2); for what
  stays outside, met only as far as R3 reads it.

## Design

ADR 0005 records the choice: copy in what is used, pinned, and switch the
rest off with a tracked settings file, rather than doing nothing, only
documenting what comes from outside, or pinning plugins through a
marketplace the settings file declares. It relies on ADR 0004 for how
copies are kept.

Anthropic's documentation (code.claude.com, read 2026-12-07) says every
plugin has an id `<name>@<origin>`, and a project's `.claude/settings.json`
can switch one off by setting that id to `false`, which a local settings
file can override. Plugins synced from a claude.ai account have the origin
`synced`; plugins loaded from a folder have `inline`. The desktop app keeps
data for this computer's plugins under `~/.claude/plugins/data/` in
folders named `<name>-inline`, which suggests `inline` here, but the
documentation doesn't say so for the desktop app; R2's test settles which,
and R3 covers whatever can't be switched off. `autoMemoryDirectory` takes
an absolute path or one starting `~/`, and a project's value applies only
once the folder is trusted. The `claude` command isn't installed on the
maintainer's computer, so the check script reads the app's folders rather
than asking Claude Code.

The desktop app installs plugins in two places under
`~/Library/Application Support/Claude/local-agent-mode-sessions/`:
`skills-plugin/<id>/<id>/` (Anthropic's own skills) and
`<id>/<id>/rpm/plugin_*/` (every other plugin, with the app's
`rpm/manifest.json` recording where each came from). Each plugin folder
holds `.claude-plugin/plugin.json`. Nothing else under that folder, such
as a session's working folders, counts as installed. The layout is the
app's own, not documented by Anthropic, so the script says it can't look,
rather than reporting nothing, when either place is empty.

The `pdf` skill the app installs differs from the public repository's in
four of its eight scripts (2026-12-07); the public repository's is copied,
since its files can be checked against a commit anyone can see.

## Files and documents affected

- New: `.claude/skills/pdf/` (copied), `.claude/skills/ANTHROPIC-SKILLS.md`,
  `.claude/settings.json`, `docs/claude-code-setup.md`,
  `scripts/check-claude-setup.py` and its tests,
  `scripts/setup-claude-memory.py`.
- Changed in this spec's pull request: spec 0001's R13 (a note that this
  spec widens it).
- Changed: `.gitignore` and its comment, CLAUDE.md (R5, R7, and its note
  on `.claude/` under "Lessons learned"), `docs/08-making-changes.md`
  §1 and §2.3, `docs/README.md`, CHANGELOG.md, and
  this spec's status line and `docs/specs/README.md` (to *implemented*).
- Searched, changed only if they describe Claude Code sessions:
  README.md, `.claude/skills/SENIORGATE.md` (ours, not a copy),
  `docs/reviewing/`.

## Test plan

- R1: each copied file's blob SHA checked against the record and the
  public repository.
- R2: a new session in this checkout, as R2's check says (skills,
  agents, commands, MCP servers, session-start text, memory), its results
  quoted; `git check-ignore` on the three paths.
- R6: the tests, each checked by exit code and message, the failing cases
  seen to fail for their own reason; the script on the maintainer's
  computer.
- R4, R6: a search of the document and the script's output for the
  maintainer's user name and any email address.

## Rollout and rollback

No site publish and no AWS. The settings file takes effect in the next
session started in the checkout, and only once the folder is trusted.
Undone by reverting the pull request; the memory notes are then pointed
back at, or copied back to, the old folder. Removing the old memory folder
can't be undone, so it waits for the maintainer's OK (R8).

## Open questions

None.

## Follow-ups

- T86: check the pinned copies in GitHub Actions.
- T88: check the copies for newer upstream versions.
- T93: run the tests of `scripts/` in GitHub Actions.
