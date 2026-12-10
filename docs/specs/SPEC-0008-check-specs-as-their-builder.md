# Spec 0008: Check a spec as its builder would, name what it relies on, list its failure cases, and plan its build

- **Status:** implemented
- **Asked for by:** the maintainer, 2026-12-09; TODO.md, T139
- **Decisions** (each with who made it and when):
  - The four ideas come as a new spec, this one, rather than as an
    amendment to spec 0001 (the maintainer, 2026-12-09).
  - The builder check (R1) runs on every new spec, and on every amendment
    that adds or alters a requirement (the maintainer, 2026-12-09).
  - The plan before building (R4) lives in the work's local state file;
    the pull request description's evidence list (spec 0001, R10) is its
    public result (the maintainer, 2026-12-09).
  - This spec's own draft gets a builder check before its first review
    round, from a draft of the brief R1 asks for, kept under
    `.claude/state/` until the pull request that builds this spec adds it
    (the maintainer, 2026-12-09).
  - After the builder check of this spec's draft (the maintainer,
    2026-12-09):
    - an amendment's builder check reads the whole spec but asks only
      about the requirements the amendment adds or alters and what they
      depend on; approved text it doesn't touch isn't reopened (R1);
    - an amendment that adds or alters a requirement, to any spec, one
      approved before this spec included, adds the two new template
      sections, filled in for the requirements
      it adds or alters; the rest of the spec isn't revisited (R2, R3);
    - a sample given as evidence is kept masked, in the work's local
      state, where the spec names it and a reviewer's brief lets the
      reviewer read it; it is never pushed (R2);
    - every build pull request opened after this spec is built writes the
      plan, whatever the age of the spec it builds (R4).
  - The author's calls after that builder check, each open to review
    (Claude, 2026-12-09): failure cases are numbered F1, F2 and so on, and
    each has a plan row, which may point to the requirement whose check
    covers it (R3, R4); the builder check runs once the draft is
    committed and its pull request is open, pinned to the head commit
    (R1); a pull request with several specs gets one builder check for
    each, given the ADRs proposed beside it as well as the accepted ones
    it names (R1); and the builder check of a spec about a weakness that
    isn't fixed reads its details file, as its reviewers do (R1).
  - After review round 1 (the maintainer, 2026-12-09): spec 0001 is
    amended in this pull request too, as #28 amended it for spec 0005,
    so that its R3 (the template's sections) and R11 (four brief
    templates) point to this spec's additions rather than contradict
    them; spec 0001 goes back to *approved* when this pull request
    merges, and to *implemented* when the pull request that builds this
    spec merges.
  - After review round 1 (Claude, 2026-12-09, open to review): R1 to R4
    apply from the same point, to spec pull requests opened after the pull request that builds this spec merges (R1, R2, R3) or build pull requests opened
    after it merges (R4).
  - After review round 2 (the maintainer, 2026-12-09): a spec owed by an
    urgent fix, which records what was already built, and a spec merged
    as *withdrawn*, which won't be built, get no builder check (R1);
    Claude had first made this call, and round 2 asked the maintainer to
    confirm it, since it narrows the maintainer's earlier decision.
  - After review round 3 (the maintainer, 2026-12-09): every approved or
    implemented spec, and every accepted ADR, was searched for the rules
    this spec changes or adds to, and each spec that would disagree once
    this spec is built is amended in this pull request to point to it,
    as spec 0001's R3 and R11 were after round 1: spec 0001's R6 (who
    settles a draft's open questions) and R10 (what a build's
    description gives evidence for), and spec 0004's R3, R5, R6 and R7
    (the builder check is a fresh subagent, read and watched as a
    reviewer is, and reports lessons). Spec 0004 goes back to *approved*
    when this pull request merges, and to *implemented* when the pull
    request that builds this spec merges. Accepted ADRs aren't edited;
    ADR 0019 says what it adds to ADRs 0004, 0007 and 0015.
  - During review round 4 (the maintainer, 2026-12-09): whenever a spec
    pull request adds or changes a spec or an ADR, the author searches
    every other spec and ADR for the rules it sets or changes, before its
    builder check, and brings each spec that would disagree into line in
    the same pull request, as this pull request did after its round 3
    (R6); spec 0001's R6 points to it.
  - After review round 6 (the maintainer, 2026-12-09, choosing to fix
    its findings): round 6 found two more places, and the search, run
    again keyed on file names as well as on the rules' words, found no
    others: spec 0005's R5,
    which sets the sections the pull request template gives, is amended
    in this pull request to point to this spec's R4 and R6, and goes back
    to *approved* when it merges and to *implemented* when the pull
    request that builds this spec merges; and ADR 0002's Confirmation,
    which lists each requirement with its evidence, is named by ADR 0019
    as one it adds to. R6's list goes in a section of the description
    that a pull request of specs and ADRs keeps, and is copied into each
    reviewer's brief, since reviewers don't read the description.
  - The author's calls, each open to review (R1): where the template's two
    new sections go (R2, R3); that the builder check runs after the draft
    is written and before the maintainer is asked its open questions, so
    the questions are asked once; that the plan's coverage is checked by hand, not by
    a script (R4); and that this spec follows the template as it stands
    today, its failure cases and what it relies on written into its Test
    plan and Design (Claude, 2026-12-09).

## Problem

Spec 0001 has Claude draft a spec, ask the maintainer every question the
draft leaves open, and then put it through review rounds until one finds
nothing material (CLAUDE.md, "Specifying a change"). Three gaps in that
process showed in #35, which amended specs 0006 and 0002 (its review log,
in the pull request's description, and its commits):

- **Gaps a builder would hit are found one round at a time.** Nobody reads
  a draft as the person who must build it before review starts, so each
  round finds a few of the places a builder would have to guess, capped at
  five (ADR 0004), and the next round finds more. #35 ran the five rounds
  CLAUDE.md allows and then needed checks of facts; its rounds reported
  4, 2, 2, 5 and 3 findings, the last of them a question.
- **What a requirement relies on in someone else's tool goes unchecked.**
  Spec 0002's rule for how Claude Code records a typed skill in its
  transcript was written from one kind of entry, and changed in four of
  #35's five rounds (its fix commits for rounds 1, 2, 3 and 5: aa2a5ee,
  157551d, e731929, 05cd40b). Round 3 found the rule would count no typed
  skill at all, and work stopped until the maintainer typed two samples. The
  template has no place to say what such a requirement relies on, or how we
  know it.
- **Failure cases surface late.** The template asks for negative tests in
  its Test plan, but not for the cases the author expects a builder to
  meet, so reviewers find them: in #35, round 5 found a typed entry recorded
  as a list of text blocks, and a typed prompt on a server named by an id,
  neither of which the spec handled.

The same gap showed in this spec's own pull request, #36: review rounds 1
and 3 each found an approved or implemented spec still stating a rule
this spec changes (spec 0001's R3 and R11 in round 1; spec 0001's R6 and
spec 0004's R6 in round 3), and the search of every spec and ADR the
maintainer then asked for found more (spec 0001's R10; spec 0004's R3,
R5 and R7) and three accepted ADRs this spec adds to (0004, 0007 and
0015); round 6 found spec 0005's R5 and ADR 0002 as well. Nothing asks the author to search the other specs and ADRs
before review, so reviewers find such disagreements a few at a time.

Building has a gap too: nothing asks the author to map each requirement to
the file it changes and the test that shows it met before the build
starts, so a requirement with no test is found only when the description's
evidence list (spec 0001, R10) is written, at the end.

The superpowers plugin (7.0.2, recorded in `docs/claude-code-setup.md`)
addresses the first gap with a "builder check" in its brainstorming skill,
and the last with the plan its writing-plans skill writes before building;
ADR 0019 weighs adopting the builder check.

## Goals

- **G1.** Before review round 1, the places a builder would have to guess
  are found in one pass and settled, so review rounds judge a spec with
  fewer of them left.
- **G2.** Every behaviour or format of someone else's tool that a
  requirement relies on is named with the evidence for it before review,
  so it is checked once rather than discovered in rounds.
- **G3.** The failure cases the author expects are written down with their
  checks, so review judges a list instead of finding cases one at a time.
- **G4.** Before a spec's build starts, every requirement and failure case
  has a planned check (a test or command with the result that means a
  pass, or what to read and what it must say), so none is found unchecked
  at the end.
- **G5.** Before review round 1 (and before the builder check, where
  there is one), every other spec and ADR that a new or
  changed spec or ADR would contradict is found and brought into line,
  so review doesn't find such disagreements one round at a time.

## Non-goals

- Changing how review rounds run, their cap, or when to stop (CLAUDE.md,
  "Reviewing a pull request"; ADRs 0004 and 0015).
- Adopting superpowers' process wholesale: its design documents under
  `docs/superpowers/`, its plans committed to the repository, or its
  skills as our rules (ADR 0019 weighs this; CLAUDE.md, "Claude Code
  sessions", keeps any skill as guidance at most).
- Going back over specs already approved or implemented: their missing
  sections aren't filled in except where an amendment adds or alters a
  requirement (R2, R3), and a build pull request already open when this
  spec is built isn't re-planned (R4).
- A builder check for a pull request without a spec (its scope statement),
  for an ADR on its own, or for code.
- Automating any of this in GitHub Actions (TODO.md, T15, automates review
  rounds) or measuring whether it works (TODO.md, T89, a benchmark of our
  review briefs).

## Requirements

Each requirement has an ID that later pull requests cite, and an acceptance
check: how a reviewer tells it is met, and when it can be seen.

- **R1. A builder check before review round 1.** A new spec, and an
  amendment that adds or alters a requirement, gets one builder check
  after Claude drafts it and before the maintainer is asked the draft's
  open questions (spec 0001, R6). A fresh subagent, not a fork, briefed
  from a new template, `docs/reviewing/builder-check.md`, reads the draft
  as the person who must build it and reports only the places where it
  would have to guess and a wrong guess would matter: for each, the
  spec's line, the question, and what the answer would change, ranked by
  importance; or that nothing important is left. Its report ends with a
  "Lessons" heading, outside its questions, as CLAUDE.md's "Dividing the
  work" asks of every agent's report; a lesson there is recorded as any
  agent's is.
  - It applies to spec pull requests opened after the pull request that builds this spec merges.
    A spec pull request, here and in R2 to R6, is any pull request of
    specs and ADRs (CLAUDE.md, "Approval and changes").
  - It runs once the draft is committed and its pull request is open, and
    reads the branch pinned to that head commit. A pull request with
    several specs, or amendments, gets one builder check for each.
  - For an amendment, it reads the whole spec but asks only about the
    requirements the amendment adds or alters and what they depend on;
    approved text the amendment doesn't touch isn't reopened. Its brief
    names the requirements the amendment adds or alters.
  - Its brief gives it the draft, the template, CLAUDE.md, TODO.md, the
    accepted ADRs the draft names, the ADRs proposed in the same pull
    request, the files it changes, and, for a spec about a weakness that
    isn't fixed, the details file its reviewers read (spec 0001, R5); and
    nothing of the author's: not the work's other state files, the
    conversation or the author's notes. It reads the checkout under the
    same rules as a reviewer (CLAUDE.md, "Dividing the work": no one changes the checkout
    while it reads, and the main session watches it as it watches a
    reviewer), and writes only its own state file, which the author doesn't
    read.
  - The author sorts each question into one of three: *answered already* by
    the conversation or the repository, and the answer goes into the
    spec; *the author's call*, which a sensible builder could settle
    without changing what gets built, settled by the author and added to
    the spec's Decisions as Claude's, with the date; or *the
    maintainer's*, asked together with the draft's other open questions
    (spec 0001, R6), each answer recorded as a decision. The author's
    calls are open to review like the rest of the spec; only the
    maintainer's decisions are given to reviewers as fact.
  - It isn't a review round: it has no cap on its questions, isn't counted
    toward the five rounds or the other stop rules of "When to stop", and
    runs once. It doesn't run for a correction, a status change, a change
    that only corrects wording or facts or adds held-back details, a spec
    owed by an urgent fix, a spec merged as *withdrawn*, or a pointer
    added to another spec under R6, which the builder check of the spec
    that caused it covers.
  - It is recorded in the pull request description's review log, above
    round 1: how many questions in each of the three, and that the
    maintainer's were answered. Its questions aren't given to any
    reviewer.
  - *Check:* `docs/reviewing/builder-check.md` exists and holds the above,
    with a place for an amendment's requirements, the proposed ADRs and
    the details file, and a "Lessons" heading at the end of its report;
    CLAUDE.md ("Specifying a change", "Dividing the work") and
    `docs/reviewing/README.md` state when it runs and how its result is
    sorted and recorded; `.github/pull_request_template.md`'s review log
    names it; the "Given as fact" sections of
    `docs/reviewing/spec-review.md` and `docs/reviewing/adr-review.md`
    give only the maintainer's decisions as fact, and say that a call the
    header marks as Claude's is open to review. Seen in the repository as
    the pull request that builds this spec leaves it. That it is followed
    is seen only after that pull request merges, in the review log of the
    first spec pull request opened after it.
- **R2. What a spec relies on, with its evidence.**
  `docs/specs/TEMPLATE.md` gains a section, "What it relies on", after
  Design, listing each behaviour or format of something outside this
  repository (a tool, a service, Claude Code, GitHub, AWS) that a
  requirement relies on: the thing and its version, what the requirement
  relies on it doing, the requirements that rely on it, and the evidence
  with its date: a sample, its source read at a named version (file and
  version or commit), or a run (the command, the version, and its
  result). "None." where nothing is relied on. A sample is masked of all
  personal data (names, email addresses, account ids, home paths and the
  like) before it is kept, and is kept in
  `.claude/state/<work>/samples/`, which git ignores, so it is never
  pushed; the spec names the file. The builder-check brief (R1) and each
  reviewer's brief (`docs/reviewing/spec-review.md`, `code-review.md` and
  `fact-check.md`) let the agent read the samples the spec names, besides
  its own state file and the details file. A reliance without evidence is an open
  question before review round 1, not a requirement. The spec-review brief
  (`docs/reviewing/spec-review.md`) asks each reviewer to check that every
  such reliance in the spec is listed, and that each listed one's evidence
  shows what the spec says; one missing, or not shown, is a *missing*
  finding. It also asks each reviewer to report, as a finding, any
  personal data seen in a sample the spec names, or in what the spec
  quotes from one.
  - R2 and R3 apply to spec pull requests opened after the pull request that builds this spec merges. In such a pull request, an amendment that adds or
    alters a requirement, to any spec, one approved before this spec
    included, adds this section and R3's,
    filled in for the requirements it adds or alters; the rest of the
    spec isn't revisited. The spec-review brief's layout check (every
    template section present, one left out is *missing*) applies in full
    to a new spec in such a pull request, and to an amendment's two
    sections for what it adds or alters.
  - *Check:* the template has the section, in that place, with its
    guidance, including that a sample is masked before it is kept and
    where samples are kept; the spec-review brief asks for the check,
    asks reviewers to report personal data seen in a named sample or in
    what the spec quotes from one, and states from when and how its
    layout check applies; the builder-check brief and the three reviewer briefs let
    the agent read the named samples. Seen in the repository as the pull request that builds this
    spec leaves it.
- **R3. The failure cases the author expects.** `docs/specs/TEMPLATE.md`
  gains a section, "Failure cases", after Requirements, listing each case
  the author expects a builder to meet where something goes wrong or
  differs from the usual (a missing file, an input of another shape, a
  tool that fails, an empty result), each numbered F1, F2 and so on, so
  later pull requests and the plan (R4) can cite it: what must happen, the requirement it
  falls under, and its acceptance check, or the requirement whose check
  covers it. "None.", with the reason, where no case applies. The
  spec-review brief asks each reviewer to judge the list complete against
  the requirements and what they rely on (R2): a case a builder would meet
  that isn't listed, or one listed without a check, is a *missing*
  finding.
  - It applies from the same point as R2.
  - *Check:* the template has the section, in that place, with its
    guidance and the numbering; the spec-review brief asks for the
    judgement. Seen in the repository as the pull request that builds
    this spec leaves it.
- **R4. A plan before building.** Before the first commit that builds a
  spec, the author writes a plan in the work's local state file
  (`.claude/state/<work>/`, CLAUDE.md, "Keeping state on local disk"): for
  each requirement and failure case the pull request builds, the files it
  changes and its check, worded as the template words an acceptance
  check: a test or command with the result that means a pass, or what to
  read and what it must say. A failure case whose check is a
  requirement's still has a row, which points to that requirement's.
  For any requirement the spec's "Failure cases" section doesn't cover
  (in a spec with no such section, every requirement; in an amended one,
  those the amendment left alone), the plan first lists the failure
  cases the spec's requirements and Test plan name for it, each to get a
  row of its own. The author then checks by hand that every one of those
  IDs in the spec, and every failure case so listed, has a row, and
  records the result in the plan; a missing row is added before
  building. The plan is updated when the
  build changes it, and the description's evidence list (spec 0001, R10)
  is drawn from it: it names each requirement ID and each failure case
  the pull request builds, by its ID where it has one, with the evidence
  each is met. The plan stays local,
  so reviewers never see it.
  Every build pull request opened after the pull request that builds this
  spec merges writes one,
  whatever the age of the spec it builds.
  - *Check:* CLAUDE.md ("Specifying a change", under "Building against a
    spec"; "Keeping state on local disk") states it, and the "Spec and
    requirements" comment in `.github/pull_request_template.md` and
    `docs/08-making-changes.md`'s account of building against a spec ask
    for the failure cases' evidence alongside the requirements'. Seen in the repository
    as the pull request that builds this spec leaves it. That it is
    followed is seen only in a work's local state file, after the merge,
    and in the evidence list of the first build after it.
- **R5. Documents in step.** Every document that describes how a spec is
  written, reviewed or built says what R1 to R4 and R6 set, pointing to where
  each rule is set rather than restating it (CLAUDE.md, "Keeping the
  documents right"; the lesson "Point to a rule where it is set"). Each
  practice these retire is noted where it was described, as "Until the
  pull request that builds spec 0008 …", with why it changed: the gaps
  #35 showed. The places are found by searching the whole repository,
  with lines joined across their breaks (CLAUDE.md lesson "A search for a
  phrase in Markdown misses it wherever a line wraps").
  - *Check:* a search of the repository, lines joined, for the steps of
    writing, reviewing and building a spec finds no document that
    disagrees with R1 to R4 or R6, apart from records of an earlier date that
    aren't rewritten (CHANGELOG.md entries, accepted ADRs, and notes of a
    retired practice); the pull request lists the places it
    changed. Seen in the repository as the pull request that builds this
    spec leaves it.
- **R6. Other specs and ADRs in step.** Whenever a spec pull request adds
  or changes a spec or an ADR, the author, before review round 1, and
  before the builder check (R1) where there is one, searches every other spec and every ADR, with lines joined, for each
  rule the new or changed text sets or changes. A spec that would
  disagree once the change is built is brought into line in the same
  pull request, with a pointer to where the rule is now set, a later
  decision and its status as spec 0001, R2, sets it (as specs 0001 and 0004
  were in #36). Such a pointer is covered by the builder check and review
  of the pull request that caused it: it gets no builder check of its
  own (R1), and adds neither of R2's and R3's sections to the spec it
  points from. An accepted ADR isn't rewritten (spec 0001, R17): the
  new spec or ADR names it as one it adds to or supersedes. The pull
  request's description lists the searches run (each pattern, and the
  files it covered), each place found, and what was done with it,
  including places judged to agree, in a section of its own, "Other
  specs and ADRs", which a pull request of specs and ADRs keeps and every
  other pull request removes. Since reviewers don't read the
  description, the same list is copied into each round's brief: the
  spec-review brief, and the ADR-review brief for an ADR in a pull
  request of its own, each have a placeholder for it and ask the
  reviewer to check that the search was done and its list is complete; a
  disagreement it missed is a *contradictory* finding, as today (spec
  0001, R7).
  - It applies from the same point as R1.
  - *Check:* CLAUDE.md ("Specifying a change", under "Writing one" and
    "Approval and changes"; "Recording decisions") states it;
    `docs/reviewing/spec-review.md` and `docs/reviewing/adr-review.md`
    each have a placeholder for the list and ask for the check;
    `.github/pull_request_template.md` has the "Other specs and ADRs"
    section, whose comment asks a pull request of specs and ADRs for the
    list and every other pull request to remove it; `docs/08-making-changes.md`'s account of how a
    spec is written names the step. Seen in the repository as the pull
    request that builds this spec leaves it. That it is followed is seen
    only after that pull request merges, in the description of the first
    spec pull request opened after it.

## Threat model

Honest mistakes by the author (Claude) and the maintainer: a draft that
leaves a builder guessing, a requirement resting on an unchecked belief
about another party's tool, a failure case nobody thought to write down,
a requirement built without a test, a spec or ADR left contradicting
another. Also an honest mistake by the builder
check itself: a wrong question, or a wrong sorting by the author. Against
that, the author's calls are marked in the spec and reviewed like the rest
of it, and the review rounds still decide when a spec is done. Not a
determined insider: nothing here is a safety check.

## Principles and rules touched

None of the principles in "How the website is run": nothing here changes
the site. Rules in CLAUDE.md: "Specifying a change" (R1, R2, R3, R4, R6);
"Recording decisions", for naming the accepted ADRs a change adds to
(R6);
"Dividing the work", for the builder check's independence and how it is
watched (R1); "Reviewing a pull request", whose rounds and stop rules the
builder check stays outside (R1); "Keeping state on local disk", where the
plan lives (R4); "Keeping the documents right" (R5); and the standard.

## Design

The builder check follows superpowers 7.0.2's brainstorming skill
(`skills/brainstorming/builder-check-prompt.md`): a fresh agent, told it
can't talk to the author, reports only the questions it would need
answered, ranked, and skips what the document leaves to the builder;
the author sorts them into answered, minor (settled by the author and
marked) and the maintainer's. We add our own brief from a tracked template,
the reading rules every fresh agent here follows, and the record in the
review log. ADR 0019 records the choice and the options weighed, and
what it adds to four accepted ADRs, which aren't edited: to ADR 0007's
list of what keeps fresh subagents (review rounds, checks of facts and
reading a large copy in full), the builder check; to ADR 0015's review
log, a line for the builder check above round 1; beside ADR 0004's
cap of five, which applies to review rounds, a check with no cap, as it
isn't a round; and to ADR 0002's Confirmation, where a build lists each
requirement with its evidence, the failure cases it builds (R4).

The plan before building follows the "Spec coverage" step of superpowers'
writing-plans skill (every requirement has a task), cut down to what our
evidence list needs; it stays in the local state file, by the maintainer's
decision, rather than in `docs/superpowers/plans/` as that skill writes
it.

R6 makes a step of the search the maintainer asked for after this pull
request's review round 3, and of the CLAUDE.md lesson that pull request
records ("A new or changed spec can change what other specs and ADRs
say"; since spec 0012's build, part of CLAUDE.md's rule "Writing one"). It adds nothing to how an accepted ADR changes: it is still
superseded, never rewritten (spec 0001, R17; ADR 0003).

This spec relies on nothing outside the repository but the superpowers
plugin's text, read at 7.0.2 on 2026-12-09 in the plugin's folder that
`docs/claude-code-setup.md` records; nothing is copied from it. It
creates ADR 0019, and relies on ADRs 0002 (specs before building, whose Confirmation it adds
to, R4), 0004, 0007 and 0015.

## Files and documents affected

By this pull request: this spec, ADR 0019, spec 0001 (its R3, R6, R10
and R11 point to this spec, R6 to its R6 as well, a later decision, its Files and documents
affected, and its status, back to *approved*), spec 0004 (its R3, R5,
R6 and R7 point to this spec, a later decision, its Files and documents
affected, and its status, back to *approved*), spec 0005 (its R5 points
to this spec's R4 and R6, a later decision, its Files and documents
affected, and its status, back to *approved*), `docs/specs/README.md`,
`docs/decisions/README.md` and `CHANGELOG.md`.

By the pull request that builds this spec:

- `docs/reviewing/builder-check.md`: new (R1).
- `docs/reviewing/README.md`: its table and text (R1).
- `docs/reviewing/spec-review.md`: the checks R2 and R3 ask for, its
  layout check for an amendment, and reading named samples (R2, R3); its
  "Given as fact" section, which gives only the maintainer's decisions as
  fact and leaves Claude's calls open (R1); and a placeholder for the
  list of the search of other specs and ADRs, with the check of it (R6).
- `docs/reviewing/adr-review.md`: its "Given as fact" section, as
  spec-review.md's (R1), and a placeholder for the list of the search of
  other specs and ADRs, with the check of it, for an ADR in a pull
  request of its own (R6).
- `docs/reviewing/code-review.md` and `docs/reviewing/fact-check.md`:
  reading named samples (R2).
- `docs/specs/TEMPLATE.md`: the two new sections (R2, R3).
- `CLAUDE.md`: "Specifying a change", "Dividing the work", "Reviewing a
  pull request" where it says what comes before round 1, "Keeping state
  on local disk" and "Recording decisions" (R1, R4, R5, R6).
- `.github/pull_request_template.md`: the review log's comment (R1); the
  "Spec and requirements" comment, which asks for the failure cases'
  evidence (R4); and a new section, "Other specs and ADRs", for the list
  of the search of other specs and ADRs, which a pull request of specs
  and ADRs keeps and every other pull request removes (R6).
- `docs/08-making-changes.md`: its account of how a spec is written and
  reviewed (R5, R6), and its paragraph on building against a spec (R4).
- `docs/specs/README.md` (this spec's status, and those of specs 0001,
  0004 and 0005 back to *implemented*), `CHANGELOG.md` and `TODO.md` (T139's row removed), as
  every build does.
- The status lines of specs 0001, 0004 and 0005, back to *implemented*
  (the decisions above).
- Any other document R5's search finds.

## Test plan

- R1 to R6 are rules and templates; each check above is read in the
  pull request that builds this spec, and that pull request's evidence
  list names, for each, the file and lines that meet it.
- The builder-check brief is tried on this spec's own draft before its
  first review round (a decision above), and the result is recorded in
  this pull request's review log; the brief the build adds is that draft,
  changed by what the trial and review teach.
- R5 and R6: each search is run with lines joined, and shown to find a known
  passage that wraps (spec 0001's R6 in CLAUDE.md, "Writing one"), so a
  search that finds nothing has been shown able to find something.
- Failure cases the build must handle: a builder check that finds nothing
  (recorded as such, with no questions to sort); a question the author
  can't place (it goes to the maintainer); a reliance whose evidence
  can't be had before round 1 (an open question for the maintainer, R2);
  a spec with no failure case or no reliance (the section says "None."
  and why, R2, R3); a builder check stopped or crashed partway (a new one
  started to replace it reads its state file first, as for a reviewer);
  a build whose plan finds a requirement with no possible test (a
  finding that the spec may be wrong, for the maintainer, spec 0001, R9);
  an amendment whose builder check asks about text the amendment doesn't
  touch (left out, as R1 says, or a TODO.md item if it is worth doing);
  a sample that can't be masked without losing what it shows (an
  open question for the maintainer before round 1, R2); a search of
  other specs and ADRs that finds nothing (the description says so, with
  the searches run, R6); a disagreement found in an accepted ADR (named
  as one the change adds to or supersedes, never edited, R6); and a
  disagreement found in a document that isn't a spec or ADR (brought
  into line under "Keeping the documents right", as R5 asks of this
  spec's own build).

## Rollout and rollback

Nothing publishes the site, and nothing needs AWS access or a setting
changed. This spec merges first, in a pull request of specs and ADRs with
ADR 0019; the pull request that builds it follows. To undo the build,
revert its pull request; this spec and ADR 0019 stay, as every spec and
ADR does (ADR 0003), and a change of mind is a new spec or ADR that
supersedes them.

## Open questions

None.

## Follow-ups

- T15: automating review in GitHub Actions would need the builder check
  too, once it is part of the process.
- T89: a benchmark of our review briefs could measure whether the builder
  check reduces findings in round 1 and the number of rounds.
