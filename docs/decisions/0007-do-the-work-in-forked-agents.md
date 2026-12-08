---
status: proposed
date: 2026-12-08
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Do the work in forked agents, with the main session watching

## Context and Problem Statement

A Claude Code session here can do its work itself, or hand it to agents:
fresh subagents, which know only their brief, or forks, which start with
the whole conversation. Until 2026-12-08 a session did most work itself and
used fresh subagents for review rounds and checks of facts, which must stay
independent (CLAUDE.md, "Reviewing a pull request"), and for reading large
copies in full. While it worked, it couldn't tell the maintainer where
things stood, and steps that didn't depend on each other ran one after
another. How should a session divide its work between itself and its
agents?

## Decision Drivers

- The maintainer's time waiting, and wanting to see where long work stands
  while it runs (CLAUDE.md, lessons on waiting).
- Independent steps finishing sooner when run side by side.
- An agent doing the work needs what the session already knows; a brief
  that retells it drops detail.
- Review must stay independent of the author's view.
- Two agents changing the same file, or both committing, would overwrite
  or tangle each other's work.
- Every agent's work survives a crash or compaction (CLAUDE.md, "Keeping
  state on local disk").

## Considered Options

- The main session does the work itself
- Fresh subagents, each with a written brief
- Forks with the session's full context, the main session watching
- A mix chosen case by case, with no rule

## Decision Outcome

Chosen option: "Forks with the session's full context, the main session
watching", because a fork starts with everything the session knows, so
nothing is lost in a brief. That is what sets it apart: fresh subagents
also run side by side while the main session watches, but each knows only
what its brief retells. The main session checks each fork's state file
about every 15 seconds, reports to the maintainer about once a minute, and
starts the next step as soon as one ends. Review rounds, checks of facts
and reading a large copy in full keep fresh subagents, as before. Commits
and pushes stay with the main session, and a file two agents could both
change is given to one. Quick things (a question, a read, a single edit)
stay in the main session, and the maintainer may tell a session to do
something itself. Spec 0004 carries this out.

### Consequences

- Good, because the maintainer hears where work stands while it runs.
- Good, because independent steps finish sooner, and the next one starts
  as soon as one ends.
- Good, because a fork needs no brief retelling the conversation.
- Bad, because a fork carries the whole conversation, which costs more to
  run than a brief, and grows with the session.
- Bad, because a fork shares the author's view, so it is no use for
  review; the rule must keep the two apart.
- Bad, because the main session sees a fork's work only through its
  report and state file, and must check it before relying on it (spec
  0004, R11).

### Confirmation

CLAUDE.md's "Claude Code sessions" states the rule (spec 0004); review
briefs in `docs/reviewing/` still name a fresh subagent; and
`scripts/check-claude-setup.py` lists the `fork` agent among what sessions
here use.

## Pros and Cons of the Options

### The main session does the work itself

- Good, because nothing is handed over, and nothing is lost in a handover.
- Bad, because the session can't report while it works, and runs
  independent steps one after another.
- Bad, because the conversation fills with the work's detail, so it is
  compacted sooner.

### Fresh subagents, each with a written brief

- Good, because each brief is small and cheap to run, and its agent's
  view is independent, as review needs.
- Good, because they too run in parallel while the main session watches.
- Bad, because the brief must retell what the session knows, and what it
  leaves out the agent doesn't know.

### Forks with the session's full context, the main session watching

- Good, because a fork knows what the session knows.
- Good, because the main session is free to watch and report.
- Bad, because each fork costs more than a fresh subagent.
- Bad, because a fork isn't independent, so it can't review.

### A mix chosen case by case, with no rule

- Good, because each case gets what suits it.
- Bad, because sessions would divide the work differently, and the
  maintainer couldn't count on hearing where work stands.

## More Information

The maintainer decided this on 2026-12-08, during #24, and asked the same
day for running work to be checked about every 15 seconds. Spec 0004
carries it out. Look again if forks become much costlier, or if a fork's
work is found to have gone wrong unseen.
