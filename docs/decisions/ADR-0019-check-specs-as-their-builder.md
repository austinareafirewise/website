---
status: accepted
date: 2026-12-09
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Check each draft spec once, as its builder would, before its first review round

## Context and Problem Statement

A spec goes from Claude's draft, through the maintainer's answers to its
open questions, to review rounds that stop when a round finds nothing
material, or after five (CLAUDE.md, "Specifying a change" and "Reviewing a
pull request"). Each round reports at most five findings (ADR 0004), so
the places where a builder would have to guess come out a few at a time:
#35's five rounds reported 4, 2, 2, 5 and 3 findings, and one rule changed
in four of them (spec 0008, Problem). How should the gaps a builder would
hit be found before review, so the rounds judge a spec with fewer of them
left?

## Decision Drivers

- Fewer review rounds, each with less to find, since every round costs a
  fresh reviewer's run, the author's checks and fixes, and the
  maintainer's time (ADR 0015).
- Independence: whoever looks for gaps must not share the author's
  assumptions, which is why review uses fresh subagents rather than forks
  (ADR 0007).
- The maintainer is asked every question a draft leaves open, all at once,
  before the first review round (spec 0001, R6), and no more than
  needs the maintainer: a question a sensible builder could settle
  without changing what gets built needn't wait on the maintainer.
- The review rounds, their cap and their stop rules stay as they are (ADRs
  0004 and 0015).
- CLAUDE.md, accepted ADRs and approved specs win over any skill (CLAUDE.md,
  "Claude Code sessions").

## Considered Options

- No check before review, as today
- A builder check by a fresh subagent before round 1
- An extra review round before round 1
- More questions to the maintainer, from the author alone
- The superpowers plugin's process, wholesale

## Decision Outcome

Chosen option: "A builder check by a fresh subagent before round 1",
because it looks for exactly what review rounds keep finding (places a
builder would have to guess) in one uncapped pass, from a context that
doesn't share the author's assumptions, and sends the maintainer only the
questions that need the maintainer, together with the draft's other open
questions. It leaves the review rounds, their cap and their stop rules as
they are. It is adapted from the "builder check" of the superpowers
plugin's brainstorming skill (7.0.2), with our own tracked brief and the
reading rules every fresh agent here follows. Spec 0008, R1, sets the
rule.

It adds to four accepted ADRs without changing them: to ADR 0007's list
of what keeps fresh subagents, the builder check; to the review log ADR
0015's Confirmation describes, a line for the builder check above round
1; beside ADR 0004's cap of five findings, which applies to review
rounds, a check with no cap, as it isn't a round; and to ADR 0002's
Confirmation, where a build lists each requirement with its evidence,
the failure cases it builds (spec 0008, R4).

### Consequences

- Good, because a builder's questions are found together, before review,
  rather than five at most a round.
- Good, because the maintainer's part of them is asked once, with the
  draft's other questions.
- Good, because the author's calls are written into the spec and marked,
  so review can question them.
- Bad, because every new spec and every amendment that adds or alters a
  requirement waits for one more agent's run, and the checkout is held
  while it reads.
- Bad, because the author sorts the questions, and could settle as the
  author's call one that was the maintainer's; review rounds are the
  safeguard.

### Confirmation

`docs/reviewing/builder-check.md` exists, and CLAUDE.md, "Specifying a
change", names the check; each spec pull request that spec 0008's R1
covers records the builder check in its review log, above round 1; each
spec's Decisions marks the author's calls as Claude's.

## Pros and Cons of the Options

### No check before review, as today

- Good, because it costs nothing more before review.
- Bad, because gaps are found at most five a round, and each round has a
  fixed cost; #35 ran the five rounds CLAUDE.md allows.

### A builder check by a fresh subagent before round 1

- Good, because it reads as a builder, the reader every requirement is
  written for, and its questions aren't capped.
- Good, because a fresh subagent knows only its brief, as review does.
- Neutral, because a fork could do it more cheaply, but would carry the
  author's conversation and assumptions with it; ADR 0007 keeps fresh
  subagents for review rounds, checks of facts and reading a large copy,
  and this decision adds the builder check to that list.
- Bad, because it is one more agent's run for each spec.

### An extra review round before round 1

- Good, because it uses a brief we already have.
- Bad, because a round is capped at five findings and leaves out what
  isn't a defect, so it finds gaps no faster than the rounds after it.
- Bad, because it would count toward, or need an exception from, the
  five-round stop rule.

### More questions to the maintainer, from the author alone

- Good, because it needs no agent.
- Bad, because the author can't see the gaps that come from the author's
  own assumptions, which is what independence is for.
- Bad, because it moves to the maintainer questions a builder could settle.

### The superpowers plugin's process, wholesale

- Good, because it is a whole process, written and used elsewhere.
- Bad, because it writes design documents and plans into
  `docs/superpowers/`, beside our own specs, ADRs and briefs, so the same
  thing would be recorded in two places.
- Bad, because its skills are guidance at most here, and its steps (its
  approval gate, its plans, its review) differ from rules CLAUDE.md and
  our ADRs already set.

## More Information

Spec 0008 sets the rule (R1) along with three other changes to how specs
are written and built. The sources weighed were the superpowers plugin
7.0.2 (https://github.com/obra/superpowers, MIT licence; recorded in
`docs/claude-code-setup.md`), its brainstorming skill's
`builder-check-prompt.md` and its writing-plans skill, read on
2026-12-09; and #35's review log. Look at this again if T89's benchmark
shows the check doesn't reduce what round 1 finds, or once review is
automated (T15).
