---
status: proposed
date: 2026-12-07
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Bring what Claude Code uses here into the repository, pinned, and switch off what comes from outside it

## Context and Problem Statement

A Claude Code session here loads plugins, skills, hooks, MCP servers,
built-in tools and an auto-memory folder that the repository doesn't
provide, from the maintainer's Claude account and computer (spec 0002,
Problem). Some of it gives instructions that differ from CLAUDE.md, some of
it runs code on the maintainer's computer, none of it is pinned, and almost
none of it is used here. ADR 0004 brought SeniorGate's skills in by copying
and pinning them; nothing decides how everything else is treated. What
should the repository do about what its sessions load from outside it?

## Decision Drivers

- Nothing that can shape development here should come from outside the
  repository unless there is no other choice; what does should be
  documented in full (the maintainer, 2026-12-07).
- ADR 0004's drivers: third-party text every session loads should be
  pinned and read, and no third-party code should run on the maintainer's
  computer unless it has been read in full and earns its place.
- Where instructions differ, which ones win must be written down.
- Nothing should be brought in that isn't used here.
- A change to what is installed or in effect should show, every
  development cycle, without relying on anyone remembering to look.

## Considered Options

- Do nothing
- Document what comes from outside, and put this repository's rules first
- Copy in what is used, pinned, and switch the rest off with a tracked settings file
- Pin plugins through a marketplace the tracked settings file declares

## Decision Outcome

Chosen option: "Copy in what is used, pinned, and switch the rest off with
a tracked settings file", because it is the only option that meets the
first driver and both of ADR 0004's for everything the repository can
control: what is used (on 2026-12-07, Anthropic's `pdf` skill) is copied
and read as SeniorGate's skills are, and the rest doesn't load here. What
can't be controlled from the repository — Claude Code's own bundled skills
and agents, the desktop app's own tools, and any plugin the settings file
proves unable to switch off — is documented in full, and this
repository's rules come first over it. The auto-memory folder moves into
the checkout, in a folder git ignores, so it stays with the repository
without publishing what it holds; since Claude Code takes only an
absolute path for it, that one setting goes in each checkout's untracked
local settings file, written by a script.

"Document what comes from outside" was the first draft of spec 0002. The
maintainer turned it down after reading its consequences: skill text and
code would keep loading unpinned and largely unread, with the rule that
CLAUDE.md wins as the only safeguard.

### Consequences

- Good, because what shapes a session here is in the repository, pinned
  and read, apart from what comes with Claude Code and the desktop app.
- Good, because every development cycle starts with a check that shows
  when something from outside is installed or in effect.
- Bad, because the maintainer's other plugins are unavailable in sessions
  here; using one means bringing it in, read and pinned, in a pull request.
- Bad, because which plugin id the desktop app's Code tab gives its
  plugins (and so which key switches each off) isn't documented for that
  app; until spec 0002's test shows it, switching off may not work, and
  then those plugins can only be documented or removed from the account.
- Bad, because an untracked local settings file overrides the tracked one,
  and Claude Code writes to it itself; the check has to read it too.
- Bad, because the check depends on the desktop app's folder layout, which
  Anthropic doesn't document and may change; the check then says it can't
  look, rather than reporting nothing.
- Bad, because copies go stale: each needs a pull request to update, and a
  scheduled check for new versions (TODO.md, T88).
- Bad, because the memory folder, being ignored by git, isn't shared with
  other contributors or versioned.

### Confirmation

`.claude/settings.json` switches off every plugin the check script
(`scripts/check-claude-setup.py`) finds installed; the copies in
`.claude/skills/` match their records; the script exits 0 on the
maintainer's computer; `docs/claude-code-setup.md` documents what stays
outside; and CLAUDE.md carries the rules and the start-of-cycle step
(spec 0002).

## Pros and Cons of the Options

### Do nothing

- Good, because it costs nothing.
- Bad, because what shapes a session stays invisible, unpinned and
  unread, and differences from CLAUDE.md are settled by chance.

### Document what comes from outside, and put this repository's rules first

- Good, because it makes what is loaded visible, settles which rules win,
  and leaves every plugin available.
- Bad, because skill text and most code stay unpinned and unread, against
  ADR 0004's drivers and the first driver.

### Copy in what is used, pinned, and switch the rest off with a tracked settings file

- Good, because it meets every driver for what the repository can control,
  and brings in only what is used.
- Bad, because unused plugins are unavailable here, copies need updating,
  and switching off desktop-app plugins from the project is untested.

### Pin plugins through a marketplace the tracked settings file declares

- Good, because Claude Code supports it (`extraKnownMarketplaces`, with a
  commit SHA as the pin), and updates are a change of one line.
- Bad, because the plugin's files are fetched from outside when a session
  starts rather than held in the repository, and a marketplace declared in
  project settings applies only once the folder is trusted.
- Bad, because the files a session runs aren't in the repository for
  review in the pull request that changes the pin.

## More Information

Spec 0002 carries this out. Anthropic's documentation on plugin loading,
settings and memory at code.claude.com was read on 2026-12-07. Look again
if the desktop app gains a documented way to switch off plugins per
project, or if a plugin used here can't be copied.
