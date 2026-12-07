# Spec 0001: Specify a change, and record its decisions, before building it

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-07
- **Decisions** (all by the maintainer, 2026-12-07):
  - an in-repo process of our own, not GitHub Spec Kit;
  - SeniorGate's skills only, pinned, with no hooks, gate script or
    benchmark;
  - a spec for every change except trivial ones;
  - reviewers report every material finding, written SeniorGate's way, with
    no cap on their number;
  - a spec always merges in a pull request of its own, before its code;
  - a change to an approved spec gets review rounds when it adds, removes
    or alters a requirement, and otherwise a check of its factual claims;
  - architectural decisions are recorded as ADRs, and that process is part
    of this spec;
  - decisions made before this spec are recorded as ADRs afterwards, as a
    TODO.md item, not as part of building it;
  - every spec and ADR ever written is kept, built, withdrawn or not;
  - an urgent fix may skip the spec with the maintainer's say-so in the
    conversation, its spec written afterwards as a carry-over;
  - CLAUDE.md wins wherever SeniorGate's skills differ from it, in changes
    as well as in reviews;
  - a CLAUDE.md lesson doesn't need an ADR; an ADR is for a choice between
    real options.

## Problem

Today a pull request states its scope and threat model in its description,
written alongside the code, and each review round judges the code against
that statement. What a change must do, and which cases it must cover, is
first reviewed at the same time as the code. In #11 and #14, cases a
reviewer raised mid-review (content a sighted visitor can't see; rule ids
that share a name) were left for later as TODO.md items (T79,
T83). And the reasons behind the repository's larger choices
(hosting, the checks, how work is done) are spread over CLAUDE.md, pull
request descriptions and the changelog, or not written down. The
maintainer wants what a change must do agreed and reviewed before any code,
and each significant decision recorded with the options weighed and why one
was chosen.

## Goals

- **G1.** Every change that isn't trivial (R4) has a written spec, approved
  by the maintainer, before its code is written.
- **G2.** A spec is reviewed in rounds by fresh reviewers until a round
  finds no blocking or should-fix point (missing, extraneous, ambiguous or
  contradictory: R7), or until the rounds stop converging and a person
  decides, as for code.
- **G3.** Code is reviewed against its approved spec, and the pull request
  shows each requirement met.
- **G4.** Every architectural decision is recorded as an ADR, with the
  options considered and the reasons, and is kept, as every spec is.
- **G5.** SeniorGate's skills are available to every session, pinned and
  attributed, and our reviews write findings its way.

## Non-goals

- Installing GitHub Spec Kit, an ADR tool, or any other process tool.
- SeniorGate's hooks (`dist/claude-plugin/hooks/hooks.json`), its gate
  script (`dist/claude-plugin/skills/seniorgate-core/checks/sg_check.py`)
  and its benchmark, SeniorBench. The script hasn't been read in full, the
  hooks run it on every session start, file edit and stop, and SeniorGate's
  own README reports no measurable gain from the gates on Sonnet (and none
  that is significant on Haiku). SeniorBench takes hundreds of runs, on
  tasks unrelated to this repository.
- Prompt caching. Claude Code already caches its own requests, and this
  repository makes no Claude API calls of its own.
- Writing specs for work already done, or ADRs for decisions already made.
  Those ADRs are a TODO.md item (R19).
- Anything on the website, in AWS, or in GitHub's settings.

## Requirements

Each requirement has an ID that later pull requests cite, and an acceptance
check: how a reviewer tells it is met.

### Specs

- **R1. Where specs live, and that all are kept.** Each spec is one file,
  `docs/specs/NNNN-<slug>.md`, numbered in order from 0001; a number is
  never reused. The slug is neutral: it is public as soon as it is pushed.
  Every spec written is kept in the repository for good, whether built,
  withdrawn or superseded: a spec that won't be built still merges, with
  its status set to *withdrawn* and the reason, so nothing written is lost.
  `docs/specs/README.md` lists every spec with its status.
  - *Check:* the folder, this file and the index exist; CLAUDE.md says
    specs are never deleted and withdrawn specs still merge.
- **R2. Status.** A spec's first lines give its status: *draft* while
  written and before review; *approved*; *implemented*; *withdrawn*
  (with the reason); or *superseded by NNNN*. The spec's own pull request
  sets *approved* after its final check of facts, in the commit the
  maintainer is then asked to approve: it describes the spec as it will
  stand on `main`, and becomes true at the merge. Later status changes
  (*implemented*, *withdrawn*, *superseded by*) are made in the pull request
  that causes them, with the index updated to match, and need no review
  rounds: they are checked with that pull request's other factual claims.
  - *Check:* CLAUDE.md states the statuses and who sets each; this spec
    and the index follow them.
- **R3. What a spec holds.** `docs/specs/TEMPLATE.md` gives, in order: the
  header (title; status; who asked for it and when; decisions, each with
  who made it and when); Problem; Goals; Non-goals; Requirements, each
  with an ID and an acceptance check that a reviewer can run or read;
  Threat model (what a check or safety measure guards against and what it
  doesn't); Principles and rules touched (from CLAUDE.md); Design, limited
  to the decisions that matter, each naming its ADR (R16); Files and
  documents affected; Test plan, negative tests included; Rollout and
  rollback (whether it publishes the site, needs AWS access or a setting
  changed); Open questions; Follow-ups known when it was written. A section
  that doesn't apply says "None".
  - *Check:* the template exists with that header and those sections; this
    spec follows it.
- **R4. When a spec is needed.** Every change needs an approved spec before
  its code is written, except: a typo or wording fix that changes no
  meaning; a revert of a merged change (docs/08 §2.5); a carry-over commit
  ("Nothing waits outside the repository"); a pull request that changes
  only TODO.md and its changelog entry; Dependabot's updates; a spec pull
  request itself; a pull request that only adds ADRs or changes their
  status (reviewed as R17 says); and a new pin of SeniorGate's skills
  (R12). An urgent fix (a live weakness or outage) may also go straight to
  review with the maintainer's say-so in the conversation; its spec is
  written afterwards, as a carry-over in the next pull request, so the
  record is complete. Work that turns out not to be trivial stops until it
  has a spec.
  - *Check:* CLAUDE.md states the rule, each exception, the urgent path,
    and what happens to work that grows.
- **R5. A spec or ADR for a weakness that isn't fixed.** The public spec or
  ADR names the area that needs work in general terms only, as TODO.md
  does; its requirements, checks, context and options are written so they
  don't describe the weakness. The details live in
  `.claude/state/specs/NNNN-details.md` or
  `.claude/state/decisions/NNNN-details.md` until the fix merges, and its
  reviewers read them there. Once the fix merges, the details go into the
  spec or ADR and the changelog as a carry-over, checked as facts; if
  they change a requirement, that change takes review rounds (R8).
  - *Check:* CLAUDE.md states it, beside "A weakness that isn't fixed".
- **R6. How a spec is written.** Claude drafts it from what the maintainer
  asked for, then asks the maintainer every question the draft leaves open
  before the first review round, and records each answer in the header as
  a decision. A spec goes to review with no open questions.
  - *Check:* CLAUDE.md states it; this spec's Open questions section was
    empty when its first round started.
- **R7. How a spec is reviewed.** As code is reviewed (CLAUDE.md,
  "Reviewing a pull request": a fresh reviewer each round, the author
  verifies before fixing, the round recorded in the pull request's review
  log, the same stop rules), with the spec reviewer brief (R11) as the
  yardstick. A finding is one of:
  - *missing:* a requirement the problem or goals need; a requirement
    without an acceptance check, or with one that could pass while the
    requirement isn't met; a failure or edge case; a principle, rule, file
    or document the change touches but the spec doesn't name; a gap in the
    threat model;
  - *extraneous:* a requirement that serves no goal; design detail that
    constrains the build for no stated reason; repetition;
  - *ambiguous:* two careful readers could build different things from it;
  - *contradictory:* with itself, CLAUDE.md, TODO.md, an accepted ADR,
    another spec, or the repository as it stands.

  A missing, ambiguous or contradictory point a builder would act on is
  should-fix or blocking; extraneous text is should-fix when it would make
  the change bigger, and a nit otherwise. A claim about the repository as
  it stands is tested, not assumed.
  - *Check:* CLAUDE.md and the spec reviewer brief give this yardstick and
    severity rule.
- **R8. Approval.** A spec is approved by merging its pull request, with
  the maintainer's approval as for any pull request; its code comes in
  later pull requests, however small the change. A change to an approved
  spec that adds, removes or alters a requirement gets review rounds; one
  that only corrects wording or facts gets a check of its factual claims.
  A pull request that merges a spec as *withdrawn*, or an ADR as
  *rejected*, needs the maintainer's approval and a check of its factual
  claims, not review rounds.
  - *Check:* CLAUDE.md states it; this spec merges on its own, before the
    pull request that builds it.
- **R9. Building against a spec.** An implementation pull request names its
  spec and the requirement IDs it builds. Its reviewers get the spec, and
  the accepted ADRs it names, as their yardstick, in place of a scope
  statement in the description. When a review finding shows the spec
  wrong or incomplete, rather than outside it, the maintainer decides
  which it is, as CLAUDE.md already has a person decide when a finding
  shows the scope wrong; if the spec is wrong, work stops until a pull
  request changing it (R8) merges. A finding outside the spec becomes a
  TODO.md item and goes in the pull request's follow-up list, as today; the
  spec's own Follow-ups section isn't edited after approval.
  - *Check:* CLAUDE.md and docs/08 state it; the code reviewer brief (R11)
    takes a spec and its ADRs.
- **R10. Showing it is built.** Before asking for approval, an
  implementation pull request's description lists each requirement it
  builds with the evidence that it is met (a test, a check's output, a
  commit). The pull request that builds a spec's last requirement sets its
  status to *implemented* (R2).
  - *Check:* CLAUDE.md states it; the implementation of this spec does it.
- **R11. Reviewer briefs are kept in the repository.** The brief templates
  for a spec review, an ADR review (R17), a code review and a check of
  factual claims are tracked in `docs/reviewing/`, so any maintainer on any
  computer has them; each round's filled-in copy and the reviewer's state
  file stay in `.claude/state/`. Each template carries what CLAUDE.md's
  "One round" asks of a brief: the yardstick (the spec, its accepted ADRs,
  or the claims to check); what the maintainer saw for themself, given as
  fact; the bar for each severity; read-only rules and testing in a
  scratch folder; "test, don't assert"; and the separate "elsewhere in the
  repository" list. Each also tells the reviewer to write findings as
  SeniorGate's review mode does (anchored on the line to change, one cause
  per finding, "when X, then Y instead of Z"), on our own severity scale
  and bar (blocking, should fix, nit, question) rather than SeniorGate's
  (blocker, major, minor, nit), and to set aside what the `seniorgate-core`
  skill says when loaded: its cap of five findings, its leaving out of
  nits, and its ranking that puts documentation "last or not at all" (step
  A.4). Every material finding is reported.
  - *Check:* the four templates exist, each with those contents, and each
    names the three parts of the skill it sets aside.

### SeniorGate

- **R12. SeniorGate's skills, pinned.** The four SKILL.md files built for
  Claude Code at commit `acdba327a9ee78f08613e5b2a18e38ddf8a7b62c` of
  `moelsaka01/seniorgate` are copied unchanged, from
  `dist/claude-plugin/skills/<name>/SKILL.md` to
  `.claude/skills/<name>/SKILL.md`, with these git blob SHAs:

  | Skill | Blob SHA |
  | --- | --- |
  | `seniorgate-core` | `b1e6263fba263a3e02fa08a0f6a24790c5580fe1` |
  | `seniorgate-backend` | `23dddf9f8d87281916d5898cbb9a74ed1a809ab9` |
  | `seniorgate-devops` | `4cd29c619e922ee0ac1b11a73d2c2a9f177dfb79` |
  | `seniorgate-data-engineer` | `43ea6e45e804ef7f3abe79e75c0fdc979a635a45` |

  Beside them, `.claude/skills/SENIORGATE.md` names the source, the commit,
  each path and SHA, and the licence; `LICENSE` (blob
  `12eef9da780750b41ae62c986e30b7cd343a7e51`) is copied beside it. No file
  from SeniorGate's `checks/` or `hooks/` folders is copied. A script,
  `.github/scripts/check-vendored-skills.sh`, checks each copied file
  against the SHAs in `SENIORGATE.md`, with no network, and fails if any
  differs or is missing; it runs on every push as a gate job of **Security
  scan**, so an edited copy can't merge unnoticed. A new pin changes the
  SHAs and files in a pull request of its own, in which the changed skill
  text is read.
  - *Check:* `git hash-object` of each file matches the table; the script
    passes on them and fails on an edited copy and on a missing one, by
    exit code and message; the job runs in Security scan; no `checks/` or
    `hooks/` file is tracked.
- **R13. What git tracks under `.claude/`.** `.gitignore` ignores
  everything under `.claude/` except `.claude/skills/` (`.claude/*`, then
  `!.claude/skills/`; a rule for `.claude/` itself can't be undone for a
  folder inside it). Its comment, and CLAUDE.md's note on `.claude/` under
  "Lessons learned", say what the folder holds and what is tracked.
  - *Check:* `git check-ignore` reports a path under `.claude/state/`,
    `.claude/settings.local.json` and `.claude/launch.json` as ignored,
    and a file under `.claude/skills/` as not ignored.

### Architectural decisions

- **R14. Where ADRs live, and that all are kept.** Each ADR is one file,
  `docs/decisions/NNNN-<title-with-dashes>.md`, numbered in order from
  0001, never reused, with a neutral title. Every ADR written is kept for
  good, whatever its status. `docs/decisions/README.md` lists every ADR
  with its status.
  - *Check:* the folder and its index exist; CLAUDE.md says ADRs are never
    deleted.
- **R15. What an ADR holds.** `docs/decisions/TEMPLATE.md` follows MADR
  4.0.0: front matter (status, date, decision-makers, consulted,
  informed); title; Context and Problem Statement; Decision Drivers;
  Considered Options; Decision Outcome ("Chosen option: …, because …"),
  with Consequences (good and bad) and Confirmation (how we will know the
  decision is followed); Pros and Cons of the Options; More Information,
  linking the spec that led to it. Statuses: *proposed*, *accepted*,
  *rejected*, *deprecated*, *superseded by ADR-NNNN*.
  - *Check:* the template exists with those parts and statuses.
- **R16. When an ADR is needed.** A decision gets an ADR when it is hard to
  reverse or shapes how the site, its infrastructure, its checks or our way
  of working are built: choosing a service, tool, library or vendored
  material; a data or storage model; a security or privacy design; how a
  principle in "How the website is run" is met; a rule for how we work
  chosen from real alternatives; and turning down an option that will
  otherwise keep coming up. A choice inside one change that nothing else
  depends on doesn't, and nor does a CLAUDE.md lesson, which records what
  was learned rather than a choice. A spec's Design section names each ADR
  it relies on or creates.
  - *Check:* CLAUDE.md gives this test; the template's Design section asks
    for the ADRs.
- **R17. How an ADR is reviewed and accepted.** A new ADR comes in the spec
  pull request that needs it, or in a pull request of its own, and is
  reviewed in the same rounds, with the ADR brief (R11) adding: the
  options were real and fairly described, the consequences name the bad
  as well as the good, and the confirmation can be checked. Its status
  follows R2's rule: *accepted* in the last commit before approval,
  becoming true at the merge. An accepted ADR is never rewritten: a change
  of mind is a new ADR that supersedes it, and the old one's status line
  is the only edit made to it.
  - *Check:* CLAUDE.md states it.
- **R18. Claude and reviewers use ADRs, and CLAUDE.md comes first.**
  CLAUDE.md tells Claude to read the accepted ADRs for an area before
  changing it, and to propose an ADR when a change makes a decision R16
  covers. A change that contradicts an accepted ADR, without one
  superseding it, is a should-fix or blocking finding in review. CLAUDE.md
  also says that wherever SeniorGate's skills differ from it, in a change
  or a review, CLAUDE.md wins; and that `seniorgate-core`'s optional gate
  step doesn't apply, since its script isn't copied.
  - *Check:* CLAUDE.md and the code and spec briefs say so.
- **R19. The decisions already made.** A TODO.md item lists the decisions
  made before this spec that need ADRs (among them: a static site on
  Amplify, Lambdas deployed by hand, nothing loaded from others' servers,
  the checks every push must pass, squash-only merges through pull
  requests, independent review rounds, the checkout kept outside folders
  a sync service manages), to be written in pull requests of their own.
  The decisions in this spec become ADRs 0001 to 0004 when it is built:
  recording decisions as ADRs; an in-repo spec process instead of Spec
  Kit; SeniorGate's skills without its hooks or benchmark; and keeping
  every spec and ADR.
  - *Check:* the TODO.md item exists with that list; ADRs 0001 to 0004
    exist, accepted.

### Documents

- **R20. Documents in step.** CLAUDE.md gains sections on specifying a
  change and on recording decisions, and "Reviewing a pull request" refers
  to them; docs/08 says how a change now starts; `docs/README.md` and
  `README.md`'s map of the repository list `docs/specs/`,
  `docs/decisions/` and `docs/reviewing/`. Each says what we did
  before (a scope statement in the pull request description; decisions
  recorded nowhere in particular) and why that changed. TODO.md's T69 (a
  pull request template) is rewritten to ask for the spec, the requirement
  IDs and R10's evidence in place of a scope statement, and T15 (automated
  review) to use the tracked brief templates. Every other document that
  describes how a change is made is found and kept in step.
  - *Check:* a search of the repository for "scope and threat model", for
    how a change starts and for T15 and T69 finds nothing out of step.

## Threat model

None for the process: it is how work is done, not a check. Two parts
touch safety, and are covered above: SeniorGate's files are third-party
text every session loads, so they are pinned by SHA, read in full and
checked by script, and no third-party code is copied or run (R12); and a
spec or ADR is public, so one for a weakness that isn't fixed keeps its
details local until the fix merges (R5).

## Principles and rules touched

The standard; "Ground rules": every change through a pull request, treat
the repository as public (R1, R5, R14), merging and approval (R2, R8,
R17); "Keeping state on local disk" (filled-in briefs and private spec
details in `.claude/state/`, R5, R11); "Tracking work" (R5, R19, R20, and
"Nothing waits outside the repository", R4); "Keeping the documents right"
(R20, and "No code in documents", R12's script); "Reviewing a pull
request" (R7, R9, R11, R18); the lesson that rounds converge only with a
stated scope, which a spec now gives.

## Design

Each decision below becomes an ADR when this spec is built (R19).

- **An in-repo process, not GitHub Spec Kit.** Spec Kit installs a
  command-line tool and writes its own scripts and folder conventions, and
  its "constitution" would sit beside CLAUDE.md. Its useful steps are taken
  as practice instead: *clarify* (R6), its requirement checklist and
  read-only cross-check (R7) and *converge* (R10).
- **One file per spec, not Kiro's three** (requirements, design, tasks):
  our changes are small enough that one file reads better, and tasks
  belong in pull requests.
- **MADR for ADRs.** It is the most widely used Markdown ADR template,
  keeps the options and their pros and cons beside the outcome, and has a
  *Confirmation* part that suits our "test, don't assert" rule. A separate
  folder from specs, because a spec says what one change must do and is
  done when built, while an ADR records a choice that outlives many
  changes.
- **SeniorGate copied, not installed as a plugin** (R12): copying gives a
  pinned, reviewed version with no hooks; installing would run its script
  on every session, edit and stop.

## Files and documents affected

New: this spec; `docs/specs/README.md` and `TEMPLATE.md`;
`docs/decisions/README.md`, `TEMPLATE.md` and ADRs 0001 to 0004;
`docs/reviewing/` with the four brief templates; `.claude/skills/` with
the four SeniorGate skills, `SENIORGATE.md` and `LICENSE`;
`.github/scripts/check-vendored-skills.sh`. Changed: CLAUDE.md,
`docs/08-making-changes.md` (§2.4's required checks, §4.3), `docs/README.md`,
`README.md`, `.github/workflows/security-scan.yml` (the new job),
`.github/scan/README.md`, `.gitignore`, TODO.md (T15, T69 and R19's new
item) and CHANGELOG.md.
Local: Claude's memory notes on how work is done.

## Test plan

- R12: `git hash-object` on each copied file against the table; the pin
  script on the copies (passes), on an edited copy and with one file
  missing (fails, by exit code and message); the Security scan job runs
  it on the branch.
- R13: `git check-ignore -v` on the four paths R13 names, and
  `git status --porcelain -uall` in a scratch checkout with stand-in local
  files.
- R20: a repository-wide search for how a change starts and for "scope and
  threat model".
- The rest is documentation, checked by the review rounds.

## Rollout and rollback

No site publish and no AWS. One GitHub setting: once the new Security
scan job (R12) has run, the maintainer adds it to the ruleset's required
checks (docs/08 §2.4, TODO.md T3). The process applies to every
change started after the pull request that builds it merges; work in
progress then finishes under the old rules. Rollback: revert that pull
request; specs and ADRs already written stay, as R1 and R14 require.

## Open questions

None. The questions the drafts raised were answered by the maintainer on
2026-12-07 (Decisions).

## Follow-ups

The ADRs for decisions made before this spec (R19).
