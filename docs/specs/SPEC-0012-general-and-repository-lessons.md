# Spec 0012: Keep general lessons and rules apart from this repository's, and review them regularly

- **Status:** implemented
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
  - The repository's file is `docs/this-repository.md`, one file (the
    maintainer, 2026-12-09, answering the builder check).
  - The regular review runs monthly, and in any pull request that moves
    a tool's pin (the maintainer, 2026-12-09, answering the builder
    check).
  - The build updates every Markdown document and brief that refers to a
    section it moves; references under `.github/` are left to a
    follow-up pull request (the maintainer, 2026-12-09, answering the
    builder check). That the pull request template, being under
    `.github/`, waits with them is Claude's reading of that answer
    (2026-12-09; open to review).
  - A general lesson keeps its rule in CLAUDE.md with the tool version
    and date that show it; its evidence that names this repository moves
    to a table in `docs/this-repository.md`, keyed by the lesson's title
    (the maintainer, 2026-12-09, answering the builder check). Where the
    table lives was changed by the amendment below; the rest stands.
  - **Amendment, 2026-12-09:** the table "Where each lesson was found"
    goes in a separate file that CLAUDE.md doesn't import, so that it
    isn't loaded automatically with CLAUDE.md, and it is kept up to date
    as appropriate (the maintainer, 2026-12-09, after the session that
    checked R2 warned that CLAUDE.md and `docs/this-repository.md`
    together are over Claude Code's recommended total for instruction
    files; TODO.md, T162). Wherever this spec names that table, it means
    the table in that file (R8). From the same amendment (Claude,
    2026-12-09; open to review): the evidence file counts with the
    conventional files a general rule may name (R1); a lesson commit
    keeps its rows in step in the same commit (R3, R8); and R6's review
    also compares the rows with the lessons, both ways (R6, F12).
  - **Amendment, answering its builder check (the maintainer,
    2026-12-09):** the evidence file is `docs/lessons-evidence.md`
    (R8); and R6's review reports the two loaded files' combined size,
    counted in characters (Python's `len`, not bytes), against 150,000,
    the total Claude Code recommends for the model our work uses, over
    which is a finding; the brief states the figure, and it is updated
    if the model we work with changes (R6, F15). The size part was
    withdrawn on 2026-12-10 by the decision after round 8.
  - **Amendment, from its builder check (Claude, 2026-12-09; open to
    review):** a row's key matches when it is a lesson's bold title or
    the start of one, the first words of a lesson without one, or a
    rule's section and the rule's title or first words; the build may
    rewrite a key that matches nothing, and text that calls the
    repository's file "this file", keeping each row's evidence (R8). A
    row the review finds out of step is fixed by a lesson-kind commit
    touching only the evidence file, in the pull request the review runs
    in, except a row whose lesson has moved into
    `docs/this-repository.md`, which is fixed as R3 sets a move (R6).
    (Amended 2026-12-10, after round 5.) The amendment's build runs only the review's new checks, the
    rows both ways and the rules specs and ADRs set with no row, from
    the amended brief, by a fresh
    subagent, and the "last reviewed" line gains their counts (R6). A
    commit that isn't a lesson commit but renames, rewrites the title of
    or removes a rule or lesson with a row changes the row in the same
    pull request (R8). The build rewords T162 to what is left of it,
    shortening lessons, rather than closing it.
  - **Amendment, from its review round 1 (Claude, 2026-12-09):** the
    size R6's review reports was to be that of every instruction file
    Claude Code counts on the maintainer's computer, the user's, managed
    and local ones included. Withdrawn on 2026-12-10 by the next
    decision.
  - **Amendment, after its review round 3 (the maintainer,
    2026-12-10):** the size R6's review reports is that of the two
    files the repository holds, CLAUDE.md and `docs/this-repository.md`,
    against 150,000 (R6, F15). Instruction files outside the repository
    also count toward Claude Code's limit, but aren't the repository's
    to review, and Claude Code's own start-up warning covers them. Why:
    counting every instruction file drew findings in review rounds 2 and
    3 (where to look, a file that can't be read, a path that names the
    user, a file Claude Code itself can't read), each fix adding more to
    review, for files the repository can't change. With it, as Claude
    recommended after round 3: a commit touching only the evidence file
    is a lesson commit (R3). Its size part was withdrawn on 2026-12-10
    by the decision after round 8; the evidence-only commit stands.
  - **Amendment, after its review round 6 (the maintainer,
    2026-12-10):** R8's session check confirms only that the evidence
    file isn't loaded, recording the session's Claude Code version; it
    no longer judges the size by Claude Code's start-up warnings, and
    the size's evidence is R6's own count of the two files in Python
    (R8). Why: what those warnings count depends on the version and on
    a server-side flag neither the maintainer nor Claude can see ("What
    it relies on"), and judging by them drew findings in review rounds
    2, 3 and 6. The context-window case (F16) went with it. Its size
    part was withdrawn on 2026-12-10 by the decision after round 8,
    which also has the check show the two files loaded.
  - **Amendment, from its review round 2 (Claude, 2026-12-10; open to
    review):** a
    pull request that adds a rule a spec or ADR sets adds its row, and
    R6's review compares those rules with the rows (R6, R8); and R8's
    check covers every place in the two loaded files that says where
    lesson evidence is (R8).
  - **Amendment, after its review round 7 (the maintainer, 2026-12-10):**
    the brief's figure no longer follows the context window a session
    runs with, as round 2's decision had it: it is 150,000, the total
    Claude Code recommends for the model our work uses at its default
    window of 1,000,000 tokens, and a session found running at another
    window becomes a TODO.md item (R6, F15). Why: at a smaller window the
    limit the files break is the per-file one, which a total doesn't
    follow (round 7), and following each window would bring back the
    detail rounds 2, 3 and 6 found gaps in. Withdrawn on 2026-12-10 by
    the next decision.
  - **Amendment, after its review round 8 (the maintainer,
    2026-12-10):** the size check is taken out of this amendment, into
    a spec of its own (TODO.md, T164): R6's review no longer reports a
    size, F15 is withdrawn, and R8's check no longer counts one. The
    evidence still moves to a file nothing imports (G6, R8). R8's
    session check confirms, in one `/memory` listing, that CLAUDE.md and
    `docs/this-repository.md` loaded and the evidence file didn't. Why:
    review rounds 2, 3, 6, 7 and 8 each found gaps in measuring the
    files against limits that depend on Claude Code's version, the
    session's context window, its settings and a flag its server sets,
    and each narrowing showed a new one.
  - **Amendment, after its review round 10 (the maintainer,
    2026-12-10):** the precondition added after round 9, that R8's
    session check runs with no setting that changes which instruction
    files load, is dropped: the `/memory` listing is the evidence that
    CLAUDE.md and its import loaded. Why: round 10 found more such
    settings, some from policy settings no file shows, so the list
    could never be shown complete.
  - **Amendment, after #44's review round 3 (the maintainer,
    2026-12-10):** three decisions. First, R4's "CLAUDE.md is shorter"
    is counted in characters, the text's length, not in lines (R4, Test
    plan). Why: the build's lines grew, with rewrapping and with the
    lessons merged in from `main` during the build, while its text
    shrank (1,922 lines and 124,959 characters before the build; 1,984
    and 124,810 at round 3), and characters are what Claude Code's
    limits on instruction files count (What it relies on). Second, a
    row keyed to the section or bold title a rule sits under covers
    each rule a spec or ADR sets there, whichever spec or ADR that row
    names (R1, R6, R8). Why: the second lessons review counted eleven
    rules with no row naming the spec or ADR that set them, most of
    them under a section whose row points to where its rules were set;
    a row for each would repeat what that row already points to. Third, a lesson whose
    evidence is a story from our work here (something a fork, a review,
    the maintainer or this checkout did or met, dated or not) owes a
    row though it names no pull request, round, path or number (R1, R6,
    R8). Why: round 3 found lessons of that kind with no row, which
    neither the review nor a lesson commit would have added, since
    nothing in them marked their evidence as this repository's. The
    third decision, and the second's reach of a section's row, were
    superseded on 2026-12-10 by the decision after review round 2.
  - **Amendment, from its builder check (the maintainer,
    2026-12-10):** the section-row decision needs no ADR (Design).
    R4 compares CLAUDE.md's length with `main`'s CLAUDE.md at the
    build's last merge of `main` (their merge base), not with the
    file before the build began (R4, F19, Test plan). Why: lessons
    recorded on `main` while the build is open come in with each
    merge of `main`, and aren't the build's to shorten. A story from
    our work here stays in CLAUDE.md beside its row, which names its
    source; "the maintainer", "a fork" and "a review" are roles, not
    this repository's own things (R1). A dated tool trial (a version
    and date that show how a tool behaves) and a rule's "(the
    maintainer, <date>)" are not stories, and owe no row (R1). Why:
    the story is what makes the lesson's rule clear, and the row says
    where to check it; a trial's version and date already stay with
    the lesson, as R1 asks. What a story is, and that a trial or an
    attribution owes no row, were superseded on 2026-12-10 by the
    decision after review round 2; the rest stands.
  - **Amendment, from its builder check (Claude, 2026-12-10; open to
    review):** a row keyed to a section, its first paragraph
    included, covers the rules in that section's own text, not those
    under its `###` subsections, which have their own headings; a row
    keyed to a numbered step covers that step only (R1, R6, R8). The
    build runs R6's changed checks again (lessons owing a row, story
    lessons among them, and the rules specs and ADRs set with no row)
    from the amended brief, by a fresh subagent, and replaces those
    counts in the "last reviewed" line (R6). Story lessons are counted
    within "lessons with no row", with no field of their own (R6).
    R8's verdict list covers the bullets under CLAUDE.md's "Lessons
    learned", one verdict a bullet, its sub-bullets with it, and each
    rule elsewhere whose "Until <date>" note tells a story from our
    work here (R8; the rules' part from review round 1). The reach of
    a section's row, story lessons as a kind, and the rules' stories
    were superseded on 2026-12-10 by the decision after review round
    2; that the build runs R6's changed checks again stands.
  - **Amendment, from its review round 1 (Claude, 2026-12-10; open to
    review):** R1 gives a test for a story (an event in our work beyond
    running a tool to see what it does) with an example of each kind;
    a section's row is keyed by its heading alone or with "(its first
    paragraph)" or "(its introduction)", and R8 lists that form and a
    numbered step's among the keys that match (R1, R8); R6 and R8 read
    a rule's "Until <date>" note that tells a story like a lesson's
    (R6, R8). Why: round 1 found two readers would count stories,
    section rows and rules' stories differently. Superseded on
    2026-12-10 by the decision after review round 2.
  - **Amendment, after its review round 2 (the maintainer,
    2026-12-10):** every bullet under CLAUDE.md's "Lessons learned"
    owes a row (its sub-bullets with it), whose evidence names at least
    the pull request that added the lesson, found with `git log -S` on
    CLAUDE.md, and what that pull request's records add; there is no
    test of whether a lesson's evidence is a story, and none is needed.
    A story in a lesson stays in CLAUDE.md beside its row. Rules
    outside "Lessons learned" owe rows as before (R1). A row keyed to a
    heading, `##` or `###`, alone or with "(its first paragraph)" or
    "(its introduction)", covers every rule under that heading, its
    subsections included; a key of several titles joined by ";" covers
    each title it names; and a key "<section>, <subsection>, <title or
    first words>" or "<section>, <subsection>, step N" covers that one
    (R1, R8). Why: review rounds 1 and 2 each found a new edge in where
    a story ends and in what a section's row reaches, and a rule that
    asks no judgment has no edge to find; CLAUDE.md's lesson "Point to
    a rule where it is set; don't restate it" prefers the simpler rule,
    even at the cost of detail. Which bullets owe a row, that a row's
    evidence names the pull request found with `git log -S`, and a
    heading's row covering a lesson were superseded on 2026-12-10 by
    the decision after #46's review round 3; the rest stands.
  - **Amendment, after #46's review round 3 (the maintainer,
    2026-12-10):** the lessons that owe a row are the bullets under the
    `###` subsections of CLAUDE.md's "Lessons learned", each with a row
    of its own (its sub-bullets with it); the bullets of its
    introduction are rules. A row's evidence says where the lesson came
    from as far as the records show (a pull request, a commit, a review
    or a date), none of them required; `git log -S` is one way to look,
    not a required one. A row keyed to a heading, alone or with "(its
    first paragraph)" or "(its introduction)", covers rules, and never
    stands in for a lesson's own row (R1, R6, R8, F17). Why: that
    round found the `git log -S` method unreliable, since it finds nothing for
    a phrase a line break splits, and requiring a pull request left a
    row written before its pull request exists with nothing to name.
  - From review round 5 (Claude, 2026-12-10; open to review): a
    lesson's row has a key naming that lesson alone; keys of titles
    joined by ";" and keys of a heading are for rules only, and a
    lesson's first-words key matches the start of one lesson only (R1,
    R8). Why: "a row of its own" and a ";" key covering each title it
    names could otherwise be read as both counting and not counting
    for two lessons.
  - From the builder check (Claude, 2026-12-09; open to review): both
    files count as "this file" for every rule that puts CLAUDE.md first,
    and where they disagree CLAUDE.md wins until the review settles it
    (R2); the Semgrep lesson keeps its samples, its 1.188.0 result and
    its rule about pin moves (R4, point 5); the build sorts CLAUDE.md as
    it stands, the 2026-12-09 inventory being a local starting point
    only (R4); whichever build of this spec and spec 0011 merges first
    states the once-a-minute rule (R4, point 4); the review counts the
    pull requests we open, not Dependabot's, by the maintainer's time
    zone, and its "last reviewed" line is a record commit (R3, R6); the
    maintainer starts the session that shows the file loaded (R2); F2's
    search covers both files; R1's sample is of bullets and paragraphs,
    drawn by the build's round-1 reviewer; R5's dates come from the
    memory notes; the build is one pull request; and R5's placing of the
    four rules.
  - Specs 0001 (R12, R13, R18), 0002 (R3), 0003 (R1, R10), 0004 (R1),
    0005 (R2, R9), 0009 (R2) and 0010 (R1, R4, F9) point to this spec
    where they name CLAUDE.md text the first sort may move, each in this
    pull request (CLAUDE.md, "Writing one"), and ADR 0022 comes in it
    too (CLAUDE.md, "Reviewing and accepting one").
  - A general rule may name the conventional files and folders it works
    through (TODO.md, CHANGELOG.md, `.claude/state/`, `docs/specs/`,
    `docs/decisions/`, `docs/reviewing/` and the briefs in it, and the
    imported file, `docs/this-repository.md`), since another project
    that adopts the same way of working has the same layout; spec, ADR, TODO.md and pull request numbers, the site's
    details, settings, pins and this repository's own scripts are
    particular and move (the maintainer, 2026-12-09, answering review
    round 1).
  - From review round 2 (Claude, 2026-12-09; open to review), following
    the maintainer's decision on evidence: a general rule's note of a
    practice it retired ("Until <date> …, because …") stays in CLAUDE.md
    with the rule, dated, its reason in words, without spec, ADR, pull
    request or TODO.md numbers; the numbered reference goes in the same
    table of `docs/this-repository.md`, keyed by the rule (R1); since the
    amendment, that table is in the evidence file (R8). And
    `docs/claude-code-setup.md`'s sentence on where what should last goes
    names the repository's file too (R7).
  - From review round 3 (Claude, 2026-12-09; open to review): the
    imported file, `docs/this-repository.md`, counts with the
    conventional files a general rule may name, so the rules R3, R6 and
    R7 word that name it pass R1's test (R1); and ADRs 0004, 0005 and
    0019, which put CLAUDE.md first, are named as accepted ADRs this
    spec and ADR 0022 add to (Design).
  - From review round 4 (Claude, 2026-12-09; open to review): a
    Dependabot pull request that moves a pin counts for the review of
    that tool's lessons, which runs in the next pull request we open,
    since Dependabot's branch isn't ours to push to, and a review of one
    tool's lessons writes a line of its own, not the whole review's
    "last reviewed" line (R6); a memory folder missing or empty is
    "couldn't look", not clean (R6, F10); a general rule's pointer to
    the spec or ADR that sets it is a row of "Where each lesson was
    found" (R1); and R2's evidence is seen on the build's branch after
    its push.
  - R5's deploy rule means that Claude never starts the **Deploy to
    Amplify** workflow by hand; a merge, which deploys a change under
    `src/` on its own (docs/08 §3.1) and needs the maintainer's approval
    anyway, is unaffected (the maintainer, 2026-10-31, in the
    instruction the memory note records; worded here in answer to
    review round 4).
  - From review round 5 (Claude, 2026-12-09; open to review): F4 leaves
    accepted ADRs, which are never rewritten, and the specs that carry
    this pull request's pointer out of its update and its check, and
    ADR 0022 records the ADRs that keep naming moved sections; a move
    between the two files that R6's review finds is a lesson-kind
    commit, and any other correction it finds gets a correction pull
    request or a TODO.md item (R6); and R6's review is a fresh reviewer
    for "Dividing the work", which adds it to what fresh subagents keep,
    the hold and the watching, adding to ADR 0007 (R6, F9).
  - 2026-12-11, in the pull request of spec 0015: R6 points to spec
    0015, whose R2 changes the review's month from the maintainer's own
    time zone's to the UTC month. No requirement here is added, removed
    or altered, so the status stays *implemented*.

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
2026-12-09 at 5c6ee95 (a commit of #42's branch; the inventory is kept
locally, in `.claude/state/lessons-review/`, which git ignores), counted 213 items: 166 general, 26 particular to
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
- **Obsolete items.** The Semgrep lesson framed as what 1.182.1 and
  earlier couldn't parse, while the pin is 1.188.0, which the lesson
  itself records reads all three cases; and a lesson whose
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

*Amendment, 2026-12-09.* The session the maintainer started to check R2
on the build's branch warned, at start-up, that its two instruction
files "add up to 150.3k chars, over the 150.0k-char total limit"
(CLAUDE.md 116.6k, `docs/this-repository.md` 33.8k). Before the build,
CLAUDE.md alone was 124,959 characters (125,110 bytes). The table "Where each lesson was
found" was about 15,500 of `docs/this-repository.md`'s characters, read
in every session though no session needs it to act.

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
- **G6.** The evidence for lessons, which no session needs in order to
  act, is kept out of what every session loads, and read only when it
  is needed: every session pays for that text, and Claude Code advises
  a limit on it, which the two files passed (Problem; amendment,
  2026-12-09).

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
  merge settings, its pinned tool versions, its own scripts and the
  paths of its other files, and spec, ADR, TODO.md and pull request
  numbers. The conventional files and folders a general rule works
  through are not this repository's own things: TODO.md, CHANGELOG.md,
  `.claude/state/`, `docs/specs/`, `docs/decisions/`,
  `docs/reviewing/` with the briefs in it, `docs/this-repository.md`
  itself, and the evidence file beside it (R8), which a general rule
  names where it says where something goes (R3, R6, R7). A general rule names them as
  it needs to, since another project that adopts the same way of working
  has the same layout. A *mixed* item is split: its
  general rule stays in CLAUDE.md, written without this repository's
  names ("the maintainer", "a fork" and "a review" are roles, not its
  names; amendment, 2026-12-10), and the example or story that ties it
  here, where it names them, moves to the
  repository's file, or is dropped where it adds nothing to the rule.
  A general lesson keeps in CLAUDE.md its rule and the tool version and
  date that show it; its evidence that names this repository (a pull
  request, a review round, a path other than the conventional ones, a
  TODO.md, spec or ADR number) moves to the table. Every lesson under
  the `###` subsections of CLAUDE.md's "Lessons learned" (a bullet, its
  sub-bullets with it; the introduction's bullets are rules) has a row
  of its own, whose evidence says where the lesson came from as far as
  the records show: a pull request, a commit, a review or a date, none
  of them required. A row written before its pull request has a number
  gives what it has. A story a lesson tells stays in CLAUDE.md beside
  its row (amendment, 2026-12-10, after #46's review round 3).
  The table is "Where each lesson was found" in the evidence file
  (R8), with the columns `Lesson` (the lesson's bold title, or its
  first words where it has none), `Found` and `Evidence`. Rows are owed
  only for CLAUDE.md's general lessons and rules; the lessons in
  `docs/this-repository.md` keep their evidence inline (amendment). A general
  rule's note of a practice it retired ("Until <date> …, because …",
  as "Keeping the documents right" asks) stays in CLAUDE.md with the
  rule, dated, its reason in words, without spec, ADR, pull request or
  TODO.md numbers; the numbered reference goes in the same table, keyed
  by the rule (its section's heading and its bold title or first words)
  in the `Lesson` column. Where
  a general rule is set by one of this repository's specs or ADRs, the
  rule stays in CLAUDE.md without naming it, and the pointer to the spec
  or ADR is a row of the same table, keyed by the rule (its section's
  heading and its bold title or first words), with the spec or ADR in
  `Evidence`; a row keyed to a heading the rule sits under, or to its
  bold title, covers it, whichever spec or ADR that row names
  (amendment, 2026-12-10). A row keyed to a heading, `##` or `###`,
  alone or with "(its first paragraph)" or "(its introduction)",
  covers every rule under that heading, its subsections included, and
  never stands in for a lesson's own row; a key of several titles joined by ";" covers each title it names; and
  a key "<section>, <subsection>, <title or first words>" or
  "<section>, <subsection>, step N" covers that one. A key is first
  matched whole against a lesson's bold title or a rule's title, and is
  read as titles joined by ";", or as a section, subsection and title
  split at ",", only when it matches none whole, since titles can hold
  either mark. A lesson's row has a key naming that lesson alone: keys
  of titles joined by ";" and keys of a heading are for rules only, and
  a lesson's first-words key matches the start of one lesson only.
  - *Check:* CLAUDE.md, as the build leaves it, says this test where it
    says where lessons go (R3); a reader taking ten items at random
    from each file (an item is a bullet, or a paragraph outside a list;
    the reader is the build's round-1 reviewer, from its brief, and the
    sample and its result go in the review log) finds none in CLAUDE.md that names this repository's
    own things, the conventional files and folders above, the imported
    file and the evidence file among them, not counting as its own
    things (so the import line, R2, the sentence saying what the
    imported file is, and the rules of R3, R6, R7 and R8 that name them
    all pass), and none in the repository's file that
    is general; and a search of CLAUDE.md, lines joined, for each "Until"
    note finds none that names a spec, ADR, pull request or TODO.md
    number, each such reference being in the table; and each rule R4
    shortens or strips of a spec or ADR name has its row there, or one
    for a heading or bold title that covers it. Seen in the
    repository as the pull request that builds it leaves it.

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
  CLAUDE.md's (R3). Every rule that puts CLAUDE.md, or "this file",
  first over other guidance (CLAUDE.md's "Claude Code sessions", its
  SeniorGate rule, `docs/claude-code-setup.md`, the briefs' "CLAUDE.md
  wins") means both files; where the two disagree, that is a conflict
  R6's review reports, and until it is settled CLAUDE.md's text wins.
  - *Check:* the import line is in CLAUDE.md, outside code, and names
    a file git tracks; a session started in the checkout on the build's
    branch, after its push, lists `docs/this-repository.md` among the files it loaded
    (Claude Code's `/memory` command, or `/context`): the maintainer
    starts that session, since a running session doesn't load CLAUDE.md again, and the
    build's pull request records in its description what it listed. Seen in the repository, and in a session on the
    branch.

- **R3. Placing a lesson when it is recorded, and moving it.** The
  ground rule "Record every lesson learned" and the introduction to
  "Lessons learned" say: each lesson or rule is placed, when it is
  recorded, in CLAUDE.md or `docs/this-repository.md` by R1's test,
  split if it is mixed, with its evidence row, if it has one, in the
  evidence file (R8); the commit that records it says which file and
  why, in a line; and one can later be moved from one file to the
  other, in a commit that touches only those two files, and the
  evidence file where the move adds, changes or removes a row (R8), and
  says why. A lesson moved into `docs/this-repository.md` takes its
  evidence inline, and its row is removed.
  Everything CLAUDE.md now says of a lesson commit applies to a commit
  touching either file or both, and the evidence file with them: it changes nothing else, it is outside
  a review's scope but its claims are checked in the next round or the
  check of facts, and it waits while a fork holds the file or a fresh
  reviewer reads the checkout. A commit that touches only the evidence
  file (a row added, changed or removed) is a lesson commit of the same
  kind. A commit that changes only the "last
  reviewed" line, or a tool's line, of `docs/this-repository.md` (R6) is a record commit
  of the same kind, allowed in any pull request a lesson commit is. The rules that name "this file" or
  "CLAUDE.md" as where lessons go say both files. Wherever CLAUDE.md
  limits a commit that carries a lesson to the lesson files, the
  evidence file is allowed with them: in "Nothing waits outside the
  repository", whose carried-over commit may touch TODO.md,
  CHANGELOG.md, the setup record and the two lesson files; and in "A
  correction", whose pull request carries the lessons it turns up, each
  as a commit touching only that file.
  - *Check:* CLAUDE.md's ground rule and Lessons introduction say each
    of these; `git grep` for "lesson" across CLAUDE.md and
    `docs/this-repository.md`, read line by line, finds no rule that
    still sends every lesson to CLAUDE.md alone, and the rule for a
    lesson commit names the "last reviewed" commit as one of its kind
    and the evidence file as one a lesson commit may touch, alone or
    with the lesson files; "Nothing
    waits outside the repository" and "A correction" each allow the
    evidence file beside the lesson files. Seen in the repository
    as the pull request leaves it.

- **R4. The first sort.** The build applies R1 to everything in
  CLAUDE.md as it stands when the build starts, and clears what the
  2026-12-09 inventory found; the inventory, kept locally, is a starting
  point, and the build's table (below) is the record:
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
     spec or ADR, named in a row of the evidence file (R8). A lesson that only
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
     when the build is written; the once-a-minute progress rule is stated,
     where "Dividing the work" sets how work is watched, by whichever
     build of this spec and spec 0011 merges first, and the other points
     to it rather than stating it again; and the Lessons
     introduction's split trigger is replaced by R2's file and R6's
     review.
  5. *Obsolete:* the Semgrep lesson framed as what 1.182.1 and earlier
     couldn't parse is reworded as what changed between the two
     versions, and merged with the lesson that Semgrep's parser changes
     between minor releases (point 2), keeping its three samples, that
     1.188.0 reads all three, and its rule to check the lessons about a
     tool whenever its pin moves, which R6 relies on; the lesson naming T103 keeps its rule with an example
     that is still true, or none.

  A practice the move retires is noted as "Keeping the documents right"
  asks ("Until <date> …, because …"), once, in the file where the rule
  now lives; in CLAUDE.md, in the form R1 sets for a general rule's
  history note, as are the notes CLAUDE.md's general rules already
  carry.
  - *Check:* each numbered point above is done, item by item, in a table
    in the build's description (item, from, to or what was done); the
    combined text of CLAUDE.md, `docs/this-repository.md` and the
    evidence file (R8) holds every
    fact and evidence the old CLAUDE.md held (one the build leaves to a
    spec or ADR counts as held where that spec or ADR states it, and the
    table names it; a story R1 drops is listed in the table as dropped,
    with why), apart from the obsolete facts named in point 5 (a reviewer compares the old file with the
    two new ones, section by section); and CLAUDE.md is shorter than
    `main`'s CLAUDE.md at the build's last merge of `main` (their merge
    base), counted in characters (the text's length, as Python's `len`
    counts it), not in lines (amendment, 2026-12-10).
    Seen in the repository as the pull request leaves it.

- **R5. Lasting rules held only in memory.** The build records in the
  repository each lasting rule the inventory found only in the
  maintainer's local memory, by R1's test: in
  `docs/this-repository.md`, that for now the maintainer, not Claude,
  starts the **Deploy to Amplify** workflow by hand (a merge, which
  deploys a change under `src/` on its own, as docs/08 §3.1 says, is
  unaffected), and that work which publishes
  nothing (checks, scripts, documents, settings) comes before changes
  under `src/`; in CLAUDE.md, that a new linter or scanner is set up
  broadly, with its stricter rule sets switched on, and narrowed only
  for a stated reason; and in `docs/this-repository.md`, that the local
  backup is run after each clean state, naming the script only as the
  maintainer's local tool, since it isn't tracked. Records in tables
  are left to spec 0011, and taking on related items is already set by
  ADR 0021 and spec 0005. Each such rule is worded as the maintainer's
  memory note records it, with the date the note gives, or, where it
  gives none, the date it was first recorded there, said so.
  - *Check:* each of the four rules is in the file R1 places it in, with
    its date, the deploy rule agreeing with docs/08 §3.1; neither file names a person's private details or the
    backup's folder. Seen in the repository as the pull request leaves
    it.

- **R6. A regular review.** A fresh subagent, from a new brief
  `docs/reviewing/lessons-review.md`, reads CLAUDE.md,
  `docs/this-repository.md`, the evidence file (R8), the accepted ADRs and approved or
  implemented specs that set process rules, `docs/reviewing/`, and the
  maintainer's local memory folder (`.claude/state/memory/`, or, since
  spec 0013's amendment of 2026-12-11, `memory/` in the state root its
  R4 sets; read only),
  and reports, each
  with file, line and evidence: items that conflict with each other or
  with the code; items no longer true (a version or file that has moved
  on, a closed TODO.md ID used as current, a dated "until" that has
  passed); items in the wrong file by R1's test, or under the wrong
  heading; items said twice; lasting rules held only in memory; rows of
  the evidence file whose key matches no lesson or rule in CLAUDE.md,
  CLAUDE.md's lessons with no row of their own (every lesson under
  the `###` subsections of "Lessons learned" owes one, R1), its rules outside them whose evidence names
  this repository with no row, and the rules approved or implemented
  specs and accepted ADRs set in CLAUDE.md with no row that covers
  them (R1)
  (F12, F17). It
  runs once a month, in the first pull request we open that month (a
  Dependabot update doesn't count), the month by the maintainer's own
  time zone (spec 0015, R2, changes it to the UTC month), and
  also in any pull request that moves a tool's pin, for the lessons
  about that tool (as CLAUDE.md's Semgrep lesson already asks); for a
  pin a Dependabot pull request moved, that tool's review runs in the
  next pull request we open, as "Nothing waits outside the repository"
  brings in such a merge's records. A review of one tool's lessons
  records its own dated line ("Tool lessons last reviewed: <tool>,
  <date>") and doesn't change the whole review's "last reviewed" line.
  When the memory folder is missing or empty (a clone where
  `scripts/setup-claude-memory.py` hasn't run, say), the review reports
  that it couldn't look there, not that it found nothing, and its "last
  reviewed" line says memory wasn't read (F10). It is
  not a review round: it has no cap, and its findings don't hold the
  pull request it runs in. It is a fresh reviewer for CLAUDE.md's
  "Dividing the work": the build adds it to that section's list of what
  fresh subagents keep, to the hold (no one changes the checkout while
  it reads, apart from files under `.claude/state/`), and to how running
  work is watched, as a fresh reviewer is (F9). A lasting rule found
  only in memory is
  recorded in the file R1's test places it in, or as a TODO.md item in
  general terms; only a memory note's own private content, and any
  detail of a weakness that isn't fixed, stays out of anything pushed.
  A finding that is a move between the two files is made as a
  lesson-kind commit (R3) in the pull request the review runs in, or,
  if that pull request is approved or a fork or reviewer holds a file,
  in the next one we open. Any other correction gets a correction pull
  request, as CLAUDE.md's "A correction" sets one, or becomes a TODO.md
  item; a row whose key matches a lesson now in
  `docs/this-repository.md` is fixed as R3 sets a move: its evidence
  goes inline beside that lesson and the row is removed, in one lesson
  commit touching both files; a row whose key matches nothing anywhere,
  or out of step with its lesson, and a rule a spec or ADR sets with
  no row, are fixed by a lesson-kind commit (R3) touching only the
  evidence file that adds or changes the row; every lesson with no row
  of its own is fixed by a lesson commit (R3) adding its row to the
  evidence file, touching CLAUDE.md too only when its text names this
  repository (R1), which then moves to the row; and a rule in CLAUDE.md
  whose evidence names this repository in CLAUDE.md's text and has no
  row by one lesson commit (R3) that moves that evidence into a row,
  touching CLAUDE.md and the evidence file together; either in the pull request the review runs in, or as a
  move is when that can't be; every other
  finding becomes a TODO.md item. The run's date and counts, among them
  the rows with no lesson, the lessons with no row and the rules specs
  and ADRs set with no row, go in
  `docs/this-repository.md`'s
  "last reviewed" line (a tool's review, in its own line), in a commit
  of the pull request the review runs in that changes only that line
  (R3).
  - *Check:* the brief exists with every point above, including what
    of memory is recorded and what stays local, a Dependabot pin move,
    a tool's own line, a missing or empty memory folder, the comparison
    of rows with lessons both ways (every lesson under the `###`
    subsections of "Lessons learned" owing a row of its own, and a
    heading's or bold title's row counted only for the rules it covers,
    R1), telling a row
    whose lesson has moved
    into `docs/this-repository.md` apart from one matching nothing, and
    of the rules approved or implemented specs and accepted ADRs set
    with the rows, and how each kind is fixed; CLAUDE.md's
    ground rules say when the review runs and point to the brief (a
    conventional folder, R1); "Dividing the work" names the review among
    what fresh subagents keep, in its hold and in how work is watched;
    and
    the first review is run in the pull request that builds this spec,
    after the first sort, its counts recorded in the "last reviewed"
    line; where that review ran before the amendment, the amendment's
    build runs only the new checks (the rows both ways, and the rules
    specs and ADRs set with no row)
    from the amended brief, by a fresh subagent, and adds their counts
    to the line; after the amendment of 2026-12-10, its build runs the
    checks that amendment changed (lessons with no row, and the rules
    with no row that covers them) the same way, and replaces those
    counts. Seen in the repository as the pull request leaves it;
    each later review is seen in its own pull request.

- **R7. The briefs and the setup record.** Every brief in
  `docs/reviewing/` that tells its reader to read CLAUDE.md's rules or
  lessons names `docs/this-repository.md` beside it, and each that asks
  its reader to check a lesson's claims or evidence (the code, spec and
  ADR reviews, the check of facts and the lessons review) names the
  evidence file (R8) as where a lesson's evidence is. The briefs keep
  restating the review rules they need, since a fresh reviewer reads
  only its brief; the rule "Change one, check them all" already makes a
  change to those rules a change to the briefs, and R6's review checks
  that they agree. `docs/claude-code-setup.md` records what Claude Code
  loads from outside the repository, so the imported file, being in
  the repository, needs no row there; if that document says only
  CLAUDE.md is loaded from the repository, it says both. Its sentence on
  the memory folder, that what should last goes into "CLAUDE.md,
  TODO.md or `.claude/state/`", names the repository's file too: "CLAUDE.md
  or `docs/this-repository.md`, TODO.md or `.claude/state/`", as R5 and
  R6 send a lasting rule particular to this repository there.
  - *Check:* `git grep -n "CLAUDE.md" docs/reviewing/` read line by line:
    each place that sends the reader to CLAUDE.md's rules or lessons
    also names `docs/this-repository.md`, and each that checks a
    lesson's claims or evidence names the evidence file;
    `docs/claude-code-setup.md`
    read for what it says the repository provides; and `git grep -n -i
    -E "auto-?memory|working aid"` outside `docs/specs/` and
    `docs/decisions/` read line by line, each sentence saying where what
    should last goes naming `docs/this-repository.md`. Seen in the
    repository as the pull request leaves it.

- **R8. The evidence file (amendment, 2026-12-09).** The table "Where
  each lesson was found" (R1) is in a tracked file of its own,
  `docs/lessons-evidence.md` (the maintainer, 2026-12-09), which nothing imports: neither CLAUDE.md nor
  `docs/this-repository.md` names it with a bare `@` path, and its name
  and place are not ones Claude Code loads on their own (a
  `CLAUDE.md`, `CLAUDE.local.md` or `AGENTS.md` anywhere in the
  checkout, or a file under `.claude/rules/`), so a session reads it
  only when a task needs it. It opens by saying what it is, that no
  session loads it on its own, and that each lesson commit keeps it in
  step. A lesson commit (R3) that records, moves, retitles, merges or
  removes a lesson or rule with a row, or with evidence that names this
  repository, adds, changes or removes the row in the same commit, so
  each row's `Lesson` key matches a lesson or rule as they stand: a
  lesson's bold title or the start of one, the first words of a lesson
  without one, a rule's section and the rule's title or first words, a
  heading alone or with "(its first paragraph)" or "(its
  introduction)", several titles joined by ";", or "<section>,
  <subsection>, <title or first words>" or "<section>, <subsection>,
  step N", a key matched whole first and split at ";" or "," only when
  it matches no title whole, a lesson's key naming that lesson alone
  (R1; amendment, 2026-12-10).
  A commit that isn't a lesson commit but renames, rewrites the title of
  or removes a rule or lesson with a row (a spec's build, say) changes
  the row in the same pull request, as "Change one, check them all"
  asks; and a pull request that adds to CLAUDE.md a rule a spec or ADR
  sets adds that rule's row, naming the spec or ADR, in the same
  pull request, unless a row for a heading or bold title it sits under
  covers it (R1). A lesson commit that records a lesson under "Lessons
  learned" adds its own row (R1). Rows are owed only for CLAUDE.md's general lessons and rules
  (R1). The build moves every row the old table held, and may rewrite a
  key that matches nothing, and text that calls the repository's file
  "this file", keeping each row's evidence. Every place in CLAUDE.md
  and `docs/this-repository.md` that says where lesson evidence is
  (CLAUDE.md's opening and its "Lessons learned" introduction,
  `docs/this-repository.md`'s opening and its pointer under its own
  lessons) names the evidence file, and `docs/this-repository.md`
  holds no table of evidence of its own. The evidence file's opening
  says every lesson under the `###` subsections of "Lessons learned"
  has a row of its own, and points to R1 and R8 for the key forms,
  rather than limiting rows to evidence that names this repository or
  listing only the old forms. It is read by R6's review, by a
  reviewer or check of facts checking a lesson's evidence (R7), and by
  anyone tracing why a rule was set. It is a document under "Keeping the
  documents right".
  - *Check:* the file is tracked (`git ls-files --error-unmatch`); F2's
    search finds only CLAUDE.md's import line, so no `@` path names the
    evidence file; every row the old table held is in it, and each row's
    key matches a lesson or rule in CLAUDE.md, in one of the forms
    above; every bullet under the `###` subsections of CLAUDE.md's
    "Lessons learned" (its sub-bullets with it) has a row of its own, a
    heading's row and a ";" key not counting, and no first-words key
    matching the start of two lessons, by a script comparing the
    bullets with the rows' keys, its output in the build's
    description; the evidence file's opening says what this
    requirement asks of it;
    CLAUDE.md's rule on
    lesson commits names the file, and so does its rule on a pull
    request that adds a rule a spec or ADR sets; that rule on lesson
    commits and the "Lessons learned" introduction each say that every
    lesson under the `###` subsections adds its own row, and neither
    makes a lesson's row depend on its evidence naming this
    repository; `git grep -n -i -E
    "evidence|where each lesson|was found"` on CLAUDE.md and
    `docs/this-repository.md`, read line by line, finds every place that
    says where lesson evidence is naming `docs/lessons-evidence.md`,
    the four above included; and in a session the maintainer starts
    in the checkout on the build's branch, after its push, one
    `/memory` listing shows CLAUDE.md and `docs/this-repository.md`
    loaded and the evidence file not, the build's description recording
    this and the session's Claude Code version. Seen in the repository, and in a session on the branch.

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
  - *Check:* a search of CLAUDE.md and `docs/this-repository.md`,
    outside code spans and blocks, for `@` followed by a path finds only
    the import line, in CLAUDE.md.

- **F3.** An item fits both kinds, or neither, or two careful readers
  would place it differently. It is split as R1 says; where it can't be
  split, it goes in CLAUDE.md, the file every project would have, and
  the commit says why. Under R1 and R3.
  - *Check:* R1's text says so.

- **F4.** A move breaks a reference to a section that moved or was
  renamed: a link by anchor (`CLAUDE.md#…`); a section named in quotes
  after CLAUDE.md (CLAUDE.md, "Merging", say); one of CLAUDE.md's
  own links to its headings (`](#…)`); or a relative link inside the
  moved text, whose folder changes from the top of the repository to
  `docs/`. Each such reference in a Markdown document or brief outside
  dated records is updated to the new place in the build;
  CHANGELOG.md's entries, which record what was true when written, are
  left as they are. So are accepted ADRs, which are never rewritten
  (CLAUDE.md, "Recording decisions"): ADRs 0010, 0012, 0013, 0014 and
  0020 name sections the first sort moves ("How the website is run" and
  its table, "Ground rules", "Merging"), and keep naming CLAUDE.md as of
  their date, a cost ADR 0022 records; and so are the specs that carry
  this pull request's pointer to this spec (Files and documents
  affected), whose pointer already says "CLAUDE.md" there means either
  file. References under `.github/` (the pull request
  template, and comments in the workflows, scripts and accessibility
  check) are left to a follow-up pull request, since a change there is
  code or starts the scans; until it merges they read "CLAUDE.md" as
  both files (R2). Under R4.
  - *Check:* outside CHANGELOG.md, `.github/`, `docs/decisions/` and the
    specs that carry the pointer: `git grep -n
    "CLAUDE.md#"`, each anchor resolving to a heading in the file it
    names; a search, lines joined, for each moved section's name in
    quotes near "CLAUDE.md", each place naming the file that now holds
    it; and every `](#…)` and relative link in the two files resolving.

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
  it does today, whichever file it would go in. R6's review records a
  lasting rule it finds only in memory, but not a memory note's private
  content or any detail of a weakness that isn't fixed, which stays out
  of anything pushed. Under R3 and R6.
  - *Check:* R3's text and the brief say so.

- **F8.** The review's month passes with no pull request of ours
  opened. It runs in the first one we open after that; a month without
  one isn't made up twice. Under R6.
  - *Check:* R6's text in CLAUDE.md says so.

- **F9.** A lesson commit is due while a fork holds one of the two
  files, or a fresh reviewer reads the checkout (a review round, a
  check of facts, a builder check, or R6's review). It waits, noted in
  `.claude/state/session.md`, as a lesson for CLAUDE.md does today.
  Under R3.
  - *Check:* R3's check covers it, and R6's check that "Dividing the
    work" holds the checkout for R6's review.

- **F10.** The memory folder is missing or empty when the review (R6)
  runs: in a new clone, a second maintainer's checkout, or anywhere the
  memory setup script hasn't run. The review would otherwise report no
  lasting rules held only in memory, having read none. It reports that
  it couldn't look there, and the "last reviewed" line says memory
  wasn't read. Under R6.
  - *Check:* the brief says so, and a review run against a copy of the
    checkout with no memory folder reports "couldn't look" for it.

- **F11. The evidence file is imported by mistake** (amendment): an
  `@` path to it is added to either loaded file, so every session loads
  it again. Under R8.
  - *Check:* F2's search finds only the import line; R8's session check.

- **F12. The table drifts from the lessons** (amendment): a lesson is
  retitled, merged, moved or removed and its row isn't changed, or a
  lesson with evidence that names this repository is recorded without
  a row, or a rule a spec or ADR sets is added to CLAUDE.md without
  one. Since no session loads the file, nobody notices by reading.
  The lesson commit keeps them in step (R8), and R6's review compares
  rows with lessons both ways. Under R3, R6 and R8.
  - *Check:* R8's check of keys and of lessons owing rows in the build;
    the brief asks for the
    comparison both ways.

- **F13. The evidence file is renamed or deleted** (amendment). No
  import line breaks to show it: CLAUDE.md and `docs/this-repository.md`
  name it in text, "Change one, check them all" applies to a rename,
  and R6's review checks that the file they name is tracked. Under R6
  and R8.
  - *Check:* the brief asks for it, with `git ls-files
    --error-unmatch`.

- **F14. A session doesn't know the evidence file is there**
  (amendment): since it isn't loaded, a reviewer checking a lesson's
  claim, or a session recording one, could miss it. CLAUDE.md's
  Lessons introduction names it, and the briefs that check evidence
  name it. Under R7 and R8.
  - *Check:* R7's and R8's checks.

- **F15. The loaded files grow back past Claude Code's recommended
  total** (amendment). Withdrawn on 2026-12-10, with the size check,
  by the decision after round 8: keeping the files within Claude
  Code's limits is a spec of its own (TODO.md, T164), and T162,
  reworded by the build, holds the other way to shrink them
  (shortening lessons).

- **F17. A lesson is recorded without a row** (amendment, 2026-12-10):
  a session records a lesson under "Lessons learned" and adds no row,
  or counts its heading's row as one. Every such lesson owes a row of
  its own, saying where it came from as far as the records show (R1,
  R8). Under R1, R6 and R8.
  - *Check:* R8's check of every bullet against the rows, and of what
    CLAUDE.md's rule on lesson commits and its Lessons introduction say;
    the brief asks the review to count lessons with no row.

- **F18. A rule is covered only by a row that names another spec or
  ADR** (amendment, 2026-12-10): the row for its section or bold title
  names the spec that set the section, not the later one that set this
  rule, so a reader tracing the rule from the row alone lands on the
  wrong spec. Accepted: the row still sends the reader to where the
  section's rules were first set, and CLAUDE.md's history (`git log
  -S` on a phrase within one line of the rule, say) shows the pull
  request, and so the spec, that added it; R6 reports a
  rule only when no row covers it (R1). Under R1, R6 and R8.
  - *Check:* none beyond R6's; the decision accepts this.

- **F19. A length is counted in bytes, or in lines** (amendment,
  2026-12-10): `wc -c` counts bytes, which a non-ASCII character
  (`§`, `—`) makes more than characters, and `wc -l` counts lines,
  which rewrapping changes without changing the text; either can
  report a CLAUDE.md that grew as shorter, or one that shrank as
  longer. R4 counts characters, as Python's `len` counts the decoded
  text. Under R4.
  - *Check:* R4's check names the measure, and the build's description
    gives both lengths in characters, `main`'s at the merge base and the
    build's, with the command that measured them.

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
  during forks and review rounds (R3, F9), and for R6's review, which
  joins what fresh subagents keep, the hold and the watching (R6).
- "Reviewing a pull request", for what each brief tells its reader to
  read (R7).
- "Tracking work", for where the review's findings go (R6), and its
  "Nothing waits outside the repository", whose carried-over commit may
  touch the evidence file (R3).
- "Specifying a change", under "A correction", whose lesson commits may
  touch the evidence file (R3).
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
recording those options and the maintainer's choice. It adds to three
accepted ADRs, which aren't edited: ADRs 0004, 0005 and 0019 each say
CLAUDE.md's rules come first or win (over SeniorGate's skills, over
what is loaded from outside the repository, over any skill), and R2
makes "CLAUDE.md" in each mean both files. It also adds to ADR 0007,
whose list of what fresh subagents keep gains R6's review, as ADR 0019
added the builder check to it. It changes no other ADR's decision;
spec 0004 set that every lesson is recorded, and this spec
changes where.

*Amendment, 2026-12-09.* The evidence file goes under `docs/`, beside
`docs/this-repository.md`, for the reasons that file does, and under a
name Claude Code doesn't load on its own ("What it relies on"). ADR 0022
decides where rules and lessons are kept and that this repository's are
loaded in every session; it doesn't say where their evidence is kept,
and its "More Information" asks for a fresh look if the repository's
file grows past what a session should read. Moving the evidence, which
no session needs in order to act, keeps that decision whole, so the
amendment adds no ADR and changes none. ADR 0022's decision drivers
speak of a lesson going in "a commit touching only the file it goes
in"; R8 adds the evidence file to that commit, which adds to ADR 0022
without changing it, as an accepted ADR isn't edited.

The amendment of 2026-12-10 settles which lessons and rules owe a row,
and how R4 measures length: details of rules this spec already sets,
each decided with its reason in the header, so it adds no ADR; and no
ADR says anything of rows or of how a file's length is counted, so it
changes and adds to none (the search of other specs and ADRs, in its
pull request).

The review is a brief, not a script: deciding whether a lesson is
general is a judgement, and a conflict between two rules is found by
reading them. A fresh reader is used for the same reason review rounds
use one.

## What it relies on

*Added by the amendment, 2026-12-10:*

- **Claude Code counts its instruction files' limits in characters,
  version 2.1.337.** Its start-up warning, quoted below, gives the
  files' total in "chars", and its binary, read as text, measures each
  file by its text's length, not its bytes. R4's measure relies on
  this only as the reason it counts characters; nothing in R4 compares
  the files with a limit. Evidence: the warning, in the maintainer's
  session on #44's branch, 2026-12-09, and the binary's strings, read
  2026-12-10 in #44.

*Added by the amendment, 2026-12-09:*

- **Which files Claude Code loads on its own, version 2.1.337.** Its
  own guidance text, in the binary read as text, lists what loads in a
  project's sessions: `CLAUDE.md`, `CLAUDE.local.md` and `AGENTS.md` in
  the project's root, its parent folders and nested folders,
  `.claude/CLAUDE.md` and `.claude/AGENTS.md`, `~/.claude/CLAUDE.md`,
  files under `.claude/rules/` and `~/.claude/rules/`, a managed
  (policy) CLAUDE.md, and the files these import with `@`
  (the import parser, below). `AGENTS.md` is loaded by a built-in
  plugin: by default only where the project has no `CLAUDE.md`; by
  that plugin's `instructionFiles` option, "loaded beside CLAUDE.md,
  left out, or with the project instructions dropped"; and in its
  `managed-only` mode "only auto-memory and your organization's files
  load at start". The `claudeMdExcludes` setting takes "Glob patterns
  or absolute paths of CLAUDE.md files to exclude from loading … Only
  applies to User, Project, and Local memory types". A file under
  `docs/` with another name, named in text or backticks only, is none
  of these. Settings can stop CLAUDE.md loading: among them the
  plugin's option and its `managed-only` mode, `claudeMdExcludes`, the
  `CLAUDE_CODE_DISABLE_CLAUDE_MDS` environment variable, and `--bare`,
  which skips "CLAUDE.md auto-discovery"; some come from policy
  settings that no file in the checkout or under `~/.claude` shows.
  So G2 and R8 rely on CLAUDE.md and its imports loading as a session
  shows it, and the evidence that they loaded is the session's
  `/memory` listing (R8's check), not the settings. Evidence: the binary's strings,
  read 2026-12-09, and the plugin's option and modes and
  `claudeMdExcludes`, `CLAUDE_CODE_DISABLE_CLAUDE_MDS` and `--bare`
  read 2026-12-10; that a session lists the two files and not the
  evidence file is seen only after the build (R8's check).
- **Claude Code advises a total for instruction files, version
  2.1.337.** At start-up it warns when the instruction files it loads
  "add up to … chars, over the …-char total limit"; the warning is
  advice, and the files still load. G6 relies on this only as the
  reason the evidence moves: nothing in this amendment measures the
  files against it, which a spec of its own will settle (TODO.md, T164).
  Evidence: the maintainer's session on #44's branch, 2026-12-09, which
  showed the warning (Problem) and still listed
  `docs/this-repository.md` as imported.

*As first approved:*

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
  (R4); the general rule from memory (R5); when the review runs, and
  "Dividing the work" for the review (R6); "Nothing waits outside the
  repository" and "A correction", for the evidence file (R3); its
  opening, its Lessons introduction and its rule on adding a rule a
  spec or ADR sets, for the evidence file (R8).
- `docs/this-repository.md`, new (R2, R4, R5, R6), holding no table of
  evidence since the amendment, and its opening and its pointer under
  its lessons naming the evidence file (R8).
- `docs/lessons-evidence.md`, new, with the table "Where each lesson was
  found" (R8), and `docs/README.md`, the index of the guides, which
  gains a row for it.
- `docs/reviewing/lessons-review.md`, new (R6), and
  `docs/reviewing/README.md`, which lists the briefs.
- `docs/reviewing/code-review.md`, `spec-review.md`, `adr-review.md`,
  `fact-check.md`, `builder-check.md`, wherever they send the reader to
  CLAUDE.md's rules or lessons (R7), and `lessons-review.md` too, for
  the evidence file (R7, R8).
- Spec 0001, whose R4 says a correction's lessons are each a commit
  touching only that file: a pointer to R3, added by the amendment's
  pull request.
- Spec 0011, whose decision on R7's notes names "`docs/this-repository.md`'s
  table": a pointer to R8, added by the amendment's pull request.
- `docs/claude-code-setup.md`, if it says what the repository
  provides, and its sentence on the memory folder saying where what
  should last goes (R7).
- Every Markdown document and brief outside `.github/` that refers to
  a section the build moves (F4); references under `.github/` wait for
  a follow-up.
- `docs/08-making-changes.md`, which names CLAUDE.md's "Merging" (its
  §2.3, under F4) and cites the lesson "A push runs the workflows in
  the pushed commit" (its §2.4; under F4 if that lesson's evidence or
  title moves);
  it says nothing of where lessons go.
- ADR 0022, with this spec, for where lessons are kept (Design).
- Other specs that name CLAUDE.md as where lessons, or a note the first
  sort may move, are kept: spec 0001's R12, R13 and R18, spec 0002's R3,
  spec 0003's R1 and R10, spec 0004's R1, spec 0005's R2 and R9, spec
  0009's R2 and spec 0010's R1, R4 and F9 each got a pointer to this
  spec in its pull request, found by the search of other specs and
  ADRs.
- *Amendment, 2026-12-10:* CLAUDE.md's ground rule on lesson commits,
  where it says a pull request adding a rule a spec or ADR sets adds
  its row, and where it says every lesson under the `###` subsections
  adds its own row, whatever its evidence names, and its Lessons
  introduction, where it says what evidence names this repository and
  that every lesson has a row (R1, R8); `docs/reviewing/lessons-review.md`,
  for what the review counts (R6); and the evidence file, for a row for
  every lesson under the `###` subsections of "Lessons learned", and
  for its opening, which says so and points to R1 and R8 for the key
  forms (R1, R8).
- TODO.md (T158 closed by the build; T162 reworded to what is left of
  it, shortening lessons) and CHANGELOG.md, as every build
  does.

## Test plan

- R1, R3, R5, R7: read the named passages against their checks; for R1,
  the round-1 reviewer's random sample of ten items from each file.
- R2: the import line checked with `git ls-files`; a session on the
  build's branch shows the file loaded (recorded in the description).
  F2's search: a pattern for a bare `@` path outside code spans and
  blocks, tried first on a copy of CLAUDE.md with a planted `@docs/x.md`
  in prose, which it must find, then on the real file, where it must
  find only the import line.
- R4: the table of moves; the section-by-section comparison of the old
  CLAUDE.md with the two new files, so that no fact or evidence is
  lost; CLAUDE.md's length in characters (Python's `len` of its text)
  below that of `main`'s CLAUDE.md at the build's merge base
  (amendment, 2026-12-10).
- R6: the brief read against R6's points; the first review run in the
  build's pull request, its counts in the "last reviewed" line; F1's
  case, a copy of the checkout with the file renamed, reported by it;
  F10's case, a copy with no memory folder, reported as "couldn't
  look".
- F4: the anchor search, the search for moved sections named in
  quotes, and the links in both files.
- R8 (amendment): `git ls-files --error-unmatch` on the evidence file;
  a script comparing every bullet under the `###` subsections of
  "Lessons learned" with the rows' keys, a heading's row not counting
  for a lesson, its output listed (amendment, 2026-12-10);
  F2's search; a script comparing each row's key with the lessons' bold
  titles and the rules' sections in CLAUDE.md, and the rows with
  the old table's; the search for every place that says where lesson
  evidence is; the maintainer's session after the push, for one
  `/memory` listing showing CLAUDE.md and
  `docs/this-repository.md` loaded and the evidence file not, and its
  Claude Code version; the review's new checks, run by a
  fresh subagent from the amended brief, their counts in the "last
  reviewed" line.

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
- T164: a spec for keeping the instruction files within Claude Code's
  limits, which this amendment's size check became (amendment, after
  round 8).
- References under `.github/` (the pull request template, and comments
  in the workflows, scripts and accessibility check) to the sections
  the build moves: a pull request of their own, its TODO.md item added
  with this spec.
