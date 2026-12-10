# Spec 0012: Keep general lessons and rules apart from this repository's, and review them regularly

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-09; TODO.md, T158
- **Decisions** (each with who made it and when):
  - Lessons and rules are of two kinds: general, recorded in CLAUDE.md,
    which should be portable to another project; and particular to this
    repository, recorded elsewhere. Each new one is placed when it is
    recorded, and can be moved later. All of them are reviewed
    regularly for conflicts, obsolete items and items in the wrong
    place (the maintainer, 2026-12-09).
  - The second kind goes in a file of the repository's that CLAUDE.md
    imports, not in a standing spec, since every lesson added to a spec
    would need a pull request of specs and ADRs with its own review (the
    maintainer, 2026-12-09, choosing between the two).

## Problem

The maintainer, on 2026-12-09:

> So, as I think more about this, it seems to me like we have two
> different types of lessons that we learn or procedures that we want
> to follow. The first type is general, like weirdnesses with how
> different versions of bash do things differently, or personal
> preferences that I want to have applied. The second type is things
> that are unique to this repo and probably wouldn't happen anywhere
> else.
>
> I'm thinking that the first type should be recorded primarily in
> CLAUDE.md, although they can be referred to elsewhere, such as in
> specs, etc....
>
> […] Any time we learn a new lesson or record a new preference type, I
> think we should decide where it would make the most sense to record
> that information. And if we change our mind at a later time, we can
> move that item from one place to the other.
>
> And we should review all of these things periodically, so that we
> make sure that we don't carry forward any conflicting lessons or
> preferences, we don't carry forward any obsolete lessons or
> preferences, and that we are accurately keeping them in the correct
> place, depending on what type they are.
>
> […] The reason behind this is that I'm thinking that the CLAUDE.md
> file is something that should be portable from one project to
> another, and therefore it shouldn't be particularly tightly tied down
> to a particular repo.

Today every rule and lesson goes in CLAUDE.md: its ground rule "Record
every lesson learned" says so, and the introduction to "Lessons
learned" repeats it. A read-only inventory of CLAUDE.md, taken on
2026-12-09 at 5c6ee95, counted 213 items: 166 general, 26 particular to
this repository, and 21 mixed, most of those a general rule told
through this repository's story. It also found:

- **Conflicts.** The rule that every lesson goes in CLAUDE.md, against
  the maintainer's new direction; the merging rule's "Claude does the
  check by hand" until T14, while merges run a local script
  (`.claude/tools/merge-check.sh`, which git ignores); the maintainer's
  request of 2026-12-09 for a progress row at least once a minute, held
  only in local memory and in spec 0011's draft; and the Lessons
  introduction's own trigger for splitting the file ("when this file
  gets too long to read in one go"), reached (1887 lines at 5c6ee95)
  and not acted on.
- **Obsolete items.** The Semgrep lesson about what 1.182.1 and earlier
  couldn't parse, while the pin is 1.188.0, which parses all three
  cases (the lesson after it already says so); and a lesson whose
  example names T103, which is closed.
- **Restatements.** About 44 places where CLAUDE.md restates, in full, a
  rule a spec or ADR sets, or a lesson repeats the rule of its own
  section, against CLAUDE.md's own lesson "Point to a rule where it is
  set; don't restate it". The largest are spec 0001's R4 (corrections,
  about 45 lines), spec 0003 (scanning only what is new), spec 0004 and
  ADR 0007 (dividing the work), spec 0005 and ADR 0008 (clearing items
  together) and spec 0008 (writing a spec).
- **Lessons under the wrong heading.** "`gitleaks dir` scans only one
  path" under Shell; six lessons about grep and Python under Other
  scanners; "On macOS, a temporary folder has two names" under Writing
  and reviewing.
- **Lasting rules kept only in local memory**, which CLAUDE.md calls "a
  working aid, not a record": the maintainer runs the deploys;
  housekeeping that publishes nothing comes before changes to the site;
  new linters and scanners are configured broadly; the local backup
  runs after each clean state; records go in tables (spec 0011); and a
  pull request takes on related items (now ADR 0021).

Nothing says when lessons are reviewed, so the conflicts and obsolete
items above were found only because the maintainer asked.

## Goals

- **G1.** CLAUDE.md holds what would hold in another of the
  maintainer's projects, so it can be carried there.
- **G2.** What is true only of this repository is still recorded, in
  one place every session loads.
- **G3.** Each lesson's place is decided when it is recorded, and can
  be changed.
- **G4.** Lessons and rules are reviewed on a schedule, and what the
  review finds is fixed or tracked.
- **G5.** The conflicts, obsolete items, restatements and misplaced
  lessons found on 2026-12-09 are cleared.

## Non-goals

- Carrying CLAUDE.md to another project, or making it a shared file
  across repositories. G1 makes that possible; doing it is the
  maintainer's later choice.
- Changing any rule's substance. The build moves, shortens and corrects
  text; where it shortens a restated rule, the rule stays as the spec or
  ADR sets it.
- The merge-check script and its tests (T14), the scripts' Python tests
  (T157) and records in tables (T147, spec 0011). The build only says
  truly what is done today, and points to them.
- Scripts that check where a lesson belongs: the review is done by a
  fresh reader from a brief (R6), as review rounds are.
- The third-party text in `.claude/skills/` and `vendor/claude/`, kept
  exactly as published.
- Local memory itself: the maintainer's local notes are tidied outside
  the repository (2026-12-09); R5 takes only the lasting rules found
  there into the repository.

## Requirements

- **R1. Two kinds, by one test.** A rule or lesson is *general* when it
  would hold, as written without this repository's names, in another
  project the maintainer works on: how a tool, a shell, git, GitHub or
  Claude Code behaves; how a check is written; how work is specified,
  reviewed, tracked and recorded; how documents are kept; and the
  maintainer's own ways of working (how progress is reported, warnings
  before a prompt from the operating system, long commands run where
  they can be watched). It is *particular to this repository* when it
  names or depends on this repository's own things: the website and
  its principles, the status table, the maintainers, its branch and
  merge settings, its pinned tool versions, its file paths and scripts,
  and spec, ADR and TODO.md numbers. A *mixed* item is split: its
  general rule stays in CLAUDE.md, written without this repository's
  names, and the example or story that ties it here moves to the
  repository's file, or is dropped where it adds nothing to the rule. Where
  a general rule is set by one of this repository's specs or ADRs, the
  rule stays in CLAUDE.md without naming it, and the pointer to the spec
  or ADR goes in the repository's file.
  - *Check:* CLAUDE.md, as the build leaves it, says this test where it
    says where lessons go (R3); a reader taking ten items at random
    from each file finds none in CLAUDE.md that names this repository's
    own things, apart from the import line (R2) and the sentence saying
    what the imported file is, and none in the repository's file that
    is general. Seen in the repository as the pull request that builds
    it leaves it.

- **R2. The repository's file.** What is particular to this repository
  goes in one tracked file, `docs/this-repository.md`, which CLAUDE.md
  imports with a line of its own, `@docs/this-repository.md`, near its
  top and outside any code span or code block, so that Claude Code
  loads it in every session here. The file opens by saying what it is,
  that CLAUDE.md imports it, and when it was last reviewed (R6). Its
  sections follow CLAUDE.md's: this repository's rules under the
  section of CLAUDE.md they belong to, and its lessons by topic. It
  imports nothing itself. The file is a document under "Keeping the
  documents right", and its lessons follow the same rules as
  CLAUDE.md's (R3).
  - *Check:* the import line is in CLAUDE.md, outside code, and names
    a file git tracks; a session started in the checkout after the
    merge lists `docs/this-repository.md` among the files it loaded
    (Claude Code's `/memory` command, or the context it shows), which
    the build's pull request records in its description from a session
    on the branch. Seen in the repository, and in a session on the
    branch.

- **R3. Placing a lesson when it is recorded, and moving it.** The
  ground rule "Record every lesson learned" and the introduction to
  "Lessons learned" say: each lesson or rule is placed, when it is
  recorded, in CLAUDE.md or `docs/this-repository.md` by R1's test,
  split if it is mixed; the commit that records it says which file and
  why, in a line; and one can later be moved from one file to the
  other, in a commit that touches only those two files and says why.
  Everything CLAUDE.md now says of a lesson commit applies to a commit
  touching either file or both: it changes nothing else, it is outside
  a review's scope but its claims are checked in the next round or the
  check of facts, and it waits while a fork holds the file or a fresh
  reviewer reads the checkout. The rules that name "this file" or
  "CLAUDE.md" as where lessons go say both files.
  - *Check:* CLAUDE.md's ground rule and Lessons introduction say each
    of these; `git grep` for "lesson" across CLAUDE.md and
    `docs/this-repository.md`, read line by line, finds no rule that
    still sends every lesson to CLAUDE.md alone. Seen in the repository
    as the pull request leaves it.

- **R4. The first sort.** The build applies R1 to everything in
  CLAUDE.md, and clears what the 2026-12-09 inventory found:
  1. *Moves:* each item particular to this repository moves to
     `docs/this-repository.md` under the matching heading, among them
     "How the website is run" with its principles and status table, the
     maintainers, the branch-name and merge settings, the scanning rule
     of spec 0003, the SeniorGate and reference-copy rules, and the
     lessons whose subject is this repository's own pins, settings or
     files. Mixed items are split as R1 says.
  2. *Restatements:* where CLAUDE.md restates a spec or ADR in full,
     what stays is the rule as a session applies it, in a sentence or a
     short list, and the detail, history and edge cases are left to the
     spec or ADR, named in the repository's file. A lesson that only
     repeats the rule its section sets is removed, or merged into that
     rule where it adds a case. Lessons that overlap (the four about
     `uv pip compile`, the two about Semgrep's parser, the two about
     `git grep -E`, the two about grep and `-Z`, the two about minified
     code, the three about squash merges) are merged, each keeping
     every fact and its evidence.
  3. *Headings:* "`gitleaks dir` scans only one path" goes under
     gitleaks; the grep, Python and `pathlib` lessons get a heading of
     their own ("Shell tools and Python"), out of Other scanners; "On
     macOS, a temporary folder has two names" goes there too.
  4. *Conflicts:* the lesson rule is replaced as R3 says; the merging
     rule says that, until T14, the check is done with the maintainer's
     local script or by hand to the same standard, whichever is true
     when the build is written; the once-a-minute progress rule is left
     to spec 0011 if it merges first, and otherwise stated where
     "Dividing the work" sets how work is watched; and the Lessons
     introduction's split trigger is replaced by R2's file and R6's
     review.
  5. *Obsolete:* the Semgrep lesson about 1.182.1 is removed, its facts
     kept in the lesson after it, which records that 1.188.0 reads all
     three cases; the lesson naming T103 keeps its rule with an example
     that is still true, or none.

  A practice the move retires is noted as "Keeping the documents right"
  asks ("Until <date> …, because …"), once, in the file where the rule
  now lives.
  - *Check:* each numbered point above is done, item by item, in a table
    in the build's description (item, from, to or what was done); the
    combined text of CLAUDE.md and `docs/this-repository.md` holds every
    fact and evidence the old CLAUDE.md held, apart from the obsolete
    facts named in point 5 (a reviewer compares the old file with the
    two new ones, section by section); and CLAUDE.md is shorter than it was
    before the build. Seen in the repository as the pull request leaves it.

- **R5. Lasting rules held only in memory.** The build records in the
  repository each lasting rule the inventory found only in the
  maintainer's local memory, by R1's test: in
  `docs/this-repository.md`, that the maintainer runs the **Deploy to
  Amplify** workflow for now, not Claude, and that work which publishes
  nothing (checks, scripts, documents, settings) comes before changes
  under `src/`; in CLAUDE.md, that a new linter or scanner is set up
  broadly, with its stricter rule sets switched on, and narrowed only
  for a stated reason; and in `docs/this-repository.md`, that the local
  backup is run after each clean state, naming the script only as the
  maintainer's local tool, since it isn't tracked. Records in tables
  are left to spec 0011, and taking on related items is already set by
  ADR 0021 and spec 0005. Each such rule is worded as the maintainer
  set it, with its date.
  - *Check:* each of the four rules is in the file R1 places it in, with
    its date; neither file names a person's private details or the
    backup's folder. Seen in the repository as the pull request leaves
    it.

- **R6. A regular review.** A fresh subagent, from a new brief
  `docs/reviewing/lessons-review.md`, reads CLAUDE.md,
  `docs/this-repository.md`, the accepted ADRs and approved or
  implemented specs that set process rules, `docs/reviewing/`, and the
  maintainer's local memory folder (`.claude/state/memory/`, read only,
  its findings about it kept out of anything pushed), and reports, each
  with file, line and evidence: items that conflict with each other or
  with the code; items no longer true (a version or file that has moved
  on, a closed TODO.md ID used as current, a dated "until" that has
  passed); items in the wrong file by R1's test, or under the wrong
  heading; items said twice; and lasting rules held only in memory. It
  runs once a month, in the first pull request opened that month, and
  also in any pull request that moves a tool's pin, for the lessons
  about that tool (as CLAUDE.md's Semgrep lesson already asks). It is
  not a review round: it has no cap, and its findings don't hold the
  pull request it runs in. Each finding becomes a TODO.md item, or, when
  it is a correction (CLAUDE.md, "A correction") or a move between the
  two files (R3), is fixed in a commit of that kind in the next pull
  request. The run's date and counts go in `docs/this-repository.md`'s
  "last reviewed" line, in that pull request.
  - *Check:* the brief exists with every point above; CLAUDE.md's
    ground rules say when the review runs and point to the brief; and
    the first review is run in the pull request that builds this spec,
    after the first sort, its counts recorded in the "last reviewed"
    line. Seen in the repository as the pull request leaves it; each
    later review is seen in its own pull request.

- **R7. The briefs and the setup record.** Every brief in
  `docs/reviewing/` that tells its reader to read CLAUDE.md's rules or
  lessons names `docs/this-repository.md` beside it. The briefs keep
  restating the review rules they need, since a fresh reviewer reads
  only its brief; the rule "Change one, check them all" already makes a
  change to those rules a change to the briefs, and R6's review checks
  that they agree. `docs/claude-code-setup.md` records what Claude Code
  loads from outside the repository, so the imported file, being in
  the repository, needs no row there; if that document says only
  CLAUDE.md is loaded from the repository, it says both.
  - *Check:* `git grep -n "CLAUDE.md" docs/reviewing/` read line by line:
    each place that sends the reader to CLAUDE.md's rules or lessons
    also names `docs/this-repository.md`; `docs/claude-code-setup.md`
    read for what it says the repository provides. Seen in the
    repository as the pull request leaves it.

## Failure cases

- **F1.** The imported file is renamed, moved or deleted, and CLAUDE.md's
  import line isn't updated: Claude Code loads CLAUDE.md alone and says
  nothing, so a session works without this repository's rules. R6's
  review checks that the import line names a tracked file, and "Change
  one, check them all" applies to a rename. Under R2 and R6.
  - *Check:* the brief asks for the import line to be checked against
    `git ls-files`, and a review run against a copy of the checkout
    with the file renamed reports it.

- **F2.** A word starting `@` in CLAUDE.md's prose, outside a code span,
  that names a file (`@docs/…`, say) is read by Claude Code as a second
  import. Paths written as text in either file go in backticks, as they
  already do, and the import line is the only bare `@` path. Under R2.
  - *Check:* a search of CLAUDE.md, outside code spans and blocks, for
    `@` followed by a path finds only the import line.

- **F3.** An item fits both kinds, or neither, or two careful readers
  would place it differently. It is split as R1 says; where it can't be
  split, it goes in CLAUDE.md, the file every project would have, and
  the commit says why. Under R1 and R3.
  - *Check:* R1's text says so.

- **F4.** A move breaks a link: a document that links to a section of
  CLAUDE.md by its anchor (`CLAUDE.md#…`) now points at a section that
  moved or was renamed. Each such link outside dated records is updated
  to the new place; CHANGELOG.md's entries, which record what was true
  when written, are left as they are. Under R4.
  - *Check:* `git grep -n "CLAUDE.md#"` across the repository, outside
    CHANGELOG.md: each anchor resolves to a heading in the file it
    names.

- **F5.** Shortening a restated rule (R4, point 2) drops a case a
  session needs and the spec doesn't make plain, or the spec states it
  differently from CLAUDE.md. The shortened rule keeps every condition
  a session acts on; where the two disagree, the build stops and the
  maintainer decides which is right, as for a finding that may show a
  spec wrong. Under R4.
  - *Check:* R4's comparison of the old and new text covers it.

- **F6.** The review (R6) finds something it can't settle: a fact it
  can't check, or a conflict whose right answer is a choice. It
  reports it as unsettled, and the item becomes a TODO.md item for the
  maintainer; nothing is removed on a suspicion. Under R6.
  - *Check:* the brief says so.

- **F7.** A lesson describes a weakness that isn't fixed. It waits, as
  it does today, whichever file it would go in, and R6's review reads
  local memory without putting what it finds there into anything
  pushed. Under R3 and R6.
  - *Check:* R3's text and the brief say so.

- **F8.** The review's month passes with no pull request opened. It runs
  in the first pull request opened after that; a month without one
  isn't made up twice. Under R6.
  - *Check:* R6's text in CLAUDE.md says so.

- **F9.** A lesson commit is due while a fork holds one of the two
  files, or a fresh reviewer reads the checkout. It waits, noted in
  `.claude/state/session.md`, as a lesson for CLAUDE.md does today.
  Under R3.
  - *Check:* R3's check covers it.

## Threat model

Honest mistakes by the maintainer or by Claude Code sessions: a lesson
recorded in the wrong place, a rule restated until two copies disagree,
a fact left standing after the version it described has moved on, a
file renamed without its import. Not a deliberate attempt to hide a
rule. The change guards nothing security-related; it keeps the rules
sessions follow true and findable.

## Principles and rules touched

- CLAUDE.md's ground rule "Record every lesson learned" and the
  introduction to "Lessons learned" (R3, R4).
- "Keeping state on local disk", for what memory may hold (R5).
- "Keeping the documents right": the imported file is one of the
  documents, and a move is checked like any change (R2, F4).
- "Claude Code sessions" and "Dividing the work", for the hold on files
  during forks and review rounds (R3, F9).
- "Reviewing a pull request", for what each brief tells its reader to
  read (R7).
- "Tracking work", for where the review's findings go (R6).
- No principle of "How the website is run": the site isn't changed.

## Design

`docs/this-repository.md` is chosen over a file under `.claude/`
because git ignores everything there except `.claude/skills/`, which
holds third-party text kept as published; a file under `docs/` is
tracked and public, and readers find it beside the other documents.
CLAUDE.md's Lessons introduction already names an import with
`@path/to/file.md` as the way to split it.

Claude Code reads an import from CLAUDE.md's text and loads the named
file as its own entry ("What it relies on"), so a session sees both
files. One import line, near the top, keeps the order plain: CLAUDE.md's
general rules first, then this repository's.

The rule about where lessons go is a choice of how we work, made from
real alternatives (one file; a standing spec; an imported file), so it
gets an ADR in the same pull request of specs and ADRs, ADR 0022,
recording those options and the maintainer's choice. It adds to no accepted ADR's
decision; spec 0004 set that every lesson is recorded, and this spec
changes where.

The review is a brief, not a script: deciding whether a lesson is
general is a judgement, and a conflict between two rules is found by
reading them. A fresh reader is used for the same reason review rounds
use one.

## What it relies on

- **Claude Code's imports from CLAUDE.md, version 2.1.337.** It reads
  each `@<path>` in CLAUDE.md's Markdown text, skipping code blocks and
  code spans, and also inside HTML comments; it drops anything from
  `#` on; it accepts a path beginning `./`, `~/`, `/` or a letter, digit,
  `.`, `_` or `-`, resolved against the importing file's folder; it
  loads each imported file once, follows imports at most five levels
  deep, and skips a file over 4 MiB or one behind a link it can't check.
  R2 and F2 rely on this. Evidence, 2026-12-09: Claude Code 2.1.337's
  binary read as text, not run (`strings -a` on
  `claude-code/2.1.337/…/claude.app/Contents/MacOS/claude`, then Python
  over the strings): the import parser (the pattern
  `(?:^|\s)@((?:[^\s\\]|\\ )+)` and the walk that skips `code` and
  `codespan` tokens), the path filter that follows it, the depth limit
  (`AJs=5`) and the size limit (`4194304` bytes) in the loader. Claude
  Code's own guidance text in the same binary tells users to "use
  `@path/to/import` syntax" to inline a file into CLAUDE.md. That a
  session lists the imported file among those it loaded is seen only in
  a session after the build (R2's check).
- **Claude Code's notice of an import that names no file.** Not relied
  on: F1 is caught by R6's review, not by Claude Code.

## Files and documents affected

- `CLAUDE.md`: the import line; the ground rule and Lessons introduction
  (R3); everything the first sort moves, shortens, merges or corrects
  (R4); the general rule from memory (R5); when the review runs (R6).
- `docs/this-repository.md`, new (R2, R4, R5, R6).
- `docs/reviewing/lessons-review.md`, new (R6), and
  `docs/reviewing/README.md`, which lists the briefs.
- `docs/reviewing/code-review.md`, `spec-review.md`, `adr-review.md`,
  `fact-check.md`, `builder-check.md`, wherever they send the reader to
  CLAUDE.md's rules or lessons (R7).
- `docs/claude-code-setup.md`, if it says what the repository provides
  (R7).
- Any document linking to a moved section of CLAUDE.md (F4).
- `docs/08-making-changes.md`, where it says lessons go in CLAUDE.md.
- ADR 0022, with this spec, for where lessons are kept (Design).
- Other specs that name CLAUDE.md as where lessons, or a note the first
  sort may move, are kept: spec 0001's R13, spec 0002's R3 and spec
  0004's R1 (for R1 to R3) each got a pointer to this spec in its pull
  request, found by the search of other specs and ADRs.
- TODO.md (T158 closed by the build) and CHANGELOG.md, as every build
  does.

## Test plan

- R1, R3, R5, R7: read the named passages against their checks; for R1,
  the random sample of ten items from each file.
- R2: the import line checked with `git ls-files`; a session on the
  build's branch shows the file loaded (recorded in the description).
  F2's search: a pattern for a bare `@` path outside code spans and
  blocks, tried first on a copy of CLAUDE.md with a planted `@docs/x.md`
  in prose, which it must find, then on the real file, where it must
  find only the import line.
- R4: the table of moves; the section-by-section comparison of the old
  CLAUDE.md with the two new files, so that no fact or evidence is
  lost; `wc -l CLAUDE.md` below its count before
  the build.
- R6: the brief read against R6's points; the first review run in the
  build's pull request, its counts in the "last reviewed" line; F1's
  case, a copy of the checkout with the file renamed, reported by it.
- F4: the anchor search.

## Rollout and rollback

Documents only: nothing publishes the site, and nothing needs AWS or a
setting. The build is one pull request, since moving text in several
would leave the rules split between an old and a new layout in
between. To undo it, revert the build's pull request: CLAUDE.md returns
whole, and the import line goes with it. The ADR, once accepted, is
superseded rather than edited if the choice changes.

## Open questions

None.

## Follow-ups

- T14: the merge-check script, which the merging rule will then name.
- T147: records in tables (spec 0011), which holds the once-a-minute
  progress rule.
- T157: running the scripts' Python tests.
