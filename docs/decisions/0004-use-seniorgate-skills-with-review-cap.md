---
status: proposed
date: 2026-12-07
decision-makers: the maintainer
consulted: Claude (reading SeniorGate's repository), independent reviewers of #15
informed: anyone who works on this repository
---

# Use SeniorGate's skills, copied and pinned, with its review cap, without its hooks, gate script or benchmark

## Context and Problem Statement

SeniorGate (<https://github.com/moelsaka01/seniorgate>, MIT) is a set of
four Claude Code skills, a gate script its hooks can run, and a benchmark,
SeniorBench. The maintainer wants it brought in. Its own published results
matter to how:

- its gain on review tasks came almost entirely from cleaner reviews with
  fewer extra findings, which its cap of five findings and its leaving
  out of nits are meant to produce (its results don't test the cap on its
  own); it didn't find the defect a human reviewer found
  any more often than no skill did;
- its gates showed no measurable gain on its senior rate, at about twice
  the time;
- a one-line prompt ("You are a senior backend engineer…") matched about
  three quarters of its overall gain across all its tasks with one model
  (Sonnet), and less with the other (Haiku).

How should SeniorGate be brought in, if at all?

## Decision Drivers

- Third-party text every session loads should be pinned and read, so it
  can't change unseen.
- No third-party code should run on the maintainer's computer or in CI
  unless it has been read in full and earns its place.
- Each review round should bring the problems that matter most, without
  findings of little weight.
- CLAUDE.md's rules win wherever SeniorGate's differ, except where an
  accepted ADR, such as this one, adopts SeniorGate's rule.

## Considered Options

- Copied skills with the review cap
- Copied skills without the review cap
- SeniorGate's plugin
- A one-line persona prompt
- No SeniorGate

## Decision Outcome

Chosen option: "Copied skills with the review cap", because it keeps the
part of SeniorGate most closely tied to its measured gain (reviews capped at five findings,
most severe first, without nits) along with its change discipline and its
way of writing a finding, and runs no third-party code. The four skill
files are copied into `.claude/skills/`, pinned by commit and blob SHA;
code, spec and ADR reviews use its review mode as written, on our own
severity scale, while a check of factual claims stays uncapped; and
SeniorGate's ranking that puts documentation "last or not at all", and its
optional gate step, don't apply (spec 0001, R11, R12, R18). SeniorBench
isn't run: it takes hundreds of runs on tasks unrelated to this repository.
A smaller benchmark built from this repository's own review history is a
TODO.md item (T89), to be decided in a spec of its own.

### Consequences

- Good, because each review round brings at most five findings, the most
  severe first, so rounds stay focused. It doesn't by itself make rounds
  converge sooner: nits never counted toward CLAUDE.md's stop rules.
- Good, because the skills are available to every session at a known,
  read version, and no third-party code runs.
- Bad, because a capped round can hold back a real problem past the fifth
  until a later round, so a change with many real problems needs more
  rounds just to bring them to light, and can reach the five-round limit
  because of the cap; and CLAUDE.md's stop rule that the count "doesn't
  fall" can't be judged from a round that reached the cap.
- Bad, because the benefit of SeniorGate's change discipline and finding
  format, beyond what a one-line prompt gives, is unmeasured.
- Bad, because the copies must be updated by hand, in a pull request of
  their own, and until a check script exists (TODO.md, T86) an edited copy
  is caught only by reading its diff in review.

### Confirmation

Each copied file's git blob SHA matches the one
`.claude/skills/SENIORGATE.md` lists, the record of the current pin (the
first pin's SHAs are in spec 0001, R12); no
file from SeniorGate's `checks/` or `hooks/` folders is tracked; and the
review brief templates state the cap and the leaving out of nits (R11).

## Pros and Cons of the Options

### Copied skills with the review cap

- Good, because it keeps the part most closely tied to SeniorGate's
  measured gain.
- Good, because the version is fixed and reviewed, and no code runs.
- Bad, because capped rounds can hold real problems back a round.

### Copied skills without the review cap

- Good, because every material finding is reported each round.
- Bad, because it keeps only the parts of SeniorGate with no measured
  benefit, and rounds have more findings of little weight.

### SeniorGate's plugin

- Good, because it is SeniorGate as its author ships it.
- Bad, because its hooks run its script on every session start, file edit
  and stop (the script gates only when opted in), the script hasn't been
  read in full, and the gates showed no measurable gain on its senior rate.

### A one-line persona prompt

- Good, because it is one sentence, and matched about three quarters of
  SeniorGate's overall gain with one of the two models tested.
- Bad, because on review tasks it did worse than no skill, where
  SeniorGate's review mode did better.

### No SeniorGate

- Good, because there is nothing to pin or maintain.
- Bad, because we lose its review cap and finding format.

## More Information

Spec 0001 (`docs/specs/0001-spec-driven-development.md`). SeniorGate at
commit `acdba327a9ee78f08613e5b2a18e38ddf8a7b62c`: its README and
RESULTS.md report the results above.
