---
status: accepted
date: 2026-12-09
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Keep general lessons and rules in CLAUDE.md, and this repository's own in a file CLAUDE.md imports

## Context and Problem Statement

Every rule and lesson for working on this repository goes in CLAUDE.md:
its ground rule "Record every lesson learned" says so, and spec 0004's R1
to R3 set how a lesson reaches it. By 2026-12-09 the file had grown to
1,887 lines. An inventory that day sorted its 213 items into 166 that
would hold in any repository (how bash, git, gh, uv or npm behave; how to
write a check; how to review; the maintainer's own way of working), 26
that hold only here (the website's principles, its pins, its paths, its
spec and TODO.md numbers), and 21 that mix the two. The maintainer wants
CLAUDE.md to be something that can be carried from one project to another,
while what is true only of this repository is still kept and still read
in every session. Where should each kind be kept?

## Decision Drivers

- CLAUDE.md portable: a general rule or lesson can go to another project
  without this repository's names and history coming with it.
- This repository's own rules and lessons still tracked in git and loaded
  in every session, as CLAUDE.md is.
- A lesson recorded as quickly as now: a commit touching only the file it
  goes in, with its claims checked in the next round (spec 0004).
- One place for each rule, so two texts don't drift apart (CLAUDE.md's
  lesson "Point to a rule where it is set").

## Considered Options

- Everything in CLAUDE.md
- This repository's lessons in a standing spec
- This repository's lessons in a file CLAUDE.md imports
- CLAUDE.md split by topic into many imported files

## Decision Outcome

Chosen option: "This repository's lessons in a file CLAUDE.md imports",
because it is the only option that keeps CLAUDE.md portable while this
repository's own rules and lessons stay tracked and are loaded in every
session through one `@path` line, and a lesson for either file is still
recorded in a commit of its own, as fast as today. The maintainer chose
it on 2026-12-09, over a standing spec, which they had first proposed.
Spec 0012 sets the file, the test for which kind an item is, how a lesson
is placed and moved, the first sort, and the regular review.

### Consequences

- Good, because CLAUDE.md can be read, or copied to another project, as
  the general rules alone.
- Good, because this repository's rules are in one file of their own, so
  a reader sees what is particular to it without searching.
- Bad, because every new lesson needs a decision about which file it
  goes in, and an item that is half of each is split, so a reader may
  need both files to follow one rule.
- Bad, because a session that loads CLAUDE.md without the import (the
  file renamed, the line removed) silently loses this repository's
  rules; the regular review is what notices (spec 0012, F1).
- Bad, because accepted ADRs and specs that cite a lesson or a section
  "in CLAUDE.md" stay as written: ADRs 0010, 0012, 0013, 0014 and 0020
  name sections the first sort moves ("How the website is run" and its
  table, "Ground rules", "Merging"), and ADR 0012's confirmation looks
  for that table in CLAUDE.md. A lesson or section they cite that moves
  is found where the repository's file says it went.

### Confirmation

CLAUDE.md has one import line naming the repository's file, and the file
is tracked (`git ls-files`); the ground rule "Record every lesson learned"
says which file a lesson goes in and how it is decided; the regular
review's brief exists in `docs/reviewing/`, and the repository's file
records when it was last reviewed. A review round finding a lesson
recorded in the wrong file, without a reason, reports it against this
ADR.

## Pros and Cons of the Options

### Everything in CLAUDE.md

- Good, because there is one file to read and one place to record.
- Bad, because CLAUDE.md can't be carried to another project without
  carrying this repository's names, pins and history with it.
- Bad, because the file keeps growing past what can be read in one go,
  the point at which its own Lessons introduction says to split it.

### This repository's lessons in a standing spec

- Good, because a spec is reviewed before it changes, so each rule there
  is agreed.
- Bad, because every lesson added would change a spec's requirements,
  which merges only in a pull request of specs and ADRs with review
  rounds: a lesson would wait days instead of being a commit.
- Bad, because a spec records what a change must do, not a running list;
  sessions don't load specs, so its lessons would need pointing to from
  CLAUDE.md anyway.

### This repository's lessons in a file CLAUDE.md imports

- Good, because Claude Code loads an imported file in every session, as
  CLAUDE.md is (spec 0012, "What it relies on").
- Good, because a lesson there is recorded exactly as one in CLAUDE.md is.
- Bad, because the import is one line whose loss is silent.

### CLAUDE.md split by topic into many imported files

- Good, because each file is short and on one subject.
- Bad, because it doesn't by itself separate general from particular:
  each topic file would still mix the two.
- Bad, because many imports mean many lines that can each go missing,
  and a lesson's place is harder to decide.

## More Information

Spec 0012 (T158) builds this. It adds to three accepted ADRs, which
aren't edited: ADR 0004 ("CLAUDE.md's rules win wherever SeniorGate's
differ"), ADR 0005 (this repository's rules first, over what is loaded
from outside it) and ADR 0019 (CLAUDE.md, accepted ADRs and approved
specs win over any skill). Under spec 0012's R2, "CLAUDE.md" in each
means CLAUDE.md and the file it imports, and where the two disagree
CLAUDE.md wins until the regular review settles it. It also adds to ADR
0007: the regular review joins the work fresh subagents keep, held and
watched as a fresh reviewer is, as ADR 0019 added the builder check. It
changes no other ADR's decision: spec 0004's R1 to R3 set that every
lesson is recorded
and how it reaches the main session, and spec 0012 changes only where. ADRs 0006, 0007, 0013 and 0020
cite lessons in CLAUDE.md by name; each cited lesson is general and stays
there. Look at this again if Claude Code stops loading `@path` imports
from CLAUDE.md, or if the repository's file grows past what a session can
read in one go.
