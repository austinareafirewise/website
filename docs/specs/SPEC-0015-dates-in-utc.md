# Spec 0015: Write every date and time the repository records in UTC, in ISO 8601

- **Status:** approved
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
  - The website's own dates stay in US Central for now: the rule covers
    dates and times we record as text, not what the site shows its
    visitors or the data its code reads and writes (the maintainer,
    2026-12-11T22:45Z, answering this draft's open question: "For now, I
    think the website can stay in US/Central, but we should allow for
    the possibility in the future that a user might want to choose their
    own timezone and their own date/time format. We're not doing that
    yet, but we might in the future."). That possibility is TODO.md,
    T197.
  - After review round 3, the rounds' stop rule was hit (the count of
    verified findings didn't fall: 3, then 3). The maintainer chose, on
    2026-12-11, to have R4 name the forms the check catches and lets
    pass by example, leaving the exact patterns to the build, whose
    tests settle their edges, and to run round 4 on the shorter spec, as
    the lessons "Don't decide by parsing a language you can only guess
    at" and "Point to a rule where it is set" advise.
  - From review round 4 (Claude's, 2026-12-11, open to review): R1 has
    "today" taken from the UTC clock, and G3, R4 and a new F9 say the
    check can't tell a local date from a UTC one when both are written
    `YYYY-MM-DD`; and the script passes `--no-relative`, which a user's
    `diff.relative` otherwise defeats (F8).
  - From review round 5 (Claude's, 2026-12-11, open to review): docs/08's
    branch-name pattern joins R2, the lessons review's "last reviewed"
    placeholders join R3, and R2's search adds `YYYY-MM-DD`; and F9's
    comparison names the commit that first added the entry's fragment,
    by its UTC author date, an assembly on a later day being no
    mismatch.
  - After review round 6, two stop rules applied (five rounds had run,
    and the count of verified findings rose from 2 to 3). The maintainer
    chose, on 2026-12-11, to make round 6's three fixes and go to the
    check of facts without a seventh round. The fixes: CLAUDE.md states
    the rule in general terms, and `docs/this-repository.md` names the
    site's exception (R1); R4 catches an ISO date and time with no zone,
    with a space for the `T`, or with ` UTC` for `Z`; and R4 adds F9's
    comparison to `docs/reviewing/fact-check.md` (R4, F9).
  - Claude's calls, 2026-12-11, open to review (the maintainer raised no
    objection to the first two, nor to the boundaries for third-party
    copies, quotations and git's own dates):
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
      dates as written: moving isn't writing (R1, F2). So does other
      text kept from what was written before (lines re-wrapped, the
      untouched part of an edited line, a fragment's `found:` line),
      from review round 1 (R1, F2).
    - From review round 1: the rule forbids a local zone for a date or
      time that records when something happened, was written, decided
      or run; text outside `src/` that describes the site's own times
      (its design documents' "Central time", texts' quiet hours) or
      names a zone without a date or time is outside it, since the
      maintainer kept the site's times in US Central (R1). The check
      runs on the head approval is asked for, and again after any later
      push, and prints the commit it read (R1, R4). Its git command
      keeps a user's configuration from changing what git prints, and
      matches `.md` in any case by pathspec magic (F7, What it relies
      on).
    - From review round 2: R4's time pattern takes a one- or two-digit
      hour, and its tests add the forms the Problem names (a bare
      `05:39Z`, `02:17:03 UTC`, `3:27 Central`, `11 Dec 2026`); a merge
      of `main` under the merge lock needs no new run of the check when
      the approval check passes (R1, R4); and R2's search adds a time
      followed by a zone's bare name, each pattern shown on any tracked
      file that holds it (R2).
    - From review round 3: the script reads from the top of the checkout
      wherever it runs (F8); R4's time pattern takes `am` and `pm` forms
      too, and R2's search with it; and R1's check names the passages a
      fourth rule would otherwise leave false (the opening's exception,
      the sentence on comments, and `docs/this-repository.md`'s count
      and training pages).
    - The rules that name the maintainer's own time zone for a committed
      record are brought into line (R2), and the spec and ADR templates'
      date placeholders say the date is the UTC date (R3).
    - The rule goes in CLAUDE.md's "Keeping the documents right", as a
      fourth rule beside the three it has, titled **Dates and times in
      UTC**, since it applies to every document and comment those rules
      cover, and "Lessons learned"'s "tool version and date that show
      it" points to it (R1).
  - Claude's calls, 2026-12-11, from the second builder check, run on
    the draft as widened (open to review):
    - The check of facts can't read a pull request's description, so
      the session copies the script's output, and the reason it gives
      for each listed line, into the check of facts' brief:
      `docs/reviewing/fact-check.md` gains a placeholder for them, as
      round briefs carry the search table (R4).
    - `.github/pull_request_template.md` gains a short section for the
      script's result and the lines named, so the step shows where
      every description starts (R1, R4).
    - The board's training pages under `src/admin/training/` are part of
      the site, whose dates the maintainer kept in US Central, so the
      rule and the check leave `src/` out (R1, R4).
    - The date in a branch name is the UTC date the branch is started
      on: it is committed, for a while, as the name of the pull request's
      `changes/<branch description>/` folder. `docs/this-repository.md`'s
      **Branch names** says so (R2).
    - The session passes `origin/main`, fetched just before, as the
      base, and the script reads the committed `HEAD`; uncommitted
      changes aren't read, and it says so when there are any (R4).
    - R2's check is the build's own search, recorded as a table in its
      description, as "Writing one" asks of a spec's search, and run
      with lines joined over every tracked text file outside the
      third-party copies; it is a one-off record, not a lasting check,
      so it needs no script of its own (R2).
    - A zone is caught when it is named as a zone ("Central time",
      "CDT") or follows a time, so that "central" or "Pacific" in prose
      isn't listed (R4).
    - `docs/lessons-evidence.md` gains rows for the two rules that have
      none ("Dates and times in UTC", and "When an item is done"), and
      spec 0015 is added to the rows for "Review the lessons and rules
      regularly" and "Lessons learned (its introduction)" (Files
      affected).
    - Markdown files are matched whatever the case of `.md` (R4).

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
- **G3.** A slip in new text that shows in its form (a local time, a
  zone, a date not in ISO 8601 form) is caught before approval, without
  failing on what was written before. A local date already written in
  ISO 8601 form can't be told from a UTC one by its form, so R1 says
  where to take the date from (F9).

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
- The website's own dates: what the pages show visitors, the board's
  training pages, and the data the site's code reads and writes stay in
  US Central for now (the maintainer, 2026-12-11). Letting a visitor
  choose their own zone and format is TODO.md, T197.

## Requirements

- **R1. The rule.** CLAUDE.md's "Keeping the documents right" gains a
  fourth rule, for every date and time written into committed text: the
  documents those rules cover, code comments, CHANGELOG.md, TODO.md,
  specs, ADRs, the lesson files and their evidence rows, rules' dated
  notes ("Until <date> …", "(the maintainer, <date>)"), and commit
  messages. It says:
  - a date is an ISO 8601 calendar date, `YYYY-MM-DD`, and is the UTC
    date: a date read from a time given in another zone is the date that
    time falls on in UTC, and "today" is taken from the UTC clock (`date
    -u`), never from the local clock or a session's own idea of the
    date, which part from the UTC date every evening in the Americas;
  - a time of day, where one is given, is in ISO 8601 form with its date
    and `Z` (`2026-12-11T22:41Z`, or with seconds,
    `2026-12-11T22:41:05Z`); a date or time that records when something
    happened, was written, decided or run is never given in a local
    zone, with a local offset, or with a zone's name;
  - outside the rule are text quoted from a tool, a page or a person (in
    quotation marks or a code span), kept as given; an elapsed time (a
    time so far, `1:13`); a version number; a relative date whose date
    is given beside it ("the evening before"); git's own author and
    committer dates; third-party text kept exactly as published; a
    product's own displayed times and the data its code reads and
    writes, where `docs/this-repository.md` names them; text that
    describes a product's own times rather than recording a date (the
    zone a form is filled in, a quiet hour); and text that names a zone
    without giving a date or time;
  - short-lived local files outside the repository (progress tables,
    dashboards, watcher lines and the like) may give a plain local
    `hh:mm` or `hh:mm:ss`;
  - it applies to text written from its build on: what was written
    before stays as it is, and so does text kept from it, as written: a
    passage moved, lines re-wrapped, the untouched part of an edited
    line, or a TODO.md row repeated as a fragment's `found:` line;
  - a pull request that adds lines to tracked Markdown files runs the
    check `docs/this-repository.md` names (R4) on the head its final
    check of facts reads and approval is asked for, and again after any
    later push of its own; its description records the commit the check
    read, and names each line the check lists that is outside the rule,
    with the reason. A merge of `main` made under the merge lock, after
    approval, doesn't need it again when the fragments script's approval
    check passes, since that check shows the lines the pull request adds
    are unchanged (CLAUDE.md, "Merging").

  CLAUDE.md states the rule in general terms, without this repository's
  paths, zone or TODO.md numbers, as its ground rule "Record every
  lesson learned" asks (*Which file*). `docs/this-repository.md`'s
  "Keeping the documents right" names the particulars: the website's
  pages and data under `src/` and `lambda/`, the board's training pages
  under `src/admin/training/` among them, stay in US Central for now
  (the maintainer, 2026-12-11; TODO.md, T197), as do its design
  documents' descriptions of the site's times (`docs/06-cms-design.md`'s
  "Times are entered in Central time", `docs/07-members-and-communications-design.md`'s
  quiet hours).

  The rule says why, in a line: a date and time in UTC reads the same
  to everyone and orders against any other, where a local one depends
  on whose zone and the time of year. As "When a practice is retired"
  asks, it says what was done before and why it changed. "Lessons
  learned"'s bullet on general lessons ("with the tool version and date
  that show it") points to the rule rather than restating it.
  - *Check:* read CLAUDE.md's "Keeping the documents right": it states
    each of the six points above, which texts the rule covers, why, and
    the retired practice, in general terms, naming none of this
    repository's paths, zone or TODO.md numbers; its opening says it has
    four rules, and that the date rule leaves out what
    `docs/this-repository.md` names as well as third-party text; "No code
    in documents"'s sentence on comments names the rules that apply to a
    comment, the date rule among them; `docs/this-repository.md`'s
    "Keeping the documents right" counts four rules and names `src/`,
    `lambda/`, the training pages, the design documents' descriptions,
    US Central and T197, as above; and "Lessons learned"'s bullet points
    to it. Seen in the repository as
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
  - `docs/this-repository.md`'s **Branch names**, and the same pattern
    in `docs/08-making-changes.md`'s passage on naming a branch: the
    date in a branch name is the UTC date the branch is started on;
  - any other rule the build's search finds (Test plan) that names the
    maintainer's own time zone, a local time, or a zone name for a
    committed record.

  Spec 0012's R6, which sets the review's month by the maintainer's own
  time zone, points to this spec, in this pull request (CLAUDE.md,
  "Writing one").
  - *Check:* the build's search (Test plan), run again after the
    build, with lines joined, over every tracked text file outside the
    third-party copies, `src/` and `lambda/`, finds no rule that dates a
    committed record by a local zone, outside notes of the retired
    practice and quotations; each pattern is first shown to match a
    line known to hold one, in any tracked file (for the time with a
    zone's name, CLAUDE.md's "03:27 Central"). Its table, before and after, is in the build's description.
    Seen in the repository as the pull request that builds it leaves
    it.
- **R3. The templates.** `docs/specs/TEMPLATE.md`'s "Asked for by"
  placeholder, `docs/decisions/TEMPLATE.md`'s `date:` field, and the
  "Last reviewed" and "Tool lessons last reviewed" placeholders in
  `docs/reviewing/lessons-review.md` say the date is the UTC date.
  - *Check:* read the three files. Seen in the repository as the pull
    request that builds it leaves it.
- **R4. A check of the dates a pull request adds.** A tracked script
  with tests, `scripts/check-dates.py`, given a base commit (the session
  passes `origin/main`, fetched just before), reads the lines the
  committed `HEAD` adds to tracked Markdown files (`.md` in any case)
  since its merge base with that commit, from the top of the checkout
  wherever it is run from, outside `.claude/skills/`, `vendor/claude/`
  and `src/`, and lists, with file and line, each added line that holds
  a date or time whose form breaks R1. It can't tell a local date from a
  UTC one when both are written `YYYY-MM-DD` (F9). The exact patterns are the
  build's, settled by its tests (the maintainer, 2026-12-11); the forms
  are these, by example:
  - *caught:* a bare time of day (`13:05`, `05:39Z` with no date,
    `02:17:03 UTC`); a time with a one-digit hour (`3:27`); a time
    with `am` or `pm`, with or without minutes, a space or dots (`6pm`,
    `9 PM`, `8 a.m.`, `7:27:11 PM`); a time with a zone's bare name
    (`3:27 Central`, `6pm Central`); a zone named as a zone (`Central
    time`, `CDT`, `CST`); an ISO 8601 date and time with a numeric
    offset (`2026-12-11T16:41-06:00`); an ISO 8601 date and time with
    no zone designator (`2026-12-11T16:41`); a date and time with a space
    for the `T` (`2026-12-11 22:41Z`); a date and time followed by ` UTC`
    instead of `Z` (`2026-12-11T22:41 UTC`); and a date not in `YYYY-MM-DD`
    form: short (`12-09`), with slashes (`12/9/2026`), or written out
    (`December 11`, `11 Dec 2026`);
  - *let pass:* an ISO 8601 date (`2026-12-08`), and an ISO 8601 date
    and time ending in `Z` (`2026-12-11T22:41Z`,
    `2026-12-11T22:41:05Z`); and prose that only names a direction or a
    place (`central Texas`, `the Pacific`).

  It exits 0 when it has read the added lines (none added is a pass,
  saying so), 1 when it lists anything, and 2 when it couldn't look.
  Uncommitted changes aren't read; when there are any, it says so. It
  prints the commit it read as its head, so a result can be matched to
  the head approval is asked for. It reads nothing but added lines, so
  text already in the files never makes it fail. It can't tell a
  quotation, a code span or an elapsed time from a time of day by form
  alone, so a listed line outside the rule is named in the pull
  request's description, with the reason, in the section
  `.github/pull_request_template.md` gains for the script's result; the
  session copies that output and those reasons into the check of facts'
  brief, for which `docs/reviewing/fact-check.md` gains a placeholder,
  since a checker doesn't read the description; and the check of facts
  confirms each. `docs/reviewing/fact-check.md` also gains F9's step:
  the checker compares each CHANGELOG.md entry's date with the UTC
  author date of the commit that first added the entry's fragment under
  `changes/` (or last changed the fragment's date), an assembly commit on
  a later UTC day being no mismatch (F6). `docs/this-repository.md` names
  the script in its "Keeping the documents right" section, with when to
  run it and what a pass means.
  - *Check:* the build's tests include a sample of each form named
    above, each caught or let pass as listed, and each seen to fail
    first for the reason it tests; caught in a `.md` and in a `.MD`
    file; and not listed when it is already in the base, added under
    `.claude/skills/`, `vendor/claude/` or `src/`, added to a file that
    isn't Markdown, or left uncommitted (which it reports as not read).
    They also show it exiting 0, saying so, when nothing is added; F7's
    and F8's cases still listing the added line; and F1's, F3's and
    F5's cases exiting 2. Run on the build's own branch, it exits 0 or
    lists only lines the build's description names. Seen in the
    repository as the pull request that builds it leaves it; that the
    rule is followed, only after the merge, in the next pull request
    that adds Markdown, whose description records the script's result.

## Failure cases

- **F1.** The base commit given to R4's script doesn't resolve, or has
  no merge base with the branch. It exits 2, naming the base, and lists
  nothing as clean, rather than reading an empty diff as a pass. Under
  R4.
  - *Check:* a test gives it a base that doesn't exist, and one with no
    common history, and sees exit 2.
- **F2.** Text already written comes back as added lines: a passage
  moved, to another file or within one; lines re-wrapped because a word
  was added above; an edited line whose old date is untouched; or a
  TODO.md row repeated as a fragment's `found:` line. The script lists
  them as it lists any added line; the pull request's description names
  each as kept from text already written, keeping its dates as written,
  and the check of facts confirms the text was in the base. Under R1
  and R4.
  - *Check:* R4's check covers the listing; the description's naming is
    confirmed by the check of facts, from its brief.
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
- **F7.** A user's git configuration changes what `git diff` prints:
  `diff.external` replaces the patch with another tool's output (exit 0),
  and `diff.noprefix` drops the `a/` and `b/` from its headers. The
  script passes the options "What it relies on" gives, so it reads the
  patch whatever the configuration, rather than finding no added lines
  and passing. Under R4.
  - *Check:* a test sets `diff.external` to a command that prints
    something else, and `diff.noprefix=true`, and sees the added line
    still listed, with its file.

- **F8.** The script is run from a subfolder of the checkout. git reads
  a pathspec relative to the folder it runs in, so a plain pattern
  would read only that subfolder's files and pass. The script names its
  paths from the top (`top` pathspec magic, its exclusions included)
  and passes `--no-relative`, since a user's `diff.relative` otherwise
  narrows the diff to the subfolder whatever the pathspec says.
  Under R4.
  - *Check:* a test runs it from a subfolder, with and without
    `diff.relative=true`, and sees a top-level file's added line listed
    under its full path.
- **F9.** A date is written after 00:00 UTC from the local clock (from
  18:00 Central in winter, 19:00 in summer), so it reads `2026-12-11`
  where the UTC date is `2026-12-12`. Its form follows R1, so R4's
  script can't catch it, and says so (R4). R1 has the date taken from
  the UTC clock, which is what prevents it; where a date can be checked
  against a record, the check of facts compares them: a CHANGELOG.md
  entry's date with the UTC author date of the commit that first added
  its fragment under `changes/` (or last changed the fragment's date). An
  assembly commit on a later UTC day isn't a mismatch, since the entry
  keeps the date it was written (F6). Under R1
  and R4.
  - *Check:* read R1's rule as built: it says to take the date from the
    UTC clock; R4's description of the script says what it can't tell
    apart; and `docs/reviewing/fact-check.md` as built has the checker
    compare each CHANGELOG.md entry's date with the UTC author date of
    the commit that first added its fragment, with F6's exception for an
    assembly on a later UTC day.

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
git's output (colour off, names unquoted, renames off), and with the
options that keep a user's configuration from changing what git prints
(no external diff, no text conversion, no relative paths, prefixes
named), as "What it relies on" gives them (F7, F8). No ADR: the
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
  core.quotePath=false diff --no-ext-diff --no-textconv --no-relative
  --src-prefix=a/ --dst-prefix=b/ --no-color --unified=0 --no-renames
  <base>...<head> -- ':(top,glob,icase)**/*.md'` gives each added line with
  a `+`, under a `+++ b/<file>` header, for Markdown files whatever the
  case of `.md`, and nothing of unchanged lines, whatever the user's
  `diff.external`, `diff.noprefix` and `diff.relative` say. Relied on by R4 and F7.
  Evidence, 2026-12-11, in throwaway repositories (Apple Git 2.54.0): a
  commit changing `b` to `b 13:05` and adding `c` gave the hunk `@@ -2
  +2,2 @@` with `-b`, `+b 13:05` and `+c`, exit 0; with `-c
  diff.external=<a script printing EXT>` the command without
  `--no-ext-diff` printed only `EXT`, exit 0, and with `-c
  diff.noprefix=true` its header read `+++ x.md`; the pathspec `'*.md'`
  left out an added `Y.MD` even with `core.ignorecase=true`; and the
  command as given here, with both settings, listed `+++ b/Y.MD`, `+c`,
  `+++ b/x.md` and `+b 13:05`; and run from a subfolder, the pathspec
  without `top` listed only that subfolder's file, exit 0, while with
  `top` it listed all three; but with `-c diff.relative=true`, from a
  subfolder, even the `top` pathspec listed only that subfolder's file,
  as `+++ b/z.md`, until `--no-relative` was added, which listed all
  three.

## Files and documents affected

- `CLAUDE.md`: "Keeping the documents right" (R1: its opening, its
  new rule, and "No code in documents"'s sentence on comments), "Lessons learned"'s
  bullet (R1), "Tracking work" (R2), the ground rule "Review the lessons
  and rules regularly" (R2).
- `docs/this-repository.md`: "Keeping the documents right", naming the
  check (R4), counting four rules, and naming what the date rule leaves
  out here: `src/`, `lambda/`, the training pages, the design documents'
  descriptions of the site's times, US Central and T197 (R1); and
  **Branch names** (R2).
- `docs/08-making-changes.md`: its passage on naming a branch (R2).
- `docs/reviewing/lessons-review.md` (R2, and its two "last reviewed"
  placeholders, R3), and
  `docs/reviewing/fact-check.md`, a placeholder for the script's output
  and the reasons given, and F9's comparison of each CHANGELOG.md
  entry's date with the commit that first added its fragment (R4, F9).
- `.github/pull_request_template.md`: a section for the script's result
  and the lines named (R1, R4).
- `CHANGELOG.md`'s opening (R2).
- `docs/specs/TEMPLATE.md` and `docs/decisions/TEMPLATE.md` (R3).
- `docs/lessons-evidence.md`: rows for "Keeping the documents right,
  Dates and times in UTC" (R1) and "Tracking work, When an item is done"
  (R2), and spec 0015 added to the rows "Ground rules, Review the
  lessons and rules regularly" (R2) and "Lessons learned (its
  introduction)" (R1) (CLAUDE.md, "Record every lesson learned", *How it
  goes in*).
- `scripts/check-dates.py`, new, and its tests in `scripts/tests/` (R4).
- In this pull request: `docs/specs/README.md` (this spec's row) and
  spec 0012's R6 (a pointer, R2).
- TODO.md and CHANGELOG.md, as fragments: T185's row removed by the
  build, and each pull request's entry.

## Test plan

- R1, R2, R3: read the built text against each point; the build's check
  of facts confirms each. For R2, the build first searches every
  tracked text file outside the third-party copies, `src/` and
  `lambda/`, lines joined, for `time zone`, `own time`, `local time`,
  a zone named as a zone, a time with a zone's bare name (the forms R4
  names), and `YYYY-MM-DD`, which finds date fields and patterns that
  name no zone, reads each place, and records the
  searches and what each found in its description, as a table with the
  columns "Writing one" sets for a spec's search; it runs them again
  after the build (R2's check).
- R4, F1, F3, F5, F7, F8: the script's tests, as R4's check lists, each seen to
  fail first for the reason it tests. Then the script run on the
  build's own branch against its base.
- F2, F4: confirmed by the check of facts on the first pull request
  that meets them; F6, by reading R2's rule; F9, by reading R1's and R4's text, and by the check of facts on each pull request comparing a CHANGELOG.md entry's date with the UTC author date of the commit that first added its fragment, as F9 says.

## Rollout and rollback

Publishes nothing, needs no AWS access or setting. The build waits for
this spec's approval and for spec 0014's build, which changes
`docs/reviewing/` and the files in `scripts/` the build would otherwise
work beside, and whose one runner for the scripts' tests its new
script's tests join. Undone by reverting the build's commits; no date
already written changes, so nothing is lost.

## Open questions

None.

## Follow-ups

- T197: perhaps, later, let a visitor choose their own time zone and
  date and time format on the site.
