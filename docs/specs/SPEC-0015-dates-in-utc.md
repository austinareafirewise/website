# Spec 0015: Write every date and time the repository records in UTC, in ISO 8601

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-11, during #53 (TODO.md,
  T185), and widened by the maintainer on 2026-12-11
- **Decisions** (each with who made it and when):
  - This spec covers T185 alone. T155, which asks for CLAUDE.md's
    "Clear items together" to be brought into line with ADR 0021, needs
    no spec of its own: spec 0005's amended R1 already sets its rule,
    as the maintainer decided on 2026-12-09, and it is built against
    that requirement in an implementation pull request (the maintainer,
    2026-12-11, choosing Claude's recommendation).
  - Every date and time written into committed text, anywhere in the
    repository, is written in UTC, in ISO 8601: a date as its UTC date
    (`2026-12-11`), a time of day with `Z` (`2026-12-11T22:41Z`). No date
    or time in a local zone goes into committed text. The rule applies
    from now on: nothing already written is rewritten. Short-lived local
    files outside the repository (progress tables, the dashboard,
    watcher lines, the usage snapshot) may keep a plain local `hh:mm` or
    `hh:mm:ss`, since their useful life is hours, not days. The
    maintainer, 2026-12-11T22:41Z: "In terms of what we commit to the
    repo, we should be recording dates in UTC anyway, in ISO 8601
    format. That should be the standard across the entire repo. No
    exceptions." This replaced the maintainer's answers of
    2026-12-11T22:37Z, which had kept the rule to the lesson files, in
    the maintainer's own time zone, with UTC allowed.
  - The maintainer's other answers of 2026-12-11T22:37Z still stand:
    the rule covers rules' dated notes ("Until 2026-12-08 …", "(the
    maintainer, 2026-12-09)"), and nothing already written is rewritten,
    so the check reads only lines a pull request adds.
  - Claude's calls, 2026-12-11, open to review (the maintainer raised no
    objection to the first two):
    - R4's check is a tracked script with tests, as CLAUDE.md's "No code
      in documents" and spec 0014 ask of every check the work runs. It
      reads only the lines a pull request adds, compared with its base,
      and lists every candidate with file and line; the pull request's
      description names each listed line that is outside the rule, with
      the reason (R1, R4).
    - The pull request's session runs it before asking for approval on
      any pull request that adds lines to a Markdown file it reads, as
      the rule says; `docs/this-repository.md` names the script, since
      the general rule names none (R1, R4).
    - It reads tracked Markdown files only. The rule covers a code
      comment or a commit message as much as a document, but in code a
      pattern can't tell a time of day from code, and a commit message
      isn't a file; so those are kept to the rule by the people writing
      them, not by the check (R1, R4).
    - Third-party text kept exactly as published (`.claude/skills/`,
      `vendor/claude/`) isn't text we record, and CLAUDE.md forbids
      editing it, so it is outside the rule and the check (R1, R4).
    - Text quoted from a tool, a page or a person is kept as given; an
      elapsed time (a time so far, `1:13`), a version number and a
      relative date whose date is given beside it ("the evening before")
      are outside the rule; and git's own author and committer dates,
      which git writes with the committer's offset, aren't text we write
      (R1).
    - A passage moved from one file to another, or within one, keeps its
      dates as written: moving isn't writing (R1, F2).
    - The rules that name the maintainer's own time zone for a committed
      record are brought into line (R2), and the spec and ADR templates'
      date placeholders say the date is the UTC date (R3).
    - The rule goes in CLAUDE.md's "Keeping the documents right", as a
      fourth rule beside the three it has, since it applies to every
      document and comment those rules cover, and "Lessons learned"'s
      "tool version and date that show it" points to it (R1).

## Problem

Nothing says how a date or time in the repository is written. The text
written so far uses several forms at once: a plain date (`2026-12-08`);
a time with a zone name in words ("at 18:35 Central on 2026-12-08", "at
03:27 Central"); a time in UTC written two ways ("02:17:03 UTC",
"05:39Z"); a time with no zone at all ("stamped its state file 13:05,
13:10 and 13:18 while the clock read 13:02 to 13:04"); and a short date
("from 18:00 Central on 12-09"). A reader can't always tell which day a
passage means: from 18:00 Central on, a time in UTC falls on the next
day, and a time with no zone can't be put in order with one that has
one.

Where a rule does name a zone, it names the maintainer's own:
CHANGELOG.md's entries go "under the date it is written, in the
maintainer's own time zone as the commits record it" (CLAUDE.md,
"Tracking work"), and the monthly review of lessons runs in the first
pull request "each month, the month by the maintainer's own time zone"
(CLAUDE.md, "Review the lessons and rules regularly";
`docs/reviewing/lessons-review.md`). Yet other records already use UTC:
the scanners' seven-day cutoff is defined by the UTC date (CLAUDE.md,
"Other scanners", the lesson that starts "A cutoff defined by the UTC
date"), and GitHub, git's own timestamps once converted, and the tools'
logs give UTC. A local zone also leaves out anyone working from another
one, and changes its offset twice a year.

## Goals

- **G1.** Every date and time written into committed text from the
  build on can be read the same way by any reader, and put in order with
  any other, without knowing anyone's zone.
- **G2.** No rule asks for a committed record to be dated in a local
  zone.
- **G3.** A slip in new text is caught before approval, without failing
  on what was written before.

## Non-goals

- Rewriting any date or time already written (the maintainer,
  2026-12-11): the rule applies to text written from the build on.
- Short-lived local files outside the repository: the progress tables
  and their `Clock` column (spec 0011), the dashboard, watcher lines,
  the usage snapshot and other state files keep a plain local `hh:mm`
  or `hh:mm:ss` (the maintainer, 2026-12-11).
- Third-party text kept exactly as published, which isn't edited.
- Text quoted from a tool, a page or a person, which is kept as given
  ("with a date before 12/2/2026, 7:27:11 PM").
- Git's own author and committer dates, and the times scripts write to
  their own logs and state files.
- Checking code comments and commit messages by script (Claude's call
  above): the rule covers them; the check doesn't read them.

## Requirements

- **R1. The rule.** CLAUDE.md's "Keeping the documents right" gains a
  fourth rule, for every date and time written into committed text: the
  documents those rules cover, code comments, CHANGELOG.md, TODO.md,
  specs, ADRs, the lesson files and their evidence rows, rules' dated
  notes ("Until <date> …", "(the maintainer, <date>)"), and commit
  messages. It says:
  - a date is an ISO 8601 calendar date, `YYYY-MM-DD`, and is the UTC
    date: a date read from a time given in another zone is the date that
    time falls on in UTC;
  - a time of day, where one is given, is in ISO 8601 form with its date
    and `Z` (`2026-12-11T22:41Z`, or with seconds,
    `2026-12-11T22:41:05Z`); no local time, offset or zone name goes
    into committed text;
  - outside the rule are text quoted from a tool, a page or a person (in
    quotation marks or a code span), kept as given; an elapsed time (a
    time so far, `1:13`); a version number; a relative date whose date
    is given beside it ("the evening before"); git's own author and
    committer dates; and third-party text kept exactly as published;
  - short-lived local files outside the repository (progress tables,
    dashboards, watcher lines and the like) may give a plain local
    `hh:mm` or `hh:mm:ss`;
  - it applies to text written from its build on: what was written
    before stays as it is, and a passage moved keeps its dates as
    written;
  - a pull request that adds lines to tracked Markdown files runs the
    check `docs/this-repository.md` names (R4) before approval is asked,
    and its description names each line the check lists that is outside
    the rule, with the reason.

  The rule says why, in a line: a date and time in UTC reads the same
  to everyone and orders against any other, where a local one depends
  on whose zone and the time of year. As "When a practice is retired"
  asks, it says what was done before and why it changed. "Lessons
  learned"'s bullet on general lessons ("with the tool version and date
  that show it") points to the rule rather than restating it.
  - *Check:* read CLAUDE.md's "Keeping the documents right": it states
    each of the six points above, which texts the rule covers, why, and
    the retired practice; its opening says it has four rules; and
    "Lessons learned"'s bullet points to it. Seen in the repository as
    the pull request that builds it leaves it.
- **R2. The rules that name a local zone.** Every rule that dates a
  committed record by the maintainer's own time zone is changed to the
  UTC date, each with a note of the retired practice and why, as
  "Keeping the documents right" asks:
  - CLAUDE.md's "Tracking work", **When an item is done**: a
    CHANGELOG.md entry goes under the UTC date it is written (still not
    moved later);
  - CLAUDE.md's ground rule **Review the lessons and rules regularly**,
    and `docs/reviewing/lessons-review.md`: the month is the UTC month;
  - CHANGELOG.md's opening, which says entries are ordered "by the date
    each entry was written", says it is the UTC date;
  - any other rule the build's search finds (Test plan) that names the
    maintainer's own time zone, a local time, or a zone name for a
    committed record.

  Spec 0012's R6, which sets the review's month by the maintainer's own
  time zone, points to this spec, in this pull request (CLAUDE.md,
  "Writing one").
  - *Check:* `git grep -n -i -E "time zone|own time|local time"` over
    the tracked files, run after the build with lines joined, finds no
    rule that dates a committed record by a local zone, outside notes of
    the retired practice, quotations and third-party copies; the
    pattern is first shown to match a line known to hold one (CLAUDE.md
    as it stands at this spec's merge). Seen in the repository as the
    pull request that builds it leaves it.
- **R3. The templates.** `docs/specs/TEMPLATE.md`'s "Asked for by"
  placeholder and `docs/decisions/TEMPLATE.md`'s `date:` field say the
  date is the UTC date.
  - *Check:* read both templates. Seen in the repository as the pull
    request that builds it leaves it.
- **R4. A check of the dates a pull request adds.** A tracked script
  with tests, `scripts/check-dates.py`, given a base commit, reads the
  lines the branch adds to tracked Markdown files (`*.md`) since its
  merge base with that commit, outside `.claude/skills/` and
  `vendor/claude/`, and lists, with file and line, each added line that
  holds:
  - a time of day (`hh:mm`, with or without seconds) that isn't part of
    an ISO 8601 date and time ending in `Z`;
  - an ISO 8601 date and time with a numeric offset (`-06:00`);
  - a zone name or abbreviation other than UTC (`Central`, `CST`, `CDT`,
    and the other North American zones' names and abbreviations);
  - a date not in `YYYY-MM-DD` form: a short date (`12-09`), a date
    with slashes (`12/9/2026`), or a month's name with a day
    (`December 11`, `11 Dec 2026`).

  It exits 0 when it has read the added lines (none added is a pass,
  saying so), 1 when it lists anything, and 2 when it couldn't look.
  It reads nothing but added lines, so text already in the files never
  makes it fail. It can't tell a quotation, a code span or an elapsed
  time from a time of day by form alone, so a listed line outside the
  rule is named in the pull request's description, with the reason, and
  the check of facts confirms each. `docs/this-repository.md` names it
  in its "Keeping the documents right" section, with when to run it and
  what a pass means.
  - *Check:* its tests, each seen to fail first for the reason it
    tests, show it listing an added line of each form it must catch (a
    time with "Central", a bare `13:05`, an offset `-06:00`, a `12-09`,
    a `12/9/2026`, a `December 11`); not listing an added line that
    follows R1 (`2026-12-11T22:41Z`, `2026-12-11T22:41:05Z`,
    `2026-12-08`); not listing a line of any form already in the base,
    or one added under `.claude/skills/` or `vendor/claude/`, or in a
    file that isn't Markdown; exiting 0, saying so, when nothing is
    added; and F1's, F3's and F5's cases exiting 2. Run on the build's
    own branch, it exits 0 or lists only lines the build's description
    names. Seen in the repository as the pull request that builds it
    leaves it; that the rule is followed, only after the merge, in the
    next pull request that adds Markdown, whose description records the
    script's result.

## Failure cases

- **F1.** The base commit given to R4's script doesn't resolve, or has
  no merge base with the branch. It exits 2, naming the base, and lists
  nothing as clean, rather than reading an empty diff as a pass. Under
  R4.
  - *Check:* a test gives it a base that doesn't exist, and one with no
    common history, and sees exit 2.
- **F2.** A passage is moved, to another file or within one, so its old
  dates show as added lines. The script lists them as it lists any
  added line; the pull request's description names each as moved,
  keeping its dates as written, and the check of facts confirms the
  lines were in the base. Under R1 and R4.
  - *Check:* R4's check covers the listing; the description's naming is
    confirmed by the check of facts.
- **F3.** git fails while the script reads the diff, or a file it must
  read is missing at the head. It exits 2, naming the command or file
  and the error's type, and lists nothing as clean. Under R4.
  - *Check:* a test runs it with git failing and sees exit 2 and the
    command named.
- **F4.** A passage quotes a tool's output that holds a date or time in
  another form (npm's "12/2/2026, 7:27:11 PM"). It is kept as quoted;
  the text around it follows R1. Under R1 and R4.
  - *Check:* when R4's script lists the quotation's line, the pull
    request's description names it as a quotation, and the check of
    facts confirms it.
- **F5.** An added Markdown file isn't text the script can read (git
  calls it binary, or it isn't UTF-8). The script refuses it: exit 2,
  naming the file, rather than passing it unread (CLAUDE.md, "Every
  file is either read or refused"). Under R4.
  - *Check:* a test adds a `.md` file holding a NUL byte, and one that
    isn't UTF-8, and sees exit 2 and the file named.
- **F6.** An entry or record is written before 00:00 UTC and assembled,
  merged or read after it, when the UTC date has moved on. It keeps the
  UTC date on which it was written; a CHANGELOG.md entry is still not
  moved later (R2). Under R1 and R2.
  - *Check:* read R2's rule as built: it says the date is the one the
    entry was written on, in UTC, and isn't moved.

## Threat model

None: the change guards nothing. It is about records being read alike.
The check guards against honest slips in new text by maintainers and
Claude sessions, not against anyone setting out to get past it.

## Principles and rules touched

No principle of the website. CLAUDE.md's "Keeping the documents right"
(R1), whose opening count of its rules changes; "Lessons learned" (its
bullet on general lessons, R1); "Tracking work" (R2); the ground rule
"Review the lessons and rules regularly" (R2); "No code in documents",
which puts the check in a script (R4); `docs/this-repository.md` (R4);
`docs/reviewing/lessons-review.md` (R2); and spec 0012's R6 (R2).

## Design

R1's rule goes in "Keeping the documents right" as its fourth bullet,
so that it reaches every document and comment those rules already
cover, and is read with them. ISO 8601 is chosen because CHANGELOG.md,
branch names and spec dates already use its calendar date form, and its
`Z` form is the only one that reads the same everywhere and sorts as
text. R4's script reads `git diff --unified=0` against the merge base,
with the options CLAUDE.md's git lessons ask of a script that parses
git's output (colour off, names unquoted, renames off). No ADR: the
choice is a convention within one rule, which nothing else depends on
(CLAUDE.md, "Recording decisions", When one is needed).

## What it relies on

- **ISO 8601's calendar date and UTC time forms.** That `YYYY-MM-DD`
  and `YYYY-MM-DDThh:mmZ` (with or without seconds) are its forms for a
  calendar date and for a time in UTC. Relied on by R1. Evidence,
  2026-12-11: Python 3's `datetime.fromisoformat`, which reads ISO
  8601's extended forms, accepts `2026-12-10T05:39Z` as a time with an
  offset of zero (a run, Python 3.15.2).
- **git's diff of added lines.** That `git -c color.ui=never -c
  core.quotePath=false diff --no-color --unified=0 --no-renames
  <base>...<head> -- '*.md'` gives each added line with a `+` and the
  file it is in, and nothing of unchanged lines. Relied on by R4.
  Evidence, 2026-12-11: in a throwaway repository, a commit changing
  `b` to `b 13:05` and adding `c` gave the hunk `@@ -2 +2,2 @@` with
  `-b`, `+b 13:05` and `+c`, exit 0 (Apple Git 2.54.0).

## Files and documents affected

- `CLAUDE.md`: "Keeping the documents right" (R1), "Lessons learned"'s
  bullet (R1), "Tracking work" (R2), the ground rule "Review the lessons
  and rules regularly" (R2).
- `docs/this-repository.md`: "Keeping the documents right", naming the
  check (R4).
- `docs/reviewing/lessons-review.md` (R2).
- `CHANGELOG.md`'s opening (R2).
- `docs/specs/TEMPLATE.md` and `docs/decisions/TEMPLATE.md` (R3).
- `docs/lessons-evidence.md`: a row for R1's rule, and spec 0015 added
  to the rows of the rules R2 changes (CLAUDE.md, "Record every lesson
  learned", *How it goes in*).
- `scripts/check-dates.py`, new, and its tests in `scripts/tests/` (R4).
- In this pull request: `docs/specs/README.md` (this spec's row) and
  spec 0012's R6 (a pointer, R2).
- TODO.md and CHANGELOG.md, as fragments: T185's row removed by the
  build, and each pull request's entry.

## Test plan

- R1, R2, R3: read the built text against each point; the build's check
  of facts confirms each. For R2, the build first searches every
  tracked file, lines joined, for `time zone`, `own time`, `local time`
  and the zone names R4 lists, reads each place, and records the
  searches and what each found in its description.
- R4, F1, F3, F5: the script's tests, as R4's check lists, each seen to
  fail first for the reason it tests. Then the script run on the
  build's own branch against its base.
- F2, F4: confirmed by the check of facts on the first pull request
  that meets them; F6, by reading R2's rule.

## Rollout and rollback

Publishes nothing, needs no AWS access or setting. The build waits for
this spec's approval and for spec 0014's build, which changes
`docs/reviewing/` and the files in `scripts/` the build would otherwise
work beside, and whose one runner for the scripts' tests its new
script's tests join. Undone by reverting the build's commits; no date
already written changes, so nothing is lost.

## Open questions

1. Does the rule reach the website's own pages and data: the dates and
   times the pages show visitors, formatted in `America/Chicago` by
   `src/js/content.js`, `src/admin/admin.js` and
   `src/admin/admin-data.js`; the Lambdas' Central-day logic in
   `lambda/firedanger/` and `lambda/comms/`; and the dates in the
   content the board edits through the admin pages? Drafted as not:
   the rule covers dates and times we record as text, not what the site
   shows visitors or the data its code reads and writes.

## Follow-ups

None.
