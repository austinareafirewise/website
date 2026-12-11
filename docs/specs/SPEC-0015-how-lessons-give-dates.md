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
  - Answered by the maintainer on 2026-12-11, before the first review
    round:
    - The rule covers all three lesson files: CLAUDE.md's lessons and
      rules, the lessons in `docs/this-repository.md`, and the rows of
      `docs/lessons-evidence.md` (R1).
    - It applies to text written from the build on. The build rewrites
      no date or time already written, the npm lessons' "2026-12-10"
      included, though their quoted cutoff puts the run at 19:27
      Central on 2026-12-09 (a date in UTC); and the check must not fail
      on dates already there (R1, R3). Claude had recommended rewriting
      the existing lessons.
    - A time a source gives in UTC may be kept in UTC, written with `Z`
      (`2026-12-10T05:39Z`), keeping its UTC date (R1).
    - The rule covers a rule's dated notes too ("Until 2026-12-08 …",
      "(the maintainer, 2026-12-09)"), which are already plain dates
      (R1).
  - Claude's calls, 2026-12-11, from the builder check, open to review
    (the maintainer raised no objection to the first two, the zone, and
    the build's wait):
    - A time kept in UTC with `Z` keeps its UTC date inside it, since
      the `Z` makes it unambiguous; a date given on its own beside it (a
      lesson's "(tool, date)") follows R1's first point (R1).
    - R3's check is a tracked script with tests, as CLAUDE.md's "No
      code in documents" and spec 0014 ask of every check the work runs.
      Since the rule applies only from the build on, it reads only the
      lines a pull request adds to the three files, compared with its
      base, and lists every candidate with file and line; the pull
      request's description names each listed line that is outside the
      rule, with the reason (R3).
    - The pull request's session runs it before asking for approval,
      on any pull request that adds lines to the three files, as the
      rule in CLAUDE.md says; `docs/this-repository.md` names the
      script, since the general rule names none (R1, R2, R3).
    - A relative date ("the evening before") is outside R1 when the date
      it hangs on is given beside it (R1).
    - A lesson or row moved from one of the three files to another, or
      within one, keeps its dates as written: moving isn't writing (F2).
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

- **G1.** Every date and time written in a lesson or rule from the build
  on can be read the same way by any reader, and put in order with any
  other, without guessing its zone.
- **G2.** A lesson's dates match CHANGELOG.md's, so one day is written
  the same in both.
- **G3.** Where a date belongs to UTC rather than to the maintainer's
  clock (a cutoff, a source's own UTC date), the text says so.

## Non-goals

- Rewriting any date or time already written in the lesson files (the
  maintainer, 2026-12-11): the rule applies to text written from the
  build on.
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
  learned" says how a lesson or rule in CLAUDE.md, in the file it
  imports, or in the evidence file's rows gives a date or a time, a
  rule's dated notes included ("Until <date> …", "(the maintainer,
  <date>)"), and its bullet on general lessons ("with the tool version
  and date that show it") points to that rule rather than restating it:
  - a date is a plain ISO 8601 calendar date, `YYYY-MM-DD`, in the
    maintainer's own time zone, as CHANGELOG.md's dates are; a date
    read from a time given in another zone (a UTC timestamp, say) is
    the date that time falls on in the maintainer's zone;
  - where the order within a day matters, a time of day is given in
    ISO 8601 form with its date and its offset from UTC
    (`2026-12-11T03:27-06:00`), so that it can be compared with any
    other; a time a source gives in UTC may be kept in UTC, written
    with `Z` (`2026-12-10T05:39Z`), and keeps its UTC date inside it;
  - a date that belongs to UTC rather than to the maintainer's clock
    (the date that defines a cutoff, or the only date a source gives,
    in UTC, with no time to convert) is written `YYYY-MM-DD` followed
    by "UTC", saying so;
  - text quoted from a tool, a page or a person (in quotation marks or
    a code span), an elapsed time (a time so far, `1:13`), a version
    number, and a relative date whose date is given beside it ("the
    evening before") are outside the rule;
  - it applies to text written from the build of this rule on: dates
    and times written before are left as they are, and a lesson or row
    moved keeps its dates as written;
  - a pull request that adds lines to those files runs the check
    `docs/this-repository.md` names (R3) before approval is asked, and
    its description names each line the check lists that is outside the
    rule, with the reason.

  The rule is general, so it names no zone and no script;
  `docs/this-repository.md` names both (R2).
  - *Check:* read CLAUDE.md's "Lessons learned": it states each of the
    six points above and which texts it covers, and the bullet on
    general lessons points to it. Seen in the repository as the pull
    request that builds it leaves it.
- **R2. The zone and the check, named once.** `docs/this-repository.md`,
  in its "Lessons learned" section, says which time zone is "the
  maintainer's own time zone" for this repository: US Central time
  (`America/Chicago`), UTC−06:00 in winter and UTC−05:00 while daylight
  saving time is in force; and names R3's script as the check R1 asks
  for, with when to run it and what a pass means.
  - *Check:* read `docs/this-repository.md`'s "Lessons learned": it
    names the zone, both offsets and the script. Seen in the repository
    as the pull request that builds it leaves it.
- **R3. A check of the dates a pull request adds.** A tracked script
  with tests, `scripts/check-lesson-dates.py`, given a base commit,
  reads the lines the branch adds to CLAUDE.md,
  `docs/this-repository.md` and `docs/lessons-evidence.md` since its
  merge base with that commit, and lists, with file and line, each
  added line that holds a time of day not in ISO 8601 form with an
  offset or `Z`, or a short date (`12-09`). It exits 0 when it has
  read the added lines (none added is a pass, saying so), 1 when it
  lists anything, and 2 when it couldn't look. It reads nothing but
  added lines, so a date already in the files never makes it fail. It
  can't tell a quotation, a code span or an elapsed time from a time of
  day by form alone, so a listed line outside the rule is named in the
  pull request's description, with the reason, and the check of facts
  confirms each.
  - *Check:* its tests, each seen to fail first for the reason it
    tests, show it listing an added line of each form it must catch (a
    time with "Central", a bare `13:05`, a `12-09`); not listing an
    added line that follows R1 (`2026-12-11T03:27-06:00`,
    `2026-12-10T05:39Z`, `2026-12-08`, `2026-12-02 UTC`); not listing a
    line of any form already in the base; exiting 0, saying so, when
    nothing is added; and F1's and F3's cases exiting 2. Run on the
    build's own branch, it exits 0 or lists only lines the build's
    description names. Seen in the repository as the pull request that
    builds it leaves it; that the rule is followed, only after the
    merge, in the next pull request that adds a lesson, whose
    description records the script's result.

## Failure cases

- **F1.** The base commit given to R3's script doesn't resolve, or has
  no merge base with the branch. It exits 2, naming the base, and lists
  nothing as clean, rather than reading an empty diff as a pass. Under
  R3.
  - *Check:* a test gives it a base that doesn't exist, and one with no
    common history, and sees exit 2.
- **F2.** A lesson or row is moved, to another of the three files or
  within one, so its old dates show as added lines. The script lists
  them as it lists any added line; the pull request's description names
  each as moved, keeping its dates as written, and the check of facts
  confirms the lines were in the base. Under R1 and R3.
  - *Check:* R3's check covers the listing; the description's naming is
    confirmed by the check of facts.
- **F3.** One of the three files is missing or unreadable at the head,
  or git fails while the script reads the diff. It exits 2, naming the
  file or the command and the error's type, and lists nothing as clean.
  Under R3.
  - *Check:* a test runs it with a file missing, and with git failing,
    and sees exit 2 and the file or command named.
- **F4.** A lesson quotes a tool's output that holds a date or time in
  another form (npm's "12/2/2026, 7:27:11 PM"). It is left as quoted;
  the lesson's own text around it follows R1. Under R1 and R3.
  - *Check:* when R3's script lists the quotation's line, the pull
    request's description names it as a quotation, and the check of
    facts confirms it.

## Threat model

None: the change guards nothing. It is about records being read alike.
The check guards against honest slips in new text, not against anyone
setting out to get past it.

## Principles and rules touched

No principle of the website. CLAUDE.md's "Lessons learned" (its bullet
on general lessons, R1), its ground rule "Record every lesson learned",
whose new lessons follow R1, and "Tracking work", whose rule for
CHANGELOG.md's dates R1 points to as its model; "No code in documents"
in "Keeping the documents right", which puts the check in a script
(R3); `docs/this-repository.md` (R2); and `docs/lessons-evidence.md`,
whose new rows follow R1.

## Design

R1's rule goes in "Lessons learned" beside the bullet on general lessons,
as one short paragraph or bullet list, so that the rule for where a
lesson goes and the rule for how it is dated are read together. R2's
lines go in `docs/this-repository.md`'s "Lessons learned" section, which
holds what is particular to this repository about its lessons. ISO 8601
is chosen because CHANGELOG.md, branch names and spec dates already use
its calendar date form, and its offset form is the only one that sorts
and compares without knowing a zone's name. R3's script reads `git diff`
against the merge base, with the options CLAUDE.md's git lessons ask of
a script that parses git's output (colour off, names unquoted). No ADR:
the choice is a convention within one rule, which nothing else depends
on (CLAUDE.md, "Recording decisions", When one is needed).

## What it relies on

- **ISO 8601's calendar date and time-with-offset forms.** That
  `YYYY-MM-DD`, `YYYY-MM-DDThh:mm±hh:mm` and `YYYY-MM-DDThh:mmZ` are its
  forms for a calendar date and for a local time with its offset from
  UTC. Relied on by R1. Evidence, 2026-12-11: Python 3's
  `datetime.fromisoformat`, which reads ISO 8601's extended forms,
  accepts `2026-12-11T03:27-06:00` and `2026-12-10T05:39Z` as aware
  times (a run, Python 3.15.2).
- **The IANA zone `America/Chicago`.** That it is UTC−06:00 in winter
  and UTC−05:00 in daylight saving time. Relied on by R1 and R2.
  Evidence, 2026-12-11: `zoneinfo.ZoneInfo("America/Chicago")` gives
  offsets of −6 hours on 2026-12-11 and −5 hours on 2026-07-01 (a run,
  Python 3.15.2).

## Files and documents affected

- `CLAUDE.md`: "Lessons learned" (R1).
- `docs/this-repository.md`: "Lessons learned" (R2).
- `docs/lessons-evidence.md`: spec 0015 added to the row "Lessons
  learned (its introduction)" for R1's rule (CLAUDE.md, "Record every
  lesson learned", *How it goes in*: a rule a spec sets has its row).
- `scripts/check-lesson-dates.py`, new, and its tests in
  `scripts/tests/` (R3, F1, F3).
- `docs/specs/README.md`: this spec's row.
- TODO.md and CHANGELOG.md, as fragments: T185's row removed by the
  build, and each pull request's entry.

## Test plan

- R1, R2: read the built text against each point; the build's check of
  facts confirms each.
- R3, F1, F3: the script's tests, as R3's check lists, each seen to
  fail first for the reason it tests. Then the script run on the
  build's own branch against its base.
- F2, F4: confirmed by the check of facts on the first pull request
  that meets them.

## Rollout and rollback

Publishes nothing, needs no AWS access or setting. The build waits for
this spec's approval and for spec 0014's build, whose one runner for the
scripts' tests its new script's tests join, and which changes files in
`scripts/` the build would otherwise work beside. Undone by reverting
the build's commits; no date already written changes, so nothing is
lost.

## Open questions

None.

## Follow-ups

None.
