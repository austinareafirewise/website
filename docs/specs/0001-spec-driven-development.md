# Spec 0001: Specify a change before building it

- **Status:** draft, in review
- **Asked for by:** the maintainer, 2026-12-07
- **Decisions** (all by the maintainer, 2026-12-07): an in-repo process of
  our own, not GitHub Spec Kit; SeniorGate's skills only, pinned at commit
  `acdba32`; a spec for every change except trivial ones; reviewers report
  every material finding, written SeniorGate's way, with no cap on their
  number; a spec always merges in a pull request of its own, before its
  code; a change to an approved spec gets review rounds when it adds,
  removes or alters a requirement, and otherwise a check of its factual
  claims

## Problem

Today a pull request states its scope and threat model in its description,
written alongside the code, and each review round judges the code against
that statement. So what a change is for, and what counts as done, is first
reviewed at the same time as the code, and a disagreement about either
costs a round of code review to find. #14 ran three rounds, plus a check of
the facts, before the maintainer decided to stop; #11 ran five. The
maintainer wants what a change must do settled, and reviewed in rounds of its
own, before any code is written.

## Goals

- **G1.** Every change that isn't trivial has a written spec, approved by
  the maintainer, before its code is written.
- **G2.** A spec is reviewed in rounds by fresh reviewers until a round
  finds nothing missing, nothing extraneous, nothing ambiguous and nothing
  contradictory, or until the rounds stop converging and a person decides.
- **G3.** Code is reviewed against its approved spec.
- **G4.** SeniorGate's skills are available to every session, pinned and
  attributed, and its way of writing a review finding is used in our
  reviews.

## Non-goals

- Installing GitHub Spec Kit or any other spec tool. Its useful steps are
  taken as practice instead (Design).
- SeniorGate's hooks, its gate script (`checks/sg_check.py`) and its
  benchmark, SeniorBench. The script hasn't been read in full, the hooks run
  it on every session start, file edit and stop, and the benchmark's own
  results show no measurable gain from the gates. Running SeniorBench would
  take hundreds of runs on general tasks and say nothing about this
  repository.
- Prompt caching. Claude Code already caches its own requests, and this
  repository makes no Claude API calls of its own.
- Writing specs for work already done, or for open TODO.md items before
  work on them starts.
- Anything on the website, in AWS, or in GitHub's settings.

## Requirements

Each requirement has an ID that later pull requests cite, and an acceptance
check: how a reviewer tells it is met.

- **R1. Where specs live.** Each spec is one file, `docs/specs/NNNN-<slug>.md`,
  numbered in order from 0001; a number is never reused. A spec stays in the
  repository after it is built, as the record of what was agreed and why.
  Its first lines give its status: *draft*, *approved*, *implemented*, or
  *superseded by NNNN*.
  - *Check:* the folder and this file exist with that naming; the template
    (R2) has the status line.
- **R2. What a spec holds.** `docs/specs/TEMPLATE.md` gives these sections,
  in this order: Problem; Goals; Non-goals; Requirements, each with an ID
  and an acceptance check that a reviewer can run or read; Threat model
  (for a check or a safety measure: what it guards against and what it
  doesn't); Principles and rules touched (from CLAUDE.md); Design, limited
  to the decisions that matter, each with the alternatives rejected and
  why; Files and documents affected; Test plan, negative tests included;
  Rollout and rollback (whether it publishes the site, needs AWS access or
  a setting changed); Open questions; Follow-ups. A section that doesn't
  apply says "None" rather than being left out.
  - *Check:* the template exists with those sections; this spec follows it.
- **R3. When a spec is needed.** Every change needs an approved spec before
  its code is written, except: a typo or wording fix that changes no
  meaning; a carry-over commit ("Nothing waits outside the repository");
  and Dependabot's updates. Work that turns out not to be trivial stops
  until it has a spec.
  - *Check:* CLAUDE.md states the rule and the three exceptions, and the
    rule for work that grows.
- **R4. How a spec is written.** Claude drafts it from what the maintainer
  asked for, then asks the maintainer every question the draft leaves open
  before the first review round. Each answer is recorded in the spec as a
  decision, with who made it and when. A spec goes to review with no open
  questions.
  - *Check:* CLAUDE.md states it; this spec's Open questions section is
    empty when its first review round starts.
- **R5. How a spec is reviewed.** As code is reviewed today (CLAUDE.md,
  "Reviewing a pull request": a fresh reviewer each round, the author
  verifies before fixing, the round recorded in the pull request's review
  log, the same stop rules), with this yardstick in place of a scope
  statement. A finding is one of:
  - *missing:* a requirement the problem needs; a requirement without an
    acceptance check, or with a check that could pass while the
    requirement isn't met; a failure or edge case; a principle, rule,
    file or document the change touches but the spec doesn't name; a gap
    in the threat model;
  - *extraneous:* a requirement that serves no goal; design detail that
    constrains the build for no stated reason; repetition;
  - *ambiguous:* two careful readers could build different things from it;
  - *contradictory:* with itself, CLAUDE.md, TODO.md, another spec, or the
    code as it stands.

  A missing, ambiguous or contradictory point that a builder would act on
  is should-fix or blocking; extraneous text is should-fix when it would
  make the change bigger, and a nit otherwise. A claim the spec makes about
  the code as it stands is tested, not assumed.
  - *Check:* CLAUDE.md gives this yardstick and severity rule; a reviewer
    brief template for specs exists and carries them.
- **R6. Approval.** A spec is approved by merging it, in a pull request of
  its own, with the maintainer's approval as for any pull request; the
  merge sets its status to *approved*. Its code comes in later pull
  requests, however small the change.
  - *Check:* CLAUDE.md states it; this spec merges on its own, before the
    pull request that builds it.
- **R7. Building against a spec.** An implementation pull request names its
  spec and the requirement IDs it builds. Its reviewers get the spec as
  their yardstick, in place of a scope statement written in the
  description. When a review finds the spec itself wrong or incomplete,
  work stops until a pull request changing the spec is reviewed and merged;
  the code doesn't drift from it quietly. A change to an approved spec that
  adds, removes or alters a requirement gets review rounds (R5); one that
  only corrects wording or facts gets a check of its factual claims, as a
  lesson does. A finding outside the spec becomes a TODO.md item, as today.
  - *Check:* CLAUDE.md and docs/08 state it; the reviewer brief template
    for code takes a spec.
- **R8. Showing it is built.** Before asking for approval, an
  implementation pull request's description lists each requirement it
  builds with the evidence that it is met (a test, a check's output, a
  commit). The pull request that builds the last requirement sets the
  spec's status to *implemented*.
  - *Check:* CLAUDE.md states it; the implementation of this spec does it.
- **R9. TODO.md and specs.** A TODO.md item started as spec work names its
  spec, and the item is removed by the pull request that finishes building
  it, as today.
  - *Check:* CLAUDE.md states it.
- **R10. SeniorGate's skills.** The four SKILL.md files of SeniorGate
  (`seniorgate-core`, `-backend`, `-devops`, `-data-engineer`) are copied,
  unchanged, from commit `acdba32` of `moelsaka01/seniorgate` into
  `.claude/skills/<name>/SKILL.md`, tracked in git, with its MIT licence
  and a note naming the source and commit. `.gitignore` is narrowed so
  `.claude/skills/` is tracked and `.claude/state/` stays ignored. Its
  `checks/` folder and hooks are not copied. A later update pins a new
  commit in a pull request of its own, after reading what changed.
  - *Check:* the files match those at the commit byte for byte;
    `git check-ignore` passes for `.claude/state/` and fails for
    `.claude/skills/`; the licence and note exist; no file from `checks/`
    or `hooks/` is in the repository.
- **R11. SeniorGate's way of writing findings.** Review briefs, for code
  and for specs, ask each finding to be written as SeniorGate's review
  mode does: anchored on the line to change, one cause per finding, stated
  as "when X, then Y instead of Z", with a severity that matches Y. Unlike
  SeniorGate, no cap on how many: every material finding is reported, so a
  real problem isn't held back for a later round.
  - *Check:* both reviewer brief templates say so, and set no cap.
- **R12. Documents.** CLAUDE.md gains a section on specifying a change, and
  "Reviewing a pull request" refers to it; docs/08 says how a change now
  starts; each says what we did before (a scope statement in the pull
  request description) and why that changed. Every other document that
  describes how a change is made is checked and kept in step.
  - *Check:* a search of the repository for "scope and threat model" and
    for how a change starts finds nothing out of step.

## Threat model

None: this is how work is done, not a check. SeniorGate's files are
third-party text that every session loads; they are pinned and read in full
before being added (R10), and no third-party code runs.

## Principles and rules touched

The standard; "Ground rules" (every change through a pull request);
"Keeping state on local disk" (a spec's drafts and reviewer briefs live in
`.claude/state/` like any other); "Tracking work" (TODO.md items and specs,
R9); "Keeping the documents right" (R12); "Reviewing a pull request" (R5,
R7); the lesson in "Lessons learned" that rounds converge only with a
stated scope, which this replaces with a spec.

## Design

- **An in-repo process, not GitHub Spec Kit.** Spec Kit installs a
  command-line tool and writes its own scripts and folder conventions, and
  its "constitution" would sit beside CLAUDE.md. Its useful steps are taken
  as practice instead: *clarify* (R4), its requirement checklist and
  read-only cross-check (the yardstick in R5), and *converge* (R8).
- **One file per spec, not Kiro's three** (requirements, design, tasks): our
  changes are small enough that one file reads better, and tasks belong in
  the pull requests.
- **A spec merged on its own** (R6), so the approved version is on `main`,
  where implementation reviews can cite it, before any code is written.
- **SeniorGate copied, not installed as a plugin** (R10): copying gives a
  pinned, reviewed version with no hooks; installing would run its script
  on every session, edit and stop.

## Files and documents affected

New: `docs/specs/0001-spec-driven-development.md` (this file),
`docs/specs/TEMPLATE.md`, `.claude/skills/seniorgate-*/SKILL.md` and the
licence and note beside them. Changed: CLAUDE.md, `docs/08-making-changes.md`,
`.gitignore`, TODO.md and CHANGELOG.md. Local, outside the repository: the
reviewer brief templates in `.claude/state/`, and Claude's memory notes on
how work is done.

## Test plan

- R10: compare each copied file with the file at commit `acdba32`
  (`git hash-object` against the upstream blob SHA); `git check-ignore -v`
  on a path under `.claude/state/` (ignored) and under `.claude/skills/`
  (not ignored); confirm no `checks/` or `hooks/` file is tracked.
- R12: search the repository for every description of how a change is made.
- The rest is documentation, checked by the review rounds.

## Rollout and rollback

No site publish, no AWS, no GitHub setting. The process applies to every
change started after the pull request that builds it merges; work already
in progress then finishes under the old rules. Rollback: revert that pull
request, and any spec files stay as a record.

## Open questions

None. The three the first draft raised were answered by the maintainer on
2026-12-07 (see Decisions).

## Follow-ups

None yet.
