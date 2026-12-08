---
status: proposed
date: 2026-12-07
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Document what Claude Code loads from outside the repository, and put this repository's rules first

## Context and Problem Statement

A Claude Code session here loads plugins, skills, hooks, MCP servers,
built-in tools and an auto-memory folder that the repository doesn't
provide, from the maintainer's Claude account and computer (spec 0002,
Problem). Some of it gives instructions that differ from CLAUDE.md, some of
it runs code on the maintainer's computer, and none of it is recorded in
the repository. ADR 0004 brought SeniorGate's skills in by copying and
pinning them; nothing decides how everything else is treated. What should
the repository do about what its sessions load from outside it?

## Decision Drivers

- Anyone reading the repository should be able to see what shaped a
  session's work.
- Where instructions differ, which ones win must be written down, not left
  to whichever text a session read last.
- ADR 0004's drivers: third-party text every session loads should be
  pinned and read, and no third-party code should run on the maintainer's
  computer unless it has been read in full and earns its place.
- The plugins belong to the maintainer's account and are useful to the
  maintainer beyond this repository; a contributor's setup will differ.
- Keeping a record current costs effort at every pull request; it should
  be small.

## Considered Options

- Do nothing
- Document what is loaded, and put this repository's rules first
- Switch plugins off for this repository with a tracked settings file
- Copy each plugin used here into the repository, pinned

## Decision Outcome

Chosen option: "Document what is loaded, and put this repository's rules
first", because it makes what shapes a session visible and settles which
rules win, at the cost of a list and one script, while leaving the
maintainer's account as it is. Code that runs unasked on the maintainer's
computer (plugins' hooks, and MCP servers run there) is read and
described, late, as it has already run, and the maintainer decides, piece
by piece, whether it earns its place. Other code a plugin holds, which
runs only when a session chooses to run it at a skill's, agent's or
command's direction, is read when a session is about to run it, not in
advance. So ADR 0004's driver about code is met for what runs unasked,
and for the rest only at the point it would run.

ADR 0004's driver about text is met only in part: the outside plugins'
skill text is neither read nor pinned. That is accepted because those
skills are subordinate to CLAUDE.md, accepted ADRs and approved specs
(spec 0002, R3), whereas SeniorGate's skills were adopted as part of how
review is done here, with some of their rules taking precedence.

### Consequences

- Good, because the repository says what its sessions load, and which
  rules win when they differ.
- Good, because the code that runs unasked is read, and a change to it
  shows as a changed hash.
- Bad, because the scripts plugins hold for their skills, agents and
  commands to run (78 under their `skills/` folders alone on 2026-12-07)
  aren't read until a session is about to run one, so the rule that they
  are read first depends on each session following it.
- Bad, because a skill that isn't read can still steer a session in ways
  no one has checked; the rule that CLAUDE.md wins limits that only where
  CLAUDE.md, an ADR or a spec says something.
- Bad, because every pull request gains a step: running the script and
  comparing its output with the list.
- Bad, because the script depends on the desktop app's folder layout,
  which Anthropic doesn't document and may change; the script then fails,
  rather than reporting nothing.

### Confirmation

`docs/claude-code-setup.md` matches the output of
`scripts/list-claude-plugins.py`, and CLAUDE.md carries the rule that its
own rules win, the rule that a session reads a plugin's code before
running it, and the step that compares the two at the start of each pull
request (spec 0002).

## Pros and Cons of the Options

### Do nothing

- Good, because it costs nothing.
- Bad, because what shapes a session stays invisible, and differences
  between outside instructions and CLAUDE.md are settled by chance.
- Bad, because code would keep running unread, against ADR 0004's driver.

### Document what is loaded, and put this repository's rules first

- Good, because it meets the first two drivers fully, and ADR 0004's driver
  about code for what runs unasked, and leaves the maintainer's account
  alone.
- Bad, because skill text stays unread and unpinned, and the list needs
  upkeep.

### Switch plugins off for this repository with a tracked settings file

- Good, because every session here would start with only what the
  repository provides, the same for every contributor.
- Bad, because it gives up skills the maintainer finds useful here.
- Bad, because whether a project's settings can switch off plugins
  installed through a Claude account in the desktop app hasn't been
  tested, and `.claude/` is ignored by git except for `.claude/skills/`, so
  the file would need un-ignoring.

### Copy each plugin used here into the repository, pinned

- Good, because it would meet both of ADR 0004's drivers in full.
- Bad, because the plugins hold over a hundred skills, most unrelated to
  this repository; reading and pinning them all would cost far more than it
  gains, and they would still load from the account as well unless also
  switched off.

## More Information

Spec 0002 is the change that carries this out. Look again if the desktop
app gains a supported way to list or switch off plugins per project, or if
an outside skill is found to have steered work here wrongly despite the
rule.
