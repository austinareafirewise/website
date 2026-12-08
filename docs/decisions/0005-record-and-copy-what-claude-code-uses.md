---
status: proposed
date: 2026-12-07
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Record what Claude Code uses in our work, keep pinned reference copies, and switch nothing off

## Context and Problem Statement

A Claude Code session here loads plugins, skills, hooks, MCP servers,
built-in tools and an auto-memory folder that the repository doesn't
provide, from each developer's Claude account and computer (spec 0002,
Problem). A few of them are used in our work; none of them is recorded,
pinned or kept, so a plugin we rely on can disappear or change with
nothing to say what it was. ADR 0004 brought SeniorGate's skills in by
copying and pinning them; nothing decides how everything else is treated.
What should the repository do about what its sessions use from outside
it?

## Decision Drivers

- What is used in our work should survive a plugin being removed or
  changed, and a developer's setup lacking it (the maintainer,
  2026-12-07).
- A developer's own plugins and skills shouldn't be switched off blindly;
  only what we actually use needs care (the maintainer, 2026-12-07).
- ADR 0004's drivers: third-party text every session loads should be
  pinned and read, and no third-party code should run on the maintainer's
  computer unless it has been read in full and earns its place.
- Where instructions differ, which ones win must be written down.
- A change to what is installed or used should show, every development
  cycle, without relying on anyone remembering to look.

## Considered Options

- Do nothing
- Document what comes from outside, and put this repository's rules first
- Switch off everything the repository doesn't provide, and copy in what is used
- Record what is used, keep pinned reference copies, and switch nothing off
- Keep loaded copies of what is used in `.claude/skills/`

## Decision Outcome

Chosen option: "Record what is used, keep pinned reference copies, and
switch nothing off", because it keeps what our work depends on — recorded,
and copied where its licence allows, pinned and read — without taking
anything away from a developer's setup. Copies are kept where Claude Code
doesn't load them, so a developer who has the plugin doesn't get it
twice, and anyone who lacks it can bring it back. What can't be copied is
documented well enough to find again. This repository's rules come first
over anything from outside it, and a check at the start of every
development cycle shows what is installed and used that the record
doesn't cover.

The two options before it were each chosen in turn and then turned down by
the maintainer after reading their consequences in spec 0002's drafts:
documenting alone kept nothing, and switching off everything not copied in
took away plugins and skills developers may rely on for other work, for
little gain where they aren't used.

### Consequences

- Good, because what our work depends on is recorded, and kept, pinned,
  where its licence allows.
- Good, because developers keep their own setups.
- Good, because a newly used plugin or skill shows at the start of the
  next development cycle.
- Bad, because unused plugins still load, with whatever instructions they
  carry; only the rule that this repository's rules come first stands
  against them.
- Bad, because installed plugins' hooks run their own scripts at every
  session start, unread, before a session can apply any rule; ADR 0004's
  driver that no third-party code runs unread isn't met for them. The
  check records each hook and shows when one is added or changed, but
  doesn't stop it running.
- Bad, because the check reads the desktop app's folders, whose layout
  Anthropic doesn't document, and Claude Code's session transcripts, whose
  line format it doesn't; when they
  change, the check says it can't look rather than reporting nothing.
- Bad, because reference copies go stale: each needs a pull request to
  update, and a scheduled check for new versions (TODO.md, T88).
- Bad, because some of what is used (the desktop app's own skills and
  tools, Claude Code's bundled ones) can't be copied, and is only
  documented.

### Confirmation

`docs/claude-code-setup.md` records everything the check script
(`scripts/check-claude-setup.py`) finds used; the copies in
`vendor/claude/` and `.claude/skills/` match their records; the script
exits 0 on the maintainer's computer; and CLAUDE.md carries the rules and
the start-of-cycle step (spec 0002).

## Pros and Cons of the Options

### Do nothing

- Good, because it costs nothing.
- Bad, because what our work depends on can disappear with nothing to say
  what it was, and differences from CLAUDE.md are settled by chance.

### Document what comes from outside, and put this repository's rules first

- Good, because it makes what is loaded visible and settles which rules
  win.
- Bad, because nothing is kept: a plugin that disappears is gone.

### Switch off everything the repository doesn't provide, and copy in what is used

- Good, because what shapes a session here would be in the repository.
- Bad, because it takes away plugins and skills developers may use for
  other work, and whether the desktop app honours a project's switch is
  undocumented.

### Record what is used, keep pinned reference copies, and switch nothing off

- Good, because it keeps what is used and leaves developers' setups alone.
- Bad, because unused plugins still load, and the check relies on
  undocumented layouts.

### Keep loaded copies of what is used in `.claude/skills/`

- Good, because every session here would have the copies, whatever its
  developer has installed.
- Bad, because a developer who also has the plugin would get each skill
  twice, under two names.

## More Information

Spec 0002 carries this out. Anthropic's documentation on plugin loading,
settings and memory at code.claude.com was read on 2026-12-07. Look again
if an unused plugin is found steering work here wrongly despite the rules,
or if the desktop app documents its plugin layout.
