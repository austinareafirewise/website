# Reviewer briefs

The templates for the briefs a fresh reviewer is given, so any maintainer on
any computer starts from the same text (spec 0001, R11). Each round's
filled-in copy stays in `.claude/state/`, which git ignores, so it is never
pushed to GitHub. How review works is CLAUDE.md's "Reviewing a pull request".

| Template | For |
| --- | --- |
| [builder-check.md](builder-check.md) | A builder check of a draft spec, before review round 1, where spec 0008's R1 says one runs |
| [spec-review.md](spec-review.md) | A review round of a spec, and of the ADRs in the same pull request |
| [adr-review.md](adr-review.md) | What to check in an ADR, and a review round of an ADR in a pull request of its own |
| [code-review.md](code-review.md) | A review round of a change built against a spec, or of one that needs no spec and has review rounds |
| [fact-check.md](fact-check.md) | A check of factual claims, which has no cap: after the last round, and instead of rounds for a correction and the other kinds CLAUDE.md's "Reviewing a pull request" names |
| [lessons-review.md](lessons-review.md) | The regular review of lessons and rules in CLAUDE.md and `docs/this-repository.md`, monthly and whenever a tool's pin moves (spec 0012, R6); not a review round, and with no cap |

Review rounds report at most five findings, most severe first, and leave out
nits, as SeniorGate's review mode does (ADR 0004); a check of facts reports
every false claim. Every report also ends with a "Lessons" list, outside any
cap, as CLAUDE.md's "Reviewing a pull request", step 4, says. A builder
check isn't a review round: it reports every place a builder would have to
guess, with no cap, and its questions are sorted and recorded as CLAUDE.md's
"Specifying a change", under "Writing one", says; until the pull request
that built spec 0008 (2026-12-09), a draft spec went to review round 1
unread by anyone who would build it, and the rounds of #35 found, a few at a
time, gaps a builder would have asked about at once (spec 0008, Problem).
Before this folder existed (until the pull request that built spec 0001),
each brief was written afresh for each round and kept only in
`.claude/state/`, so its text could differ from one round, or one computer,
to the next, and another maintainer had nothing to start from.
