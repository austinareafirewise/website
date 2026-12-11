# Spec 0011: Keep review logs, checks of facts, searches and progress reports in tables

- **Status:** approved
- **Asked for by:** the maintainer, 2026-12-09; TODO.md, T147
- **Decisions** (each with who made it and when):
  - Review logs, checks of facts, the builder check's record, the search
    of other specs and ADRs, and progress reports are kept as real
    Markdown tables, headers given once and a row for each entry (the
    maintainer, 2026-12-09, during #40).
  - Progress is one running table in `.claude/state/progress.md`, newest
    row first, just under the header, the file shown to the maintainer
    in the app's file pane rather than a one-row table in each message
    (the maintainer, 2026-12-09, during #40).
  - Each piece of work gets a progress table of its own, under a title
    naming it, and the previous one's file is kept under another name,
    because a file reused under the last pull request's title misleads
    whoever watches it (the maintainer, 2026-12-09, at the start of #41).
  - The progress script moves from `.claude/tools/`, which git ignores
    (spec 0001's check of what `.claude/` ignores), to `scripts/`, with
    tests, since the process depends on it and "No code in documents"
    puts a procedure of more than one command in a script (Claude,
    2026-12-09; open to review).
  - No ADR of its own: the form of a record is easy to change, so this
    spec adds to ADR 0015 and ADR 0019 rather than recording a new
    decision (Claude, 2026-12-09; open to review).
  - A check of facts counts its claims: claims checked, true, false and
    unsettled, with what was fixed or taken out, as T147 asks, and the
    fact-check brief asks the checker to count every claim it checks,
    which also shows that it looked (the maintainer, 2026-12-09, asked
    after the builder check; #40 and #41 had recorded what was read,
    with no count of true claims).
  - From the builder check (Claude, 2026-12-09; open to review): the
    progress script takes each cell as a separate argument and escapes
    a `|` itself; stamps the Clock cell from the system clock, in local
    time, so the
    caller gives four cells; reads and writes one file at a fixed path
    with a fixed layout; is told the previous file's name when a table
    starts; and has a third operation, retitle, for the pull request's
    number (R5, R6, F10). That it is written in Python, with `unittest`
    tests, as `scripts/*.py` are, was answered already by the
    repository.
  - While any work runs, the progress table gets a row at least once a
    minute, whatever else is happening, and R6's script adds one when
    none has been added for 50 seconds (the maintainer, 2026-12-09,
    after a three-minute gap between rows during #42's round 2: the
    table is the main way they watch the work).
  - This spec was drafted in #42 and taken out of it after that pull
    request's review round 3, to go in a pull request of specs and ADRs
    of its own with the spec TODO.md's T158 asks for (the maintainer,
    2026-12-09). Round 3's three findings on the tick (what its rows
    show, two writers at once, and its inputs missing) are answered in
    R5, R6 and F15 to F18.
  - From #42's round 3 (Claude, 2026-12-09; open to review): the tick's
    row for each kind of work shows what spec 0004's R7 lists for that
    kind, so the watch list names each piece of work's kind and its
    start, and the tick times it from that start; every operation of
    the script holds a lock across its read, write and move into place;
    and a missing input never stops the tick.
  - From the builder check of #43 (Claude, 2026-12-09; open to review):
    `.claude/tools/watch-work.sh`, which also reads the watch list, is
    retired with the other two scripts, and CI is a fourth kind of work,
    so every kind spec 0004's R7 lists gets its row; one tick runs per
    session, and a second is refused; the tick's `Work` cell names the
    work from its watch line, its `Estimate` is left empty, and a time
    of an hour or more is written h:mm:ss; a name or title that could
    write outside `.claude/state/` or break line 1 is refused; the watch
    list is changed only through two more operations of the script,
    `watch` and `unwatch`; each look at GitHub (`git ls-remote` and `gh
    pr checks`) never prompts and gives up after 10 seconds; a fork's diff counts staged and unstaged changes,
    a reviewer's checkout counts untracked files as a change, and its
    scratch files are counted in every subfolder; a search that finds
    several places gets a row for each; and a log's lines end at a line
    feed or a carriage return, each cell the tick builds cut to 140
    characters. That the tests run as the repository's other script
    tests do (`python3 -m unittest discover -s scripts/tests`, a
    hyphen-named script loaded with `importlib`) was answered already by
    the repository.
  - Spec 0012 (T158), in the same pull request, also names the
    once-a-minute progress rule: whichever of the two builds merges
    first states it in CLAUDE.md, and the other points to it rather than
    stating it again (Claude, 2026-12-09; open to review).
  - Spec 0012, in the same pull request, may place text R1 to R6 say
    CLAUDE.md holds in `docs/this-repository.md` instead: here,
    "CLAUDE.md" means whichever of the two files spec 0012 places that
    text in. Under spec 0012's decision on conventional files, the
    `.claude/state/` paths (`progress.md`, `progress-<name>.md`,
    `watching.txt`, `progress.last`) stay in CLAUDE.md's rules, while the
    progress script's name and path go in `docs/this-repository.md` once
    spec 0012 is built (Claude, 2026-12-09, answering review round 1;
    open to review). The same holds for R7's notes of what came before:
    once spec 0012 is built, each takes the form its R1 sets for a
    general rule's history note, dated and in words in CLAUDE.md, with
    the pull request numbers R7 names in `docs/this-repository.md`'s
    table (Claude, 2026-12-09, answering review round 2; open to
    review). Since spec 0012's amendment of 2026-12-09, that table is in
    a file CLAUDE.md doesn't import (spec 0012, R8), and "the table" here
    means that one.
  - From review round 1 (Claude, 2026-12-09; open to review): a fork's
    diff also counts files git doesn't track or ignore, with their
    lines, since `git diff --shortstat HEAD` leaves them out; and the CI
    row reads `gh pr checks`'s exit status as that command documents it,
    "couldn't tell" being only an exit other than 0, 1 or 8, or output
    it can't parse.
  - From review round 2 (Claude, 2026-12-09; open to review): `gh pr
    checks` exits 1 both when a check failed, after listing the checks,
    and when it fails before listing any, so exit 1 gives the checks'
    row only when it listed at least one check.
  - From review round 3 (Claude, 2026-12-09; open to review): a check
    `gh pr checks` lists as `skipping` (skipped or neutral) is a result
    the row shows, not output it can't parse; and `gh pr checks` runs
    with `GH_PROMPT_DISABLED=1` and is stopped after 10 seconds, as the
    reviewer's `git ls-remote` is (`gh help environment` names that
    setting, gh 2.103.3).
  - From review round 5 (Claude, 2026-12-09; open to review): forks
    share the checkout, so a `fork` line names the paths the fork holds,
    and its row counts only changes under them; without that, two forks
    running at once would each show both forks' changes as their own.
  - 2026-12-10, in the pull request of spec 0013 (ADR 0023; TODO.md,
    T173 and T119), with review rounds, as spec 0001's R8 asks of a
    change that alters requirements: R5 and R6 say what the table, the
    watch list and the tick are when several pull requests are worked
    at once, each in a worktree and session of its own: a table, watch
    list and `progress.last` per pull request, in its state folder in
    the main checkout (in the state root beside it since 2026-12-11,
    spec 0013's R4); one tick for the computer, started by the
    coordinating session, over every open pull request; every
    operation's files found in the main checkout from a worktree too;
    and paths in a watch line read in that pull request's worktree. The
    "What it relies on" and "Failure cases" entries dated 2026-12-10
    cover what it alters. The status stays *approved*: this spec isn't
    built yet.
  - From the builder check of that amendment (Claude, 2026-12-10; open
    to review), each a call a builder could make without changing what
    gets built: `pull-requests.tsv`'s form is the one spec 0013's R5
    sets, and R6 points to it; the stage comes from that file only,
    with no stage file of its own; the tick writes
    `.claude/state/dashboard.md` under a lock of its own,
    `.claude/state/dashboard.lock`, with the columns R6 names; the tick
    prints spec 0013's R11 line for each open pull request every minute
    and a line as soon as anything it watches changes; `tick --dir` is
    refused, and so is `watch --dir` for a folder `pull-requests.tsv`
    doesn't list; R6's text finds its files one way only; a pass runs
    its looks at GitHub at the same time, so it stays within the row's
    bound; and the missing inputs R6's **The tick** lists are handled
    as it says.

## Problem

CLAUDE.md's "One round", step 7, asks for each round to be recorded in
the pull request description's review log with its counts, and "Writing
one" asks for the builder check's counts above round 1, but neither says
in what form. Before #39 each pull request wrote its rounds as lines of
prose or a list, which are hard to compare from one round to the next.
#39 to #41 (2026-12-09) used a table for the rounds, and #40 and #41 one
for the checks of facts too; but #39's builder checks were four lines of
counts in parentheses, and its search of other specs and ADRs (spec
0008, R6) a paragraph and three bullets of prose. While work runs, the
main session reports to the maintainer about once a minute ("Dividing
the work"); since #40 it has done so as rows of one running table in
`.claude/state/progress.md`, added by `.claude/tools/progress-row.sh`, a
script git ignores, with no tests, that writes the file without checking
what it read. Nothing records these forms, so the next session, or
another maintainer, may not use them.

## Goals

- **G1.** Each record named above has one tabular form, set where the
  rule for that record is set, so rounds, checks and searches can be
  compared at a glance.
- **G2.** Progress reports keep one running table per piece of work,
  titled for it, written by a tracked, tested script.

## Non-goals

- What a round, a check of facts, a builder check or a search must do,
  or when it runs: CLAUDE.md, ADR 0015, spec 0008 and ADR 0019 set that,
  and this spec changes only the form of their records.
- What each report shows for each kind of work, and how often running
  work is checked (spec 0004, R7): unchanged. This spec adds to R7 and
  doesn't change what it lists: it sets where a report is written, its
  form, and that the table gets a row at least once a minute while work
  runs, each row showing what R7 lists for its kind of work.
- The other scripts in `.claude/tools/` (the merge check, T14; the
  backup script): they stay where they are. (Spec 0014, once built,
  moves both into `scripts/`, with tests; added 2026-12-11.) `progress-row.sh`,
  `progress-ticker.sh` and `watch-work.sh`, which R6's script replaces,
  are retired.

## Requirements

Each requirement has an ID that later pull requests cite, and an acceptance
check: how a reviewer tells it is met, and when it can be seen.

- **R1. The review log's rounds.** CLAUDE.md's "One round", step 7, says
  the review log records the rounds in one table, a row for each round,
  with the columns `Round`, `Blocking`, `Should fix`, `Question`,
  `Verified / not reproduced` and `Fixed / declined`. A count goes in
  each count column; a short reason (a stop rule hit and the
  maintainer's choice, a finding declined and why) goes in the last
  cell, after its counts. A round that found nothing material says so in
  that cell. The review log's comment in
  `.github/pull_request_template.md` gives the header row and points to
  step 7.
  - *Check:* step 7 and the template's comment say so, with the six
    column names. Seen in the repository as the pull request that builds
    this spec leaves it. That it is followed is seen only after that pull
    request merges, in the review log of the first pull request with
    review rounds opened after it.
- **R2. Checks of facts.** The same step, and CLAUDE.md's "When to stop"
  where it sets the check of facts, say each check of facts is recorded
  in the review log, below the rounds (or alone, for a pull request that
  gets only checks of facts), in one table, a row for each check, with
  the columns `Check of facts`, `Claims checked`, `True`, `False`,
  `Unsettled` and `Fixed or taken out`: the check's number; how many
  claims it checked; how many it found true, how many false and how many
  it couldn't settle (the three adding up to the claims checked); and
  what was done with each false or unsettled one. What it read (the
  commits, and the changelog entry and TODO.md rows against the branch)
  goes in a line below the table. The template's comment gives this
  header row too, and the fact-check brief (`docs/reviewing/fact-check.md`)
  asks the checker to count every claim it checks and report the
  counts, as well as each false and unsettled claim.
  - *Check:* as R1's, for the six column names; the fact-check brief
    asks for the counts, read. Seen as R1's is.
- **R3. The builder check's record.** CLAUDE.md's "Writing one", where it
  says the builder check goes in the review log above round 1, says it is
  a table above the rounds, a row for each builder check (one for each
  spec or amendment checked, as spec 0008's R1 runs them), with the
  columns `Builder check` (the spec or amendment), `Questions`,
  `Answered already`, `Claude's calls`, `The maintainer's` and `The
  maintainer's answered` (yes, or which are open). A pull request in
  which no builder check runs says so above the rounds in one line,
  with the reason (spec 0008's R1 says when it runs). The template's
  comment gives this header row.
  - *Check:* as R1's, for the six column names and the line for no
    builder check. Seen in the repository as the pull request that builds
    this spec leaves it; that it is followed, only after it merges, in
    the review log of the first pull request of specs and ADRs opened
    after it.
- **R4. The search of other specs and ADRs.** Where CLAUDE.md's
  "Writing one" sets the search (spec 0008, R6), it says its list is a
  table, a row for each place a search found (the search's ID and pattern
  repeated on each of its rows), with the columns `Search`, `Pattern`,
  `Files covered`, `Places found` and `What was done`; a place found is
  named by its file and requirement or section, and what was done is
  "brought into line", "added to, not edited" (an accepted ADR) or
  "judged to agree", with the reason in a few words. A search that
  found nothing has one row, saying so in `Places found`, and the line it was first shown
  to match (spec 0008's Test plan). The comment of the template's "Other
  specs and ADRs" section, and the placeholders for the list in
  `docs/reviewing/spec-review.md` and `docs/reviewing/adr-review.md`,
  give the header row.
  - *Check:* "Writing one", the template's comment and both placeholders
    say so, with the five column names and a row for each place found. Seen as R3's is.
- **R5. Progress reports in one table per piece of work.** CLAUDE.md's
  "Dividing the work", where it says the main session reports to the
  maintainer, says each report is a row added to the table in
  `.claude/state/progress.md`, newest first, just under its header row,
  with the columns `Clock` (stamped by R6's script from the system
  clock), `Work`, `Time so far` (a clock
  reading, 1:13), `State` (the work's real state, as that part lists it
  for each kind of work) and `Estimate`; that the file is shown to the
  maintainer in the app's file pane, opened without a line number; and
  that each piece of work (a pull request, or a branch before it has
  one) has a table of its own: before its first row the file is started
  afresh under a title naming the work (its pull request number once
  known, its branch, and the TODO.md items it takes on), and the
  previous file is kept as `.claude/state/progress-<name>.md`, where
  `<name>` is its pull request (`pr41`) or, without one, its branch's
  description. A `State` that runs to several lines (the last lines of
  a command's log, say) is given on one line, its lines joined with
  "; ". While any work runs (an agent, or a command), the table gets a
  row at least once a minute, whatever else is happening: the main
  session starts R6's script's tick when the work starts, and keeps
  `.claude/state/watching.txt` listing each piece of work running, one
  line each, in the form R6 sets: its kind (a fork, a fresh reviewer, a
  command, or CI on a pull request), when it started, recorded as the
  work is launched, and its file (an agent's state file, a command's
  log) or, for CI, the pull request's number. The main session adds a
  line with R6's `watch` as it launches the work (or pushes, for CI)
  and takes it off with `unwatch` when the agent's report arrives, the
  command ends or every check has finished; it doesn't edit the file
  by hand. One tick runs at a time, started once in the session, in the
  app's Terminal panel, and stopped by the main session when the
  session's work is done. Only the main session adds rows,
  by hand or through the tick it started; a fork's progress reaches the
  table through the main session's check of its state file.
  What a row shows when a piece of work reports its end, or reports
  the same state three rows running, and that the tick never takes a
  line off the watch list itself, are set by spec 0014's R13; that the
  coordinating session's table also carries every pull request's rows,
  from a session's launch, under a title of its own that is never
  started afresh for a pull request, by its R15; and that every session
  adds a row for each step of its own, by its R16 (added 2026-12-11).
  "Keeping state on local disk" names the file among the state files.

  When pull requests are worked in worktrees (spec 0013, which makes
  it always; added 2026-12-10): each pull request has its own `progress.md` and
  `watching.txt` in its own state folder, `<work>/` in the state root
  beside the main checkout (spec 0013's R4; `.claude/state/<work>/` in
  the main checkout until 2026-12-11), written by that pull request's
  session and by the one tick, under the folder's lock: only that
  session adds rows and watch lines there, for its own work. One tick
  runs on
  the computer, started by the coordinating session in the main
  checkout and stopped by it when no pull request has work running
  (spec 0013's R11); it ticks the table of every pull request open in
  `pull-requests.tsv` in the state root, and the coordinating
  session's own
  table in `.claude/state/`. A pull request's session doesn't start a
  tick of its own.
  - *Check:* both parts say so, with the five column names, the
    one-line `State`, the row at least once a minute, the watch list
    with each line's kind, start and file, and `watch` and `unwatch` as
    the only way it changes; and, since 2026-12-10, a table and watch
    list per pull request, written by its own session, and one tick
    for the computer. Seen in the
    repository as the pull request that builds this spec leaves it; that
    it is followed is seen only in `.claude/state/`, which git ignores,
    after the merge.
- **R6. A tracked, tested script writes the table.** A script in
  `scripts/`, with tests in `scripts/tests/` run as the repository's
  other script tests are (Python, with `unittest`, as `scripts/*.py`
  are), does the six steps R5 needs: start a piece of work's table
  (`start --previous <name> <title>`: keep the previous file as
  `progress-<name>.md`, then write the title and the header), add a row
  below the header, retitle the table (rewriting line 1 only, F10),
  `watch` and `unwatch` (below), and tick. The tick runs until stopped: every 10 seconds, when no row has
  been added for 50 seconds, it adds a row for each piece of work listed
  in the folder's `watching.txt` (**Which files** below). Only one tick runs at a time: it
  records its process ID in `.claude/state/progress.tick` as it starts
  and removes it as it stops, and a tick that finds that file naming a
  process still running refuses to start (one naming a process that has
  gone is stale, and replaced). Each line of `watching.txt` is
  `fork <start> <state file> <path>…` (one or more paths the fork
  holds, files or folders), `reviewer <start> <state file> <scratch
  folder> <commit>` (the commit its brief pins it to), `command <start>
  <log>` or `ci <start> <pull request number>`, where `<start>` is seconds since the epoch and a path
  is read as **Whose paths** below says unless it starts with `/`.
  `watch <kind> <fields>` adds such a line, its `<start>` the time it
  runs, and refuses a kind or a number of fields not in these forms;
  `unwatch <file or number>` removes the line naming it, and refuses
  when none does. Both hold the lock below.
  Each row's `Time so far` is the time since `<start>`, never the age
  of a file, since an agent can rewrite its state file (CLAUDE.md's
  lesson "Time running work from when it started, not from its state
  file"), and its `State` is what spec 0004's R7 lists for that kind of
  work:
  - a fork: its diff so far, under the paths its line names only
    (`git diff --shortstat HEAD -- <path>…`, `HEAD` read at each pass,
    so staged and unstaged changes both count, together with the files
    `git status --porcelain --untracked-files=all -- <path>…` lists as
    untracked, which git doesn't ignore, each counted as a file added
    with all its lines: files, lines added and removed, or none) and the
    last line its state file
    records that isn't blank;
  - a fresh reviewer: that it is running, its state file's lines and
    bytes and the time since it was last written, how many files its
    scratch folder holds, counted in every subfolder ("no scratch folder
    yet" when there is none), whether the checkout has changed (`git
    status --porcelain` lists anything, untracked files that git doesn't
    ignore included, or `HEAD` is a commit other than `<commit>`), and
    whether the checkout's branch on GitHub, where the pull request's
    head is, has moved past `<commit>` (from `git ls-remote origin` for
    that branch, run with `GIT_SSH_COMMAND` set to `ssh -o BatchMode=yes
    -o ConnectTimeout=5`, so it never stops to ask for a key, and
    stopped after 10 seconds; "couldn't tell" when it fails or is
    stopped); never what its state file says (spec 0014's R13 lets the
    tick test its last line for the end marker, showing nothing of it;
    added 2026-12-11);
  - a command: the last three lines of its log that aren't blank,
    joined with "; " (R5), a line ending at a line feed, a carriage
    return or both, so a progress bar's carriage returns never reach a
    cell;
  - CI: each check of the pull request and its result so far (`gh pr
    checks <number>`, its name and pass, fail, pending or skipping,
    joined with "; "), run with `GH_PROMPT_DISABLED=1` so it never stops
    to ask, and stopped after 10 seconds, which gives "couldn't tell". `gh pr checks` exits 0 when every check passed and 8 while
    any is pending, listing the checks in both cases, and those exits
    give the row. It exits 1 both when a check failed, after listing the
    checks, and when it fails before listing any: so exit 1 with at
    least one check on standard output gives the row; exit 1 with none
    gives "no checks yet" when its standard error says no checks were
    reported, and "couldn't tell" otherwise. Any other exit, or output
    the tick can't parse, gives "couldn't tell".

  Each row's `Work` cell names the work from its line: an agent's state
  file without `agent-` and `.md`, a command's log without `.log`, or
  `CI #<number>`; the "no work running" row's is `—`. Its `Estimate`
  is left empty. `Time so far` is m:ss under an hour and h:mm:ss from
  an hour on. Each cell the tick builds from a file or a command's
  output is cut to 140 characters, ending in `…` when cut.

  A listed agent whose state file isn't there yet gets a row saying it
  is starting, with its time since `<start>`; a command whose log isn't
  there yet, one saying its log isn't there yet; a line not in one of
  these forms, a row naming the line's number and saying it can't be
  read; and with nothing listed, one row saying no work is running.
  The tick keys on when a row was last added, which the script records
  in the folder's `progress.last` each time it adds one by any
  operation, reading and writing it under the lock below, so a tick and
  another writer can't both find a row due, never on the table file's modification time, so a retitle
  or a hand edit neither holds back nor brings forward a row. A missing
  or unreadable `progress.last`, or one later than the clock, counts as
  no row added yet, so the tick adds one at once; `start` removes it,
  so a new table gets its first row at the next pass. A missing
  `watching.txt` counts as nothing listed. When adding its row is
  refused (F5), it prints the refusal on its own output, where the
  maintainer watching it sees it, and tries again at the next pass
  rather than stopping; no missing or unreadable input stops it.
  The file is `progress.md` in the table's folder, found as **Which
  files** below says (the coordinating session's under the main
  checkout, a pull request's in the state root, spec 0013's R4); there
  is no other path,
  and its tests run it in a throwaway repository. Its layout: line 1
  `# Progress: <title>`, line 2 blank, line 3 the header row
  `| Clock | Work | Time so far | State | Estimate |`, line 4
  `| --- | --- | --- | --- | --- |`, rows from line 5, newest first.
  Adding a row compares lines 3 and 4 byte for byte, and line 1 only by
  its prefix `# Progress: `. The script takes each cell as a separate
  argument, the caller giving `Work`, `Time so far`, `State` and
  `Estimate`, and stamps `Clock` itself from the system clock, in local
  time (`HH:MM`, as the maintainer's own clock reads;
  CLAUDE.md's lesson "Take times from the clock, never from memory").
  It refuses,
  with a message naming what is wrong and a non-zero exit, and changes
  no file, when: the table file is missing or its lines 1, 3 or 4
  aren't as above (adding a row, retitling); a `progress.md` is there
  and no `--previous` name is given, or the name the previous file would
  be kept under is already taken (starting); a `--previous` name is
  empty, holds anything but letters, digits, `.`, `_` and `-`, or
  starts with `.` (starting), so the kept file
  stays in `.claude/state/`; a title holds a line break (starting,
  retitling), which would break line 1; a row isn't given
  exactly four cells; or a cell holds a line break (a line feed or a
  carriage return), which would split the row in two, the rest of it
  under the wrong columns. A `|` inside a cell is written `\|`, as GitHub's tables
  need (CLAUDE.md's lesson "A pipe inside backticks still splits a
  Markdown table's cell"); the script escapes every `|` in a cell that
  isn't already escaped. Every operation (start, add, retitle, watch,
  unwatch, and the tick's adding of rows) holds an exclusive lock, `fcntl.flock` on
  the folder's `progress.lock`, from before it reads the table until
  after the new one is in place, so that two writers, the main session
  and the tick it started, can't both read the old table and the later
  lose the earlier's row; an operation that can't take the lock within
  5 seconds refuses and changes nothing. It writes the new text in full
  to a temporary file of its own beside the table (a unique name, so
  that two writers never share one) and then moves it into place, so a
  failure leaves the old file whole. It masks nothing,
  and writes only under `.claude/state/`. CLAUDE.md names it where R5's
  rule is, and says when to run it and what a pass means ("No code in
  documents"). `.claude/tools/progress-row.sh`,
  `.claude/tools/progress-ticker.sh` and `.claude/tools/watch-work.sh`
  are retired: the session that builds this deletes them from its own
  checkout, and its notes in `.claude/state/` name the new script.

  With several pull requests (spec 0013; added 2026-12-10):
  - **Which files.** The files are found from the main checkout, the
    parent folder of `git rev-parse --path-format=absolute
    --git-common-dir`, not `--show-toplevel`, which in a worktree gives
    the worktree, whose own `.claude/state/` is a stale copy (spec
    0013's R4). Every operation takes `--dir <work>`, naming a pull
    request's state folder in the state root beside the main checkout,
    as spec 0013's R4 finds it (below the main checkout's
    `.claude/state/` until 2026-12-11) (letters, digits, `.`, `_` and
    `-`, not starting with `.`); without
    it, the files are those in `.claude/state/` itself, as above. In
    that folder are its `progress.md`, `watching.txt`, `progress.last`
    and `progress.lock`, and its kept `progress-<name>.md` files: the
    lock and the record of the last row are per folder. `progress.tick`
    stays one, in the main checkout's `.claude/state/`, since one tick
    runs on the computer.
  - **Whose paths.** A path in a pull request's watch lines is read
    relative to that pull request's worktree, as `pull-requests.tsv`
    names it, unless it starts with `/`; a fork's diff and a reviewer's
    `git status`, `HEAD` and branch on GitHub are taken in that
    worktree. In `.claude/state/`'s own watch list, paths are relative to
    the main checkout. A path is resolved at each pass of the tick,
    against the worktree `pull-requests.tsv` names then; `watch --dir
    <work>` refuses a folder that file doesn't list.
  - **The tick.** The tick takes no `--dir`. It goes over each folder
    `pull-requests.tsv` in the state root lists, in the form spec
    0013's R5
    sets, each against its own `progress.last`, and adds rows to each
    table as above, a pull request with nothing listed getting its "no
    work running" row each minute; and over `.claude/state/` itself
    only when its `progress.md` is there. Its looks at GitHub in one
    pass run at the same time, each stopped after 10 seconds as above,
    so that a pass over three pull requests ends within the row's bound
    of a minute. What it meets:
    - the state root missing or unreadable: "couldn't look" for the
      state root each minute, and the tick goes on over
      `.claude/state/` (spec 0013's F33; amendment, 2026-12-11);
    - no `pull-requests.tsv` inside a state root that is there:
      nothing listed, not "couldn't look";
    - a listed folder with no `progress.md` yet: its line says "not
      started", and no row is added;
    - a listed folder that is missing, a line not in spec 0013's R5
      form, or a table it can't add to: "couldn't look" for that pull
      request, on its output and in the dashboard, and the tick goes on
      with the others;
    - a listed worktree that is gone, its state folder still there:
      "couldn't look" in its fork and reviewer rows only; its command
      and CI rows, and the rest of its table, are added as usual.

    Each minute, whether or not anything changed, it prints spec 0013's
    R11 line for each open pull request, and one for the coordinating
    session's own work when `.claude/state/`'s table lists any; and it
    prints a line as soon as anything it watches changes (a row's
    `State` other than in the last row added for it), as CLAUDE.md's
    lesson "Watch running work more often than you report it, and print
    each change" asks. Each pass it rewrites
    `.claude/state/dashboard.md` whole, holding a lock of its own,
    `fcntl.flock` on `.claude/state/dashboard.lock`, and moving a
    temporary file into place as for the table: line 1 `# Dashboard`,
    line 2 blank, line 3 the header row `| Pull request | Stage | Work
    running | Last row |`, line 4 `| --- | --- | --- | --- |`, then a
    row for each open pull request (its number, or its branch before
    it has one; its stage from `pull-requests.tsv`; each piece of work
    as `<kind> <name> <time so far>`, joined with "; ", or `—`; the
    clock time of its table's last row) and one for the coordinating
    session when its table lists work. Before rewriting it, it checks
    lines 1, 3 and 4 as `progress.md`'s are checked, and with them not
    as above it refuses that rewrite, printing why, and goes on.
  - **More refusals.** It also refuses, changing nothing: a `--dir` name
    not of the form above, or naming a folder that isn't there; `tick`
    given `--dir`; `watch --dir` for a folder `pull-requests.tsv`
    doesn't list; a `pull-requests.tsv` line not of the form spec
    0013's R5 sets (that line is reported and skipped by the tick, which
    goes on).
  - *Check:* the tests pass, exit 0, and include each refusal above (each
    seen to fail for its reason, with the file unchanged), a start that
    keeps the previous file, a start with no previous file, a row added
    to a table that has rows and to one that has none, its Clock cell
    the local time of the run (compared with the local clock, not UTC), a retitle that changes line 1 only, a cell with
    a `|`, and a cell with a `\|` left as it was; a cell with a line
    break refused, the file unchanged; and the tick, run for a set
    number of passes with its clock and its 10-second wait replaced in
    the test: no row while the last row is under 50 seconds old, then
    one row for each line listed, of each kind (a fork's diff and last
    state line; a reviewer's state file lines, bytes and last write,
    scratch files, checkout and branch, with no text from its state
    file; a command's last three log lines joined), each timed from its
    `<start>` and not from a file's age (a state file rewritten
    mid-run doesn't reset it), a "starting" row for a listed agent with
    no state file, a row for an unreadable line, a "no work running" row
    with none listed and with `watching.txt` missing, a row at once with
    `progress.last` missing, unreadable or later than the clock and
    after a `start`, no row brought forward by a retitle, and a refusal
    printed with the tick still running; and two writers at once, each
    adding 30 rows in a separate process, leaving all 60 rows, and an
    operation refused, with the file unchanged, while another holds the
    lock past 5 seconds; a second tick refused while one runs, and
    started when the first's process has gone; a name with `/` or `..`
    and a title with a line break refused; `watch` and `unwatch`, and
    each refusing a line not in R6's forms or a name not listed; a CI
    row, one of its checks listed as `skipping`; a log whose last lines
    end in carriage returns; a cell cut at
    140 characters; a time of over an hour as h:mm:ss; a scratch folder
    with a subfolder, and none; an untracked file reported as a changed
    checkout; and each look at GitHub (`git ls-remote` and `gh pr
    checks`) stopped after 10 seconds with "couldn't tell"; and, since
    2026-12-10, in a throwaway clone with two worktrees: run from a
    worktree, every operation writes in the state root beside the main
    checkout (spec 0013's R4), never under the worktree; the bare
    `.claude/state/` stays the coordinating session's; two `--dir`
    folders each get
    their own rows and `progress.last`; a fork line's path is read in its
    own pull request's worktree; one tick adds rows to both folders and
    to `.claude/state/`, and goes on past a folder that is missing; and
    a bad `--dir` name is refused; `tick --dir` and `watch --dir` for an
    unlisted folder refused; no `pull-requests.tsv` inside a state root
    that is there taken as nothing listed; a missing state root shown as
    "couldn't look" each minute, with rows still added to
    `.claude/state/`; a listed folder with no `progress.md` shown "not
    started" with no row; a removed worktree with its folder kept,
    "couldn't look" in its fork and reviewer rows only, its CI row
    added; an idle pull request's "no work running" row; R11's line
    printed for each pull request and the coordinating session each
    minute, and a line printed at the pass a fork's diff changes; the
    dashboard rewritten with the columns above, its rewrite refused when
    its header is changed; and a pass with three pull requests whose
    looks at GitHub each take the full 10 seconds, ending within 50
    seconds. Seen in the repository as the pull request that builds this
    spec leaves it.

  Spec 0014 changes the tick (added 2026-12-11): its R13 sets the
  "ended" states, the flag after three unchanged rows, and the tick's
  `progress.stall`; its R15 copies each pull request's rows to the
  coordinating session's table and makes the dashboard one view of
  `pull-requests.tsv` (its branch cut, its columns changed); its R16 has the tick show a session's own last
  step when nothing listed runs, in place of "no work running"; and its
  R17 sets what a fork's watch line may name.
- **R7. Why, and what came before.** Each rule R1 to R5 changes says
  what was done before and why it changed ("Keeping the documents
  right"): until the pull request that builds this spec, the forms
  weren't set, and pull requests before #39 wrote their rounds, and
  before #40 their checks of facts, as prose or lists, and builder
  checks and searches stayed so; the maintainer asked for tables on
  2026-12-09, so rounds and checks can be compared at a glance; and the
  progress table was reused under the previous pull request's title
  until #41, which misled the maintainer, who watches it.
  - *Check:* each changed passage says so. Seen in the repository as the
    pull request that builds this spec leaves it.
- **R8. Documents in step.** Every document that describes these records
  or the progress script is brought into line in the pull request that
  builds this spec, found by searching the repository, lines joined, for
  "review log", "check of facts", "builder check", "Other specs and
  ADRs", "progress" and "progress-row", and for each file R1 to R6 name;
  the pull request's description lists the searches and what each found.
  - *Check:* the description lists them, and each passage found either
    agrees or was changed. Seen in the pull request that builds this
    spec.

## Failure cases

- **F1.** A round or check needs more than a cell can hold (a long
  reason, a finding that didn't reproduce, with its evidence): the cell
  says it in a few words, and the rest goes in a paragraph below the
  table, as #40's log did for round 1's "elsewhere" list. Under R1, R2.
  - *Check:* R1's and R2's checks cover it: step 7 says where the rest
    goes.
- **F2.** A cell holds a `|` (a type such as `str | None`, a pattern with
  an alternation): it is written `\|`, by hand in a description and by
  the script in a progress row. Under R1 to R4, R6.
  - *Check:* R6's test of a cell with a `|`; for the review log and the
    search, the template's comments say so.
- **F3.** No builder check runs (a build, a correction, a change that
  isn't a requirement's): one line above the rounds says so and why, not
  an empty table. Under R3.
  - *Check:* R3's check covers it.
- **F4.** A search of other specs and ADRs finds nothing: its row says
  so, with the line it was shown to match. Under R4.
  - *Check:* R4's check covers it.
- **F5.** The progress file is missing, or its lines 1, 3 or 4 aren't as
  R6 sets (it was edited by hand, or started by something else): adding
  a row or retitling refuses and changes nothing. Under R6.
  - *Check:* R6's check covers it.
- **F6.** Starting a table when the name for the previous file is already
  taken (a pull request's table started twice): the script refuses and
  overwrites nothing. Under R6.
  - *Check:* R6's check covers it.
- **F7.** Starting the first table, with no previous file: it writes the
  new file and keeps nothing. Under R6.
  - *Check:* R6's check covers it.
- **F8.** A row given fewer or more than four cells (the script stamps
  the fifth, the Clock): refused. Under R6.
  - *Check:* R6's check covers it.
- **F9.** The script fails partway (the disk is full, the session is
  stopped): the table file is the old one, whole, because the new text
  is moved into place only once written. Under R6.
  - *Check:* R6's tests include a failure while writing (the temporary
    file can't be written), with the old file unchanged.
- **F10.** A piece of work has no pull request yet when its table starts:
  its title names the branch and items, and the pull request number is
  added to the title with the script's retitle when the pull request is
  opened. Under R5 and R6.
  - *Check:* R5's check covers it: "Dividing the work" says so; R6's
    test of a retitle.
- **F11.** A table is started while a `progress.md` is there and no name
  is given for keeping it: the script refuses and changes nothing, so
  no earlier table is lost. Under R6.
  - *Check:* R6's check covers it.
- **F12.** A cell holds a line break (a log's last lines passed as they
  are): the row is refused and the file is unchanged, since the break
  would split it in two, the rest under the wrong columns; R5 gives a
  several-line state on one line. Under R5 and R6.
  - *Check:* R6's test of a cell with a line break.
- **F13.** The watch list still names an agent that has finished (its
  report arrived, but it wasn't taken off): the tick keeps reporting it
  as running, its last write growing older each minute, which shows on
  the table; R5 has the main session take it off when its report
  arrives. Spec 0014's R13 adds an "ended" state for an agent that
  writes its end marker, and a flag after three unchanged rows (added
  2026-12-11). Under R5 and R6.
  - *Check:* R5's check covers the rule; R6's tick test shows a row's
    last write as the time since the state file was written.
- **F14.** The table file is changed by hand (its title edited, a row
  corrected): the tick keys on when a row was last added, not on the
  file's modification time, so the edit neither holds back nor brings
  forward its row; if the edit breaks lines 1, 3 or 4, adding the row is
  refused (F5), the tick prints why and tries again at its next pass.
  Under R6.
  - *Check:* R6's tick test: a retitle brings no row forward, and a
    refusal is printed with the tick still running.
- **F15.** Two writers change the table at once (the main session adds a
  row while the tick adds one, or a `start` runs while the tick
  writes): without a lock both read the old table and the later move
  puts back a table without the earlier's row, or the old table under
  the old title. Each operation holds R6's lock across its read, write
  and move, so the second waits; one that can't take it within 5
  seconds refuses, its file unchanged. Under R6.
  - *Check:* R6's tests: two writers at once keep all 60 rows; an
    operation refused while the lock is held.
- **F16.** The tick's record of the last row, `progress.last`, is
  missing (none added yet, or removed by `start`), unreadable, or later
  than the clock (the clock set back): it counts as no row added yet,
  and the tick adds one at once. Under R6.
  - *Check:* R6's tick test for each.
- **F17.** `watching.txt` is missing, or a line in it isn't in one of
  R6's forms: missing counts as nothing listed, and an unreadable line
  gets a row saying so; the tick keeps running. Under R5 and R6.
  - *Check:* R6's tick test for each.
- **F18.** A reviewer rewrites its state file partway through its run:
  its `Time so far` comes from the start recorded in `watching.txt`, so
  it doesn't fall back to 0:00. Under R5 and R6.
  - *Check:* R6's tick test of a state file rewritten mid-run.
- **F19.** A second tick is started while one runs (in another
  Terminal tab, say): both would find a row due and add it. The second
  refuses to start; a record left by a tick that has gone doesn't stop
  a new one. Under R5 and R6.
  - *Check:* R6's test of a second tick.
- **F20.** A command's log ends in a progress bar's carriage returns:
  read as one line, its cell would hold a carriage return and be
  refused at every pass. The tick ends a line at a carriage return too.
  Under R6.
  - *Check:* R6's test of such a log.
- **F21.** A look at GitHub (`git ls-remote` for a reviewer, `gh pr
  checks` for CI) stops to ask for a key, or hangs: the tick would miss
  its minute. Each never prompts, is stopped after 10 seconds, and says
  "couldn't tell". Under R6.
  - *Check:* R6's tests with each look replaced in turn by one that
    doesn't end: a `git` stub and a `gh` stub.
- **F22.** A `--previous` name holds `/` or `..`, or a title a line
  break: the kept file could land outside `.claude/state/`, or line 1
  break and every later row be refused. Both are refused. Under R6.
  - *Check:* R6's tests of each.

- **F23.** CI is still running, or a check has failed: `gh pr checks`
  exits 8 or 1, not 0, and a tick that took any non-zero exit as a
  failure would say "couldn't tell" for as long as CI runs. Exits 0 and
  8, and 1 with checks listed, give the checks' row; any other, or
  output it can't parse, gives "couldn't tell". Under R6.
  - *Check:* R6's tests, with `gh` replaced by a stub that prints
    checks and exits 8 (one pending), 1 (one failed), 0 (all passed,
    and again with one check listed as `skipping`, which the row shows
    as skipping) and 4 (another failure).
- **F25.** `gh pr checks` exits 1 having listed nothing: no check is
  reported yet (the CI line is added as the session pushes, before
  GitHub has registered any), or `gh` itself failed. A tick that read
  every exit 1 as "a check failed" would show a CI row with no checks.
  Exit 1 with nothing on standard output gives "no checks yet" when
  standard error says no checks were reported, and "couldn't tell"
  otherwise. Under R6.
  - *Check:* R6's tests, with a stub that prints nothing, exits 1 and
    writes `no checks reported on the 'b' branch` to standard error
    (gives "no checks yet"), and one that prints nothing, exits 1 and
    writes another message (gives "couldn't tell").
- **F24.** A fork's work so far is only new files: `git diff
  --shortstat HEAD` prints nothing for files git doesn't track, and the
  row would say none. Untracked files that git doesn't ignore are
  counted with their lines. Under R6.
  - *Check:* R6's tests, with a fork whose only change is a new file,
    and one with a new file and a tracked change.

- **F26.** Two forks run at once in the one checkout, each holding its
  own files: a diff of the whole checkout would show both forks'
  changes in each fork's row. Each row counts only the paths its
  `fork` line names. Under R6.
  - *Check:* R6's tests, with two `fork` lines naming different files,
    both files changed: each row shows one file and its own lines.
- **F27.** (Added 2026-12-10.) An operation run in a pull request's
  worktree finds the worktree's own `.claude/state/`, a stale copy the
  app made, and writes there, so the rows are lost with the worktree.
  The files are found through `--git-common-dir`, never
  `--show-toplevel`, and a pull request's in the state root beside the
  main checkout (spec 0013's R4). Under R6.
  - *Check:* R6's tests, run from a worktree.
- **F28.** (Added 2026-12-10.) A pull request listed in
  `pull-requests.tsv` has no state folder, or its table can't be added
  to (its worktree removed, its folder moved): the tick reports it as
  "couldn't look" and goes on with the others. Under R6.
  - *Check:* R6's tests, with one of two listed folders missing.
- **F29.** (Added 2026-12-10.) Two pull requests' sessions add rows at
  the same moment: each holds its own folder's lock, and the tick holds
  each folder's in turn, so no row is lost and neither waits on the
  other. Under R6.
  - *Check:* R6's tests, two writers in two folders at once.
- **F30.** (Added 2026-12-10, from the builder check.) A pull request's
  worktree is removed while its state folder and its line in
  `pull-requests.tsv` remain: its fork and reviewer rows say "couldn't
  look", and its other rows are added as usual. Under R6.
  - *Check:* R6's tests, with a removed worktree.
- **F31.** (Added 2026-12-10, from the builder check.) Looks at GitHub
  are slow for several pull requests at once: run together, each
  stopped after 10 seconds, a pass still ends within a minute. Under
  R6.
  - *Check:* R6's tests, three pull requests, each look taking 10
    seconds.

## Threat model

Honest mistakes by the author (Claude) and the maintainer: a record
written in a form the next reader can't compare, a progress table that
names the wrong work, a script that loses the table. Not a determined
insider: nothing here is a safety check, and the progress table is a
local working aid, never pushed.

## Principles and rules touched

None of the principles in "How the website is run": nothing here changes
the site. Rules in CLAUDE.md: "Reviewing a pull request", step 7 and
"When to stop" (R1, R2); "Specifying a change", under "Writing one" (R3,
R4); "Dividing the work" and "Keeping state on local disk" (R5, R6);
"Keeping the documents right" and "No code in documents" (R6, R7, R8);
and the standard, for the script and its tests (R6).

## Design

The records keep what they hold today; only their form is set. ADR
0015's Confirmation says each pull request's description carries a
review log with each round's counts by rank, what reproduced, and what
was fixed or declined; ADR 0019 adds a line for the builder check above
round 1. This spec adds to both, which aren't edited (spec 0001, R17):
the log is a table, and so is the builder check's line. It relies on ADR
0015 and ADR 0019, and creates no ADR (a decision above).

The progress script replaces `.claude/tools/progress-row.sh`, which adds
a row by copying the file's first four lines, the row, and the rest into
a temporary file and moving it into place, with no check of what it
read; since #42's round 3 it takes a lock, a folder made with `mkdir`.
The tick adds to spec 0004's R7 without changing what R7 lists: R7 says
what each report shows for each kind of work and how often running work
is checked, and the tick writes rows that show the same, at least once
a minute. It moves to `scripts/`, where the repository's other scripts that
a session runs live, with tests beside theirs; it writes only under
`.claude/state/`, which stays ignored.

## What it relies on

- **GitHub's Markdown tables (GitHub Flavored Markdown, as github.com
  rendered it on 2026-12-09).** A header row, a delimiter row, and a row
  for each entry render as a table in a pull request's description, and
  a `|` not written `\|` splits a cell, inside a code span too. Relied on
  by R1 to R4, R6. Evidence, 2026-12-09: a run: the descriptions of #40
  and #41, read with `gh pr view <n> --json body`, hold such tables,
  which github.com shows as tables; the split is CLAUDE.md's lesson "A
  pipe inside backticks still splits a Markdown table's cell", found in
  #40's check of facts.
- **The Claude desktop app's file pane (its version on 2026-12-09).** A
  Markdown file opened without a line number is shown rendered, a table
  as a table; opened at a line, it is shown as plain text. Relied on by
  R5. Evidence, 2026-12-09: what the maintainer saw, in this session,
  opening `.claude/state/progress.md` both ways.

- **`fcntl.flock` on macOS (Python 3.15.2, macOS 27.2.1).** An
  exclusive lock taken on a lock file before a read, held until after
  the new table is moved into place, stops a second writer losing the
  first's rows. Relied on by R6 and F15. Evidence, 2026-12-09: a run in
  a scratch folder: two processes each adding 300 rows to one table at
  once kept 600 of 600 with the lock, and 306 of 600 without it. The
  same day, `.claude/tools/progress-row.sh`, run twice at once 30 times,
  kept 30 of 60 rows without a lock and 60 of 60 with one (a folder made
  with `mkdir`; CLAUDE.md's lesson "Two writers lose rows unless they
  take a lock").
- **`gh pr checks`'s exit status (gh 2.103.3).** It exits 0 when every
  check passed and 8 while any is pending, listing the checks; it exits
  1 when a check failed, after listing the checks, and also when it
  fails before listing any, such as when no checks are reported on the
  branch, with a message on standard error. A cancelled check is listed
  as `fail`, and a skipped or neutral one as `skipping`, a fourth result
  besides pass, fail and pending. Relied on by R6, F21, F23 and F25. Evidence, 2026-12-09:
  `gh pr checks --help` reads "Additional exit codes: 8: Checks
  pending", and `gh pr checks 43` exited 0 with every check passed
  (run); gh's own source at v2.103.3, read as text, not run:
  `pkg/cmd/pr/checks/checks.go` returns `SilentError` when a check
  failed and `PendingError` when one is pending (lines 248 to 251), and
  the error "no checks reported on the '<branch>' branch" before
  printing anything (line 303); `internal/ghcmd/cmd.go` defines exits 1
  and 8 (lines 44 to 48) and maps an error to 1 and a pending result to
  8 (lines 188 to 191); `pkg/cmd/pr/checks/aggregate.go` puts a SKIPPED
  or NEUTRAL check in the bucket `skipping` (lines 76 to 78); and
  `pkg/cmd/pr/checks/output.go` prints a cancelled check as `fail` and
  every other bucket as it is (lines 51 to 56).
- **`git diff --shortstat HEAD` leaves out untracked files (Apple Git
  2.54.0).** Relied on by R6 and F24. Evidence, 2026-12-09: a run in a
  throwaway repository: with only a new untracked file it printed
  nothing and exited 0; after one change to a tracked file it printed
  `1 file changed, 1 insertion(+)`.
- **Spec 0004's R7 (implemented).** It lists what a report shows for a
  fork, a fresh reviewer and a command, and the tick's rows show the
  same for each. Relied on by R5 and R6. Evidence: R7's text, read
  2026-12-09.
- **`git rev-parse --path-format=absolute --git-common-dir`** (added
  2026-12-10). In a linked worktree and anywhere in the main checkout,
  it gives the main checkout's `.git` as an absolute path; without the
  option the main checkout gets a relative one, and `--show-toplevel`
  in a worktree gives the worktree. Relied on by R6 with several pull
  requests. Evidence, 2026-12-10: run in the main checkout, in `docs/`
  and in a throwaway worktree (Apple Git 2.54.0).
- **The desktop app copies `.claude/state/` into a new worktree**
  (added 2026-12-10). The copy is a snapshot, which R6 must never read
  or write. Relied on by R6 and F27. Evidence: spec 0013's "What it
  relies on", from a session the app started in a worktree on
  2026-12-10.
- **`fcntl.flock` between sessions** (added 2026-12-10). Locks taken by
  separate processes on one file on one computer exclude each other,
  whichever session started them; R6's tests already show two processes
  at once. Relied on by R6 with several pull requests. Evidence: R6's
  existing test of two writers, which runs two processes.

## Files and documents affected

By this pull request: this spec, `docs/specs/README.md` and
`CHANGELOG.md`.

By the pull request that builds this spec:

- `CLAUDE.md`: "Reviewing a pull request", step 7 and "When to stop" (R1,
  R2, R7); "Specifying a change", under "Writing one" (R3, R4, R7);
  "Dividing the work" and "Keeping state on local disk" (R5, R6, R7).
- `.github/pull_request_template.md`: the review log's comment (R1, R2,
  R3) and the "Other specs and ADRs" comment (R4).
- `docs/reviewing/spec-review.md` and `docs/reviewing/adr-review.md`: the
  placeholder for the search's list (R4).
- `scripts/`: the new progress script; `scripts/tests/`: its tests (R6);
  `.github/scan/semgrep-allowed.txt`: an entry for each of its tests
  that runs the script through `subprocess`, as the other script tests'
  entries are kept (R6).
- `docs/reviewing/fact-check.md`: it asks the checker to count every
  claim it checks and report the counts (R2).
- `docs/08-making-changes.md`, where it says a description ends with the
  log of its review rounds, and `docs/reviewing/README.md`, where it says
  how a builder check is recorded, if R8's search finds that they
  describe the form (R8).
- `docs/specs/README.md` (this spec's status), `CHANGELOG.md` and
  `TODO.md` (T147's row removed), as every build does.
- Outside the repository: `.claude/tools/progress-row.sh`,
  `.claude/tools/progress-ticker.sh` and `.claude/tools/watch-work.sh`,
  deleted from the building session's checkout (R6);
  `.claude/state/watching.txt`, `.claude/state/progress.last`,
  `.claude/state/progress.lock` and `.claude/state/progress.tick`, the
  tick's and the lock's local files, and, since 2026-12-10, the same
  per pull request folder (`<work>/` in the state root, spec 0013's
  R4; `.claude/state/<work>/` until 2026-12-11),
  `.claude/state/dashboard.md` and `.claude/state/dashboard.lock` (R5,
  R6).

## Test plan

- R1 to R5, R7: rules and templates; each check above is read in the
  pull request that builds this spec, and its evidence list names, for
  each, the file and lines that meet it.
- R6: the script's tests, run with the repository's other script tests,
  in a throwaway repository, each refusal seen to fail for its reason
  with the file unchanged (F5, F6, F8, F9, F11, F12), and the successful
  cases (F7, a row added to an empty table and to one with rows, a
  retitle, F2's `|`); the tick, run for a set number of passes with its
  clock and wait replaced (F13, F14, F16 to F18, F20, F21, F23 to F26); two
  writers at once, in separate processes (F15); a second tick (F19);
  and the name and title refusals (F22); since 2026-12-10, in a
  throwaway clone with worktrees, F27 to F31.
- R8: each search run with lines joined, and shown to find a known
  passage that wraps.
- That the forms are followed is seen only after the build merges: in
  the review log of the next pull request with rounds and of the next
  pull request of specs and ADRs, and in `.claude/state/progress.md`.

## Rollout and rollback

Nothing publishes the site, and nothing needs AWS access or a setting
changed. This spec merges first, in a pull request of specs and ADRs; the
pull request that builds it follows. To undo the build, revert its pull
request and restore `.claude/tools/progress-row.sh`,
`.claude/tools/progress-ticker.sh` and `.claude/tools/watch-work.sh`
from the session's backup; this spec stays, as every spec does (ADR 0003).

## Open questions

None.

## Follow-ups

- T14: the merge check, the other script in `.claude/tools/` that the
  process depends on, moved into a tracked script with tests.
- T158: spec 0012, which also names the once-a-minute progress rule
  (a decision above).
