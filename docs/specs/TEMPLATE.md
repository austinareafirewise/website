# Spec NNNN: <what the change does, in plain words>

<!--
Copy this file to docs/specs/SPEC-NNNN-<slug>.md: the next unused number, and a
neutral slug, since it is public once pushed. The number is checked against
main before merging, and renumbered if another spec took it first (spec
0001, R1). Add the spec to docs/specs/README.md.

Every section stays. One that doesn't apply says "None." Delete these
comments before the first review round.

A spec about a weakness that isn't fixed names the area in general terms
only, and keeps its details in SPEC-NNNN-details.md until the fix merges
(spec 0001, R5): in the main checkout's .claude/state/specs/, or, once
spec 0013's amendment of 2026-12-11 is built, in the state root's specs/
(spec 0013, R4).

Until 2026-12-08 this template didn't ask when each acceptance check can be
seen, and a check that could only be seen after the merge was found only
in review (spec 0005, R4); before then spec files were named
NNNN-<slug>.md, and details files NNNN-details.md (spec 0005, R3).
Until the pull request that built spec 0008 (2026-12-09) it had no
"Failure cases" or "What it relies on" section: in #35 a rule resting on
an unchecked belief about another party's tool changed in four of its five
review rounds, and round 5 found failure cases nobody had listed (spec
0008, Problem). An amendment that adds or alters a requirement adds both
sections, filled in for what it adds or alters; a pointer added to
another spec under spec 0008's R6 adds neither.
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

## Failure cases

<Each case you expect a builder to meet where something goes wrong or
differs from the usual (a missing file, an input of another shape, a tool
that fails, an empty result), numbered so later pull requests and the
build's plan can cite it (spec 0008, R3 and R4):>

- **F1.** <What happens, and what must happen then.> Under R<n>.
  - *Check:* <its own acceptance check, worded as a requirement's, or "R<n>'s
    check covers it">.

<Or "None.", with the reason no case applies.>

## Threat model

<What the change guards against, and what it deliberately doesn't: for
example "honest mistakes by one or two trusted maintainers, not a
determined insider". For a change that guards nothing, "None", and why.>

## Principles and rules touched

<Which of the principles in "How the website is run"
(`docs/this-repository.md`) and which rules in CLAUDE.md or
`docs/this-repository.md` the change touches, and the requirements that meet each.>

## Design

<How it will be built, as far as the requirements need. Name each ADR it
relies on or creates (spec 0001, R16).>

## What it relies on

<Each behaviour or format of something outside this repository (a tool, a
service, Claude Code, GitHub, AWS) that a requirement relies on (spec
0008, R2):>

- **<The thing, and its version.>** <What the requirement relies on it
  doing.> Relied on by R<n>. Evidence, <YYYY-MM-DD>: <a sample (its file
  under the work's state folder, `<work>/samples/`); its source read at
  a named
  version (file and version or commit); or a run (the command, the
  version, and its result)>.

<Or "None.", with the reason nothing is relied on. A sample is masked of
all personal data (names, email addresses, account ids, home paths and the
like) before it is kept, and is kept under the work's state folder,
`<work>/samples/`: in the main checkout's `.claude/state/`, which git
ignores, or, for a pull request worked in a worktree, in the state root
beside the main checkout (spec 0013, R4), outside any checkout, so it is
never pushed. A reliance without evidence, or
whose sample can't be masked without losing what it shows, is an open
question for the maintainer before the first review round, not a
requirement.>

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
