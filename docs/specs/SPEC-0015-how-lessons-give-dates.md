# Spec 0015: Say how a lesson gives its dates and times

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-11, during #53 (TODO.md,
  T185)
- **Decisions** (each with who made it and when):
  - This spec covers T185 alone. T155, which asks for CLAUDE.md's
    "Clear items together" to be brought into line with ADR 0021, needs
    no spec of its own: spec 0005's amended R1 already sets its rule,
    as the maintainer decided on 2026-12-09, and it is built against
    that requirement in an implementation pull request (the maintainer,
    2026-12-11, choosing Claude's recommendation).
  - Claude's calls, 2026-12-11, from the builder check (open to review):
    - A time kept in UTC with `Z` keeps its UTC date inside it, since
      the offset makes it unambiguous; a date given on its own beside
      it (a lesson's "(tool, date)") follows R1's first point and is
      converted (R1, F2).
    - R3's check is a tracked script with tests, as CLAUDE.md's "No
      code in documents" and spec 0014 ask of every check the work
      runs; it lists every candidate it finds, with file and line, and
      the build's description names each candidate left with the reason
      it is outside the rule (R3).
    - Where a time's zone isn't stated, "its evidence" is the lesson's
      own text, its row in `docs/lessons-evidence.md` and the commit
      that added it (its timestamp carries an offset); transcripts
      aren't searched (R3, F1).
    - A relative date ("the evening before") is outside R1 when the date
      it hangs on is given beside it, and is otherwise listed under F1
      (R1, F1).
    - Where a lesson's text shows a date belongs to UTC (a cutoff's
      date), R3 adds "UTC" after it, and a short UTC date (`12-09 in
      UTC`) becomes a full one with the label (R3).
    - R1's rule, set in "Lessons learned"'s introduction, goes into the
      introduction's existing evidence row, "Lessons learned (its
      introduction)", rather than a new one (Files affected).

## Problem

CLAUDE.md's "Lessons learned" says a general lesson goes in CLAUDE.md
"with the tool version and date that show it", and nothing anywhere says
how that date is written, in which time zone, or how a time of day is
given. The lessons written so far use several forms at once: a plain
date (`2026-12-08`); a time with a zone name in words ("at 18:35 Central
on 2026-12-08", "at 03:27 Central"); a time in UTC written two ways
("02:17:03 UTC", "05:39Z"); a time with no zone at all ("stamped its
state file 13:05, 13:10 and 13:18 while the clock read 13:02 to
13:04"); and a short date ("from 18:00 Central on 12-09"). A reader
can't always tell which day a lesson means, since a time of day in UTC
falls on the next day by the maintainer's clock from 18:00 Central on,
and a time with no zone can't be put in order with one that has one.

CHANGELOG.md's dates, by contrast, have a rule: each entry goes "under
the date it is written, in the maintainer's own time zone as the commits
record it" (CLAUDE.md, "Tracking work"). And one lesson already shows
why a date's zone matters: the seven-day cutoff for new releases is
defined by the UTC date, which moves at midnight UTC, not at local
midnight (CLAUDE.md, "Other scanners", the lesson that starts "A cutoff
defined by the UTC date").

## Goals

- **G1.** Every date and time in a lesson or rule can be read the same
  way by any reader, and put in order with any other, without guessing
  its zone.
- **G2.** A lesson's dates match CHANGELOG.md's, so one day is written
  the same in both.
- **G3.** Where a date belongs to UTC rather than to the maintainer's
  clock (a cutoff, a source's own UTC date), the text says so.

## Non-goals

- Changing CHANGELOG.md's dates, or any record of what was true at an
  earlier date: they already follow their own rule.
- Changing how the progress table's `Clock` column or a report's "time
  so far" is written (CLAUDE.md, "Dividing the work"): a time so far
  (1:13) is an elapsed time, not a time of day.
- Changing text quoted from a tool, a page or a person: a quotation is
  kept as it was given ("with a date before 12/2/2026, 7:27:11 PM").
- Dates in specs, ADRs, TODO.md and other documents beyond the lesson
  files: each already follows the date form its own template or rule
  gives.

## Requirements

- **R1. The rule for dates and times in lessons.** CLAUDE.md's "Lessons
  learned" says how a lesson or rule gives a date or a time, and its
  bullet on general lessons ("with the tool version and date that show
  it") points to that rule rather than restating it:
  - a date is a plain ISO 8601 calendar date, `YYYY-MM-DD`, in the
    maintainer's own time zone, as CHANGELOG.md's dates are; a date
    read from a time given in another zone (a UTC timestamp, say) is
    the date that time falls on in the maintainer's zone;
  - where the order within a day matters, a time of day is given in
    ISO 8601 form with its date and its offset from UTC
    (`2026-12-11T03:27-06:00`), so that it can be compared with any
    other; a time a source gives in UTC may be kept in UTC, written
    with `Z` (`2026-12-10T05:39Z`);
  - a date that belongs to UTC rather than to the maintainer's clock
    (the date that defines a cutoff, or the only date a source gives,
    in UTC, with no time to convert) is written `YYYY-MM-DD` followed
    by "UTC", saying so;
  - a time given in UTC with `Z` keeps its UTC date inside it, while a
    date given on its own beside it follows the first point;
  - text quoted from a tool, a page or a person (in quotation marks or
    a code span), an elapsed time (a time so far, `1:13`), a version
    number, and a relative date whose date is given beside it ("the
    evening before") are outside the rule.

  The rule is general, so it names no zone; `docs/this-repository.md`
  names the maintainer's zone (R2).
  - *Check:* read CLAUDE.md's "Lessons learned": it states each of the
    five points above, and the bullet on general lessons points to it.
    Seen in the repository as the pull request that builds it leaves
    it.
- **R2. The maintainer's zone, named once.** `docs/this-repository.md`
  says which time zone is "the maintainer's own time zone" for this
  repository: US Central time (`America/Chicago`), UTC−06:00 in winter
  and UTC−05:00 while daylight saving time is in force.
  - *Check:* read `docs/this-repository.md`: it names the zone and both
    offsets, in a section that CLAUDE.md's rule (R1) can be read beside.
    Seen in the repository as the pull request that builds it leaves
    it.
- **R3. Existing lessons brought into line.** The pull request that
  builds this spec rewrites every date and time of day in the lessons
  and rules of CLAUDE.md and `docs/this-repository.md`, and in the rows
  of `docs/lessons-evidence.md`, that doesn't follow R1, keeping what it
  says: a time with a zone in words becomes ISO 8601 with its offset; a
  time with no zone is given the zone it was read in, where the lesson's
  own text, its evidence row or the commit that added it shows which,
  and otherwise is reported to the maintainer rather than guessed (F1);
  a short date (`12-09`) becomes a full one; a UTC time keeps UTC; a
  date the lesson's text shows to belong to UTC gains "UTC"; and a
  plain date that the lesson's own text (a time or a quotation beside
  it) shows was taken from a UTC time is converted (F2). Plain dates
  whose text shows nothing of their origin are left as they are: the
  build doesn't trace each one through the history. A record of an
  earlier date is rewritten only in its form, never in what it says.
  Each such rewrite is in the build's own commit, not a lesson commit,
  since it records nothing new.
  - *Check:* a tracked script with tests, `scripts/check-lesson-dates.py`,
    reads the three files and lists, with file and line, every time of
    day not in ISO 8601 form with an offset or `Z` and every short
    date; it exits 0 when it has read all three, 1 when it lists
    anything, and 2 when it couldn't look (a file missing or
    unreadable). Its tests show it listing a sample of each form it
    must catch (a time with "Central", a bare `13:05`, a `12-09`) and
    not listing a sample that follows R1 (`2026-12-11T03:27-06:00`,
    `2026-12-10T05:39Z`, `2026-12-08`). It can't tell a quotation, a
    code span or an elapsed time from a time of day by form alone, so
    after the rewrite each line it still lists is named in the build's
    description with the reason it is outside the rule, and the check of
    facts confirms each; a pass is that every listed line is so named
    and nothing else is listed. The build's description also lists each
    rewrite, as before and after. Seen in the repository as the pull
    request that builds it leaves it.

## Failure cases

- **F1.** A time of day in an existing lesson has no zone, and neither
  the lesson's own text, its evidence row nor the commit that added it
  shows which zone it was read in; or a relative date hangs on no date
  given beside it. The
  build doesn't guess: it lists the time for the maintainer, who
  decides, and the time stays as it is until then. Under R3.
  - *Check:* the build's description lists every such time and the
    maintainer's answer for each.
- **F2.** A plain date in an existing lesson was taken from a UTC time,
  as the lesson's own text shows (a time or a quotation beside it), and
  falls on the next day by the maintainer's clock (a UTC time from
  00:00 to 05:59, or to 04:59 in summer): the npm lessons dated
  "2026-12-10", whose quoted cutoff puts the run at 19:27 Central on
  2026-12-09, are one. The build gives the date that time falls on in
  the maintainer's zone, and says so in its description, since the
  lesson's date then changes. A time kept with `Z` keeps its own UTC
  date. Under R1 and R3.
  - *Check:* R3's list of rewrites shows each such date with the time
    or quotation that shows its origin, and the converted date.
- **F3.** A lesson quotes a tool's output that holds a date or time in
  another form (npm's "12/2/2026, 7:27:11 PM"). It is left as quoted;
  the lesson's own text around it follows R1. Under R1.
  - *Check:* if R3's script lists the quotation's line, the build's
    description names it as a quotation, and the check of facts
    confirms it.
- **F4.** R3's script can't read one of the three files (missing,
  unreadable, not UTF-8). It exits 2, naming the file and the error's
  type, and lists nothing as clean. Under R3.
  - *Check:* a test runs it with each file missing, and with one
    unreadable, and sees exit 2 and the file named.

## Threat model

None: the change guards nothing. It is about records being read alike.

## Principles and rules touched

No principle of the website. CLAUDE.md's "Lessons learned" (its bullet
on general lessons, R1), its ground rule "Record every lesson learned",
whose lessons now follow R1, and "Tracking work", whose rule for
CHANGELOG.md's dates R1 points to as its model; `docs/this-repository.md`
(R2); and `docs/lessons-evidence.md`, whose rows follow R1 (R3).

## Design

R1's rule goes in "Lessons learned" beside the bullet on general lessons,
as one short paragraph or bullet list, so that the rule for where a
lesson goes and the rule for how it is dated are read together. R2's
line goes in `docs/this-repository.md`'s "Lessons learned" section, which
holds what is particular to this repository about its lessons. ISO 8601
is chosen because CHANGELOG.md, branch names and spec dates already use
its calendar date form, and its offset form is the only one that sorts
and compares without knowing a zone's name. No ADR: the choice is a
convention within one rule, which nothing else depends on (CLAUDE.md,
"Recording decisions", When one is needed).

## What it relies on

- **ISO 8601's calendar date and time-with-offset forms.** That
  `YYYY-MM-DD`, `YYYY-MM-DDThh:mm±hh:mm` and `YYYY-MM-DDThh:mmZ` are its
  forms for a calendar date and for a local time with its offset from
  UTC. Relied on by R1. Evidence, 2026-12-11: Python 3's
  `datetime.fromisoformat`, which reads ISO 8601's extended forms,
  accepts `2026-12-11T03:27-06:00` and `2026-12-10T05:39Z` as aware
  times (a run, Python 3.15.2).
- **The IANA zone `America/Chicago`.** That it is UTC−06:00 in winter
  and UTC−05:00 in daylight saving time. Relied on by R2 and F2.
  Evidence, 2026-12-11: `zoneinfo.ZoneInfo("America/Chicago")` gives
  offsets of −6 hours on 2026-12-11 and −5 hours on 2026-07-01 (a run,
  Python 3.15.2).

## Files and documents affected

- `CLAUDE.md`: "Lessons learned" (R1), and the dates and times in its
  lessons and rules (R3).
- `docs/this-repository.md`: "Lessons learned" (R2), and the dates and
  times in its lessons (R3).
- `docs/lessons-evidence.md`: the rows' dates and times (R3), and spec
  0015 added to the row "Lessons learned (its introduction)" for R1's
  rule (CLAUDE.md, "Record every lesson learned", *How it goes in*: a
  rule a spec sets has its row).
- `scripts/check-lesson-dates.py`, new, and its tests in
  `scripts/tests/` (R3, F4).
- `docs/specs/README.md`: this spec's row.
- TODO.md and CHANGELOG.md, as fragments: T185's row removed by the
  build, and each pull request's entry.

## Test plan

- R1, R2: read the built text against each point; the build's check of
  facts confirms each.
- R3: the script's tests, each seen to fail first for the reason it
  tests: one sample of each form it must catch listed, each sample that
  follows R1 not listed, and F4's cases exiting 2. Then the script run
  over the three files before the rewrite, listing what it finds, and
  after, listing only lines the description names as outside the rule
  or under F1.

## Rollout and rollback

Publishes nothing, needs no AWS access or setting. The build waits for
this spec's approval and for spec 0014's build, whose one runner for the
scripts' tests its new script's tests join, and which changes files in
`scripts/` the build would otherwise work beside. Undone by reverting the build's commits; the
rewritten dates say the same as before, so nothing is lost.

## Open questions

1. Does R1's rule cover the lessons in `docs/this-repository.md` and the
   evidence file's rows, as R3 assumes, or only CLAUDE.md's general
   lessons, as T185's row says ("a lesson")?
2. Should R3 rewrite the existing lessons now, in the build, or should
   the rule apply only to dates and times written from now on? And if
   now, is it enough to convert only the plain dates whose own text
   shows they came from a UTC time (as drafted), leaving the others
   untraced, or should the build trace every plain date's origin
   through the history (about 390 dated lines)?
3. For a time a source gives in UTC, should R1 allow keeping it in UTC
   (`2026-12-10T05:39Z`), as drafted, or require the maintainer's zone
   (`2026-12-09T23:39-06:00`) everywhere but a cutoff?
4. Should the rule also reach the dated notes of retired practices in
   the rules ("Until 2026-12-08 …") and a rule's "(the maintainer,
   <date>)", as drafted, since they are already plain dates and need no
   rewrite, or name only lessons?

## Follow-ups

None.
