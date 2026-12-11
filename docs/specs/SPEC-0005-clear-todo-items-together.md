# Spec 0005: Clear TODO.md items together, and tidy how specs and ADRs are kept

- **Status:** approved
- **Asked for by:** the maintainer, 2026-12-08 (after #27 merged: finish
  the work on specs and ADRs before anything else, and clear as many
  TODO.md items in one pull request as possible); TODO.md, T69, T101,
  T108, T115
- **Decisions** (each with who made it and when):
  - TODO.md items are cleared together, as many in one pull request as
    share its files or rules, rather than one item a pull request; the
    rules that ask for "a pull request of its own" change to match (the
    maintainer, 2026-12-08). ADR 0008 records the options weighed.
  - This batch is two pull requests: this one, which changes specs 0001,
    0002 and 0004, adds this spec and ADRs 0008 and 0009; then one that
    builds all of it (the maintainer, 2026-12-08, "Yes, that scope").
    The ADRs for decisions made before spec 0001 (T90) come later.
  - Answered by the maintainer on 2026-12-08, before the first review
    round, each as Claude recommended:
    - While a reviewer reads the checkout, any commit waits until its
      round ends; reviewers don't get clones of their own (spec 0004,
      R5).
    - No limit on how many items one pull request clears: items that
      share files or rules go together, and the stop rules of "When to
      stop" decide when a batch is split.
    - A new reference copy or pin stays in a pull request without other
      work (R2, kept).
    - A spec's details file becomes
      `.claude/state/specs/SPEC-NNNN-details.md` (R3).
    - T116 is built against spec 0003's R1 and R8, with no change to a
      spec (R9).
    - Why each ruleset setting in docs/08 §2.4 is on (R6): restrict
      creations and restrict deletions, so `main` can't be replaced or
      removed; block force pushes, so history on `main` isn't
      rewritten; require a pull request, so every change is reviewed and
      checked before it reaches `main`; 0 required approvals, since more
      would leave a lone maintainer unable to merge anything; squash
      only, so each change is one commit on `main`, whose message is
      written and checked before the merge; required status checks,
      with branches up to date before merging, so every required check
      has passed on what `main` will hold; an empty bypass list, so the
      rule applies to owners too; and deleting head branches once
      merged, so no stale branch lingers.
    - This spec's file is named under today's rule and renamed by the
      building pull request with the others.
  - The ruleset's extra approval for changes no one is attributed with
    (`require_extra_approval_for_unattributed_changes`) stays on (R6):
    a tool such as Copilot can make and commit changes without human
    review, and though we don't use Copilot, the setting guards against
    any other source of unattributed changes (the maintainer, 2026-12-08,
    after review round 1).
  - 2026-12-09, in the pull request of spec 0008 (ADR 0019), after that
    pull request's review round 6 found the gap; the maintainer chose to
    have this change checked as facts rather than run a seventh round
    (the maintainer, after round 6): R5
    points to spec 0008, whose R4 has the "Spec and requirements"
    section ask for the evidence of each failure case a build covers,
    and whose R6 adds a section, "Other specs and ADRs", for a pull
    request of specs and ADRs. Spec 0008 holds those rules. This spec's
    status goes back to *approved* when that change merges, and to
    *implemented* when the pull request that builds spec 0008 merges.
  - 2026-12-09, amending R1 for T155 in a pull request of specs and
    ADRs, with ADR 0021: a pull request takes on every related TODO.md
    item it can, even one that may have to be split back out. The
    maintainer set the rule on 2026-12-09: "if we can clear multiple
    related TODO items with a single PR, then we should try to do so.
    Even if that means taking on something that ends up having to be
    split back out, our work on that item during this PR may [help] us
    better shape that problem for future work." ADR 0021 records the
    options weighed. This spec's status goes back to *approved* when
    that change merges, and to *implemented* when the pull request that
    builds the amended R1 merges.
  - That CLAUDE.md's change for T155 is set here, in R1, where the rule
    it changes ("an item that needs a spec waits until a spec names
    it") is set, rather than in a spec of its own: the maintainer,
    2026-12-09.
  - Claude's calls, 2026-12-09, from the builder check (open to
    review): a pull request that builds an approved spec names the
    items it takes on beyond the spec in its description, since an
    approved spec isn't edited, and their work there lands only as
    TODO.md-only commits or local drafts; the pull request template's
    "TODO.md items cleared" becomes "TODO.md items taken on", each
    marked cleared or split back out; a new reference copy or pin of
    third-party text still stays in a pull request with no other work,
    and scanner pins aren't that kind; and R1's evidence after the
    merge comes from the next pull request that takes on a related
    item. That "related" keeps the existing definition (shares the
    pull request's files or rules) was answered already by R1's own
    text.
  - A pull request of specs and ADRs names the items it takes on in its
    description, and the spec-review and ADR-review briefs get the same
    placeholder for them as the code-review brief, rather than a spec's
    decisions recording them: the maintainer, 2026-12-09, answering a
    question from the pull request's review round 3.
  - A correction, a pull request that changes only TODO.md and its
    changelog entry, and a Dependabot update take on no related items,
    since each has a route CLAUDE.md fixes; a related item one of them
    notices is recorded in a TODO.md-only commit: the maintainer,
    2026-12-09, answering a finding from the pull request's review
    round 6.
  - 2026-12-09, in the pull request of spec 0012 (ADR 0022): R2 and R9
    point to spec 0012, whose first sort may move the CLAUDE.md text
    they name to the repository's file CLAUDE.md imports. No requirement
    here is added, removed or altered, so the status stays *approved*.

## Problem

TODO.md held 103 items on 2026-12-08. Most pull requests took on one
item, each with its own spec or scope, review rounds, CI runs, merge and
backup, and many added items from what their review found, so the list
grew faster than it was cleared. CLAUDE.md asks for that one
at a time: a problem noticed elsewhere gets "a pull request of its own"
(the standard), each gap in a principle is closed "in a pull request of
its own" (How the website is run), and other rules say the same (R2).

Four smaller items also wait on a spec, each a change to how specs and
ADRs are kept or how pull requests are written:

- spec and ADR files are named `NNNN-<slug>.md` in both folders, so a
  file's name alone doesn't say which kind it is (T108);
- `docs/specs/TEMPLATE.md` doesn't ask whether an acceptance check can
  only be seen after the merge, as CLAUDE.md's lesson "Say in a spec
  when an acceptance check can only be seen after the merge" asks
  (T115);
- there is no pull request template, so each description's sections are
  written from memory of CLAUDE.md (T69);
- docs/08 §2.4 lists the ruleset's settings without saying why each is
  on, or how a branch that has fallen behind `main` is brought up to
  date (T101). Saying why a setting is on is new guidance, not a
  correction (spec 0001, R4).

## Goals

- **G1.** Each pull request clears as many TODO.md items as share its
  files or rules, so the list shrinks.
- **G2.** No rule asks for one item a pull request where there is no
  reason beyond habit; where a rule keeps work apart for a reason of its
  own, it stays, and says so.
- **G3.** A spec's or ADR's file name says which it is.
- **G4.** Every spec written, and every requirement added or amended,
  from now on says which of its checks can only be seen after the
  merge, and where that evidence goes.
- **G5.** Every pull request description starts from the sections
  CLAUDE.md asks for.
- **G6.** docs/08 §2.4 says why each ruleset setting is on, and how a
  branch is brought up to date.

## Non-goals

- Changing how a pull request is reviewed: its rounds, cap and stop
  rules (CLAUDE.md, "Reviewing a pull request") apply to a pull request
  that clears several items as to one that clears one.
- Changing that a spec merges before its code (spec 0001, R8), or that
  a new reference copy or pin is read in full in a pull request without
  other work (spec 0002, R2 and R6).
- Changing spec 0003: CLAUDE.md's weekly-run rule (T116) is brought
  into line with it as it stands (R9).
- The ADRs for decisions made before spec 0001 (T90).
- Renaming anything but spec and ADR files, or changing how specs and
  ADRs are numbered, titled or referred to in prose ("spec 0001", "ADR
  0004").

## Requirements

- **R1. Clear items together.** CLAUDE.md's "Tracking work" says that a
  pull request takes on as many TODO.md items as share its files or
  rules, and that its spec or scope statement names each one it clears,
  by ID. An item shares them when its change falls within the pull
  request's spec or scope, or touches the same passage or rule (not
  merely the same file). A pull request also takes on each related item it can
  (related as defined above: it shares the pull request's files or
  rules), except a correction, a pull request that changes only TODO.md
  and its changelog entry, and a Dependabot update, which take on none,
  since each has a route CLAUDE.md fixes: a related item one of them
  notices is recorded as any item is, in a TODO.md-only commit. It
  takes one on even
  one that may have to be split back out (ADR 0021): one that needs a
  spec or ADR it doesn't carry, a decision not yet made, or a pull
  request of another kind (a spec's, or a new reference copy or pin of
  third-party text, which stays in a pull request with no other work).
  Its spec or scope
  statement names each such item from the start, and says, before
  approval, whether it was cleared or split back out; a pull request
  that builds an approved spec names the items it takes on beyond the
  spec in its description, since an approved spec isn't edited, and
  their work there lands only as TODO.md-only commits or as drafts in
  the work's local state, so the reviewers' yardstick is the spec as
  before. A pull request of specs and ADRs names the items it takes on
  in its description too, not in a spec's or ADR's own text, which
  would keep a note about one pull request in a lasting record. Since a
  reviewer doesn't read the description, those items also go in each
  review round's brief: `docs/reviewing/code-review.md`,
  `docs/reviewing/spec-review.md` and `docs/reviewing/adr-review.md`
  each gain a placeholder for them beside the follow-up list, CLAUDE.md's
  "Reviewing a pull request", One round, step 1, adds them to what every
  brief is given, and
  `docs/reviewing/fact-check.md` has the check of facts compare each
  one's mark, cleared or split back out, with TODO.md and the
  pull request's CHANGELOG.md entry. `.github/pull_request_template.md`'s section "TODO.md items
  cleared" becomes "TODO.md items taken on": each by ID, marked cleared
  or split back out, with where its findings went; and
  `docs/08-making-changes.md` §2.2 says the same. An item split
  back out stays in TODO.md: its part in the pull request is finding
  out, recording what was found in its row (a TODO.md-only commit),
  drafting in the work's local state the spec, amendment or question it
  needs, or putting a decision to the maintainer; nothing of its own
  change merges without the spec or scope that covers it. Its TODO.md
  row says when such a draft exists, and where, since `.claude/state/`
  isn't in the repository and a session that doesn't know the draft is
  there can't find it. CHANGELOG.md's
  entry names only the items closed. One spec may name several items.
  An item is never folded into a pull request whose spec or scope
  doesn't name it, as the standard already says, since that hides it
  from its review. Its bullet on choosing what to do next says that,
  having chosen the item at the top, the session gathers the items that
  share them, even if some may be split back out. It points to ADR 0008
  and ADR 0021.
  - *Check:* "Tracking work", under "Clear items together", says each
    of these and points to ADR 0021 as well as ADR 0008; "To choose
    what to do next" says to gather related items even if some may be
    split back out, and that a correction, a pull request that changes
    only TODO.md and its changelog entry, and a Dependabot update take
    on none, a related item they notice going in a TODO.md-only commit,
    and that an item split back out with a draft in
    local state says so in its TODO.md row; the pull request template's section is "TODO.md
    items taken on", as above, and §2.2 says the same;
    a pull request of specs and ADRs names the items it takes on in its
    description; `docs/reviewing/code-review.md`,
    `docs/reviewing/spec-review.md` and `docs/reviewing/adr-review.md`
    each have the placeholder for items taken on, CLAUDE.md's One
    round, step 1, names them among what a brief is given, and
    `docs/reviewing/fact-check.md` asks for
    their marks to be compared with TODO.md and the CHANGELOG.md entry.
    Seen in the
    repository as the pull request that builds it leaves it; that it is
    followed, only after it merges, in the next pull request that takes
    on a related item (one that takes on none, such as a correction or
    a Dependabot update, doesn't count), whose description names the
    related items it took on and what became of each; the evidence is
    recorded in that pull request's description.
- **R2. The other rules that ask for a pull request of its own.** Each
  place below is brought into line with R1 by pointing to it, or kept,
  as listed. Kept places keep their own reason; changed places drop "of
  its own" and say a pull request whose scope names the item.
  - *Changed:* CLAUDE.md's standard ("propose a pull request of its own
    for it") and "How the website is run" ("each gap is closed in a pull
    request of its own"); "Nothing waits outside the repository" ("the
    fix … still gets a pull request of its own"); "Reviewing a pull
    request", step 2 ("proposed as pull requests of their own"); the
    lesson "Clear as many TODO.md items in one pull request as it can
    carry", which says the rules are being changed, to say they were;
    TODO.md's T46, T55 and T90, and T111 ("so it needs a spec or a scope
    statement of its own"), to say it needs a spec or scope statement
    that names it; a copy that differs from its record in
    what is committed, restored from its pinned commit
    (`docs/claude-code-setup.md`, and spec 0002's R6 as this pull request
    leaves it), since a restore is neither a new copy nor a pin; the
    comments in `.github/scan/README.md`,
    `.github/scripts/security-scan.sh` and
    `.github/workflows/security-scan.yml` that say a scanner moves to
    gate in a pull request of its own.
  - *Changed to point to spec 0001's R8 as this pull request leaves it,*
    which sets the one rule for what a pull request of specs and ADRs
    may hold: "Specifying a change" ("it always merges in a pull request
    of its own", and an urgent fix's spec "follows in a pull request of
    its own"), "Recording decisions" (an ADR "in a pull request of its
    own", and work stopping "until the ADR merges in a pull request of
    its own"), and README.md's "How a change goes live" ("agreed and
    reviewed in its own pull request before the code is written").
  - *Kept, with the reason they already give:* a new reference copy or
    pin (CLAUDE.md, "Recording decisions"; `docs/claude-code-setup.md`;
    spec 0001, R12; spec 0002, R2 and R6; TODO.md, T88 and T95), since
    its third-party text is
    read in full; a change a correction's check reports as doing more
    than correct (CLAUDE.md, "Specifying a change"), which leaves the
    correction route; docs/08 §1.3 (code in a pull request after its
    spec's); `docs/reviewing/adr-review.md` and its row in
    `docs/reviewing/README.md`, which describe reviewing an ADR that
    comes without a spec, not a rule that it must.
  - *Not changed, as records of an earlier date:* CHANGELOG.md, ADR 0004,
    spec 0001's 2026-12-07 decisions, its 2026-12-08 decision for this
    pull request, its note on the later change to R4 and that change's
    rollback, and "Until …" notes.
  - *Not a rule:* this spec and ADR 0008, which quote the old rule, and
    text that quotes it as history: the lesson "Clear as many TODO.md
    items in one pull request as it can carry" as rewritten, and the
    notes R7 adds.
  - *Not about how work is split into pull requests:* uses such as a
    spec's "own pull request" that sets its status (spec 0001, R2) and
    docs/08's "approve your own pull request".
  Once spec 0012 is built, the CLAUDE.md text this names may be in
  `docs/this-repository.md`, which CLAUDE.md imports; "CLAUDE.md" here
  means either file (spec 0012, R4).
  - *Check:* a search of every tracked Markdown, shell and workflow file
    outside `vendor/`, `.claude/skills/` and CHANGELOG.md, with each
    file's lines joined first, as CLAUDE.md's lesson "A search for a
    phrase in Markdown misses it wherever a line wraps" says, for `pull
    requests? of (its|their) own` and `own pull request`, in any case,
    run and its hits quoted, finds each hit among the kept, unchanged,
    not-a-rule and not-about-splitting places above, and none among the
    changed ones; and TODO.md's T111 row no longer says "of its own", and
    says it needs a spec or scope statement that names it. Seen in the
    repository as the pull request leaves it.
- **R3. Spec and ADR file names.** Every spec is
  `docs/specs/SPEC-NNNN-<slug>.md` and every ADR
  `docs/decisions/ADR-NNNN-<title>.md`, as spec 0001's R1 and R14 now
  say; the existing ones are renamed with `git mv`, and every link to
  them, both indexes, both templates' copy instructions, CLAUDE.md's
  "Where specs live" and "Where ADRs live", and the patterns in
  `docs/reviewing/` follow. A spec's details file is
  `.claude/state/specs/SPEC-NNNN-details.md` (in the state root's
  `specs/` since spec 0013's amendment of 2026-12-11 is built, which
  spec 0013's R4 sets). `README.md` and
  `TEMPLATE.md` in each folder keep their names. The bodies of ADRs
  already accepted (0001 to 0007) are left as they are, since only an
  accepted ADR's status line is ever edited (CLAUDE.md, "Recording
  decisions"): the paths they name are a record of what was true when
  they were accepted, written as code, not links, so none breaks.
  - *Check:* `ls docs/specs docs/decisions` shows only `SPEC-` and
    `ADR-` files besides `README.md` and `TEMPLATE.md`;
    `git grep -n -E '(specs|decisions)/<?([0-9]{4}|NNNN)-|\]\([0-9]{4}-'
    -- ':!CHANGELOG.md' ':!docs/decisions/ADR-000[1-7]-*'` finds
    nothing but R7's notes, which quote the old names as history; every
    relative link in the
    repository's Markdown to a file in either folder resolves (a script
    run and its output quoted, exit 0, with the count of links checked);
    `git log --follow` on a renamed file shows its history before the
    rename. Seen in the repository as the pull request leaves it.
- **R4. When a check can be seen.** `docs/specs/TEMPLATE.md` has each
  acceptance check say whether it can be seen in the repository as the
  pull request leaves it, or only after the merge and where its evidence
  will be recorded, as spec 0001's R3 now says.
  - *Check:* the template asks it, in its Requirements section. Seen in
    the repository as the pull request leaves it.
- **R5. A pull request template.** `.github/pull_request_template.md`
  gives the sections CLAUDE.md asks of a description: the spec it builds,
  its requirement IDs and the evidence each is met; or, for a pull
  request that needs no spec, what it is for, its scope and threat
  model; or, for a correction, the source of each change; the TODO.md
  items it clears, by ID; follow-ups; and the review log; with a
  reminder that CHANGELOG.md and TODO.md are updated in the change
  itself, and that the text is public. It points to CLAUDE.md for each
  rule rather than restating it. Since `gh pr create` reads it only when
  asked (CLAUDE.md's lesson on `gh pr create` and the template), each
  process that opens a pull request names it: CLAUDE.md's "Keeping state
  on local disk" says a session drafts a description's file from the
  template, and docs/08 §2.3 gives `gh pr create --template
  pull_request_template.md` (the bare file name, which gh looks up on
  the default branch) in place of `--fill`, saying it works at a
  terminal once the template is on `main`.
  The template's alternative sections (a spec and its requirements; a
  scope and threat model; a correction's sources) each say that a
  description removes the ones that don't apply. Spec 0008 adds the
  evidence for each failure case a build covers (its R4) and a section
  for a pull request of specs and ADRs, listing its search of the other
  specs and ADRs (its R6).
  - *Check:* the file has each section and pointer, and CLAUDE.md and
    docs/08 §2.3 name it, both seen in the repository as the pull
    request leaves it; §2.3's command agrees with how `gh pr create`
    reads a template, as CLAUDE.md's lessons on it say (the bare file
    name, at a terminal, from the default branch). That it is used is seen only after the merge: the
    next pull request we open (not one Dependabot opens) has, in its
    description and in order, each of the template's headings that
    applies to it, which that pull request records in its description.
- **R6. Why each ruleset setting is on.** docs/08 §2.4 says, for each
  rule and setting it lists, why it is on, with the reasons the
  maintainer gave (Decisions); the ruleset's target (`main`) and its
  enforcement (Active) are stated as facts, with no reason. It also lists the setting the live ruleset has and §2.4
  leaves out, an extra approval required for changes no one is
  attributed with (`require_extra_approval_for_unattributed_changes`),
  with its reason (Decisions). It says how a branch that has
  fallen behind `main` is brought up to date: by merging `main` into it,
  with no force-push, as CLAUDE.md's lesson "A push runs the workflows in
  the pushed commit" says.
  - *Check:* each setting in §2.4, the one added included, has its
    reason, matching Decisions, and §2.4 says how a branch is brought
    up to date. Seen in the repository as the pull request leaves it.
- **R7. What came before.** Each rule R1 to R4 changes says what was done
  before and why it changed, as "Keeping the documents right" asks,
  dated as the pull request that builds this spec (the day the text is
  written). The practices retired are: one TODO.md item a pull request
  (R1, R2); a spec always merging in a pull request of its own, where
  now several specs and ADRs may share one (spec 0001, R8; R2); the
  spec template not asking when a check can be seen (R4); and spec and
  ADR files named `NNNN-<slug>.md`, and the details file
  `NNNN-details.md` (R3).
  - *Check:* each changed rule says what came before and why, with that
    date, for each practice listed. Seen in the repository as the pull
    request leaves it.
- **R8. Records.** TODO.md loses each item the building pull request
  clears (T69, T94, T97, T101, T105, T108, T115, T116, T117 and T118),
  and its CHANGELOG.md entry names them. T55, T100 and T110 stay out,
  though the build touches their files: T55 (commands moved into
  scripts) and T110 (a fix in the exiftool job's code) each need a spec
  that names them, which none here does, and T100 changes a passage of `docs/claude-code-setup.md`
  that none of these requirements change. docs/08 §2.2 and §2.3,
  and `docs/reviewing/README.md`, say nothing out of step with R1 or R2.
  - *Check:* the rows are gone; the entry names them; the two documents
    read in step. Seen in the repository as the pull request leaves it.

- **R9. The weekly run, as spec 0003 sets it.** CLAUDE.md's ground rule
  "No check scans when there is nothing new for it to scan" states the
  weekly full run as spec 0003's R8 has it, since a spec is where the
  rule is set: every check that can skip runs in full once a week on
  `main`, while the secrets checks, which never skip a push with a
  commit (spec 0003, R6), are left as they are, so `gitleaks` (**Check
  for secrets**) has no weekly run. It points to spec 0003. ADR 0006's
  Decision Outcome says "every check that can skip runs in full once a
  week on `main`", summarising the rule without the secrets checks'
  exception; spec 0003's R8 is where the rule is set, and the accepted
  ADR isn't edited.
  Once spec 0012 is built, the CLAUDE.md text this names may be in
  `docs/this-repository.md`, which CLAUDE.md imports; "CLAUDE.md" here
  means either file (spec 0012, R4).
  - *Check:* the ground rule says so and points to spec 0003; it agrees
    with spec 0003's R6 and R8, and with the workflows' schedules
    (`.github/workflows/secrets-scan.yml` has none;
    `.github/workflows/security-scan.yml`'s weekly run includes
    `trufflehog (gate)`). Seen in the repository as the pull request
    leaves it.

## Failure cases

These are for R1 as amended on 2026-12-09 (T155); the cases of the
requirements approved before then were not listed, as the template
didn't yet ask for them.

- **F1.** An item taken on turns out not to be related after all: it
  comes out of the pull request, its TODO.md row unchanged but for what
  was learned, and the spec or scope statement (or, for one beyond an
  approved spec, the description's "TODO.md items taken on") says so.
  Under R1.
  - *Check:* R1's check covers it.
- **F2.** An item's shaping work grows round after round: CLAUDE.md's
  "When to stop" applies to it as to the rest of the pull request, and
  the maintainer may split it out sooner. Under R1.
  - *Check:* R1's check covers it.
- **F3.** An item split back out of an implementation pull request
  leaves a spec draft as what was found: the draft stays in
  `.claude/state/<work>/`, and the item's TODO.md row says that a draft
  exists and where, as R1 asks; no spec text merges outside a pull request of specs and ADRs
  (spec 0001, R8). Under R1.
  - *Check:* R1's check covers it.
- **F4.** Approval is asked for while an item's fate is undecided: the
  description's "TODO.md items taken on" says, for each item taken on,
  whether it was cleared or split back out, and none is left open.
  Under R1.
  - *Check:* R1's check covers it.

## Threat model

None: these are rules for how work is grouped and kept, not a safety
check. They guard against honest mistakes: an item cleared in a pull
request whose scope doesn't name it, and so never reviewed against it;
a link broken by a rename; a description missing a section a reviewer
needs.

## Principles and rules touched

None of the principles' own terms; "How the website is run" changes only
in how a gap is closed (R2). In CLAUDE.md: the standard (R2); "Tracking
work" (R1); the ground rule "No check scans when there is nothing new
for it to scan" (R9); "Nothing waits outside the repository" (R2);
"Specifying a
change" and "Recording decisions" (R2, R3); "Reviewing a pull request",
step 2 (R2); "Keeping state on local disk" (R5); "Keeping the documents
right" (R3, R7); the lessons "Clear
as many TODO.md items in one pull request as it can carry" (R2; and
R1, amended 2026-12-09, with ADR 0021) and "Say
in a spec when an acceptance check can only be seen after the merge"
(R4).

## Design

R1 and R2 are a rule for how we work, chosen from real alternatives: ADR
0008, which this spec creates. R3 and R4 build spec 0001's R1, R3 and
R14 as this pull request changes them. ADR 0009, in the same pull
request, turns down hosted code-quality services (T102); this spec
doesn't rely on it. R1 as amended on 2026-12-09 relies on ADR 0021,
proposed in the same pull request, which adds to ADR 0008 (not edited).

The pull request that builds this spec also builds the requirements this
pull request amends or adds in other specs: spec 0001's R1, R3, R4,
R5, R8, R14, R17, R18 and R19; spec 0002's R5, R6 and R8; and spec
0004's R1, R5 and R7. It also builds against spec 0003's R1 and R8, which
are not changed (R9). Its reviewers get those specs as their yardstick
too.

The renames are one commit that only moves files, so git's rename
detection keeps each file's history; links are updated in the commits
after it.

## What it relies on

None, for R1 as amended on 2026-12-09: it is a rule for how we work,
and relies on no behaviour of anything outside this repository.

## Files and documents affected

- Renamed: every spec and ADR in `docs/specs/` and `docs/decisions/`
  (R3).
- Changed: CLAUDE.md (R1–R3, R5, R7); TODO.md (T46, T55, T90, T111, rows
  cleared);
  `docs/specs/README.md`, `docs/specs/TEMPLATE.md`,
  `docs/decisions/README.md`, `docs/decisions/TEMPLATE.md` (R3, R4);
  `docs/reviewing/spec-review.md`, `adr-review.md`, `code-review.md`,
  `fact-check.md` (R3's patterns, and spec 0001's R4 change);
  `docs/08-making-changes.md` §2.3 (R5), §2.4 (R6) and any part found
  out of step (R8); README.md's "How a change goes live" (R2);
  `.github/scan/README.md`, `.github/scripts/security-scan.sh`,
  `.github/workflows/security-scan.yml` (comments, R2); every Markdown
  file linking a spec or ADR (R3); CHANGELOG.md.
- Changed for spec 0002's R5, R6 and R8: `scripts/check-claude-setup.py`,
  its tests, and `docs/claude-code-setup.md`.
- New: `.github/pull_request_template.md` (R5).
- Changed by the build of R1 as amended on 2026-12-09: CLAUDE.md's
  "Tracking work", under "Clear items together" and "To choose what to
  do next"; `.github/pull_request_template.md` ("TODO.md items
  cleared" becomes "TODO.md items taken on"); CLAUDE.md's "Reviewing a
  pull request", One round, step 1 (every brief is also given the items
  taken on); `docs/reviewing/code-review.md`,
  `docs/reviewing/spec-review.md` and `docs/reviewing/adr-review.md`
  (a placeholder for the items taken on) and
  `docs/reviewing/fact-check.md` (their marks compared with TODO.md and
  the CHANGELOG.md entry); `docs/08-making-changes.md` §2.2, where it says a pull
  request takes on as many items as share its files or rules (lines
  197–201 today); the lesson "Clear as many TODO.md items in one pull
  request as it can carry", to add the 2026-12-09 widening; and, as R7
  asks, what came before: until that build, an item that needed a spec
  waited until a spec named it.
- Later, in the pull request of spec 0008: R5 points to it, with a
  later decision, and this spec's status goes back to *approved* (and
  to *implemented* when the pull request that builds spec 0008 merges).

## Test plan

Each check above is run or read by the reviewer of the building pull
request. R2's and R3's searches are run and quoted; R3's link check is a
script that is first seen to fail on a broken link.

## Rollout and rollback

Changes documents, comments, a template, and a Python script and its
tests (spec 0002's R8): nothing is published, and no AWS access or
setting is needed. A change to `.github/workflows/security-scan.yml` or
`.github/scripts/` makes the building pull request's checks scan in
full, and the Python change gives Bandit and Semgrep something new to
scan (spec 0003). The rules take
effect for work started after the building pull request merges. The
status-only commit of this spec's pull request (spec 0001, R2) sets this
spec to *approved* and ADRs 0008 and 0009 to *accepted*, and specs 0001
and 0004 back to *approved*, as their headers say, each in its file and
its index. To undo
it, revert that pull request (the renames revert with it), and supersede
ADR 0008 with a new ADR. R1's amendment of 2026-12-09 is undone the same
way: revert the pull request that builds it, and supersede ADR 0021.

## Open questions

None. Every question the draft left open was answered by the maintainer
on 2026-12-08, and every question the amendment of 2026-12-09 left open
on 2026-12-09 (Decisions).

## Follow-ups

- T90: the ADRs for decisions made before spec 0001.
