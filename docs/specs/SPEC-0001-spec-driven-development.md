# Spec 0001: Specify a change, and record its decisions, before building it

- **Status:** implemented
- **Asked for by:** the maintainer, 2026-12-07
- **Decisions** (all by the maintainer, 2026-12-07):
  - an in-repo process of our own, not GitHub Spec Kit;
  - SeniorGate's skills only, pinned, with no hooks, gate script or
    benchmark; a benchmark built from our own review history instead is a
    TODO.md item (T89), to come with a spec of its own;
  - a spec for every change except trivial ones;
  - reviewers write findings SeniorGate's way; at first with no cap on
    their number, then, after review round 4 found that SeniorGate's
    measured review gain came from cleaner reviews with fewer extra
    findings, which its cap of five findings and its leaving out of nits
    are meant to produce, with that cap and that leaving out of nits, in
    code, spec and ADR reviews (not in a check of facts);
  - a spec always merges in a pull request of its own, before its code;
  - a change to an approved spec gets review rounds when it adds, removes
    or alters a requirement, and otherwise a check of its factual claims;
  - architectural decisions are recorded as ADRs, and that process is part
    of this spec;
  - decisions made before this spec are recorded as ADRs afterwards, as a
    TODO.md item;
  - every spec and ADR ever written is kept, built, withdrawn or not;
  - an urgent fix may skip the spec with the maintainer's say-so, its spec
    written afterwards;
  - CLAUDE.md wins wherever SeniorGate's skills differ from it, except
    where an accepted ADR adopts SeniorGate's rule (ADR 0004: the cap);
  - a CLAUDE.md lesson doesn't need an ADR;
  - after review round 3, the spec is simplified: a script that checks the
    pinned skills is left to a TODO.md item, and this spec's own decisions
    come as ADRs in this pull request;
  - after review round 5, the last CLAUDE.md allows, its findings are fixed
    and checked as facts, without a sixth round.
- **Later decisions** (by the maintainer):
  - 2026-12-07, after the pull requests for spec 0002: a correction that
    brings a document into line with the repository, an accepted ADR or an
    approved spec, and adds, removes or alters no requirement or rule,
    needs no spec, and is checked as facts rather than in review rounds
    (R4). Three such corrections (T87, T91, T92) had been waiting for a
    spec each, though there was nothing to specify. This change to R4 gets
    review rounds, as R8 asks of one that alters a requirement. A
    document is what CLAUDE.md's "Keeping the documents right" calls one
    (every `.md` file, other pages written for people, and comments in
    code), never code itself. The change needs no ADR of its own: ADR 0002
    leaves to R4 which changes need no spec. This spec's status goes back
    to *approved* when the change merges, and to *implemented* when the
    pull request that builds it merges. T87, T91 and T92 then come as
    corrections in one pull request.
  - 2026-12-07, after this change's review round 1: a GitHub setting as
    applied and recorded in CHANGELOG.md is also something a document
    may be corrected to match, but saying why a setting is on is new
    guidance, not a correction (so T87's "why" goes the normal route);
    and files under `src/` are left out of the exception, since a change
    there publishes the site and can leave the board's recorded narration
    out of step.
  - 2026-12-07, after this change's review round 2, which found that a
    broad definition of a correction kept reaching files it shouldn't
    (dated records, comments that tools read, one document used as the
    source of another): the exception is narrowed to the prose of `.md`
    files outside the folders that have their own routes or that tools
    and the site read, and never a dated record; a source is what the
    prose describes, never another document except where a rule is set.
  - 2026-12-08, after round 3, which the maintainer chose to fix and
    follow with a fourth round: a correction that describes a retired
    practice notes it with the reason a record gives, and without one is
    not a correction; the threat model covers the change; and "When to
    stop" is named among the places the build changes.
  - 2026-12-08, after round 4, which the maintainer chose to fix and
    follow with round 5: only a note already written as history is
    protected, the check reports a changed practice rewritten without
    being noted, and a correction's pull request may also hold its own
    changelog entry, the TODO.md rows it closes and commits brought in
    under "Nothing waits outside the repository".
  - 2026-12-08, after round 5, the last CLAUDE.md allows: the maintainer
    chose to fix its two findings (the rows and lessons a correction's
    pull request may also hold, and that a reported overreach is taken
    out before merging) and have the fixes checked as facts.
  - 2026-12-08, in the pull request of spec 0005 (ADR 0008), each
    change getting review rounds, as R8 asks of one that alters a
    requirement: spec and ADR files are named `SPEC-NNNN-<slug>.md` and
    `ADR-NNNN-<title>.md` (R1, R14; TODO.md, T108); each acceptance check
    says whether it can only be seen after the merge (R3; T115); when a
    change a correction's check reports as doing more than correct is
    taken out, the pull request's changelog entry and TODO.md rows are
    checked as facts again (R4; T105); specs and ADRs may merge several
    to a pull request, which changes nothing but specs, ADRs and their indexes, so the
    rule that a spec merges in a pull request of its own now means one
    without other changes (R8, set there, and R4, R17, R18, R19 pointing
    to it); and a spec's details file is named `SPEC-NNNN-details.md`
    (R5). This spec's status goes
    back to *approved* when that change merges, and to *implemented* when
    the pull request that builds spec 0005 merges.
  - 2026-12-09, in the pull request of spec 0008 (ADR 0019), with review
    rounds: R3 and R11 point to spec 0008, which adds two sections to
    the template ("What it relies on", "Failure cases") and a fifth brief
    template, for a builder check; after its review round 3, R6 (who
    settles a draft's open questions) and R10 (what a build's
    description gives evidence for) point to it too, and, after its
    review round 4, R6 also points to its R6 (the search of every other
    spec and ADR before the builder check). Spec 0008 holds
    those rules. This
    spec's status goes back to *approved* when that change merges, and
    to *implemented* when the pull request that builds spec 0008 merges.
  - 2026-12-09, by the maintainer, in a pull request of specs and ADRs,
    with review rounds, as R8 asks of a change that alters a requirement
    (TODO.md, T141): R7's severity rule leaves out extraneous text that
    wouldn't make the change bigger, rather than calling it a nit, since
    reviews have left nits out since ADR 0004; and R11 says CLAUDE.md's
    "One round" has findings fixed or declined in step 6, where it said
    nits, which step 6 no longer names, and its check looks for the cap
    and the leaving out of nits in step 4 only, where CLAUDE.md states
    them; R20's check, likewise, no longer names step 6 or "When to
    stop" as places the word "nit" is found. By Claude, open to review: the
    status stays *implemented*, since CLAUDE.md ("Reviewing a spec") and
    `docs/reviewing/spec-review.md` already say this, so there is nothing
    left to build; the "Failure cases" and "What it relies on" sections
    spec 0008 asks of an amendment are added for R7, R11 and R20's check
    as amended.
  - 2026-12-09, by Claude, open to review, answering the builder check
    of this amendment (spec 0008, R1): with nothing left to build, this
    pull request clears T141, removing its row from TODO.md; R20's check
    names every place CLAUDE.md now uses the word "nit", so a fifth is
    out of step; and F1's check is met by the two documents saying such
    text is left out, since text never reported never counts toward the
    cap or the stop rules (ADR 0004, Consequences).
  - 2026-12-09, in the pull request of spec 0012 (ADR 0022): R12, R13 and R18
    point to spec 0012, which may place what they name in the repository's file
    CLAUDE.md imports. No requirement here is added, removed or altered,
    so the status stays *implemented*.
  - 2026-12-09, in the pull request of spec 0012's amendment: R4 points
    to spec 0012's R3, under which a lesson's commit may also touch the
    evidence file. No requirement here is added, removed or altered, so
    the status stays *implemented*.

## Problem

Today a pull request states its scope and threat model in its description,
written alongside the code, and each review round judges the code against
that statement. What a change must do, and which cases it must cover, is
first reviewed at the same time as the code. In #11 and #14, cases a
reviewer raised mid-review (content a sighted visitor can't see; rule ids
that share a name) were left for later as TODO.md items (T79, T83). And the
reasons behind the repository's larger choices (hosting, the checks, how
work is done) are spread over CLAUDE.md, pull request descriptions and the
changelog, or not written down. The maintainer wants what a change must do
agreed and reviewed before any code, and each significant decision recorded
with the options weighed and why one was chosen.

## Goals

- **G1.** Every change, except those R4 exempts, has a written spec,
  approved by the maintainer, before its code is written.
- **G2.** A spec is reviewed in rounds by fresh reviewers until a round
  finds no blocking or should-fix point (missing, extraneous, ambiguous or
  contradictory: R7), or until the rounds stop converging and the
  maintainer decides, as for code.
- **G3.** Code is reviewed against its approved spec, and its pull request
  shows each requirement met.
- **G4.** Every architectural decision is recorded as an ADR, with the
  options considered and the reasons, and every spec and ADR is kept.
- **G5.** SeniorGate's skills are available to every session, pinned and
  attributed, and our reviews write findings its way.

## Non-goals

- Installing GitHub Spec Kit, an ADR tool, or any other process tool.
- SeniorGate's hooks (`dist/claude-plugin/hooks/hooks.json`), its gate
  script (`dist/claude-plugin/skills/seniorgate-core/checks/sg_check.py`)
  and its benchmark, SeniorBench (ADR 0004).
- A script or CI job that checks the pinned skills. It is a TODO.md item
  (T86); until then the skills' text is read in review whenever it
  changes.
- Writing specs for work already done, or ADRs for decisions made before
  this spec (R19).
- Anything on the website, in AWS, or in GitHub's settings.

## Requirements

Each requirement has an ID that later pull requests cite, and an acceptance
check: how a reviewer tells it is met.

### Specs

- **R1. Where specs live, and that all are kept.** Each spec is one file,
  `docs/specs/SPEC-NNNN-<slug>.md`, numbered in order from 0001; a number is
  never reused, and the slug is neutral, since it is public once pushed.
  A number is taken when its spec merges: before merging, it is checked
  against `main`, and renumbered if another spec took it first.
  Every spec written is kept for good, whatever becomes of it: a spec that
  won't be built still merges, with its status set to *withdrawn* and the
  reason. `docs/specs/README.md` lists every spec with its status.
  - *Check:* this file and the index exist; CLAUDE.md says specs are never
    deleted and withdrawn specs still merge. Seen in the repository as the pull request that builds it leaves it.
- **R2. Status.** A spec's first lines give its status: *draft*;
  *approved*; *implemented*; *withdrawn* (with the reason); or *superseded
  by NNNN*. Its own pull request sets *approved*, in the spec and in the
  index, after its final check of facts, in a commit that changes only
  those status lines (and its ADRs', R17), which the maintainer is then
  asked to approve; it becomes true at the merge. Later changes of
  status are made in the pull request that causes them, again in both,
  and are checked with that pull request's other factual claims, not in
  review rounds.
  - *Check:* CLAUDE.md states the statuses and who sets each, and its
    list of what may be pushed after the "Done" round includes that
    status-only commit.
- **R3. What a spec holds.** `docs/specs/TEMPLATE.md` gives, in order: a
  header (title; status; who asked for it and when; the decisions, each with
  who made it and when); Problem; Goals; Non-goals; Requirements, each with an
  ID and an acceptance check a reviewer can run or read; Threat model;
  Principles and rules touched (from CLAUDE.md); Design, naming each ADR it
  relies on or creates (R16); Files and documents affected; Test plan,
  negative tests included; Rollout and rollback (whether it publishes the
  site, needs AWS access or a setting changed); Open questions; Follow-ups
  known when it was written. A section that doesn't apply says "None".
  Each acceptance check of a spec written, or of a requirement added or
  amended, from the pull request of spec 0005 on, says whether it can be
  seen in the repository as the pull request leaves it, or only after the
  merge, and, for one seen only after the merge, where its evidence will
  be recorded; checks written before then are left as they are. Spec
  0008 adds two sections to the template, "What it relies on" and
  "Failure cases", and says from when and where they apply (its R2 and
  R3).
  - *Check:* the template exists with that header and those sections, and
    asks each acceptance check when it can be seen; this spec follows it,
    and each check added or amended in the pull request of spec 0005 says
    when it can be seen; spec 0008's two sections are checked by its own
    R2 and R3. Seen in the repository as the pull request that builds it leaves it.
- **R4. When a spec is needed.** Every change needs an approved spec before
  its code is written, except: a typo or wording fix that changes no meaning;
  a revert of a merged change (docs/08 §2.5); a commit brought in under
  "Nothing waits outside the repository"; a pull request that changes only
  TODO.md and its changelog entry; Dependabot's updates; a pull request that
  only adds or changes specs or ADRs (as R8 defines one, reviewed as R8
  and R17 say); a new
  pin of SeniorGate's skills (R12); and a correction of a document. A
  correction changes only the prose of a `.md` file, and not one in
  `src/` (a change there publishes the site), `.github/`, `.githooks/`,
  `.claude/skills/`, `vendor/claude/`, `docs/specs/` or `docs/decisions/`
  (which have routes of their own, R8 and R17). It never changes a record
  of what was true at an earlier date: a CHANGELOG.md entry (one that was
  wrong when written is corrected as "Nothing waits outside the
  repository" says), or a note already written as history of a retired
  practice (such as "Until <date> …"). It brings
  the prose into line with its source, without changing the source. The
  source is what the prose describes: the repository's code,
  configuration and files; a GitHub setting as applied and recorded in
  CHANGELOG.md; or, for a rule, the place it is set (CLAUDE.md, an
  accepted ADR or an approved spec). Another document is never the source
  of a fact. A correction may add what its source says where the prose
  leaves it out, but adds no guidance the source doesn't give, such as
  why a setting is on. Where the prose describes a practice that has
  since changed, the correction says so, as "Keeping the documents right"
  asks, with the reason as a record states it (CLAUDE.md, an accepted
  ADR, an approved spec, or the CHANGELOG.md entry of the change that
  retired it); with no recorded reason, the change is not a correction.
  Where its sources disagree with each other, a change is not a
  correction. Besides its corrections, a correction's pull request holds
  only its own new CHANGELOG.md entry; the removal of the TODO.md rows it
  closes, with the changes to other rows that removal needs; TODO.md
  items and lessons it turns up, each as a commit touching only that
  file (a lesson's commit may also touch the evidence file: spec 0012,
  R3), as CLAUDE.md asks of every pull request; and any commit brought
  in under "Nothing waits outside the repository". These are checked as
  facts like any others, not as
  corrections. A correction's pull request names, for each change, its
  source; it gets a check of its factual claims (R11's
  fact-check template) instead of review rounds, and the maintainer's
  approval like any other. That check is told, for each change, both to
  confirm that the source says what the corrected text now says, and to
  report a change that does more than correct: one that changes a rule,
  requirement or principle where it is set, adds guidance, follows a
  source that looks wrong, rests on sources that disagree with each
  other, changes a record of an earlier date, replaces prose about a
  practice that has since changed without saying so, notes a retired
  practice without a recorded reason, or is outside the prose this
  exception covers. Such a change comes out of the pull request and is
  handled as a change of its own; the pull request's CHANGELOG.md entry
  and TODO.md rows are then checked as facts again, so neither names
  what was taken out. An
  urgent fix (a live weakness or outage) may also skip the spec with the
  maintainer's say-so in the conversation; the urgent pull request adds
  a TODO.md item for the spec it owes, and that spec, recording what was
  built, follows in a pull request of specs and ADRs (R8), with status
  *implemented*, checked as facts. A pull request without a spec states its
  scope and threat model in its description, as before, and that is its
  reviewers' yardstick. Work that turns out to fit none of these exceptions
  stops until it has a spec.
  - *Check:* CLAUDE.md states the rule, each exception, the urgent path,
    the scope statement for a pull request without a spec, and what
    happens to work that grows. For a correction, CLAUDE.md also states
    that it changes only the prose of a `.md` file outside the folders
    listed above, and never a dated record; what its source is; how it
    notes a retired practice; what its pull request names; that it is
    checked as facts; what else its pull request may hold; and what
    happens to a change that does more than correct, including that the
    changelog entry and TODO.md rows are checked again once it is out.
    `docs/reviewing/fact-check.md` gives the checker of a correction both
    duties above, with every kind of change it reports, in words a
    filled-in brief keeps. README.md's "How a change goes live", docs/08
    §2.2, `docs/reviewing/README.md` and `docs/reviewing/code-review.md`
    name it where they list the changes that need no spec or only a check
    of facts; CLAUDE.md's "Reviewing a pull request" (its opening and
    "When to stop") and docs/08 §2.2 no longer say that every pull
    request has review rounds; "When to stop" says that a pull
    request checked only as facts is ready to merge once that check
    finds nothing false or unsettled and, for a correction, every change
    it reports as doing more than correct has been taken out;
    `docs/reviewing/fact-check.md` names corrections where it lists the
    pull requests that need only a check of facts; and "When to stop"
    no longer uses "corrections" for anything but R4's. Seen in the repository as the pull request that builds it leaves it.
- **R5. A spec about a weakness that isn't fixed.** The spec names the
  area that needs work in general terms only, as TODO.md does; its
  requirements and checks are written so they don't describe the
  weakness. The details live in `.claude/state/specs/SPEC-NNNN-details.md`
  until the fix merges, and the reviewers read them there (the brief names
  the file, R11). Once it merges,
  the details are added to the spec in a pull request checked as facts
  (R8). No ADR describes a weakness that isn't fixed: an ADR for such a
  decision is written after the fix merges.
  - Since spec 0013's amendment of 2026-12-11 (T184) is built, the
    details file is `SPEC-NNNN-details.md` in the state root's
    `specs/`, beside the main checkout, which spec 0013's R4 sets, as
    the desktop app refuses a worktree session's writes to the main
    checkout's `.claude/`; where this spec names
    `.claude/state/specs/`, that folder is meant.
  - *Check:* CLAUDE.md states it, beside "A weakness that isn't fixed",
    with the details file's name. Seen in the repository as the pull
    request that builds it leaves it.
- **R6. How a spec is written.** Claude drafts it from what the maintainer
  asked for, then asks the maintainer every question the draft leaves open
  before the first review round. A question that comes up during review is
  asked too. Each answer goes in the header as a decision, with who made it
  and when. A spec goes to its first round with no open questions. Spec
  0008 adds a builder check before that first round, and lets Claude
  settle, as its own call marked in the spec's Decisions and open to
  review, a question the check raises that a sensible builder could
  settle without changing what gets built; every other open question
  is still the maintainer's (its R1). Before the first round, and
  before that check where there is one, the author searches every other
  spec and ADR for the rules the draft sets or
  changes, and brings each that would disagree into line in the same
  pull request (spec 0008, R6).
  - *Check:* CLAUDE.md states it.
- **R7. How a spec is reviewed.** As code is reviewed (CLAUDE.md,
  "Reviewing a pull request": a fresh reviewer each round, the author
  verifies before fixing, the review log, the same stop rules), with the
  spec brief (R11) as the yardstick. A finding is one of:
  - *missing:* a requirement the problem or goals need; a requirement
    without an acceptance check, or with one that could pass while the
    requirement isn't met; a failure or edge case; a principle, rule, file
    or document the change touches but the spec doesn't name;
  - *extraneous:* a requirement that serves no goal; design detail that
    constrains the build for no stated reason; repetition;
  - *ambiguous:* two careful readers could build different things from it;
  - *contradictory:* with itself, CLAUDE.md, TODO.md, an accepted ADR,
    another spec, or the repository as it stands.

  A missing, ambiguous or contradictory point a builder would act on is
  should-fix or blocking; extraneous text is should-fix when it would make
  the change bigger, and otherwise left out. A claim about the repository
  as it stands is tested, not assumed. Until 2026-12-09 this said "a nit
  otherwise", from before ADR 0004 left nits out of every review round
  (TODO.md, T141).
  - *Check:* CLAUDE.md and the spec brief give this yardstick and
    severity rule.
- **R8. Approval and changes.** A spec is approved by merging its pull
  request with the maintainer's approval, as for any pull request; its
  code comes in later pull requests, however small the change. Adding a
  spec or ADR, or changing a spec's requirements or an ADR's content,
  merges only in a pull request that changes nothing but specs, ADRs and their indexes,
  apart from the commits CLAUDE.md lets any pull request carry (its own
  TODO.md and CHANGELOG.md changes, lessons, and commits brought in under
  "Nothing waits outside the repository"); several may merge in one such
  pull request. Any pull request may change a status line as R2 says,
  rename spec and ADR files as spec 0005's R3 says, and change the index
  rows that go with either. A change
  to an approved spec that adds, removes or alters a requirement gets
  review rounds; one that only corrects wording or facts, or adds the
  details R5 held back, gets a check of its factual claims. A pull request
  that merges a spec as *withdrawn* needs the maintainer's approval and a
  check of its factual claims.
  - *Check:* CLAUDE.md states it; this spec merges before the pull request
    that builds it. Seen in the repository as the pull request that
    builds it leaves it, and in its history.
- **R9. Building against a spec.** An implementation pull request names its
  spec and the requirement IDs it builds; its reviewers get the spec and
  the accepted ADRs it names as their yardstick. When a review finding may
  show the spec wrong rather than the code, the maintainer decides which,
  as CLAUDE.md already has a person decide when a finding shows the scope
  wrong; if the spec is wrong, work stops until a pull request changing it
  (R8) merges. A finding outside the spec becomes a TODO.md item and goes
  in the pull request's follow-up list, as today; the spec's own
  Follow-ups section isn't edited after approval.
  - *Check:* CLAUDE.md and docs/08 state it.
- **R10. Showing it is built.** Before asking for approval, an
  implementation pull request's description lists each requirement it
  builds with the evidence it is met (a test, a check's output, a commit).
  Spec 0008 adds the failure cases it builds, each with its evidence, and
  the local plan that list is drawn from (its R4).
  The pull request that builds a spec's last requirement sets its status
  to *implemented* (R2). The pull request that builds this spec follows
  these rules itself.
  - *Check:* CLAUDE.md states it; the pull request that builds this spec
    lists R1 to R20 with their evidence.
- **R11. Reviewer briefs are kept in the repository.** Four brief
  templates, for a spec review, an ADR review, a code review and a check
  of factual claims, are tracked in `docs/reviewing/`, so any maintainer
  on any computer has them; each round's filled-in copy stays in
  `.claude/state/`. Each template carries everything CLAUDE.md asks of a
  reviewer's brief ("Reviewing a pull request", step 1 of "One round";
  "Keeping state on local disk", "Agents do the same"), with its own
  yardstick: the spec, the ADR, the spec and its ADRs (or a scope
  statement, R4), or the claims to check. It names, as readable, any file
  of details R5 holds back. Like any document, it follows "No code in
  documents": a procedure it needs lives in a script it names. The three
  review templates tell the reviewer to use SeniorGate's review mode as
  written: each finding anchored on the line to change, one cause per
  finding, "when X, then Y instead of Z"; at most five findings, the most
  severe first; nits left out. The five are every finding the round
  reports on the pull request, whatever its rank (blocking, should fix or
  question) and whether or not it is in scope; the "elsewhere in the
  repository" list is separate and uncapped. They keep our severity scale
  and bar rather than SeniorGate's, and set aside its ranking that puts
  documentation "last or not at all" and any step that refers to its
  benchmark's files (such as `seniorgate-core`'s check of line numbers
  against an `after/` file). The fact-check template is uncapped: every
  false claim is reported. A spec pull request that also holds ADRs gets
  one reviewer a round, whose brief is the spec template with the ADR
  template's additions. A round that reached the cap (reported five
  findings) doesn't count toward CLAUDE.md's stop rule that the count
  "doesn't fall from one round to the next". CLAUDE.md's "One round"
  says the same where it ranks findings (step 4), has findings fixed or
  declined (step 6) and records counts by severity (step 7): in code,
  spec and ADR rounds there are no nits, and in a check of facts no cap.
  Spec 0008 adds a fifth template, `docs/reviewing/builder-check.md`, for
  the builder check that comes before a spec's first review round, and
  sets what it holds (its R1).
  - *Check:* the four templates exist (spec 0008's R1 checks the fifth); each is checked against those two
    CLAUDE.md passages and "No code in documents"; the review templates
    state the cap, what counts toward it, the leaving out of nits, our
    severity scale, and what is set aside; the fact-check template states
    it is uncapped; CLAUDE.md's "One round", step 4, states the cap and
    the leaving out of nits, and "When to stop" the stop-rule exception.

### SeniorGate

- **R12. SeniorGate's skills, pinned.** The four SKILL.md files built for
  Claude Code at commit `acdba327a9ee78f08613e5b2a18e38ddf8a7b62c` of
  `moelsaka01/seniorgate` are copied unchanged, from
  `dist/claude-plugin/skills/<name>/SKILL.md` to
  `.claude/skills/<name>/SKILL.md`. This first pin has these git blob
  SHAs:

  | Skill | Blob SHA |
  | --- | --- |
  | `seniorgate-core` | `b1e6263fba263a3e02fa08a0f6a24790c5580fe1` |
  | `seniorgate-backend` | `23dddf9f8d87281916d5898cbb9a74ed1a809ab9` |
  | `seniorgate-devops` | `4cd29c619e922ee0ac1b11a73d2c2a9f177dfb79` |
  | `seniorgate-data-engineer` | `43ea6e45e804ef7f3abe79e75c0fdc979a635a45` |
  | `LICENSE` (to `.claude/skills/LICENSE`) | `12eef9da780750b41ae62c986e30b7cd343a7e51` |

  `.claude/skills/SENIORGATE.md` is the record of the current pin: it
  names the source, the commit, each path and SHA, and the licence.
  Nothing from SeniorGate's `checks/` or `hooks/` folders is copied. A new
  pin is a pull request of its own, in which the changed skill text is
  read, and which updates the copies and `SENIORGATE.md` together; the
  table above stays as the record of the first pin. CLAUDE.md names the
  copies as third-party text, kept exactly as published: they are outside
  "Keeping the documents right" and the standard's list of things to fix
  elsewhere, and a problem found in them goes to TODO.md, for the next pin
  or for SeniorGate's author, rather than into an edit.
  Once spec 0012 is built, the CLAUDE.md text this names may be in
  `docs/this-repository.md`, which CLAUDE.md imports; "CLAUDE.md" here
  means either file (spec 0012, R4).
  - *Check:* `git hash-object` of each copied file matches
    `SENIORGATE.md`; in the pull request that builds this spec,
    `SENIORGATE.md` matches the table above; no `checks/` or `hooks/` file
    is tracked; CLAUDE.md names the copies as third-party text.
- **R13. What git tracks under `.claude/`.** `.gitignore` ignores
  everything under `.claude/` except `.claude/skills/` (`.claude/*`, then
  `!.claude/skills/`; a rule for `.claude/` itself can't be undone for a
  folder inside it). Its comment, and CLAUDE.md's note on `.claude/` under
  "Lessons learned", say what the folder holds and what is tracked; spec
  0012 may move that note to the repository's file CLAUDE.md imports.
  - *Check:* `git check-ignore` reports a path under `.claude/state/`,
    `.claude/tools/`, `.claude/settings.local.json` and
    `.claude/launch.json` as ignored, and a file under `.claude/skills/` as
    not ignored.

### Architectural decisions

- **R14. Where ADRs live, and that all are kept.** Each ADR is one file,
  `docs/decisions/ADR-NNNN-<title-with-dashes>.md`, numbered in order from
  0001, never reused, with a neutral title; a number is taken as R1 says
  for specs. Every ADR written is kept for
  good, whatever its status. `docs/decisions/README.md` lists every ADR
  with its status.
  - *Check:* the folder and its index exist; CLAUDE.md says ADRs are never
    deleted. Seen in the repository as the pull request that builds it leaves it.
- **R15. What an ADR holds.** `docs/decisions/TEMPLATE.md` follows MADR
  4.0.0: front matter (status, date, decision-makers, consulted,
  informed); title; Context and Problem Statement; Decision Drivers;
  Considered Options; Decision Outcome ("Chosen option: …, because …"),
  with Consequences (good and bad) and Confirmation (how we will know the
  decision is followed); Pros and Cons of the Options; More Information,
  linking the spec that led to it. Statuses: *proposed*, *accepted*,
  *rejected*, *deprecated*, *superseded by ADR-NNNN*.
  - *Check:* the template exists with those parts and statuses; ADRs 0001
    to 0004 follow it.
- **R16. When an ADR is needed.** A decision gets an ADR when it is hard to
  reverse or shapes how the site, its infrastructure, its checks or our way
  of working are built: choosing a service, tool, library or vendored
  material; a data or storage model; a security or privacy design; how a
  principle in "How the website is run" is met; a rule for how we work,
  chosen from real alternatives; and turning down an option that will
  otherwise keep coming up. A choice inside one change that nothing else
  depends on doesn't, and nor does a CLAUDE.md lesson, which records what
  was learned rather than a choice. A spec's Design section names each ADR
  it relies on or creates.
  - *Check:* CLAUDE.md gives this test.
- **R17. How an ADR is reviewed and accepted.** A new ADR comes in the spec
  pull request that needs it, or in another pull request of specs and
  ADRs (R8), and is
  reviewed in the same rounds by the same reviewer, whose brief (R11)
  adds: the
  options were real and fairly described, the consequences name the bad
  as well as the good, and the confirmation can be checked. Its status
  follows R2's rule: *accepted* after the final check of facts, becoming
  true at the merge; an ADR that won't be accepted merges as *rejected*,
  with a check of its factual claims. An accepted ADR is never rewritten:
  a change of mind is a new ADR that supersedes it, and the old one's
  status line is the only edit made to it.
  - *Check:* CLAUDE.md states it; ADRs 0001 to 0004 come in this pull
    request. Seen in the repository as the pull request that builds it leaves it.
- **R18. Claude and reviewers use ADRs, and CLAUDE.md comes first.**
  CLAUDE.md tells Claude to read, before changing anything, the accepted
  ADRs (listed in `docs/decisions/README.md`) that bear on it, and to propose an ADR when a change makes a decision R16
  covers; when that happens during an implementation pull request, work on
  that part stops until the ADR merges in a pull request of specs and
  ADRs (R8, R17).
  A change that contradicts an accepted ADR, without one
  superseding it, is a should-fix or blocking finding. CLAUDE.md also says
  that wherever SeniorGate's skills differ from it, in a change or a
  review, CLAUDE.md wins, except where an accepted ADR adopts SeniorGate's
  rule (ADR 0004: the review cap and leaving out of nits, R11), and that `seniorgate-core`'s optional gate step
  doesn't apply, since its script isn't copied.
  Once spec 0012 is built, the CLAUDE.md text this names may be in
  `docs/this-repository.md`, which CLAUDE.md imports; "CLAUDE.md" here
  means either file (spec 0012, R4).
  - *Check:* CLAUDE.md and the code and spec briefs say so. Seen in the repository as the pull request that builds it leaves it.
- **R19. Decisions made before this spec.** A TODO.md item lists the
  decisions made before this spec that need ADRs (among them: a static site
  on Amplify; Lambdas deployed by hand; nothing loaded from others'
  servers; the checks every push must pass; squash-only merges through
  pull requests; independent review rounds), to be written in pull
  requests of specs and ADRs (R8), several to one where they can share a
  review.
  - *Check:* the TODO.md item exists with that list. Seen in the repository as the pull request that builds it leaves it.

### Documents

- **R20. Documents in step.** CLAUDE.md gains sections on specifying a
  change and on recording decisions; "Reviewing a pull request" and
  "Keeping state on local disk" (where reusable briefs live) refer to them.
  docs/08 §1.3 and §2.2 say how a change now starts and what its pull
  request carries. README.md's "How a change goes live" mentions specs.
  `docs/README.md`'s index lists `docs/specs/`, `docs/decisions/` and
  `docs/reviewing/`. TODO.md's T69 (a pull request template) asks for the
  spec, its requirement IDs and R10's evidence, or a scope statement for a
  pull request without a spec; T15 (automated review) uses the tracked
  brief templates. Each says what we did before and why it changed.
  - *Check:* each named place says so, and a search of the repository for
    "scope and threat model", "reviewer's brief" and "every material
    finding", and of CLAUDE.md for the word "nit" in any case (which
    catches the SeniorGate bullet under "Recording decisions", review
    step 4's "No nits", and step 4's note of how rounds were run before,
    which uses the word twice, however they are formatted or wrapped),
    finds nothing out of step, and the word nowhere else but the lesson
    "A whole-word search finds only the form it names" under "Lessons
    learned", which quotes the search itself. Until
    2026-12-09 this named step 6 and "nit fixes" under "When to stop"
    too, which no longer use the word (TODO.md, T141).

## Failure cases

For R7, R11 and R20's check as amended on 2026-12-09 (spec 0008, R3);
the rest of this spec was approved before that section existed.

- **F1.** A reviewer finds extraneous text that wouldn't make the change
  bigger. It is left out of the round's findings, as a nit would be, so
  it never counts toward the cap or the stop rules. Under R7.
  - *Check:* CLAUDE.md ("Reviewing a spec") and
    `docs/reviewing/spec-review.md` say such text is left out; text never
    reported isn't counted (ADR 0004, Consequences), so neither needs to
    say more.
- **F2.** The search R20's check runs fails rather than finding nothing:
  a grep that exits 2 (CLAUDE.md's lessons record two such failures)
  prints no match, which would read as "nothing out of step". Under R20.
  - *Check:* the search is `git grep -n -i -w -E 'nits?' -- CLAUDE.md`
    (both forms: `-w` alone would make "nits" a different word), and its
    exit status is read with its output: it must exit 0 and name exactly
    the places R20's check lists, the lesson it names included; 1
    (nothing found) fails the check here, and 2, or no exit status, is
    "couldn't look".

## Threat model

None for the process: it is how work is done, not a check. Two parts touch
safety and are covered above: SeniorGate's files are third-party text that
every session loads, so they are pinned by SHA and read in full, and no
third-party code is copied or run (R12); and a spec is public, so one about
a weakness that isn't fixed keeps its details local until the fix merges,
and no ADR describes one (R5).

The later change to R4, for corrections, guards against honest mistakes
by a maintainer or by Claude: a change to a rule, requirement or
principle shipped as a correction, and so not reviewed in rounds; a
document that was right "corrected" to match a source that is wrong, or
a dated record rewritten to match today; and a builder or checker unable
to tell whether a change qualifies. Its guard is the check of facts that
every correction gets, with the duties R4 gives it, and the maintainer's
approval. Deliberate abuse by a maintainer is out of scope.

## Principles and rules touched

The standard; "Ground rules": every change through a pull request, treat
the repository as public (R1, R5, R14), merging and approval (R2, R8, R17);
"Keeping state on local disk" (R5, R11); "Tracking work" (R5, R19, R20);
"Keeping the documents right" (R11, R20); "Reviewing a pull request" (R7, R9,
R11, R18); the lesson that rounds converge only with a stated scope, which
a spec now gives.

## Design

- **Record decisions as ADRs, in MADR's format** (ADR 0001).
- **Specify every change but a trivial one, with our own in-repo process
  rather than GitHub Spec Kit, one file per spec** (ADR 0002).
- **Keep every spec and ADR, built or not** (ADR 0003).
- **Copy SeniorGate's skills, pinned, with its review cap, without its
  hooks, gate script or benchmark, with CLAUDE.md taking precedence
  elsewhere** (ADR 0004).

## What it relies on

For R7, R11 and R20's check as amended on 2026-12-09. R7 and R11
describe this repository's own rules and briefs, and rely on nothing
outside it. R20's check relies on one tool:

- **`git grep -i -w` finds a word whatever its case, and tells "none"
  from a failure by its exit status** (1 for no match, 2 for an error),
  where `git grep -E` loses `\b` (CLAUDE.md's lessons). Evidence: `git
  grep -n -i -w -E 'nits?' -- CLAUDE.md`, run 2026-12-09 (Apple Git
  2.54.0) on this pull request's branch, exited 0 and named six lines:
  the SeniorGate bullet under "Recording decisions", review step 4's
  "No nits", step 4's note of how rounds were run before (two lines),
  and the lesson "A whole-word search finds only the form it names"
  (two lines), the places R20's check names; the same search for a word
  not in the file exited 1.

## Files and documents affected

In this pull request: this spec; `docs/specs/README.md`;
`docs/decisions/README.md` and ADRs 0001 to 0004; TODO.md (new items T85
to T89, corrections to others, and records of settings); CHANGELOG.md.

In the pull request that builds it: `docs/specs/TEMPLATE.md`;
`docs/decisions/TEMPLATE.md`; the four templates in `docs/reviewing/`;
`.claude/skills/` (four skills, `SENIORGATE.md`, `LICENSE`); `.gitignore`;
CLAUDE.md; `docs/08-making-changes.md` §1.3 and §2.2; README.md;
`docs/README.md`; TODO.md (T15, T69, R19's item); CHANGELOG.md. Local:
Claude's memory notes on how work is done.

The later change to R4, for corrections, in its own pull request: this
spec, `docs/specs/README.md` (its status) and CHANGELOG.md. In the pull
request that builds it: CLAUDE.md ("Specifying a change", and the
opening and "When to stop" of "Reviewing a pull request"); README.md's
"How a change goes live"; `docs/08-making-changes.md` §2.2;
`docs/reviewing/fact-check.md`, `docs/reviewing/README.md` and
`docs/reviewing/code-review.md`; CHANGELOG.md; this spec's status, back
to *implemented*. T87 (what is set), T91 and T92 then come as
corrections, in one pull request; why each rule is on, and how a branch
is brought up to date, go the normal route (T101).

The later pointers to spec 0008, in its pull request of specs and ADRs:
R3, R6, R10, R11, a later decision, and this spec's status, back to *approved*
(and to *implemented* when the pull request that builds spec 0008
merges).

## Test plan

- R12: `git hash-object` on each of the five copied files against
  `SENIORGATE.md` and the table; `git ls-files .claude/skills` lists no
  `checks/` or `hooks/` path.
- R13: `git check-ignore -v` on the five paths R13 names, in the checkout
  and in a scratch repository with stand-in files.
- R20: a repository-wide search for the phrases R20's check names.
- The rest is documentation, checked by the review rounds.

## Rollout and rollback

No site publish, no AWS, no GitHub setting. The process applies to every
change started after the pull request that builds it merges, and to that
pull request itself (R10): its own review rounds use the templates it adds,
capped, from its first round. Other work in progress then finishes under
the old rules. ADRs 0001 to 0004 are accepted when this spec merges, but the
process they describe takes effect only when the building pull request
merges; until then no change is held to it. Rollback: revert the building
pull request and set this spec's status to *withdrawn* with the reason;
this spec and the ADRs come in this pull request and stay, as R1 and R14
require; ADRs 0001, 0002 and 0004 are set to *deprecated*, and ADR 0003,
which keeps them, stays accepted.

The later change to R4 applies once the pull request that builds it
merges; until then a correction still needs a spec. Rollback: revert that
pull request, and change R4 back in a pull request of its own.

## Open questions

None. Every question raised so far was answered by the maintainer on
2026-12-07 and 2026-12-08 (Decisions, Later decisions).

## Follow-ups

- T86: a script, run in CI, that checks the pinned skills against their
  SHAs.
- T88: checking vendored skills for new upstream versions on a schedule.
- T89: a benchmark of the review skills built from this repository's own
  review history.
- The ADRs for decisions made before this spec (R19).
