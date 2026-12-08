---
status: accepted
date: 2026-12-08
decision-makers: the maintainer
consulted: independent reviewers, in the review rounds of pull requests #3 to #5
informed: anyone working on the repository
---

# Review each pull request in rounds by fresh, independent reviewers, until a round finds nothing material

## Context and Problem Statement

The repository has one maintainer. GitHub doesn't let anyone approve their own pull
request, so merging after reading it is the approval
(`docs/08-making-changes.md` §2.3). In pull request #3 (2026-10-31) the
first round of review was by the author and the next four by independent
reviewers, and CLAUDE.md (#4) made rounds of independent review the rule
(CLAUDE.md, "Reviewing a pull request"). This ADR records that decision
after the fact (spec 0001, R19). How should a pull request be reviewed
before it merges?

## Decision Drivers

- "Independent review finds what the author misses — and an independent
  reviewer is sometimes wrong" (CLAUDE.md, "Writing and reviewing").
- "A reviewer told what to look for finds that and little else" (CLAUDE.md,
  "Reviewing a pull request", step 1).
- Rounds must converge: in #3, round 3 found more than round 2, much of it
  in code added to answer round 2, until the scope was written down and
  fixes only fixed what was found (#3's review log).

## Considered Options

The record shows only the first of these in use besides the one chosen:
the author's own review, as #3's first round. A single independent review
is listed as the other option that could have been chosen; the record
doesn't show it in use.

- Review by the author
- One independent review
- Rounds of fresh, independent review against a stated scope, until a
  round finds nothing material, with conditions for stopping to ask a
  person

## Decision Outcome

Chosen option: "Rounds of fresh, independent review against a stated
scope, until a round finds nothing material, with conditions for stopping
to ask a person". Each round has a fresh reviewer (a new subagent, not a
fork carrying the author's conversation, as #4 set it), given the pull request's
scope and threat model (or its spec) but not the earlier rounds' findings;
claims are tested, not asserted; the author reproduces each finding before
fixing it, and fixes only what was found. The rounds stop when one finds
no blocking or should-fix finding that reproduces, or, for a person to
decide, when they stop converging: a finding comes back, the count doesn't
fall, the findings are mostly in the previous round's fixes, what is left
is taste, or five rounds have run. Lessons and record updates pushed after
the last round get a check of their factual claims (CLAUDE.md, "Reviewing
a pull request" and "When to stop"). A few kinds of pull request get only
a check of their factual claims, with no rounds: a correction, one that
changes only TODO.md and its changelog entry, and the others CLAUDE.md's
"Reviewing a pull request" lists (spec 0001).

### Consequences

- Good, because what the author can't see gets a reader who hasn't seen
  the author's reasoning, round after round.
- Good, because the stated scope and the stop conditions keep the rounds
  from raising the bar each time.
- Bad, because each round takes time, and a pull request waits for every
  round to finish.
- Bad, because a reviewer can be wrong, so each finding costs a
  reproduction.

### Confirmation

Each pull request's description carries its review log: each round's
counts by rank, what reproduced, and what was fixed or declined
(CLAUDE.md, "One round", step 7).

## Pros and Cons of the Options

### Review by the author

- Good, because it is quick.
- Bad, because the author misses what they missed when writing it; in #3
  the first independent round found a blocking problem after the author's
  own round.

### One independent review

- Good, because it adds a second reader at a fixed cost.
- Bad, because a fix can add a new problem that no one then reads.

### Rounds of fresh, independent review against a stated scope, until a round finds nothing material, with conditions for stopping to ask a person

- Good, because each fix is read by someone new, and the rounds end on a
  clean one or with a person's decision.
- Bad, because it is the slowest of the three.

## More Information

Set in pull requests #3 and #4 (2026-10-31). Later decisions built on it:
the yardstick a spec gives each round (ADR 0002), a cap of five findings a
round and no nits (ADR 0004); and ADR 0007 kept fresh subagents, not
forks, as reviewers when forks took over the rest of the work. Look at this again if rounds regularly fail to converge, or if
the benchmark in TODO.md, T89, shows the briefs missing what they should
find.
