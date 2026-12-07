---
status: proposed
date: 2026-12-07
decision-makers: the maintainer
consulted: Claude (reading SeniorGate's repository), independent reviewers of #15
informed: anyone who works on this repository
---

# Use SeniorGate's skills, copied and pinned, without its hooks, gate script or benchmark

## Context and Problem Statement

SeniorGate (<https://github.com/moelsaka01/seniorgate>, MIT) is a set of
four Claude Code skills, a gate script run by hooks, and a benchmark,
SeniorBench. Its own results report a gain mostly from asking for a
regression test and from its way of writing review findings, and no
measurable gain from the gates. The maintainer wants it brought in. How?

## Decision Drivers

- Third-party text every session loads should be pinned and read, so it
  can't change unseen.
- No third-party code should run on the maintainer's computer or in CI
  unless it has been read in full and earns its place.
- CLAUDE.md's rules must win where SeniorGate's differ.

## Considered Options

- Copy the four skill files into `.claude/skills/`, pinned by commit and
  SHA, without its hooks, gate script or benchmark
- Install SeniorGate's Claude Code plugin, hooks and gates included
- Don't use SeniorGate

## Decision Outcome

Chosen option: "Copy the four skill files, pinned", because it brings in
what SeniorGate's results support (its change discipline and its way of
writing a finding) without running a script that hasn't been read in full
on every session start, file edit and stop. Where SeniorGate differs from
CLAUDE.md, CLAUDE.md wins: our reviewers report every material finding,
nits included, on our own severity scale, and the skill's optional gate
step doesn't apply (spec 0001, R11, R12, R18). SeniorBench isn't run: it
takes hundreds of runs on tasks unrelated to this repository.

### Consequences

- Good, because the skills are available to every session at a known,
  read version.
- Good, because no third-party code runs.
- Bad, because the copies must be updated by hand, in a pull request of
  their own, to take up a new version.
- Bad, because until a check script exists (TODO.md, T86), an edited copy
  is caught only by reading its diff in review.

### Confirmation

Each copied file's git blob SHA matches the one spec 0001 (R12) lists, and
no file from SeniorGate's `checks/` or `hooks/` folders is tracked.

## Pros and Cons of the Options

### Copy the skills, pinned

- Good, because the version is fixed and reviewed.
- Bad, because updates are manual.

### Install the plugin

- Good, because the hooks run the gates automatically.
- Bad, because its script runs on every session start, edit and stop, and
  SeniorGate's README reports no measurable gain from the gates, at about
  twice the time.

### Don't use SeniorGate

- Good, because there is nothing to pin or maintain.
- Bad, because we lose its way of writing review findings, which its
  results support.

## More Information

Spec 0001 (`docs/specs/0001-spec-driven-development.md`). SeniorGate at
commit `acdba327a9ee78f08613e5b2a18e38ddf8a7b62c`.
