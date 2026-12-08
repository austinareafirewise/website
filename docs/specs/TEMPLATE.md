# Spec NNNN: <what the change does, in plain words>

<!--
Copy this file to docs/specs/SPEC-NNNN-<slug>.md: the next unused number, and a
neutral slug, since it is public once pushed. The number is checked against
main before merging, and renumbered if another spec took it first (spec
0001, R1). Add the spec to docs/specs/README.md.

Every section stays. One that doesn't apply says "None." Delete these
comments before the first review round.

A spec about a weakness that isn't fixed names the area in general terms
only, and keeps its details in .claude/state/specs/SPEC-NNNN-details.md until
the fix merges (spec 0001, R5).

Until 2026-12-08 this template didn't ask when each acceptance check can be
seen, and a check that could only be seen after the merge was found only
in review (spec 0005, R4); before then spec files were named
NNNN-<slug>.md, and details files NNNN-details.md (spec 0005, R3).
-->

- **Status:** draft
- **Asked for by:** <who>, <YYYY-MM-DD>
- **Decisions** (each with who made it and when):
  - <every question the draft left open, and its answer, before the first
    review round; and any question raised during review (spec 0001, R6)>

## Problem

<What is wrong or missing today, and for whom. Facts about the repository
or the site are tested, not assumed.>

## Goals

- **G1.** <An outcome the change must bring about.>

## Non-goals

- <What this change deliberately doesn't do, and where that work is
  tracked (a TODO.md item, another spec).>

## Requirements

Each requirement has an ID that later pull requests cite, and an acceptance
check: how a reviewer tells it is met, and when it can be seen.

- **R1. <Short name.>** <What must be true when the change is built.>
  - *Check:* <a test, a command and the result that means a pass, or what
    to read and what it must say>. <When it can be seen: "Seen in the
    repository as the pull request leaves it", or "Seen only after the
    merge", saying where its evidence will be recorded (spec 0001, R3).>

## Threat model

<What the change guards against, and what it deliberately doesn't: for
example "honest mistakes by one or two trusted maintainers, not a
determined insider". For a change that guards nothing, "None", and why.>

## Principles and rules touched

<Which of "How the website is run" and which rules in CLAUDE.md the change
touches, and the requirements that meet each.>

## Design

<How it will be built, as far as the requirements need. Name each ADR it
relies on or creates (spec 0001, R16).>

## Files and documents affected

<Every file the change will add or alter, and every document that
describes what it changes ("Keeping the documents right").>

## Test plan

<How each requirement is shown met, negative tests included: each check
must be seen to fail for the reason it tests.>

## Rollout and rollback

<Whether it publishes the site, needs AWS access or a setting changed, and
in what order. How to undo it, and anything that can't be undone.>

## Open questions

None.

## Follow-ups

<Work known when the spec was written that it leaves for later, each with
its TODO.md ID. This section isn't edited after approval (spec 0001, R9).>
