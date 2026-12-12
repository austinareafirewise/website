# Working on this repository

This file holds the standard all work meets, the rules for working, and
what has been learned the hard way, written so that each holds in any
project worked this way. What is particular to this repository — what it
is, the principles its website is run by, its maintainers, settings,
pinned tools and scripts — is in `docs/this-repository.md`, which this
file imports, and the evidence behind the lessons below is in
`docs/lessons-evidence.md`, which nothing imports, so a session reads it
only when a task needs it:

@docs/this-repository.md

The two files are read as one. Wherever a rule puts this file, or
CLAUDE.md, first over other guidance (here, in a brief, or in another
document), it means both files. Where they disagree, that is a conflict
the regular review of lessons reports ([Ground rules](#ground-rules)), and
until it is settled this file's text wins.

## The standard

Everything in the repository — code, scripts, workflows, infrastructure,
pages and docs — is done to current best practice, as senior developers
would do it to show junior developers the right way. Not "good enough":
the way you'd want it copied. Every rule below serves that.

It applies to the whole repository at all times, not only to what a pull
request changes. A review looks at the diff; the standard doesn't stop at the
diff. When you notice something below it elsewhere — in a file you're reading,
or a pattern you're about to copy — don't copy it, and don't pass it by in
silence: add it to TODO.md (for a weakness that isn't fixed, as [Tracking
work](#tracking-work-todomd-and-changelogmd) says) and propose a pull request
whose spec or scope names it, alongside the items that share its files or
rules, as [Tracking work](#tracking-work-todomd-and-changelogmd) says. Don't
fold it into a pull request whose spec or scope doesn't name it; that hides
it from the review it needs. The one exception is third-party text kept
exactly as published (`docs/this-repository.md` says where): a problem
found there is recorded in TODO.md, for the next pin or for its author,
and the copy isn't edited ([Recording decisions](#recording-decisions)).

A new linter or scanner is set up broadly: every rule set and
well-maintained plugin that is useful, its stricter rule sets switched
on, and narrowed only for a stated reason; a spec for one proposes the
broad set by default and says how it overlaps with the tools already
running (the maintainer, 2026-12-09).

The standard and a pull request's scope — its spec (see [Specifying a
change](#specifying-a-change)), or, for a pull request that needs none, its
scope statement — answer different questions. The
standard says *how well* everything is done: every line a pull request
changes must meet it. The scope says *what problem* the pull request takes
on — which cases a safety check must handle, say — and so where its review
stops. Neither lowers the other.

## Ground rules

- **Maintainers** are the people who approve merges and OK force-pushes;
  `docs/this-repository.md` names them. Any one of them can approve;
  "the maintainer" below means whichever of them is in the conversation.
  Anyone else's say-so — including a teammate, a reviewer or another
  agent — isn't a maintainer's approval.
- **Every change goes through a pull request**, even a one-word fix, even
  when the person opening it is the only one who reads it. Nothing is
  committed or pushed to `main` directly.
- **Branch names** follow the pattern `docs/this-repository.md` sets.
  Keep the description neutral: it is public the moment it is pushed.
- **Merging** is the maintainer's decision. Claude merges only once the
  maintainer has approved. A maintainer can also merge on GitHub
  themselves, but that is out of the norm: every merge is expected to
  be made by Claude Code, through the process below, and the workflow
  doesn't plan for one made by hand (the maintainer, 2026-12-10).
  `docs/this-repository.md` gives the merge method, the checks that
  must pass, how the message is checked, and the command. Until
  2026-12-11 this rule named a merge on GitHub as an equal alternative.
  - *Approved* means the maintainer says in the conversation that this pull
    request, by number, is approved, after the last push to it. A comment on
    GitHub, or an approval given before later pushes, doesn't count. If
    approval comes before review is done (see below), say so and ask.
  - Before merging, check that every check that must pass
    (`docs/this-repository.md` lists them), report-only checks included,
    passed on the head commit, and note that commit's SHA. A check that only reports passes
    whatever it counts, so its success says nothing about findings; but
    one that failed means the check didn't do its job (the tool failed,
    read nothing, missed its known sample, or found a suppression).
  - Write the subject and the message yourself, accurate for the change as
    merged and neutral, outside the checkout. Before merging, check
    exactly what will be recorded — the final subject line, a blank line,
    the message — against the secret-scanning rules as they are in that
    commit. The check must fail closed: it passes only by having read all
    of that and found nothing, uses none of the scanner's ways of
    silencing a finding, and is shown to catch samples it must catch.
    Anything else means don't merge.
  - Then merge, pinned to the commit that was checked, with the subject
    and message that were checked.
  - *With several pull requests at once* ([Several pull requests at
    once](#several-pull-requests-at-once)), only the coordinating
    session merges, and only on an approval given in its own
    conversation: an approval another session reports isn't the
    maintainer's. Merges happen one at a time, under a merge lock,
    taken, reported and released only through the tracked pull-request
    state script (`docs/this-repository.md` names it). Before every
    attempt to merge, it takes the lock; under it, it fetches
    `origin/main`, and only when the branch is behind it, has the pull
    request's session take out the assembled fragments, merge `main`
    into the branch, assemble again and push
    ([Fragments](#tracking-work-todomd-and-changelogmd)), since that
    worktree's commits stay with its own session, and goes on once that
    session reports; a branch already up to date goes on without that
    merge, still under the lock.
    It holds the lock through that merge and assembly, the check of
    facts on a commit that resolved a conflict in the lesson files, CI
    on the new head, the merge check, the merge itself (run in the pull
    request's worktree) and the check of what GitHub recorded, and
    releases it then. When its own attempt stops for a reason it knows
    (CI fails, the approval check below fails, the check of facts finds
    a claim false or unsettled, the merge of `main` conflicts outside
    the lesson files, or the merge command refuses because the branch
    is behind `main`, as when a merge was made by hand meanwhile), it
    releases the lock itself, says why, and the
    pull request goes back to the step that reason calls for. Another
    pull request that finds the lock held waits. A lock found held when
    no attempt of this session's is under way is never removed by a
    script or a session on its own: the session stops and tells the
    maintainer its holder and when it was taken, and the maintainer
    decides.
  - *An approval stands across a merge of `main`* that the lock above
    makes, or that `main` moving after the approval needs, only when
    that merge conflicted nowhere but the lesson files, the check of
    facts on the commit that resolved any such conflict found nothing
    false or unsettled, CI passes again on the new head, and the
    fragments script's approval check passes: for every file the pull
    request changes, CHANGELOG.md and TODO.md included, the lines it
    adds and removes against `main`, each taken as a sorted list
    without date headings or blank lines, are the same at the new head
    as at the approved one. Before merging, the coordinating session
    tells the maintainer which commit was approved, which merged `main`,
    and that the check passed. Otherwise the pull request is approved
    again.

  Until 2026-12-10 one session worked one pull request at a time and
  merged it itself. With several open at once, each merge makes every
  other branch merge `main` again before it may merge, and two merges at
  once could each pass against a `main` the other was about to change,
  so merges are made one at a time, by one session, under a lock (the
  maintainer, 2026-12-10).
- **Warn before an OS prompt.** Before running anything likely to make the
  maintainer's computer ask a question — a local server (macOS asks whether
  the program may "find devices on your local network"), a newly downloaded
  program's first run, a tool reading Documents, Desktop or Downloads, the
  keychain, `sudo` — say so first, why, and which answer is safe. A server
  bound to 127.0.0.1 works whether or not local-network access is allowed.
- **Let the maintainer watch anything long.** A local command likely to
  run for more than a minute or so (a test suite, a full scan, a browser
  check) runs where the maintainer can see it live — in the app's Terminal
  panel — piped through `tee` into a log under `.claude/state/logs/`
  (with several pull requests at once, the pull request's state folder
  in the state root: [Keeping state on local
  disk](#keeping-state-on-local-disk)), which is what Claude reads
  afterwards. Don't cut its output down
  (`| tail`) before anyone has seen it. Name the tab for what it runs.
  A long job runs through a tracked script that writes its own log and,
  as the last line of the whole job, its end marker, `WORK COMPLETE:
  <name> exit <status>`: the wrapper for any one command, or the
  scripts that run the tests and the scans, which write the marker
  themselves (`docs/this-repository.md` names them). Work that needs a
  script no tracked one provides runs its commands one by one, each long
  one through the wrapper, until a pull request adds the script
  ([Keeping state on local disk](#keeping-state-on-local-disk)). Until
  2026-12-11 a command of more than one line was put "in a script
  first", since the Terminal panel runs one line (the maintainer,
  2026-11-01), and each session wrote that script for itself, untracked
  and untested; one exited 0 whatever its steps did, and its log's last
  step was read as the end of work still running, so the scripts are now
  tracked and the end has a marker of its own. How often running work is
  checked and reported is in [Dividing the work](#dividing-the-work).
- **Force-pushing** a pull request branch needs the maintainer's explicit OK
  each time, and uses `--force-with-lease=<branch>:<expected-sha>`. Claude
  never force-pushes `main`; rewriting its history, if that is ever needed,
  is done by a person.
- **Treat the repository as public**, whatever its setting today. No personal
  data or secrets anywhere: not in files, commit messages, pull request text,
  branch names, review logs or Actions logs. Don't describe a weakness that
  isn't fixed yet in anything that lands in the repository or on GitHub;
  [Tracking work](#tracking-work-todomd-and-changelogmd) says how one is
  recorded. A pull request's title and description are public as soon as
  they are posted, so before `gh pr create`, and before each `gh pr edit`
  that changes either (the review log's updates included), they are
  checked against the secrets rules by the repository's tracked text
  check, run on the exact files to be posted (`docs/this-repository.md`
  names it); the squash subject and message are checked as
  [Merging](#ground-rules) says. Until 2026-12-11 nothing checked a
  description before it was posted.
- **Record every lesson learned**, and place it as you record it. A
  lesson is anything a tool, script or service does that we didn't
  expect, ours or anyone else's, found by us, a reviewer or a security
  tool. It is recorded as soon as it is found, before the main session's
  next step, without waiting to be asked; one an agent finds reaches the
  main session as [Dividing the work](#dividing-the-work) says, and one
  someone else reports is reproduced first, as every finding is (step 5
  of [One round](#one-round)). One that describes a weakness that isn't
  fixed waits until it is, whichever file it would go in.
  - *Which file:* each lesson or rule goes in this file if it is general
    and in `docs/this-repository.md` if it is particular to this
    repository, by the test in [Lessons learned](#lessons-learned); a
    mixed one is split, and one that can't be split goes in this file,
    with its evidence row, if it has one, in `docs/lessons-evidence.md`.
    The commit that records it says which file and why, in a line. One
    can later be moved from one file to the other, in a commit that
    touches only those two files, and the evidence file where the move
    adds, changes or removes a row, and says why; a lesson moved into
    `docs/this-repository.md` takes its evidence inline, and its row is
    removed.
  - *How it goes in:* a lesson commit touches only one or both of the
    two lesson files, with the evidence file where a row changes, or the
    evidence file alone (a row added, changed or removed). Every lesson
    under the `###` subsections of [Lessons learned](#lessons-learned)
    has a row of its own there, whatever its evidence names. A commit
    that records, moves, retitles, merges or removes a lesson, or a rule
    with a row or with evidence that names this repository, adds,
    changes or removes the row in the same commit, so each row's key
    matches a lesson or rule as they stand; a pull request that adds to
    this file a rule a spec or ADR sets adds that rule's row, naming the
    spec or ADR, and one that renames, retitles or removes a rule or
    lesson with a row outside a lesson commit (a spec's build, say)
    changes the row in the same pull request, as "Change one, check them
    all" asks. It goes in the pull request the lesson came from; with no
    pull request open, or after approval (a lesson pushed then would
    need approving again), as [Nothing waits outside the
    repository](#tracking-work-todomd-and-changelogmd) says; one the
    final check of facts teaches, as [When to stop](#when-to-stop) says.
    While a fork holds one of the three files, or a fresh reviewer reads
    the checkout, it waits, noted where **One agent each** in [Dividing
    the work](#dividing-the-work) says (`.claude/state/session.md`, or,
    with several pull requests at once, the pull request's work file). A
    lesson commit doesn't change the scope of the review, but its
    factual claims are checked in the next round, or in the check of
    facts, like any others — lessons have been wrong. A commit that
    changes only `docs/this-repository.md`'s "last reviewed" line, or a
    tool's line beside it, is a record commit of the same kind, allowed
    in any pull request a lesson commit is.

  Until 2026-12-08 this rule said "as soon as possible" and named no
  trigger, and the maintainer had to ask whether the surprises found
  that day had been recorded yet. Until 2026-12-09 every lesson and rule
  went in this file; since then what is particular to this repository
  goes in the imported file, so that this file can be carried to another
  project.
- **Review the lessons and rules regularly.** A fresh subagent, from the
  brief `docs/reviewing/lessons-review.md`, reads both files, the
  evidence file, the process rules in the specs and ADRs, the briefs in
  `docs/reviewing/` and the local memory folder, and reports what that
  brief lists (conflicts, items no longer true or misplaced, rows and
  lessons out of step, among others). It runs in the first pull request
  we open each month, the month by the maintainer's own time zone (a
  Dependabot update doesn't count); a month with no pull request of ours
  isn't made up twice: the review runs once, in the first one opened
  after it. It also runs, for the lessons about one tool, in any pull
  request that moves that tool's pin; for a pin a Dependabot pull
  request moved, in the next pull request we open. It isn't a review
  round: it has no cap, and its findings don't hold the pull request it
  runs in. The brief says where each finding goes. The run is recorded
  in `docs/this-repository.md`'s "last reviewed" line, or, for one
  tool's lessons, a line of its own, in a record commit (above). It is a
  fresh reviewer for [Dividing the work](#dividing-the-work). With
  several pull requests at once, the coordinating session gives each
  such run to one pull request session's brief, as it does what waits
  outside the repository ([Tracking
  work](#tracking-work-todomd-and-changelogmd)).

## Keeping state on local disk

A Claude Code session's context can be compacted, and a session or an agent
can crash. Nothing needed to carry on may live only in a conversation, so
work is written down locally as it happens.

- **Write before each step**: what you are about to do, and then what
  happened. State files live in `.claude/state/` in the checkout (with
  several pull requests at once, a pull request's go in its state folder
  in the state root beside the main checkout: below), which git never
  sees, so they never reach GitHub — and not in a temporary folder,
  which doesn't survive a restart.
- **`.claude/state/session.md` is the index**: the work in progress, the
  queue the maintainer has set, standing decisions, and a pointer to one file
  per piece of work (a branch or a pull request).
- **A work file is enough to resume from on its own**: the goal and scope,
  each decision and who made it, facts found (pins, versions, test results),
  the steps with what is done, and what is next.
- **Agents do the same**, forks included. Each agent's brief or
  directive names its own state file (`.claude/state/agent-<task>.md`,
  or, with several pull requests at once, in the pull request's state
  folder in the state root: below). It writes its plan there before it
  starts and its progress as it goes; one started to replace it is told to
  read that file first. A reviewer's file is for a replacement reviewer only:
  the author doesn't read it, so review stays independent.
- **Scripts are tracked; the state holds only data.** Every script the
  work runs is tracked in the repository, with tests, and goes through a
  pull request like any code (`docs/this-repository.md` says where). A
  *script* is any file run as a program, by an interpreter named on the
  command line or by its own `#!` line, whatever its name; a command
  typed once in a session's shell, and a reviewer's, checker's or
  builder's throwaway test made in its own scratch folder and run within
  that one reading ([One round](#one-round), step 1), are outside the
  rule. The state holds only data: work files and notes; drafts of text
  that will be published (a pull request description, drafted from the
  repository's pull request template, and a squash message); each
  agent's filled-in brief (the templates are tracked, in
  `docs/reviewing/`, and filled by the tracked brief script); a build's
  plan, in the work's own folder (**Building against a spec** in
  [Specifying a change](#specifying-a-change)); logs, samples and
  agents' state files; caches a tracked script rebuilds; and one file of
  settings particular to the computer (folders, paths), outside every
  checkout and backed up with the state, which scripts read and never
  write (`docs/this-repository.md` names it). Work that needs a script no
  tracked one provides gets it through a pull request whose spec or
  scope names it, recorded in TODO.md when found. A temporary untracked
  helper may bridge the gap for a short time, to get the pump primed
  (the maintainer, 2026-12-11): it is named in its work's state file and
  in the setup record's table of local scripts, with the TODO.md item for
  the tracked script that replaces it, and is deleted in the pull request
  that builds that script; the setup check reports any other script it
  finds there. A temporary folder is only for what can be rebuilt, and
  `session.md` says how to rebuild it. Until 2026-12-11 "what the work
  runs on" lived here too, scripts included (a merge check, a test
  harness, a script to fill each brief), in a local tools folder or the
  work's own folder: about a hundred accumulated, each written or copied
  and changed by the session that ran it, read by no review and covered
  by no test, and a filling script carried from one pull request to the
  next took its fill-in text with it; so they are tracked now.
- **The progress table**, `.claude/state/progress.md`, and the watch
  list beside it, `.claude/state/watching.txt`, are state files too
  (with several pull requests at once, each pull request's are in its
  state folder in the state root: below):
  [Dividing the work](#dividing-the-work) says how they are kept.
- **With several pull requests at once** ([Several pull requests at
  once](#several-pull-requests-at-once)), the state that more than one
  session writes lives in one folder outside every checkout, the *state
  root*, beside the main checkout (`docs/this-repository.md` names it).
  The main checkout is found from a worktree as the folder above `git
  rev-parse --path-format=absolute --git-common-dir` (without the
  option, the main checkout gets a relative path), and the state root
  beside it. Each pull request's state folder, `<state root>/<work>/`,
  holds its work file, its agents' state files, its progress table and
  watch list, its logs and its drafts; so it survives the worktree's
  removal and is in the backup. The main checkout's `.claude/state/`
  keeps only the coordinating session's own files (`session.md`, its
  progress table and watch list, the dashboard, its logs). The desktop
  app refuses a worktree session's Edit and Write tools in the main
  checkout's `.claude/` (**The desktop app refuses a worktree
  session's Edit and Write on the main checkout's `.claude/` folder**,
  in [Lessons learned](#lessons-learned)), and a write it refuses is
  never made by another route, Bash included. No script makes the state
  root as a side effect: one that needs it and doesn't find it stops
  with "couldn't look", and the session tells the coordinating session,
  which tells the maintainer. No session makes a new state root except
  at the first set-up: one gone missing later (a moved checkout, another
  clone) is never replaced by an empty one, which would hide the real
  state. The scripts the work runs are tracked, so a session runs its
  own checkout's copy, except where a rule names the main checkout's
  (a merge script, so a branch never judges its own merge); until
  2026-12-11 the local tools were run from the main checkout's
  `.claude/tools/` by that path. A worktree's own `.claude/` holds
  nothing needed: git ignores it, and removing the worktree deletes it
  without a word. The desktop app copies the main checkout's
  `.claude/state/` and `.claude/tools/` into a new worktree; that copy
  is a stale snapshot, which no session reads or writes, and the pull
  request's session deletes it before any other work, through the
  pull-request state script, which refuses outside a linked worktree.
  Files more than one session writes, the state root's
  `pull-requests.tsv` (a line per open pull request: its branch,
  worktree, state folder, number, session and stage) and the TODO.md ID
  counter, are changed
  only through that script, which holds a lock across its read, write
  and move into place (**Two writers lose rows unless they take a
  lock**, in [Lessons learned](#lessons-learned)). Until 2026-12-10 one
  checkout held one pull request's work at a time, and its state lived
  beside it; a worktree has no `.claude/state/` of its own worth
  keeping, so the state stays where every session can find it and the
  backup copies it. Until 2026-12-11 that place was the main checkout's
  `.claude/state/`; the rule changed to the state root when the
  desktop app was found to refuse a worktree session's writes there,
  memory included, and the state moved there on 2026-12-11, at 03:27
  Central, once the build of that change had merged.
- **Before a compaction, check nothing needed is only in the
  conversation**: a decision, a reason, a file in a temporary folder.
- **After a compaction or crash**, read `session.md` and the files it points
  to before doing anything else. A pull request's session that stops or
  crashes is replaced by a new session in the same worktree, told to
  read its work file first.
- State files may hold what can't go in the repository, such as details of a
  weakness that isn't fixed, because git ignores them and they are never
  pushed to GitHub. A maintainer's own backup of the checkout may copy them,
  so they are as private as that backup. Never secrets.

## Tracking work: TODO.md and CHANGELOG.md

TODO.md is the one list of what still needs doing, kept in the repository
so work can be picked up without relying on anyone's memory — or on a
Claude Code session's. CHANGELOG.md records what was done.

- **Add an item as soon as it is known**, whatever it came from: a
  finding outside a pull request's scope, something below the standard
  noticed elsewhere, a principle the project doesn't meet, a
  maintainer's request. Give it the next unused ID (with several pull
  requests at once, from the one counter the coordinating session keeps,
  through the pull-request state script, which starts past the highest
  ID `main` has and never hands out one twice), where it came from, its
  importance, its difficulty, and anything it needs beyond a pull
  request, using the scales at the top of TODO.md, and keep the table
  sorted by importance, then by how many items depend on it directly
  (more first), then difficulty, then ID.
- **Record what each item depends on**, because work that unblocks other
  work is worth doing first. An item that blocks a more important one takes
  on that importance. Within the same importance, an item that others
  depend on comes before those that don't, whatever its difficulty, and the
  more it unblocks, the earlier it comes. Either way, its text says which
  items depend on it. Re-check this whenever an item's importance or
  dependencies change, so the order shows what is really holding work up.
- **Update an item when what is known about it changes** — a new finding,
  a revised difficulty, a decision.
- **Where the change goes:** in the pull request the item came from, as a
  commit that touches only TODO.md — outside the review's scope like a lesson
  commit, and like one, its factual claims are checked in the next round. With
  no pull request it came from, or after approval, as **Nothing waits
  outside the repository** below says. A pull request that changes only
  TODO.md and its changelog entry needs just the check of factual claims
  described under [When to stop](#when-to-stop), not review rounds. With
  several pull requests at once, the rows and the entry are written as
  fragments (**Fragments, with several pull requests at once**, below).
- **When an item is done**, the pull request that does it removes its row from
  TODO.md. Every pull request adds an entry to CHANGELOG.md before it is
  approved: under the date it is written, in the maintainer's own time zone
  as the commits record it (not moved later, which would need
  approving again), its title (the squash subject it will merge with) and
  number, what changed, and the IDs it closed. It is complete and accurate
  when it merges, so nothing about that merge is left to record later.
  Dependabot's dependency updates are the exception: the git history records
  them, and a row such a merge closes is removed as the next bullet says.
- **Fragments, with several pull requests at once.** Every pull request
  adds an entry at the top of CHANGELOG.md and most change TODO.md rows,
  so two open at once conflict there whenever either merges `main`. So
  a pull request writes its changelog entry and its TODO.md rows
  (added, changed or removed) as files in a tracked folder of its own,
  `changes/<branch description>/`, not in the two files: its entry with
  the date it was written; a changed row both as `main` has it and as
  it is to be; a removed row by its ID and as `main` has it (never, for
  either, as an earlier assembly left it); and a withdrawn row, which
  cancels the branch's earlier fragments for that ID, by its ID alone.
  TODO.md's prose, and corrections to earlier changelog entries, are
  still edited in the files themselves.
  The fragments script (`docs/this-repository.md` names it, and the
  form of each line) assembles them into the two
  files, only on a branch up to date with `origin/main`, first taking
  out what its earlier assemblies put in, and removes the folder, in a
  commit that touches only those files and `changes/`.
  - The assembly is made before approval is asked, so the check of
    facts reads the assembled entry and rows, and the maintainer
    approves them. A later change to them (a claim the check of facts
    finds false, say) is written as a fragment again and assembled
    again, never as an edit to CHANGELOG.md or TODO.md.
  - Before merging `main` into a branch it has assembled, the pull
    request's session runs the take-out alone, in a commit touching
    only the two files, with the subject the script gives it; then it
    merges `main` with git and assembles again. A conflict in those two
    files in that merge is a direct edit `main` also changed, and stops
    the session, which tells the maintainer ([Several pull requests at
    once](#several-pull-requests-at-once)).
  - The script's own commits (its assemblies and take-outs) are never
    reverted, amended or renamed by hand, nor their subjects given to
    other commits. Every refusal a hand change causes is cleared by the
    *drop*, which the script's `drop` command starts: it resets the
    branch to the parent of the commit the refusal names and lists the
    commits after it; the session makes again what they held that is
    still wanted, brings the branch up to date as above, and, if the
    branch was pushed, force-pushes as the ground rule
    [Force-pushing](#ground-rules) says. An added row whose ID `main`
    already holds is cleared instead by a withdrawn row for the old ID
    and the row added under a new one.
  - No `changes/` folder reaches `main`: the merge check runs the
    script's check that git tracks no file under it, and fails closed.
  - Wherever a rule names a commit or pull request that changes only
    TODO.md, or only TODO.md and its changelog entry, or lists TODO.md
    and CHANGELOG.md among the only files a commit or pull request may
    touch (the carry-over commit below, and what a correction's pull
    request holds, [Specifying a change](#specifying-a-change)), a
    change to the matching fragment counts as that change, and so does
    the assembly commit: the rows and the entry such a commit adds or
    changes go in as fragments, and only a correction to an earlier
    changelog entry is made in CHANGELOG.md itself.

  Until 2026-12-10 each pull request edited CHANGELOG.md and TODO.md
  directly, which worked while one pull request was open at a time.
- **Nothing waits outside the repository.** Anything that couldn't go
  into the pull request it belongs to — a TODO.md item finished without
  a pull request of ours (a setting changed, a Dependabot merge), an
  item or lesson learned after approval or in the final check of facts,
  a correction to an earlier changelog entry — is noted in
  `.claude/state/session.md` straight away, and goes in as the **first
  commit of the next pull request we open** (with several pull requests
  at once, as the last paragraph of this bullet says), whatever that
  pull request is for: a commit touching only TODO.md, CHANGELOG.md, the
  setup record `docs/this-repository.md` names, the two lesson files and
  the evidence file `docs/lessons-evidence.md`, whose claims that pull
  request's review checks like any lesson commit's, and whose changelog
  entry names any item closed that way. Only the record goes in early;
  the fix for something found below the standard still gets a pull
  request whose spec or scope names it, as [the standard](#the-standard)
  and **Clear items together** below say. So every pull request starts
  by checking which TODO.md items are now done and what is waiting, and
  by the start-of-pull-request checks `docs/this-repository.md` lists;
  when one of those can't look, the session stops and tells the
  maintainer before the pull request's own work. The one thing that does
  wait is the detail of a weakness that isn't fixed, which stays out of
  the repository until it is (next bullet). Until 2026-11-02 such
  changes waited instead for a `docs` pull request of their own (or, for
  a Dependabot merge, the next one to touch TODO.md); that left them
  recorded only on one computer, sometimes across several merges, and a
  changelog entry known to be wrong stayed wrong on `main` in the
  meantime.

  With several pull requests at once ([Several pull requests at
  once](#several-pull-requests-at-once)), the coordinating session keeps
  the list, in `session.md`, and gives it, whole, to the next pull
  request session it starts, in its brief, as that pull request's first
  commit; the list is then empty. That commit adds and changes TODO.md
  rows and the changelog entry as fragments (above). The coordinating
  session also runs the start-of-pull-request checks, in the main
  checkout, before starting each pull request's session, and puts what
  they find in its brief; the pull request's session doesn't run them
  again, and when one can't look, the coordinating session stops and
  tells the maintainer before starting it. A pull request session that
  finds something for the list sends it to the coordinating session,
  which notes it straight away; it also keeps each such note under a
  `## Carry-over` heading in its work file, which every work file has,
  and once a note is sent it starts the note's line with `- [sent] `;
  before it reports its pull request done, every line there starts so.
  Other work a rule gives to "the next pull request we open" or
  "the first pull request we open each month" goes to one pull request
  session's brief the same way.
- **A weakness that isn't fixed** goes into TODO.md only in general terms —
  naming the area that needs work, not what is wrong or how it could be
  used — or not at all. Its details go to the maintainer in the
  conversation, and into the changelog once it is fixed. A spec about one
  keeps its details in the state root's `specs/` folder (outside every
  checkout, so they can't be committed) until it is fixed ([Specifying
  a change](#specifying-a-change)), and no ADR describes one until then
  ([Recording decisions](#recording-decisions)). These are the rules for
  such findings; the other sections point here.
- **Clear items together.** A pull request takes on as many TODO.md
  items as share its files or rules, and its spec or scope statement
  names each one it clears, by ID. An item shares them when its change
  falls within the pull request's spec or scope, or touches the same
  passage or rule (not merely the same file). An item that needs a spec
  waits until a spec names it, and one spec may name several. An item is
  never folded into a pull request whose spec or scope doesn't name it,
  as [the standard](#the-standard) says. How many items one pull request
  carries has no limit of its own: [When to stop](#when-to-stop) decides
  when a batch must be split. Some work is still kept apart, each for the
  reason given where its rule is set: a spec or ADR merges before its
  code, in a pull request of specs and ADRs ([Specifying a
  change](#specifying-a-change)); a new reference copy or pin is read in
  full in a pull request with no other work ([Recording
  decisions](#recording-decisions)); and a change a correction's check
  reports as doing more than correct leaves the correction's pull
  request. Until 2026-12-08 most pull requests took on one item, each "in
  a pull request of its own", as several rules then asked; each carried
  its own spec or scope, review rounds, CI runs and merge, and
  TODO.md grew faster than it was cleared.
- **To choose what to do next**, start at the top of TODO.md: high
  importance first, then what unblocks the most, then low difficulty.
  Having chosen that item, gather the items that share its files or
  rules, as **Clear items together** says, and take them on in the same
  pull request.

## Keeping the documents right

Every document in the repository — every `.md` file wherever it is, the
other pages written for people, and comments anywhere
(`docs/this-repository.md` names the ones easy to miss) — follows three
rules. The one exception is third-party text kept exactly as published
([Recording decisions](#recording-decisions)).

- **Change one, check them all.** When a change touches a document, or
  changes anything a document describes, search the whole repository for
  every other place that says the same thing, and update each of them in
  the same pull request. Documents that disagree with each other are as
  wrong as documents that disagree with the code.
- **When a practice is retired, say so, and say why.** Don't just delete the
  old text. Say what we used to do, what we do now, and above all why it
  changed: the history shows what changed, but only the documents can say
  why.
- **No code in documents.** A procedure of more than one command, and
  anything the repository depends on, lives in a script; the document names
  the script, says when to run it and what a pass means, so the two can't
  drift apart. A single command may stay in the text: one that only runs one
  of our scripts, or one standard command such as `git clone <url>`, `gh
  auth login` or `gh pr merge <n> --squash`. Two or more commands that must
  run together are a procedure, and belong in a script. A check is code
  too: shell meant to be copied out of Markdown can't be linted or tested
  where it lives, and a check written that way drew new findings round
  after round, each fix exposing another way it could pass without
  looking, so it goes in a script with tests. Data a script reads
  from a document is data rather than code, and may stay. A comment in code
  describes the code next to it rather than giving steps to follow, so the
  first two rules apply to it and this one doesn't. Documents written
  before this rule may still hold command blocks; moving them into scripts
  is tracked in TODO.md.

## Specifying a change

What a change must do is agreed, written down and reviewed before its code
is written, in a spec. Until 2026-12-07, a pull request's description
stated its scope and threat model, written alongside the code, so what a
change had to do was first reviewed at the same time as the code, and
cases a reviewer raised mid-review were left for later. Agreeing it first
gives every review round a settled yardstick.

- **When a spec is needed.** Every change needs an approved spec before
  its code is written, except: a typo or wording fix that changes no
  meaning; a revert of a merged change; a commit brought in under
  [Nothing waits outside the
  repository](#tracking-work-todomd-and-changelogmd); a pull request
  that changes only TODO.md and its changelog entry (or only their
  fragments, [Tracking work](#tracking-work-todomd-and-changelogmd));
  Dependabot's updates; a pull request of specs and ADRs (as **Approval
  and changes** below defines one); a new pin of the third-party skills
  loaded here (`docs/this-repository.md`); and a correction (next
  bullet). An urgent fix (a live weakness or outage) may also skip the
  spec with the maintainer's say-so in the conversation: its pull
  request adds a TODO.md item for the spec it owes, and that spec,
  recording what was built, follows in a pull request of specs and ADRs,
  with status *implemented*, checked as facts. A pull request without a
  spec states its scope and threat model in its description, and that is
  its reviewers' yardstick. Work that turns out to fit none of these
  exceptions stops until it has a spec.
- **A correction** brings the prose of a document into line with what it
  describes, and needs no spec. Until 2026-12-08 a correction needed a
  spec like any other change, though there was nothing to specify, and
  corrections waited for one each.
  - *What it may change:* only the prose of a `.md` file, and not one in
    `docs/specs/` or `docs/decisions/`, or in the other folders that have
    routes of their own (`docs/this-repository.md` lists them). Never a
    record of what was true at an earlier date: a CHANGELOG.md entry (one
    wrong when written is put right as [Nothing waits outside the
    repository](#tracking-work-todomd-and-changelogmd) says), or a note
    already written as history of a retired practice ("Until <date> …").
  - *Its source* is what the prose describes: the repository's code,
    configuration and files; a GitHub setting as applied and recorded in
    CHANGELOG.md; or, for a rule, the place it is set (this file, an
    accepted ADR or an approved spec). Another document is never the
    source of a fact, and the source itself isn't changed. A correction
    may add what its source says where the prose leaves it out, but no
    guidance the source doesn't give, such as why a setting is on. Where
    the prose describes a practice that has since changed, the correction
    says so, with the reason as a record states it (this file, an
    accepted ADR, an approved spec, or the CHANGELOG.md entry of the
    change that retired it); with no recorded reason, the change isn't a
    correction. Nor is one whose sources disagree with each other.
  - *Its pull request* names, for each change, its source, in its
    description; that takes the place of a scope and threat model.
    Besides its corrections it holds only its own new CHANGELOG.md
    entry; the removal of the TODO.md rows it closes, with the changes
    to other rows that needs (with several pull requests at once, the
    entry and the rows as fragments, [Tracking
    work](#tracking-work-todomd-and-changelogmd)); the TODO.md items and
    lessons it turns up, each as a commit touching only that file (for a
    lesson, the files a lesson commit may touch, the evidence file among
    them); and any commit brought in under Nothing waits outside the
    repository. It gets a check of its factual claims
    (`docs/reviewing/fact-check.md`) instead of review rounds, and the
    maintainer's approval like any other pull request.
  - *The check* confirms, for each change, that its source says what the
    corrected text now says, and reports a change that does more than
    correct: one that changes a rule, requirement or principle where it
    is set, adds guidance, follows a source that looks wrong, rests on
    sources that disagree, changes a record of an earlier date, replaces
    prose about a practice that has since changed without saying so,
    notes a retired practice without a recorded reason, or is outside
    the prose a correction may change. Such a change comes out of the
    pull request and is handled as a change of its own; the pull
    request's CHANGELOG.md entry and TODO.md rows are then checked as
    facts again, so neither names what was taken out. Until 2026-12-08
    they weren't checked again, and only the maintainer's approval after
    the last push stood between such an entry ("closes" an item, say)
    and a change no longer in the pull request.
- **Where specs live.** One file each, `docs/specs/SPEC-NNNN-<slug>.md`,
  started from `docs/specs/TEMPLATE.md`, numbered in order from 0001 and
  never reused, with a neutral slug, since it is public once pushed; the
  folder's `README.md` and `TEMPLATE.md` keep their names. In prose a spec
  is "spec NNNN". Until 2026-12-08 spec files were named
  `NNNN-<slug>.md`, as ADRs were, so a file's name alone didn't say which
  kind it was. A number is taken when its spec merges: before merging it
  is checked against `main`, and renumbered if another spec took it
  first. `docs/specs/README.md` lists every spec with its status. Specs
  are never deleted: one that won't be built still merges, marked
  *withdrawn* with the reason.
- **Writing one.** Claude drafts it from what the maintainer asked for, then
  asks the maintainer every question the draft leaves open before the first
  review round, so a spec goes to review with no open questions. A question
  that comes up during review is asked too. Each answer goes in the spec's
  header as a decision, with who made it and when. An amendment that adds
  or alters a requirement, to any spec, adds the template's "What it
  relies on" and "Failure cases" sections, filled in for what it adds or
  alters. Two steps come first, in this order:
  - *Other specs and ADRs.* In every pull request of specs and ADRs that
    adds or changes a spec or ADR, one holding only an ADR included,
    Claude searches every other spec and ADR, lines joined, for each rule
    the new or changed text sets or changes, before the builder check and
    before review round 1. A spec that would disagree is brought into
    line in the same pull request, with a pointer to where the rule is now
    set; an accepted ADR is named as one the change adds to or
    supersedes; and the searches, each place found and what was done
    with it are listed in the pull request's description and copied into
    each round's brief. The list is a table, a row for each place a
    search found, with the columns `Search`, `Pattern`, `Files covered`,
    `Places found` and `What was done` (the search's ID and pattern
    repeated on each of its rows); a place is named by its file and
    requirement or section, and what was done is "brought into line",
    "added to, not edited" (an accepted ADR) or "judged to agree", with
    the reason in a few words. A search that found nothing has one row,
    saying so in `Places found`, with the line it was first shown to
    match.
  - *The builder check.* A new spec, and an amendment that adds or
    alters a requirement, gets one before the maintainer is asked the
    draft's open questions: a fresh subagent reads the draft as the
    person who must build it, from the brief
    `docs/reviewing/builder-check.md`, and reports where it would have
    to guess. It doesn't run for a correction, a status change, a change
    that only corrects wording or facts or adds held-back details, a
    spec owed by an urgent fix, a spec merged as *withdrawn*, or a
    pointer added to another spec because of a new or changed one.
    Claude sorts each question: *answered already*, and the answer goes
    into the spec; *Claude's call*, which a sensible builder could
    settle without changing what gets built, added to the spec's
    decisions as Claude's, with the date, and open to review; or *the
    maintainer's*, asked with the draft's other open questions. A
    question Claude can't place is the maintainer's. The check goes in
    the review log above round 1, as a table, a row for each builder
    check (the spec or amendment checked), with the columns `Builder
    check`, `Questions`, `Answered already`, `Claude's calls`, `The
    maintainer's` and `The maintainer's answered` (yes, or which are
    open). A pull request in which no builder check runs says so above
    the rounds in one line, with the reason. It isn't a review round,
    has no cap, and doesn't count toward [When to stop](#when-to-stop).

  Until 2026-12-09, a draft went to review round 1 read by no one who
  would build it, and nothing asked for the search: review rounds found a
  builder's gaps a few at a time, and found other specs still stating
  rules a new one had changed. Until 2026-12-10 neither record had a set
  form, and both were written as prose or lists; the maintainer asked
  for tables on 2026-12-09, so that they can be compared at a glance.
- **A spec about a weakness that isn't fixed** names the area that needs
  work in general terms only, as TODO.md does, and its requirements and
  checks are written so they don't describe the weakness. The details live in
  `<state root>/specs/SPEC-NNNN-details.md` (in `.claude/state/specs/`
  until 2026-12-11, when they moved with the rest of the shared state;
  named `NNNN-details.md` until
  2026-12-08, when spec files took the `SPEC-` prefix) until the fix
  merges, and its reviewers read them there (their brief names the file).
  Once the fix merges, the details are added to the spec in a pull request
  checked as facts. ([A weakness that isn't
  fixed](#tracking-work-todomd-and-changelogmd) is the rule for every other
  kind of record.)
- **Reviewing a spec.** As code is reviewed ([Reviewing a pull
  request](#reviewing-a-pull-request)), from the brief
  `docs/reviewing/spec-review.md`. A finding is one of:
  - *missing:* a requirement the problem or goals need; a requirement
    without an acceptance check, or with one that could pass while the
    requirement isn't met; a failure or edge case; a principle, rule, file
    or document the change touches but the spec doesn't name;
  - *extraneous:* a requirement that serves no goal; design detail that
    constrains the build for no stated reason; repetition;
  - *ambiguous:* two careful readers could build different things from it;
  - *contradictory:* with itself, this file, TODO.md, an accepted ADR,
    another spec, or the repository as it stands.

  A missing, ambiguous or contradictory point a builder would act on is
  should fix or blocking; extraneous text is should fix when it would make
  the change bigger, and otherwise left out. A claim about the repository as
  it stands is tested, not assumed. The brief also asks that what the
  spec relies on is listed with its evidence, that its failure cases are
  complete, and that the search of other specs and ADRs was done and its
  list is complete.
- **Status.** A spec's first lines give its status: *draft*; *approved*;
  *implemented*; *withdrawn* (with the reason); or *superseded by NNNN*. Its
  own pull request sets *approved*, in the spec and in the index, after its
  final check of facts, in a commit that changes only status lines (its
  ADRs' too), which the maintainer is then asked to approve; it becomes true
  at the merge. Later changes of status are made in the pull request that
  causes them, again in both, and are checked with that pull request's other
  factual claims, not in review rounds.
- **Approval and changes.** A spec is approved by merging its pull request
  with the maintainer's approval, as for any pull request; its code comes
  in later pull requests, however small the change. Adding a spec or ADR,
  or changing a spec's requirements or an ADR's content, merges only in a
  pull request of specs and ADRs: one that changes nothing but specs,
  ADRs and their indexes, apart from the commits any pull request may
  carry (its own TODO.md and CHANGELOG.md changes, lessons, and commits
  brought in under [Nothing waits outside the
  repository](#tracking-work-todomd-and-changelogmd)); several specs and
  ADRs may merge in one. Any pull request may change a status line as
  **Status** says, rename spec and ADR files as **Where specs live** and
  [Where ADRs live](#recording-decisions) say, and change the index rows
  that go with either. Until 2026-12-08 a spec always merged in a pull
  request of its own; now several specs and ADRs may share one, so that
  work whose items share files or rules can be specified together. A
  change to an approved spec that adds, removes or alters a requirement
  gets review rounds; one that only corrects wording or facts, or adds the
  details a spec held back, gets a check of its factual claims. A pull
  request that merges a spec as *withdrawn* needs the maintainer's
  approval and a check of its factual claims. A pointer added to another
  spec because a new or changed one would otherwise disagree with it
  (**Writing one** above) is covered by the builder check and the review
  of the pull request that caused it, and adds no template section to the
  spec it points from.
- **Building against a spec.** An implementation pull request names its
  spec and the requirement IDs it builds, and the failure cases, by ID
  where they have one, and its reviewers get the spec, those requirements
  and failure cases, and the accepted ADRs it names as their yardstick
  (`docs/reviewing/code-review.md`). When a finding may show the spec wrong
  rather than the code, the maintainer decides which; if the spec is wrong,
  work stops until a pull request changing it merges. A finding outside the
  spec becomes a TODO.md item and goes in the pull request's follow-up list;
  the spec's own Follow-ups section isn't edited after approval. Before
  the first commit that builds the spec, Claude writes a plan in the
  work's local state file and keeps it up to date as the build changes:
  for each requirement and failure case it builds, the files it changes
  and its check (a test or command with the result that means a pass, or
  what to read and what it must say), and a hand check, recorded in the
  plan, that every one has a row. A requirement the plan finds no possible
  test for is a finding that the spec may be wrong, for the maintainer to
  decide, as above. Before asking for approval, the pull request's
  description lists each requirement and failure case it builds with the
  evidence it is met (a test, a check's output, a commit), drawn from the
  plan. The pull request that builds a spec's last requirement sets its
  status to *implemented*. Until 2026-12-09 no plan was written before a
  build, so a requirement with no test was found only when the evidence
  list was written, at the end.

## Recording decisions

Each significant decision is recorded as an architectural decision record
(ADR), with the options weighed and why one was chosen. Until 2026-12-07,
the reasons for the repository's larger choices were spread over this
file, pull request descriptions and the changelog, or not written down,
so a choice already weighed could only be weighed again.

- **When one is needed.** A decision gets an ADR when it is hard to reverse
  or shapes how the project, its infrastructure, its checks or our way of
  working are built: choosing a service, tool, library or vendored material;
  a data or storage model; a security or privacy design; how one of the
  project's principles is met; a rule for how we work, chosen from real
  alternatives; and turning down an option that will otherwise keep coming
  up. A choice inside one change that nothing else depends on doesn't, and
  nor does a lesson, which records what was learned rather than a choice.
  A spec's Design section names each ADR it relies on or creates.
- **Where ADRs live.** One file each, `docs/decisions/ADR-NNNN-<title>.md`,
  started from `docs/decisions/TEMPLATE.md` (MADR 4.0.0's format), numbered
  as specs are, with a neutral title; the folder's `README.md` and
  `TEMPLATE.md` keep their names. `docs/decisions/README.md` lists every
  ADR with its status. ADRs are never deleted. Until 2026-12-08 ADR files
  were named `NNNN-<title>.md`, as specs were; the bodies of ADRs accepted
  before then still name the old paths, as a record of when they were
  accepted.
- **Reviewing and accepting one.** A new ADR comes in the spec pull request
  that needs it, or in another pull request of specs and ADRs ([Approval
  and changes](#specifying-a-change)), and is reviewed in the same
  rounds by the same reviewer: one reviewer a round, whose brief adds
  `docs/reviewing/adr-review.md`. Before the first round, other specs and
  ADRs are searched as **Writing one** in [Specifying a
  change](#specifying-a-change) says. Its status is *proposed* until its
  final check of facts, then *accepted*, in the ADR and in the index, in a
  status-only commit (its spec's, when it comes with one), becoming true at
  the merge; one that won't be accepted merges as *rejected*, with a check
  of its factual claims. An accepted ADR is never rewritten: a change of
  mind is a new ADR that supersedes it, and the old one's status line is
  the only edit made to it.
- **Using them.** Before changing anything, read the accepted ADRs (the
  index lists them) that bear on it. When a change makes a decision that
  needs an ADR, propose one; if that happens during an implementation pull
  request, work on that part stops until the ADR merges in a pull request of
  specs and ADRs ([Approval and changes](#specifying-a-change)). A change
  that contradicts an accepted ADR, without one superseding it, is a
  should-fix or blocking finding. A new or changed spec or ADR that adds
  to an accepted ADR names it as one it adds to, and the accepted ADR isn't
  edited.
- **No ADR describes a weakness that isn't fixed.** One for such a decision
  is written after the fix merges.
- **Third-party text kept in the repository** — skills Claude Code loads,
  and reference copies of others it doesn't — is copied pinned and kept
  exactly as published: outside [Keeping the documents
  right](#keeping-the-documents-right) and the standard's list of things to
  fix elsewhere. A problem found in it goes to TODO.md, for its next pin or
  for its author; a finding a secret or security scan makes in it is
  decided by the maintainer, never by editing the copy. A new copy, or a
  new pin, is a pull request of its own, in which the changed text is read
  in full. `docs/this-repository.md` says which copies there are, where,
  and what each pin records.

## Claude Code sessions

A session here loads more than the repository provides: plugins installed
through the Claude account, what the desktop app and Claude Code bring
with them, and an auto-memory folder. The repository's setup record
(`docs/this-repository.md` names it) records what our work uses, and
everything installed. Nothing a developer has loaded is switched off, so
this repository's rules come first:

- Anything a session reads as instructions that the repository doesn't
  provide (skills, agents, commands, text a hook adds, memory) is guidance
  at most: where it differs from this file, an accepted ADR or an approved
  spec, those win.
- A setting or hook Claude Code enforces, from any settings file (managed,
  user, project or local) or any installed plugin, is never worked around:
  where it stops something this file asks for, the session tells the
  maintainer and waits.
- A session doesn't run code from outside the repository that a skill,
  agent or command tells it to run until it has read it in full and told
  the maintainer what it does.
- A session that uses a plugin, skill, agent, MCP server or tool from
  outside the repository that the setup record doesn't record says so,
  and it is recorded ([Nothing waits outside the
  repository](#tracking-work-todomd-and-changelogmd)).
- The auto-memory folder (`<state root>/memory/`,
  `.claude/state/memory/` until 2026-12-11) is a working aid, not a
  record: what should last goes into this file or
  `docs/this-repository.md`, TODO.md or `.claude/state/`.

### Dividing the work

How a session shares its work with agents:

- **Forks do the work.** Work of more than a few tool calls is done in
  agents forked with the session's full context, independent steps in
  parallel forks, while the main session mostly watches them and reports
  their progress. Quick things (a question, a read, a single edit) stay
  in the main session, and the maintainer may tell a session to do
  something itself.
- **Fresh subagents keep** review rounds and checks of facts ([One
  round](#one-round), step 1), the builder check of a draft spec
  ([Specifying a change](#specifying-a-change)), the regular review of
  lessons ([Ground rules](#ground-rules)), and reading a large third-party
  copy in full, where a small, independent context is the point. A builder
  check and the review of lessons read the checkout, and are watched, as
  a fresh reviewer is (below).
- **One agent each.** Commits and pushes stay with the main session. A
  file two agents could both change is given to one of them, the main
  session counting as one: while a fork holds a file, the main session
  doesn't change it, and a lesson meant for a file a fork holds is noted
  in `.claude/state/session.md` and committed once the fork is done. Git
  commands that change the checkout's working tree, index or current
  branch (switching branches, `stash`, `restore`, `reset` and the like)
  stay with the main session too: a fork that needs one asks the main
  session to run it. A throwaway clone under the scratch folder, which
  no one else uses, is outside this rule. While a fresh reviewer reads
  the checkout (a review round, a check of facts, a builder check, or
  the review of lessons), no one changes it: no commit, no edit to a
  tracked file, and none of those git commands; files under
  `.claude/state/`, which git ignores, and in the state root, are
  outside this. A lesson or TODO.md item found meanwhile is noted in
  `.claude/state/session.md` and committed once that reading ends, as
  under a fork's hold. Until 2026-12-08 this part said nothing of a
  reviewer, and a lesson committed during a review round changed the
  file under the reviewer.
  With several pull requests at once ([Several pull requests at
  once](#several-pull-requests-at-once)), each pull request's session is
  its main session and "the checkout" is its worktree: a hold covers
  that worktree's files, index and `HEAD` only, since branch refs and
  the stash are shared by every worktree, and a lesson or item noted
  while it holds goes in that pull request's work file, in its state
  folder, rather than in `session.md`; one the pull request can't commit
  reaches the coordinating session as **Nothing waits outside the
  repository** in [Tracking work](#tracking-work-todomd-and-changelogmd)
  says.
- **Lessons an agent finds** go in its report, under a heading of their
  own ("Lessons"); the agent doesn't edit either lesson file. A fork that
  finds one partway through also notes it in its state file at once and
  carries on, and the main session records it at its next check of that
  file, before starting its own next step. A reviewer's report is its only
  channel.
- **A fork's work is checked.** What a fork claims (tests pass, a search
  finds nothing) is confirmed from its state file, its log or a re-run,
  by exit code and output, before it is reported to the maintainer or
  committed.
- **Watching and reporting.** The main session checks running work about
  every 15 seconds, and what it reports shows the work's real state:
  - a fork: its diff so far (files, lines added and removed), read in
    the checkout it works in, and the last step its state file records.
    Its watch line names its state file, in the work's own state folder,
    and one or more paths inside that checkout; the progress script
    refuses any other path, since git can't read a diff outside the
    checkout (until 2026-12-11 a fork's line could name its state file
    as its path, and its row read "couldn't look at its diff");
  - a fresh reviewer (a review round, a check of facts, a builder check,
    or the review of lessons): that it is still running, the time so far,
    its state file's length in lines and bytes and how long since it last
    wrote, how many scratch files it has made, whether the checkout has
    changed, and whether the pull request's head has moved; never what
    its state file says ([Keeping state on local
    disk](#keeping-state-on-local-disk)), with one exception: the tick
    tests whether its state file's last line that isn't blank begins
    `WORK COMPLETE:`, and shows only that it has ended, never any other
    text of the file;
  - a command: the last lines of its log;
  - CI: each check's result as it finishes.

  The end of a piece of work is a marker that only the end of the whole
  job writes, `WORK COMPLETE: <name> exit <status>`, never a step's own
  "done" or "exit 0": the tracked wrapper and runners write it as a
  log's last line ([Ground rules](#ground-rules), **Let the maintainer
  watch anything long**), and every agent's brief, a fork's directive
  included, asks the agent to write `WORK COMPLETE: <its state file's
  name> exit 0` as the last line of its state file, as the last thing it
  does. When the tick finds the marker, or a pull request's checks have
  all finished, the row says so ("ended … check it has stopped", "ended:
  check its report is in", "all checks finished"); the session checks
  that the work has really ended (the command's process gone and its tab
  at the prompt, the agent's report in, the checks' results read) and
  only then takes its line off the watch list, which the tick never does
  itself. A line whose state is the same in the tick's last three rows
  for it, times and ages aside, is flagged "no change in 3 rows: check it
  is still running", three being the maintainer's threshold for now
  (2026-12-11); the session checks and says so in its next report. Until
  2026-12-11 the watcher reported a finished command or agent as running
  until the session took its line off, and a step's own "exit 0" in a log
  was read, for five minutes, as the end of work still running.

  A session's own steps show too, not only the work it watches: every
  session, the coordinating session included, adds a row with the
  progress script's `step` as it starts each step of its own (reading
  its brief, a search, drafting, each commit and push, each round's
  fixes, assembling, waiting for approval; for the coordinating session,
  the start-of-pull-request checks, filling a brief, starting a session,
  adding its line, handing out IDs, each merge and each removal). With
  nothing on the watch list, the tick's row gives the last step and the
  time since it started, never "no work running" while a step is
  recorded; a step waiting on someone, or done, isn't flagged. Until
  2026-12-11 a session busy with its own steps showed as "no work
  running".

  While work runs, a row goes into a progress table in `.claude/state/`
  at least once a minute, showing each piece of work's real state as
  above (the maintainer's request, 2026-12-09). The session reports to
  the maintainer about once a minute, with an estimate at the start: the
  time so far as a clock reading (1:13), and an estimate in whole
  minutes. Until 2026-12-08 it watched a fork's state file, a command's
  log and CI's status, and for a reviewer only that it was running, the
  time so far and its state file's length; the maintainer asked then to
  see each kind of work's real state.

  Each report is a row added to the table in
  `.claude/state/progress.md`, newest first, just under its header row,
  with the columns `Clock` (stamped by the progress script from the
  system clock), `Work`, `Time so far` (a clock reading), `State` (the
  work's real state, as the list above gives it, on one line, several
  lines joined with "; ") and `Estimate`. The file is shown to the
  maintainer in the app's file pane, opened without a line number. Each
  piece of work (a pull request, or a branch before it has one) has a
  table of its own, in its state folder: before its first row the file is
  started afresh
  under a title naming the work (its pull request number once known, its
  branch, and the TODO.md items it takes on), and the previous file is
  kept as `.claude/state/progress-<name>.md`, `<name>` being its pull
  request (`pr41`) or, without one, its branch's description. The
  once-a-minute row comes from the progress script's tick, which the
  main session starts once, in the app's Terminal panel, when the work
  starts, and stops when the session's work is done; one tick runs at a
  time. The tick reads the watch list `.claude/state/watching.txt`, a
  line for each piece of work running: its kind (a fork, a fresh
  reviewer, a command, or CI on a pull request), when it started,
  recorded as it is launched, and its file (an agent's state file, a
  command's log) or, for CI, the pull request's number. The main session
  adds a line with the script's `watch` as it launches the work (or
  pushes, for CI), and takes it off with `unwatch` when the agent's
  report arrives, the command ends or every check has finished; nothing
  else changes the file. Only the main session adds rows, by hand or
  through its tick; a fork's progress reaches the table through the main
  session's check of its state file. `docs/this-repository.md` names the
  script. Until 2026-12-10 the forms weren't set, and one table was
  reused under the previous pull request's title, which misled the
  maintainer, who watches it.

  With several pull requests at once ([Several pull requests at
  once](#several-pull-requests-at-once)), "the main session" here is
  each pull request's own session and "the checkout" its worktree: a
  fork's diff is taken in its pull request's worktree, and a reviewer's
  "whether the checkout has changed" and "whether the pull request's
  head has moved" are about its own pull request's worktree and branch;
  each session reports about its own work. Each pull request has its
  own `progress.md` and `watching.txt` in its state folder, written only
  by its session, for its own work, and by the one tick. That one tick
  runs on the computer, from the main checkout, started in the Terminal
  panel by the coordinating session and stopped by it when no pull
  request has work running; a pull request's session starts none of its
  own. Every minute, whether or not anything changed, it prints a line
  for each open pull request (its number or branch, its stage, each
  piece of work running with its time so far and its state as listed
  above, and the time of its table's last row) and one for the
  coordinating session's own work when it has any, which is watched and
  reported like any session's; it prints a line as soon as anything it
  watches changes; it adds a pull request's rows when none was added for
  50 seconds; and it rewrites `.claude/state/dashboard.md`, which the
  maintainer can open in the file pane. So a session's report is no
  longer the only place its work can be seen while it is busy with
  another step. Until 2026-12-10 a watcher's lines reached the
  maintainer only through the session's replies, which stop while it is
  busy, and a watcher started and stopped for each step left the steps
  between unwatched (the maintainer, 2026-12-08).

  One table shows every session's work: the tick copies each row added
  to a pull request's table, once, into the coordinating session's
  `progress.md`, titled `# Progress: all sessions`, its `Work` cell
  starting with the pull request's number, or its branch's description
  before it has one; only the tick writes that table for a pull request,
  since a pull request's session writes nothing in the main checkout's
  `.claude/`. A session's rows start at its launch, with a first step
  the coordinating session adds as it adds the session's line, and run to
  its merge, or to its end with no pull request. Each pull request's own
  table is still started afresh as above; the coordinating table isn't
  started afresh for a pull request or a launch, only when no pull
  request is open or it has no table. The dashboard is the one narrow
  view of the open pull requests: a row for each, with its branch (after
  its last `/`, without its leading date), its number, its stage, the
  work running (each name without the branch's description it repeats)
  and the time of its last row; under it, the account's usage, which no
  script can read: the coordinating session reads it with the app's
  usage tool and writes it with the progress script's `usage` at each
  update on any pull request, and whenever it is 5 minutes old, and the
  dashboard marks it stale past 5 minutes (the maintainer, 2026-12-11).
  Until 2026-12-11 each pull request's rows went only to its own table,
  so the table the maintainer watches showed none of them, and the
  dashboard summed each up in one line.

Until 2026-12-08 a session did most of its work itself, using agents
mainly for review; the maintainer decided then that forks, which carry the
whole conversation, do the work, so nothing is lost in a brief and the
main session is free to watch.

### Several pull requests at once

Pull requests whose work doesn't overlap are worked at the same time,
each in a git worktree and a Claude Code session of its own, so that
none waits on another's review rounds, CI or approval. Until 2026-12-10
one session worked one pull request at a time in the one checkout, and
every other TODO.md item waited behind whichever held it; the maintainer
asked to stop being the bottleneck and to have as many pull requests
done as possible, still approving each (2026-12-10).

- **One worktree per pull request**, made when its session starts, where
  the desktop app puts it by default (`<repo>/.claude/worktrees`).
  Before any work its session fetches `origin`, renames its branch to
  the repository's pattern (`docs/this-repository.md`) with `git branch
  -m`, resets it onto `origin/main`, and deletes the stale copy of
  `.claude/state/` and `.claude/tools/` the app made ([Keeping state on
  local disk](#keeping-state-on-local-disk)); nothing is pushed under
  the name the app gave it, and its first push sets the branch's
  upstream (`git push -u origin HEAD`), which deleting the branch with
  `git branch -d` relies on. The main checkout stays on `main` and
  holds no pull request's work. Until the shared state moved out of the
  main checkout, on 2026-12-11 at 03:27 Central, there was one
  exception: every pull request, the build that moved it included, was
  worked in the main checkout, one at a time, as before 2026-12-10,
  with no line in `pull-requests.tsv`, no merge lock, no fragments and
  no counter, and merged with the merge check and a pinned squash
  merge, so that nothing had to read the state from two places at
  once. The exception ended when the state moved.
- **A coordinating session**, in the main checkout, starts each pull
  request's session (a session of its own in the desktop app, with a
  worktree, and a brief from the template `docs/this-repository.md`
  names, giving the branch name to take, the state folder and the
  carry-over), adds that pull request's line to
  the state root's `pull-requests.tsv` through the pull-request state
  script as it starts the session, and keeps that file and `session.md`.
  It starts each session in its own permission mode, the mode in which
  a worktree session was seen to write the state root; a session that
  is asked before, or refused, a write there stops and tells the
  coordinating session, and writes the state nowhere else.
  It holds the list of what waits outside the repository and runs the
  start-of-pull-request checks ([Tracking
  work](#tracking-work-todomd-and-changelogmd)), hands out TODO.md IDs,
  runs the one watcher ([Dividing the work](#dividing-the-work)) and the
  backup, merges ([Merging](#ground-rules)), and removes each worktree
  when its pull request is done (below). It changes no tracked file
  itself: its own changes go through a pull request in a worktree, like
  any other. Its one git change in the main checkout is to fast-forward
  `main` to `origin/main` after each merge.
- **Each pull request's session is its main session.** Wherever this
  file says "the main session", it means, for a pull request, the
  session working it in its worktree: its commits, pushes, forks,
  reviewers and checks of facts stay with it (its merge is the
  coordinating session's), and "the checkout" in a rule about one pull
  request means its worktree. **One agent each** ([Dividing the
  work](#dividing-the-work)) holds within each worktree; another pull
  request's worktree, and the main checkout, are outside it. Branch refs
  and the stash are shared by every worktree and may move while a
  worktree is held, so every reviewer's, check of facts' and builder
  check's brief names its base and head as commits, never as `main` or
  a branch; and no session runs `git stash` while worktrees are in use,
  a commit of work in progress taking its place.
- **Its stage** is recorded in `pull-requests.tsv`, through the
  pull-request state script only, at each change: `building`,
  `round-<N>`, `fact-check` and `approval` by the pull request's
  session, `merging` and `done` by the coordinating session. The watcher
  shows it. The pull request's session records its pull request's
  number there too, as soon as it opens it, since the merge finds its
  line by that number.
- **Only work that doesn't overlap runs at once.** Before starting a
  pull request beside others, the coordinating session compares the
  files each will change (from its spec's "Files and documents
  affected", or its scope statement), and starts it only while fewer
  than three pull requests are open, counted as the lines below the
  header of `pull-requests.tsv` (a merged or closed one counting until
  its line is removed), and only if none but the fragments and the
  lesson files is shared; otherwise it waits, and says why. A merge of
  `main` that conflicts only in this file, `docs/this-repository.md` or
  `docs/lessons-evidence.md` is resolved by the pull request's session
  keeping both sides, in a commit that touches only those files, whose
  claims are checked as facts like a lesson commit's. A merge of `main`
  that conflicts anywhere else, CHANGELOG.md and TODO.md included,
  stops the pull request's session, which tells the maintainer and
  doesn't resolve it on its own.
- **One watcher, one Terminal tab.** The one tick takes one tab for all
  the pull requests; a session that needs a tab for a long command and
  finds none free tells the maintainer (**Close a Terminal tab once its
  run is done**, in [Lessons learned](#lessons-learned)).
- **A worktree is removed once its pull request is done**, by the
  coordinating session, under a standing approval:
  1. It runs the start-of-pull-request setup check
     (`docs/this-repository.md`), since a removed worktree's
     transcripts are no longer read.
  2. It runs the pull-request state script's removal check, which
     refuses, saying what it found, unless the pull request is merged
     or closed; its branch's head is the merged `headRefOid`, or, for a
     closed one, is on `origin`; `git status --porcelain` in the
     worktree lists nothing; the only ignored paths are those
     `docs/this-repository.md` allows, with no `.claude/state/` or
     `.claude/tools/` at all; and the pull request's work file has a
     `## Carry-over` heading, and every line under it starts with
     `- [sent] `.
  3. It checks, with the app's session and Terminal tools, that nothing
     still runs there: the session idle, and no agent, Terminal tab or
     background command working in it.
  4. It archives the session. An archive the app refuses, or the
     maintainer doesn't approve in the app's own prompt, stops the
     removal there, reported; the refusal is never worked around, and
     nothing after it runs.
  5. It runs `git worktree remove` without `--force`, and deletes the
     local branch itself, archiving being relied on to remove neither:
     a branch that is part of `main` with `git branch -d`; a
     squash-merged one with `git branch -D`, only once the script has
     shown its head is the merged `headRefOid` (**After a squash merge,
     `git branch -d` depends on a ref it doesn't own**, in [Lessons
     learned](#lessons-learned)); a closed pull request's with `git
     branch -d`, the branch left and reported when `-d` refuses.
  6. It confirms that `git worktree list` and the local branches no
     longer show either, removes the pull request's line from
     `pull-requests.tsv` through the script, and tells the maintainer.

  Anything that fails stops the removal and is reported. A worktree
  whose session never opened a pull request (its branch rename failed,
  or its work was given up) is removed the same way, except that in
  place of step 2's first two checks the script checks that every commit
  on its branch is on a remote-tracking branch of `origin`, and the
  branch is deleted with `git branch -d`, or left and reported when
  `-d` refuses. When the session's branch rename failed, its line in
  `pull-requests.tsv` names a branch the worktree doesn't have: the
  coordinating session first replaces the line with the branch the
  worktree has, as the session reports it, renaming the pull request's
  state folder with it, since a state folder is named for its branch's
  description (`docs/this-repository.md` names the command).

## Reviewing a pull request

Before a pull request is merged, it goes through rounds of independent
review until a round finds nothing material — or until the rounds stop
converging, and a person decides. A few kinds get a check of their
factual claims instead ([When to stop](#when-to-stop)): a correction
([Specifying a change](#specifying-a-change)); a pull request that
changes only TODO.md and its changelog entry (or only their fragments,
[Tracking work](#tracking-work-todomd-and-changelogmd)); a change to an
approved spec that only corrects its wording or facts, or adds the
details it held back; the spec an urgent fix owes, recording what was
built; a spec merged as *withdrawn*; and an ADR merged as *rejected*.

### Before the first round: scope and threat model

A pull request's spec says what the change is for, what it guards against,
and what it deliberately doesn't ([Specifying a
change](#specifying-a-change)); a pull request that needs no spec says the
same in its description. For a safety check that means its threat model —
for example "honest mistakes by one or two trusted maintainers, not a
determined insider". Every round's reviewer gets the spec and the accepted
ADRs it names, or the description's statement, along with the code. It isn't
a hint about findings; it is the yardstick for what the pull request must
cover. Without it each round
raises the bar, and the rounds never end. A draft spec has its builder
check before round 1 where it runs ([Writing
one](#specifying-a-change)); its questions aren't given to any reviewer. (How well it is done is
[the standard](#the-standard), which every changed line must meet.)

A finding outside the stated scope is still worth having: it becomes a
follow-up — an item in TODO.md, and its ID in the description's follow-up list
— not a reason to hold the merge. One that describes a weakness that isn't
fixed is recorded as [Tracking work](#tracking-work-todomd-and-changelogmd)
says, and stays out of the description. A finding that shows the scope itself
is wrong is for a person to decide.

### One round

1. **A fresh reviewer.** Start a new subagent — a fresh one, not a fork, which
   would carry this whole conversation, with a brief filled in from the
   template in `docs/reviewing/` for the kind of review (a spec, an ADR,
   code). Give it the branch, the pull request number, the base and
   head it reviews as commits (never as `main` or a branch, which can
   move while it reads), its yardstick (the
   spec and the accepted ADRs it names, or the description's scope and
   threat model) and its follow-up list,
   TODO.md, [the standard](#the-standard), the project's principles with
   their status (`docs/this-repository.md`), this section and the lessons
   in both files — not the review log, not the earlier rounds' findings,
   not the author's notes, not what was fixed. Tell it not to read the pull
   request's description or comments: what it needs from them is in its
   brief, and the review log is in the description. A reviewer told what to
   look for finds that and little else. Tell it the review is read-only:
   no edits, commits or pushes, no comments or approvals on the pull
   request, no triggering workflows. It tests in throwaway repositories
   under a scratch folder, never in the checkout.

   Two more things go in every brief, because rounds without them don't
   converge:
   - **What the maintainer saw for themself is given.** Something a
     maintainer observed that the reviewer can't repeat — a test sign-up on
     the live site, say — is stated as fact in the brief, and the reviewer
     checks the rest against it rather than re-deriving or doubting it.
   - **How to judge a finding against the scope.** Spell out the bar (step
     4 below), in the brief's own terms for this pull request.
2. **The standard** is [the one above](#the-standard): current best practice,
   applied to every line the pull request changes. Anything below it that the
   reviewer sees in code the pull request doesn't touch goes in a separate
   "elsewhere in the repository" list. Those are handled like out-of-scope
   findings — an item in TODO.md, recorded as [Tracking
   work](#tracking-work-todomd-and-changelogmd) says if it is an unfixed
   weakness — and proposed as pull requests whose spec or scope names them
   ([Tracking work](#tracking-work-todomd-and-changelogmd), **Clear items
   together**); they don't hold this
   merge and don't count toward the rounds. For every kind of file touched,
   that means current best practice for that kind (`docs/this-repository.md`
   lists the kinds this repository has, and what each covers), and, for
   Markdown, that every statement is true of the code and follows [Keeping
   the documents right](#keeping-the-documents-right). Plus the lessons
   in both files.
3. **Test, don't assert.** Where a claim can be checked — a regex, a range, an
   exit code, a hook, a workflow path — the reviewer runs it and quotes the
   result, failure paths included, and for anything that is run, both its exit
   code and its output. A safety check in the changed code that can pass
   without checking, on any input within the stated scope, is always
   blocking.
4. **Findings**, each with file and line (the line to change), what is
   wrong, as "when X, then Y instead of Z", why it matters (written for
   someone new to the repository), evidence, a fix, and *verified* or
   *suspected*, one cause each. Ranked blocking, should fix or question.
   **At most five a round**, the most severe first; the five are every
   finding reported on the pull request, whatever its rank and whether or
   not it is in scope, while the "elsewhere in the repository" list and the
   "Lessons" list are separate and have no cap. A lesson is a behaviour
   nobody expected (see the ground rules), never a finding against the
   pull request. **No nits.** "Nothing material found" is a valid result
   and must not be padded. Judged against the pull request's yardstick:
   - **Blocking** or **should fix** needs a realistic problem: an honest
     mistake a maintainer or volunteer could make, a check that can pass
     without having looked, a statement that is false or misleading — or
     missing — where a reader would act on it, a breach of a rule in this
     file, or a change that contradicts its spec or an accepted ADR.
   - **Not blocking or should fix:** a case only a deliberate attacker would
     set up, when the stated threat model leaves deliberate attackers out (a
     pull request whose threat model is abuse, such as a public form's abuse
     controls, judges those cases as real); a widening of what the change
     claims to cover; and wording, placement or completeness that wouldn't
     mislead anyone. Such a point is reported as a question only when the
     author must answer it, and is otherwise left out. A widening worth
     doing becomes a TODO.md item, not a reason to hold the merge.

   Until 2026-12-07 rounds had no cap, and nits were reported and then
   fixed or declined. A published review method's results put its gain
   in review on cleaner reviews with fewer extra findings, which its cap
   of five and its leaving out of nits are meant to produce, so we adopted
   both. A check of factual claims ([When to stop](#when-to-stop)) has no
   cap.
5. **The author verifies before fixing.** Reproduce each finding. One that
   doesn't reproduce is recorded as such, with the evidence, and not fixed.
   A lesson the reviewer reports is reproduced the same way before it is
   recorded. Reviewers are wrong sometimes, and so are authors.
6. **Fix or decline.** Fix every verified blocking and should-fix finding that
   is within scope, or on a changed line below the standard, and re-run the
   affected tests — checking both the exit code and the output of each. A
   question is answered, in the pull request's description or in the change.
   Fix what was found; don't add
   new capability to answer a finding — new code is new surface for the next
   round, and a pull request that grows each round can't converge.
7. **Record the round** in the pull request description's review log,
   which records the rounds in one table, a row for each round, with the
   columns `Round`, `Blocking`, `Should fix`, `Question`, `Verified /
   not reproduced` and `Fixed / declined`. A count goes in each count
   column; a short reason (a stop rule hit and the maintainer's choice,
   a finding declined and why) goes in the last cell, after its counts,
   and a round that found nothing material says so there. Anything
   longer goes in a paragraph below the table. Each check of facts
   ([When to stop](#when-to-stop)) is recorded below the rounds (or
   alone, for a pull request that gets only checks of facts), in one
   table, a row for each check, with the columns `Check of facts`,
   `Claims checked`, `True`, `False`, `Unsettled` and `Fixed or taken
   out`: the check's number; how many claims it checked; how many it
   found true, false and unsettled, the three adding up to the claims
   checked; and what was done with each false or unsettled one. What it
   read (the commits, and the changelog entry and TODO.md rows against
   the branch) goes in a line below the table. Describe findings
   neutrally. Until 2026-12-10 these forms weren't set, and rounds and
   checks were written as prose or lists; the maintainer asked for
   tables on 2026-12-09, so that they can be compared at a glance.
8. **Record the lessons** the round taught, as the ground rules say. The
   next round checks their claims.

### When to stop

**Done** when a fresh round reports no blocking or should-fix finding that the
author, in step 5, can reproduce. Only then is a pull request that has
review rounds ready to merge.

Lessons, TODO.md updates and fixes of wording or fact that misled no one,
pushed after that round, get a check of their own before the merge, from the brief
`docs/reviewing/fact-check.md`: a fresh reviewer verifies only the factual claims
in those commits, counts every claim it checks, and reports the counts
with each false or unsettled claim; it is recorded in the review log's
table of checks of facts ([One round](#one-round), step 7). It doesn't
restart the count. A claim it finds wrong is
fixed and checked again; one that can't be settled is taken out, and it and
any lessons that check itself teaches go into the next pull request, as
[Nothing waits outside the repository](#tracking-work-todomd-and-changelogmd)
says, so this one can close.

A pull request that gets only a check of facts is ready to merge once that
check finds nothing false or unsettled and, for a correction, every change
it reports as doing more than correct has been taken out.

The commit that then sets a spec's or ADR's status ([Specifying a
change](#specifying-a-change)) changes nothing but status lines, comes after
the final check of facts, and needs no check of its own.

**Stop and ask a person** — don't start another round — when the rounds stop
converging. Only blocking and should-fix findings count here; questions
don't, and a round that meets "Done" is done:

- a blocking or should-fix finding comes back after it was fixed, or after
  it was declined;
- the count of verified blocking and should-fix findings doesn't fall from
  one round to the next (a round that reached the cap of five doesn't count
  for this: it may have held findings back);
- most findings are in code changed to fix the previous round (churn);
- what remains is a matter of taste or judgment, not correctness; or
- five rounds have run.

Say which condition was hit, list what is still open, and recommend
merge, more work, or a change of approach.

## Lessons learned

Whatever teaches a lesson — a security tool, an independent reviewer, or
our own review — it is recorded as the ground rule [Record every lesson
learned](#ground-rules) says, written as the general rule rather than the
story, so the same mistake isn't made twice. Where each lesson below was
found is in `docs/lessons-evidence.md`, a row of its own for each lesson
under the subsections below, whatever its evidence names; no session
loads that file on its own: read it to check a lesson's claim or
trace why a rule was set. Each goes where this test places it:

- *General:* it would hold, as written without this repository's names,
  in another project the maintainer works on — how a tool, a shell, git,
  GitHub or Claude Code behaves; how a check is written; how work is
  specified, reviewed, tracked and recorded; how documents are kept; and
  the maintainer's own ways of working (how progress is reported,
  warnings before a prompt from the operating system, long commands run
  where they can be watched). It goes here, with the tool version and
  date that show it. A general rule may name the conventional files and
  folders it works through — TODO.md, CHANGELOG.md, `.claude/state/`,
  `docs/specs/`, `docs/decisions/`, `docs/reviewing/` with the briefs in
  it, `docs/this-repository.md` itself, and the evidence file
  `docs/lessons-evidence.md` beside it, where it says where something
  goes — since another project that works this way has the
  same layout.
- *Particular to this repository:* it names or depends on this
  repository's own things — the website and its principles, the status
  table, the maintainers, its branch and merge settings, its pinned tool
  versions, its own scripts and the paths of its other files, and spec,
  ADR, TODO.md and pull request numbers. It goes in
  `docs/this-repository.md`, under the section of this file it belongs
  to, or with its topic.
- *Mixed:* it is split. Its general rule stays here, written without this
  repository's names, and the example or story that ties it here moves to
  `docs/this-repository.md`, or is dropped where it adds nothing to the
  rule. Evidence that names this repository (a pull request, a review
  round, a path other than the conventional ones, a TODO.md, spec or ADR
  number) goes in the table "Where each lesson was found" in
  `docs/lessons-evidence.md`, keyed as that file's opening says (a
  lesson by its bold title, or its first words where it has none). Rows are owed only for this file's
  general lessons and rules; the lessons in `docs/this-repository.md`
  keep their evidence inline. A
  general rule's note of a practice it retired ("Until <date> …, because
  …") stays here, dated, its reason in words, without spec, ADR, pull
  request or TODO.md numbers; the numbered reference goes in the same
  table, keyed by the rule's section and title, or a heading, as that
  file's opening says, as does the spec or ADR that sets a general rule. When a row is added,
  changed or removed is set by the ground rule [Record every lesson
  learned](#ground-rules), under *How it goes in*.
- An item that fits both kinds or neither, or that two careful readers
  would place differently, is split as above; where it can't be split,
  it goes here, the file every project would have, and the commit says
  why.

Until 2026-12-09 this file was to be split into imported topic files
once it grew too long to read in one go; it reached that point and wasn't
split. The imported file, and the regular review ([Ground
rules](#ground-rules)) that keeps both files in order, replace that
trigger.

### Safety checks

- **A check that reports success must have looked.** The most repeated
  failure, found five different ways: an unresolvable commit range, git
  output full of color codes, a binary file, a skipped path, a file the tool
  silently ignores — each produced "no leaks found" and exit 0. Verify the
  input before scanning, and treat "scanned nothing" as a failure, never as
  clean.
- **Follow what a tool reads as far as the tool does.** A decision that
  collected the files scripts source, one level deep, skipped a change
  two levels down, which shellcheck follows. And where the decision and
  the scan share a definition, they must agree on every case: the scan
  refused a template-named file that wasn't text, while the decision,
  unable to read it, called it no template and skipped. The same goes for
  where it reads from: a decision that counted local actions in one folder
  (`.github/actions/<name>/`) missed those in others, which a workflow can
  use and actionlint loads.
- **Don't decide by parsing a language you can only guess at.** A
  decision that found what shell scripts source by matching their lines
  drew a new gap in each of three review rounds (a source after `&&`, a
  source two levels down, an apostrophe inside double quotes that threw
  off a count of single quotes). Where a rule that can't miss is
  available, such as one keyed on which kinds of file can't be the thing
  sought, prefer it, even if it scans more often.
- **Every file is either read or refused.** If a scanner can't read a file
  type, refuse that type outright rather than letting it pass unread.
- **Tell a finding apart from the tool failing.** When both share an exit
  code, give findings their own (gitleaks: `--exit-code 3`) and show the
  tool's own error when it fails.
- **Name configuration explicitly.** A tool that falls back to defaults when
  its config is missing turns a deleted file into a silently weaker check.
- **Exceptions in one visible place.** Switch off every other way a tool
  offers to silence a finding (inline comments, ignore files).
- **Log the finding, not the data.** Print rule, file, line and commit hash
  — not the matched text, its surroundings, or a commit subject. Actions
  logs are as public as the repository and outlive any later clean-up. A
  hash of the matched text counts as the data: a short or guessable value
  can be confirmed from its hash, so print one only where the log stays
  local.
- **Test a new check on the branch as it will be pushed**, files it adds
  included. A scanner tried before its own lock files were committed passed
  locally, then failed on GitHub: it misread hashes in those files as tokens.
  A scan that reads only the files git tracks (`git ls-files`) doesn't see
  new files until they are added, so a local run before then passes on
  fewer files than CI reads: Bandit and Semgrep passed locally, and failed
  in CI on the two and three files a change added, with seven findings in
  the new script and its tests. Add the files, then scan.
- **Refuse a suppression by the tool's own grammar**, not by the one form
  you know. shellcheck takes several directives on one line, and Checkov
  honours three spellings of its skips; a pattern for one form let the
  others through. Where the tool reports what it skipped, fail on that too.
- **An exclusion applies to every commit, not only today's tree.** Checking
  that an excluded file is harmless now says nothing about what it held
  before. Prefer dropping the specific false result over excluding a path.
- **Compare from both sides, and key on what tells things apart.** A check
  that walks only the record's rows passes whatever it found that has no
  row; one that files what it found under a field two things can share
  (a plugin's name, say) lets the later hide the earlier. Walk what was
  found against the record as well as the record against it, and report
  a clash of keys rather than overwriting.
- **Take what a check expects from the record, never from what is
  there.** A check that found its record files by listing the folders
  present passed when a whole folder was deleted: the deletion took its
  own record out of the check. Name the records (or ask git which are
  tracked), and treat none found as "couldn't look".
- **Every difference a check reports must say what clears it, and doing
  that must clear it.** One that the documented step can't clear (a
  duplicate the record can't express, or "couldn't look" over one bad
  line kept for good) leaves the check failing on every run, and people
  learn to ignore it. Test the clearing step, not only the report.
- **Error messages leak too.** A check that kept the user name out of its
  normal output printed it in a "couldn't look" message, through a path
  whose folder name spells out the checkout's path. Mask every message on
  the way out, failures included, and test the failure paths for it.
- **Masking a value can merge what it told apart.** Writing every id as
  `<id>` hid the ids, and also made two different things one key. When a
  value is masked or normalised, keep something else that tells them
  apart.
- **Any failure in a check is "couldn't look".** An uncaught error exits
  1 with a traceback: the same status as "found something", and a
  traceback can print paths holding the user name. Catch everything at
  the top and exit with the "couldn't look" status, naming only the
  error's type.
- **A branch runs its own copy of the checks** that judge it. Read any
  change to a check's rules or scripts line by line.

### gitleaks (8.30)

- `gitleaks git --log-opts=<range>` exits 0, having scanned nothing, when
  git can't resolve the range. Check the range with `git rev-list` first.
- It skips the config file named by `-c` when the path, as written,
  matches the path it reports while scanning (`-c .gitleaks.toml` skips
  `.gitleaks.toml`; `-c ./.gitleaks.toml` doesn't). Don't depend on either
  behaviour: hand it a copy held outside the repository, so the real file
  is always scanned.
- `[extend] useDefault = true` brings a global list of paths to skip
  (`*.svg`, well-known minified libraries such as jQuery and Bootstrap,
  some lock files, anything named like `gitleaks.toml`), and it applies to
  your own rules too. Keep custom rules in a config of
  their own, without `[extend]`.
- It honours `gitleaks:allow` comments, and `.gitleaksignore` files: the
  one in the current directory (`--gitleaks-ignore-path` defaults to `.`)
  and the one at the top of whatever folder it is pointed at, so
  `gitleaks dir src` reads both `./.gitleaksignore` and
  `src/.gitleaksignore`. Use `--ignore-gitleaks-allow`, and refuse the
  files wherever they are.
- In `git` mode it reads a file git calls binary (one with a NUL byte) as
  nothing. UTF-16 text — Excel's "Unicode Text" export, for one — matches
  nothing in any mode. Archives are opened only with `--max-archive-depth`,
  and then only by name (`.zip` and similar), never `.docx` or `.xlsx`. So
  refuse what it can't read rather than counting on it.
- `--redact` hides only the secret itself: the rest of the matched text
  is shown, the author and email appear unredacted in verbose output, and
  JSON reports also carry the commit message.
- `gitleaks stdin` without `-v` prints only how many leaks it found
  (`leaks found: 1`, exit 3 with `--exit-code 3`, 1 without it), not
  their rule or line; a JSON report
  (`-r - -f json`) gives each one's `RuleID` and `StartLine`, and with
  `--redact` its `Match` and `Secret` read `REDACTED` (8.30.1,
  2026-12-11). A check that must say which rule and line, without the
  secret, reads the JSON report.
- With a JSON report sent to standard output (`-r - -f json`),
  `gitleaks stdin` writes the report there and its own lines
  ("scanned ~N bytes", "no leaks found" or "leaks found: N") to standard
  error (8.30.1, 2026-12-11). A check that reads both captures the two
  streams apart.
- gitleaks colours its log lines (the time, "INF", "scanned ~N bytes",
  "no leaks found") with terminal escape codes even when standard error
  is a pipe; `--no-color` removes them, though its help describes it as
  for verbose output (8.30.1, 2026-12-11, read with `od -c`). A script
  that reads those lines passes `--no-color`.
- **`gitleaks stdin` without `-c` uses the current folder's
  `.gitleaks.toml`.** Its help gives the order: `-c`, then
  `GITLEAKS_CONFIG`, then `GITLEAKS_CONFIG_TOML`, then "(target
  path)/.gitleaks.toml", and only then its default rules; for `stdin`
  the target is the folder it runs in. Run at the top of a checkout
  whose `.gitleaks.toml` holds only its own rules, it read a GitHub
  token made of random characters and printed "no leaks found", exit 0,
  where run from another folder it found the token, exit 3 (with
  `--exit-code 3`; 8.30.1,
  2026-12-11). Name the rules with `-c` every time.
- `gitleaks dir` scans only one path: given several (a file list through
  `xargs`, say), it scans the current directory instead.
- Go RE2 regexes are case-sensitive unless they start with `(?i)`, and
  there is no lookaround.

### Other scanners

- shellcheck reads any comment that starts `# shellcheck ` as a
  directive, so a prose comment such as "# shellcheck reads its scripts"
  fails with SC1073 ("Couldn't parse this shellcheck directive"), and a
  script that sources the file then fails with SC1094. Don't start a
  comment with the word `shellcheck`.
- exiftool given a list of tags leaves out its own `Error` tag, so a file it
  can't read looks clean: ask for `-ExifTool:Error` explicitly. Phone video
  keeps its location under QuickTime tags (`-GPS*` reads every group). It
  reads pictures embedded in a file (a photo inside a PDF) only with `-ee`,
  and with `-G3:1` an embedded picture's tags get keys of their own
  (`Doc1:IFD0:Artist`) instead of overwriting the outer file's.
- TruffleHog's `--exclude-paths` drops those paths from every commit it reads.
- TruffleHog's git source scans each commit's message, author and
  committer as well as its changes, even for a commit that changes no
  file (3.99.7; its issue 2683).
- Bandit applies its default excludes (`.tox`, `__pycache__` and others)
  even to files named on its command line; `-x ''` turns them off. Its
  report names a relative path with `./` in front.
- axe checks only what is shown: content hidden by `display:none` or
  `visibility:hidden` is skipped, and a page's own rules (a title, a
  language) still pass, so a page whose content a mistake hides passes with
  nothing looked at. Check that there was something shown to examine.
  Content made invisible by `opacity: 0` or clipped away by `overflow` is a
  half-way case: axe still checks its structure (alt text, names) but
  measures no contrast for it, as it isn't painted.
- Semgrep's open-source JSON report doesn't include the code it matched:
  `extra.lines` and `extra.fingerprint` both read "requires login". To key
  an exception on the code, read the flagged lines from the file itself:
  all of them, from `start.line` to `end.line`. A finding can cover a whole
  template, and a key on its first line alone let an edit further down
  pass as already excused.
- **Semgrep's parser changes between minor releases.** 1.182.1's bash
  parser reported a file as only partly parsed when it met `<` inside a
  `${var:?message}` expansion (`${1:?usage: x.sh <tool>}`), a `case`
  written on one line (`case "$m" in a) echo ok ;; *) exit 2 ;; esac`),
  or two assignments on one line followed by `;` (`a=1 b="x"; return`);
  1.188.0 reads all three (tried 2026-12-09, a sample of each). Between
  the same two releases, files it couldn't read at all became files it
  reads in part, and one it read in part it now reads in full (tried
  2026-12-08; seen again in the move, 2026-12-09). So a version change
  can make a lesson about its parser false, and an allowed entry that
  names how a file fails (`Syntax error`, `PartialParsing`) stale: a file
  read better fails such a check as surely as one read worse. Check the
  lessons about a tool whenever its pin moves, and run the new version
  over the files before planning the move, not after.
- Semgrep lists a file it gave up on (`"type": "Timeout"`) in the same
  `errors` as one it couldn't parse; tell them apart by `type`, and never
  excuse a time-out, which can come and go with the machine's load.
- A package being imported and its code being run are different
  claims: `semgrep scan` imports 84 of the `mcp` SDK's modules at
  start-up and runs none of it. To see what it imports, set
  `PYTHONPROFILEIMPORTTIME=1` in the environment: `semgrep` hands over
  to `semgrep-core`, which starts Python again as a new process, so
  `python -X importtime` on the `semgrep` command sees only the wrapper
  (none of them; Semgrep 1.182.1, 2026-12-08). Count distinct module
  names: the output printed some of them twice (89 lines for 84
  modules).
- Checkov's `--skip-download` is about data from Prisma Cloud (its
  help: links, severities, custom policies), not external checks; those
  are verified, with `ecdsa`, only when `--external-checks-public-key`
  is given (Checkov 3.3.30).
- "Seven days old" picks different releases when judged by the clock and
  by the date: on 2026-12-08, Checkov 3.4.13 and 3.4.14 (uploaded
  2026-12-01 at 10:46 and 12:20 UTC) were more than seven days old by the
  clock, while uv's `--exclude-newer 2026-12-01T00:00:00Z` stopped at
  3.4.12. A cutoff needs one definition, shared by every script that uses
  it.
- A cutoff defined by the UTC date moves at midnight UTC, not local
  midnight: at 18:35 Central on 2026-12-08 it was already 12-09 in UTC,
  so the seven-day cutoff was 2026-12-02, not 12-01. A release said to be
  usable "from 2026-12-10" is usable from 18:00 Central on 12-09. Give
  such dates in UTC, and say so.
- **`uv pip compile -o <file>` reads the file it is about to replace as
  preferences** (uv 0.13.13, 2026-12-08 and 2026-12-09). What follows
  from that:
  - With the same options and cutoff, it rebuilt a requirements file byte
    for byte only with the old file in place; compiled into an empty path
    it chose newer versions (argcomplete 3.8.0 for 3.7.2, among others).
    So a regeneration keeps the pinned dependencies wherever they still
    fit, and a check that it is reproducible must run with the old file
    present.
  - A file that a regeneration reproduces doesn't show which cutoff made
    it: with the old file in place, cutoffs of 2026-12-01 and 2026-12-02
    both rebuilt it byte for byte, while a compile into an empty path at
    the first gave a different file. Record each move's cutoff when it is
    made; the file can't be made to tell it later.
  - Closing a Dependabot security update and regenerating doesn't apply
    its fix: uv keeps the old version as a preference unless the tool's
    own requirements move it. With `soupsieve==3.0.4` planted in the
    file, regenerating at the same pin exited 0 and kept 3.0.4, where a
    compile into an empty path picks a newer release.
  - `--upgrade-package A` treats the file's other lines only as
    preferences: when A's new release needs a newer B, uv moves B to B's
    newest release within the cutoff, not the lowest that fits, and drops
    lines no longer needed. Refreshing `rich` from 12.6.0 to 15.0.0 moved
    `pygments` from 2.10.0 to 2.21.0, where 2.13.0 would have done, and
    dropped `commonmark`. A refresh can change more lines than the one
    named.
  - `--upgrade-package <name>` exits 0, and changes nothing, when
    `<name>` isn't a package in the resolution (tried on a copy of a
    requirements file). A script that asks for a dependency to be
    refreshed must check that the name is there itself, and its test of
    a wrong name can't rely on uv failing.
  - It writes the input file's path, as given, into the `# via -r …`
    line: compiled from another folder, the output differed from the
    committed file in that one line. A byte-for-byte check that a file is
    reproducible runs from the repository root, with the path the script
    uses.
- A claim that updating a tool fixes something holds only for a release
  you may use now. Check it against the releases already past whatever
  wait applies to new releases before saying so.
- A tool that pins its own dependencies exactly can make an alert
  unfixable both by updating it and by constraints of your own: Semgrep
  pins `mcp==1.29.0`, so a constraint `mcp>=1.30.0` in a requirements
  input file had no solution. Read the tool's own requirements (PyPI's
  `requires_dist`) before planning an update to clear an alert.
- CPAN's `CHECKSUMS` for an author lists only the releases still on
  CPAN, while `cpan.metacpan.org` still serves older ones (marked
  `backpan`): on 2026-12-08 Image-ExifTool 13.44 downloaded, but only
  13.50, 13.55, 13.65 and 13.66 were in `CHECKSUMS`. "Downloadable" and
  "checkable against CPAN's checksums" are different claims.
- MetaCPAN's search API refuses a `fields` parameter: `release/_search`
  with `fields=version` answered HTTP 500, "Unknown param (fields) in
  (search) request" (2026-12-08). `release/versions/<distribution>`
  gives each release's version, date, maturity and status.
- zizmor `--offline` silently skips the audits that check a pinned SHA
  against its repository; they need a token (`contents: read` is enough).
- shellcheck's GitHub releases carry no checksums file (v0.7.2 to v0.12.0,
  checked 2026-12-08), unlike actionlint's, TruffleHog's and gitleaks'.
  GitHub's own record of each file (the asset's `digest`) is the only
  published one, and only from v0.11.0: v0.10.0 and earlier have no
  `digest` on any asset, so they have no published record at all. A rule
  asking for the project's own checksums can't be met for it. Check that
  each record a rule names exists for every tool and every release it
  covers.
- PyPI's upload order isn't its version order: Semgrep 1.181.1 was first
  uploaded 2.5 minutes after 1.182.1 (2026-10-22), a backport. Picking
  "the newest release" by upload date can pick a lower version; order by
  version.
- **ESLint 10 has ways to silence a finding besides inline comments.**
  An `eslint-suppressions.json` in the folder it runs in (which
  `--suppress-all` writes) is applied by itself on the next run: the
  finding moves to the report's `suppressedMessages`, and ESLint exits
  0. And a nested `eslint.config.*` replaces the root configuration for
  the files below it unless `--config` names one: with an empty nested
  file, an unused variable passed, exit 0, and `--config` brought the
  finding back, exit 1 (10.17.0, 2026-12-11). Name the configuration,
  refuse the suppressions file, and fail on any suppressed message.
- **ESLint exits 0 for a file it was given but didn't lint.** A file
  named on its command line that no part of the configuration covers
  (a `.txt`), or one outside the folder it runs from, draws one
  message with no rule and severity 1 ("File ignored because no
  matching configuration was supplied", "… outside of base path"), and
  exit 0 (10.17.0, 2026-12-11). Likewise `--no-inline-config` ignores
  directive comments without a word, while
  `linterOptions.noInlineConfig` in the configuration reports each as
  a message with no rule ("has no effect because you have
  'noInlineConfig'"). A check reads the JSON report and treats any
  message with no rule as "couldn't look". The two "File ignored"
  messages carry no `line` at all, where the `noInlineConfig` one does
  (10.17.0, 2026-12-12), so such a check decides by `ruleId` before it
  reads a message's line.
- **ESLint's JSON report leaves out `endLine` for a finding at one
  point.** `unicode-bom` reported `line` 1 with no `endLine`, and
  neither it nor an ordinary finding (`no-unused-vars`, which had both)
  carried a `fatal` key (10.17.0, 2026-12-12). A script that reads a
  finding's range falls back to `line`, and reads a missing `fatal` as
  false.
- **ESLint's JSON report gives `fatal` only to messages with no
  rule, and `line` isn't always a line.** A parse error carried
  `"fatal": true`, the two "File ignored" messages `"fatal": false`,
  and rule findings no `fatal` key at all. A syntax error's parse error
  carried its line (`line` 1), but typescript-eslint's parse error for a
  file outside its project carried no `line` (8.74.0), and
  `sonarjs/file-header` reported `line` 0 (ESLint 10.16.0, 2026-12-12).
  A check reads `fatal`'s value rather than whether the key is there,
  and gives a message with no line, or line 0, a case of its own before
  it reads lines from the file.
- **eslint-plugin-html isn't a processor, and doesn't mix with
  `language`.** It patches ESLint's `Linter` (8.2.1,
  `src/verifyPatch.js`), and its README says it is incompatible with
  ESLint's `language` option. With `@html-eslint`, both plugins share
  one configuration object when `@html-eslint/parser` is set as
  `languageOptions.parser`: a page with a missing `alt` and an unused
  variable in its script drew both findings, exit 1 (ESLint 10.17.0,
  2026-12-12). Its other way, a second configuration file run apart,
  gives up naming one configuration.
- **eslint-plugin-html runs every rule of the pages' configuration
  over the HTML as well as the inline scripts.** In the one object
  that holds it and `@html-eslint` (above), rules that read comments
  or indentation met the HTML's own and stopped ESLint, exit 2:
  `capitalized-comments` and `@stylistic/spaced-comment` on 14 of 15
  pages, `@stylistic/indent` and 51 of eslint-plugin-jsdoc's 78 rules
  on one long page (ESLint 10.16.0, eslint-plugin-html 8.2.1,
  @html-eslint 0.69.0, 2026-12-12). Run each rule over each page before
  trusting a configuration for pages, and name the ones turned off by
  rule and file.
- **eslint-plugin-html has directive comments of its own, outside
  `noInlineConfig`.** It reads the HTML comments `eslint-disable`,
  `eslint-enable` and `eslint-disable-next-script` (its
  `src/extract.js`) and drops the inline scripts they cover before
  ESLint sees them. With `noInlineConfig`, ESLint reported
  `<!-- eslint-disable -->` and `<!-- eslint-enable -->` as messages
  with no rule, though the script was still dropped, and reported
  nothing at all for `<!-- eslint-disable-next-script -->`: a
  `debugger;` in the script it hid drew no finding and no message
  (ESLint 10.16.0, eslint-plugin-html 8.2.1, 2026-12-12). A check
  refuses those comments in pages itself.
- **A rule can stop ESLint from its command line and not through its
  API.** `@stylistic/lines-around-comment` (6.0.1) stopped ESLint
  10.16.0's command line, exit 2, on two scripts that start with a
  hashbang and then a `/*` comment, while the `ESLint` class, with the
  same configuration and rule, linted both and reported findings
  (2026-12-12). Try a rule the way the check runs it.
- **An ESLint rule that needs options stops the whole run when set to
  plain "error".** eslint-plugin-perfectionist's `sort-arrays` and
  `sort-constructor-parameters` (5.14.0) given as `"error"` made ESLint
  10.16.0 refuse its configuration, exit 2, linting nothing; its own
  presets leave them out. Turning on "every rule a plugin offers" needs
  each rule's required options, or a reason it is left out.
- **A preset can turn off another plugin's rules, once its `files`
  are replaced.** typescript-eslint 8.74.0's `strictTypeChecked`
  includes its `eslint-recommended` object, which turns ESLint's own
  `no-undef` off (and others the TypeScript compiler checks), but only
  for the files it names, `**/*.ts`, `**/*.tsx`, `**/*.mts` and
  `**/*.cts`: spread after ESLint's `all`, it left `no-undef` on for a
  `.js` file, while the same objects with their `files` replaced by
  `**/*.js`, as a helper that points presets at other files does,
  turned it off (ESLint 10.16.0, 2026-12-12). A configuration that
  points presets at its own files drops, or checks one by one, the
  "off" settings each brings, and reads `--print-config` for a file of
  each kind after adding a preset.
- **ESLint's JSON report carries each file's whole text, and an
  install carries config files of its own.** Each file in the report
  with messages has a `source` field holding its entire text, beside
  each rule's message; and a `node_modules` holding ESLint's plugins
  had 12 `eslint.config.*` and `.eslintrc*` files within three folders'
  depth (10.17.0, 2026-12-11). Print only rule, file and line from the
  report, and look for stray configuration among the files git tracks.
- **A rule that throws stops ESLint, and the crash doesn't always say
  which rule.** A rule that throws makes ESLint print "Oops! Something
  went wrong" and exit 2, with no report: `capitalized-comments` on a
  page linted through eslint-plugin-html printed `Rule:
  "capitalized-comments"`, but `@stylistic/indent` on another page,
  whose throw came from ESLint's linter by way of eslint-plugin-html's
  patched verify, printed a `TypeError` and neither an `Occurred while
  linting` line nor a `Rule:` line (ESLint
  10.16.0, eslint-plugin-html 8.2.1, @stylistic 6.0.1, 2026-12-12).
  Find the rule by turning rules on one at a time (`--rule`), file by
  file.
- **ESLint's crash output names its cause at the top.** For a rule
  that throws in its own code, the banner, the `TypeError`, `Occurred
  while linting <file>:<line>` and `Rule:` come first, then about ten stack frames with absolute paths, so the
  last five lines of its standard error (`tail -5`) held only frames,
  naming no file, rule or error (ESLint 10.16.0,
  `capitalized-comments` on a page with an HTML comment, 2026-12-12). A
  script that reports a crash prints the lines that name the cause, with
  paths masked, not the end of the output.
- **Whether a rule throws can turn on a detail of the file.**
  `@stylistic/lines-around-comment` 6.0.1, run from ESLint 10.16.0's
  command line with a full configuration, threw on a file whose
  hashbang is followed by a `/* */` block comment, exit 2, and not on
  one whose hashbang is followed by a `//` line comment, exit 1
  (2026-12-12). A list of the files a rule fails on is taken by running
  it over each file, not inferred from what the files seem to share.
- **A rule that needs options may report that, and only where it
  looks.** eslint-plugin-jsdoc 65.7.1's rules that need options, set to
  `error` with none, report that their option is missing rather than
  nothing: `no-missing-syntax` once a file; `match-name`,
  `no-restricted-syntax`, `require-tags` and `text-escaping` once for
  each JSDoc block (`text-escaping` placing every report at line 1,
  column 2), so on files with no JSDoc block they report nothing
  (2026-12-12). Run a rule, before describing what it does, on a file
  that holds what it reads, and more than one of them where a count
  matters.
- **A rule can write to standard output and spoil a JSON report.**
  eslint-plugin-jsdoc 65.7.1's `imports-as-dependencies`, on a file
  with a JSDoc block, reads `package.json` from the folder ESLint runs
  in, and where there is none it prints the `ENOENT` error to standard
  output, ahead of `--format json`'s report, and carries on, exit 1
  (2026-12-12). A check that parses the report then reads nothing it
  can parse; one that runs from a folder without a `package.json` turns
  the rule off or gives it the file.
- **ESLint gives a missing file the same exit and banner as a crash.**
  Given a path that doesn't exist, ESLint 10.16.0's command line exits
  2 under the same "Oops! Something went wrong! :(" banner as for a rule
  that throws, followed by "No files matching the pattern" and the path
  exactly as it was given (an absolute path if it was given one), while
  a crash's stack trace prints absolute paths into the folder it ran
  from (2026-12-12). A mistyped rule given to `--rule` exits 2 under the
  banner too, as a `TypeError` with no `Rule:` line (`Key "rules": Key
  "<rule>": Could not find "<name>" in plugin "<plugin>"`), the same
  form as a rule that throws inside ESLint's linter. A check that a rule
  stops ESLint first shows the rule was read (the same `--rule` given to
  `--print-config` on that file exits 0, the typo exits 2), then matches
  the crash itself as well as the exit status, and output quoted from a
  run has its paths masked.
- **A file outside typescript-eslint's project is never linted.** With
  typed linting (`parserOptions.project`), a file the `tsconfig.json`
  doesn't include draws one fatal message with no rule ("Parsing error:
  \"parserOptions.project\" has been provided …"), exit 1, and no rule
  runs on it (typescript-eslint 8.74.0, ESLint 10.16.0, 2026-12-12). A
  sample written to try a rule goes where the project includes it, and
  the run is checked for fatal messages before its silence is read.
- **ESLint 10 no longer ships the `unix` formatter.** `-f unix` exits 2
  with "The unix formatter is no longer part of core ESLint" (10.16.0,
  2026-12-12); a script that wants one line a finding reads `--format
  json`.

### git

- `git log -p` and `--name-only` show **nothing** for merge commits; use
  `--remerge-diff` to see what a merge itself changed. So does `git
  diff-tree --name-only -r <merge>`, so a check that a commit touches
  only certain files passes any merge; compare with the first parent
  (`git diff <c>^1 <c>`) (Apple Git 2.54.0, 2026-12-10).
- **`%s` is the whole first paragraph, not the first line.** A message
  whose second line follows with no blank line between gives `%s` as
  both lines joined by a space (`Assembly of fragments second line`;
  Apple Git 2.54.0, 2026-12-10), so a match on the exact subject misses
  it.
- **A revert's subject isn't always `Revert "…"`.** `git revert
  --reference --no-edit` (or `revert.reference=true` in a user's
  config) records the placeholder `# *** SAY WHY WE ARE REVERTING ON
  THE TITLE LINE ***` as the subject, exit 0, so a check that finds
  reverts by `Revert "` misses it; and `git revert` takes no `-q`: it
  exits 129 with its usage and reverts nothing (Apple Git 2.54.0,
  2026-12-10).
- **git reports a conflict when two branches change neighbouring lines,
  not only the same line.** A table row changed on one branch, and a row
  added straight after it on another, conflicted when the second was
  merged into the first (Apple Git 2.54.0, 2026-12-12): git's merge
  needs a line left unchanged between two changes to keep them apart.
  So "different rows of one file", an index or a table, isn't a safe
  overlap for two pull requests open at once: count such a file as
  shared.
- `--diff-filter=AM` silently drops renames; add `--no-renames`.
- With the default `core.quotePath`, a name with accents is printed quoted
  and escaped, so its real ending can't be matched. List names with
  `-c core.quotePath=false`; refuse any still quoted.
- **A user's config can replace `git diff`'s patch, and still exit 0.**
  With `diff.external` set, `git diff --no-color --unified=0` printed
  only the external tool's output, exit 0, so a script reading `+`
  lines finds none; with `diff.noprefix=true` its headers lose `a/` and
  `b/` (`+++ x.md`). `--no-ext-diff --no-textconv --src-prefix=a/
  --dst-prefix=b/` gave the normal patch with both set (Apple Git
  2.54.0, 2026-12-11). A script that parses `git diff` passes them.
- **A pathspec's case doesn't follow `core.ignorecase`.** `git diff ...
  -- '*.md'` left out an added `Y.MD` even with `core.ignorecase=true`
  on macOS; `':(glob,icase)**/*.md'` matched it (Apple Git 2.54.0,
  2026-12-11). Ask for `icase` where case mustn't matter.
- **A pathspec is read from the folder git runs in.** Run from a
  subfolder, `git diff ... -- ':(glob,icase)**/*.md'` listed only that
  subfolder's files, exit 0; with `top` added (`':(top,glob,icase)**/*.md'`)
  it listed the whole checkout's (Apple Git 2.54.0, 2026-12-11). A
  script that must read every file names its paths with `top`, or runs
  git from the top of the checkout. A user's `diff.relative=true`
  overrides even `top`: from a subfolder the diff still showed only that
  subfolder, with paths relative to it (`+++ b/z.md`), exit 0, until
  `--no-relative` was given (same version and date).
- `color.ui=always` (or `color.diff=always`) in a user's config changes the
  output of commands that scripts parse. Force it off with
  `GIT_CONFIG_COUNT` / `GIT_CONFIG_KEY_n` / `GIT_CONFIG_VALUE_n`.
- `--numstat` shows `-` and `-` (separated by a tab) for a binary file.
- **Keep a checkout out of folders a sync service manages**, such as
  Desktop and Documents when iCloud Drive's "Desktop & Documents Folders"
  is on. A checkout kept there (2026-11-02) gained copies of git objects
  named `<object> 2` and lost its pack's `.idx`, so git couldn't read
  anything in the pack: clones failed with "unable to read tree" and
  `git fsck` listed missing objects. Everything pushed was safe on GitHub;
  a fresh clone into a folder iCloud doesn't sync (`~/src/...`), with the
  uncommitted files and `.claude/` copied across, recovered it.
- `:(attr:!binary)` and `git grep -I` follow `.gitattributes`: one line
  marking a script `binary` takes it out of both. Where it matters, decide
  binary by the file's content (a NUL byte), not by its attributes.
- **`git grep -E` reads neither `\b` nor `\s`** (Apple Git 2.54.0,
  2026-12-09). `git grep -E '\b<word>\b'` matched nothing and exited 1,
  as if nothing named the word, while `-w` and `-P` each found it. Only
  `-E` loses it: plain `git grep '\b<word>\b'` found it too, and `-E`
  with `\<` and `\>` also matched nothing. Likewise `'^\s+pull_request:'`
  missed `  pull_request:` and exited 1, while
  `'^[[:space:]]+pull_request:'` matched. Write `-w`, or `-P`, or POSIX
  classes, and try a pattern on a line known to match before trusting
  "nothing found".
- **`git ls-files -- <path>` exits 0 for a path git doesn't track**,
  printing nothing (Apple Git 2.54.0, 2026-12-09); only `git ls-files
  --error-unmatch -- <path>` exits 1, with "did not match any file(s)
  known to git". A check that a file is tracked uses `--error-unmatch`,
  or treats empty output as "not tracked", never the plain command's
  exit status.
- **`git worktree remove` deletes ignored files without a word, and
  doesn't look for unpushed commits** (Apple Git 2.54.0, 2026-12-10, in
  a throwaway repository). It refuses a worktree with modified or
  untracked files (exit 128, "contains modified or untracked files, use
  --force to delete it"), but one holding only files `.gitignore`
  covers, such as a state folder, is removed with them, exit 0; so is
  one whose branch has commits no other branch or remote has. Before
  removing a worktree, check its ignored files and its unpushed commits
  yourself.
- **`status.showUntrackedFiles = no` hides untracked files from
  `git status` and from `git worktree remove`** (Apple Git 2.54.0,
  2026-12-10, in throwaway repositories). With it set in a user's
  config, `git status --porcelain` printed nothing for an untracked
  file, exit 0, and `git worktree remove` removed a worktree holding
  one, exit 0, deleting the file; with `--ignored=matching` as well,
  `git status` stops with "Unsupported combination of ignored and
  untracked-files arguments", exit 128. A check that must see untracked
  files passes `--untracked-files=all`, and doesn't count on `git
  worktree remove` to refuse them.
- **`git check-ignore` can't judge a path outside the repository.**
  Given one, relative or absolute, with or without `--no-index`, it
  stops with "fatal: ... is outside repository at ..." and exits 128,
  rather than answering "not ignored" (Apple Git 2.54.0, 2026-12-11, in
  a throwaway repository). A check that a folder is safe because git
  ignores it can't be pointed at a folder outside the checkout; such a
  folder needs a check of its own (that it is outside every checkout).
- **`git diff` and `git status` refuse a path outside the repository
  too.** Given an absolute path outside the checkout after `--`, `git
  diff --shortstat HEAD` and `git status --porcelain` each stop with
  "fatal: ... is outside repository at ..." and exit 128 (Apple Git
  2.54.0, 2026-12-11), rather than reporting no change. A script that
  asks git about paths it was given checks they are inside the checkout
  first, and treats exit 128 as "couldn't look".
- **`git rev-parse --git-common-dir` gives a relative path in the main
  checkout and an absolute one in a linked worktree** (Apple Git
  2.54.0, 2026-12-10): `.git` at the top of the main checkout, `../.git`
  from a folder below it, and the full path in a worktree. A script that
  finds the main checkout from it passes `--path-format=absolute`.
- **After a squash merge, `git branch -d` depends on a ref it doesn't
  own** (Apple Git 2.54.0, 2026-12-10, in throwaway repositories). A
  squash-merged branch is never part of `main`, so `-d` deletes it only
  while its upstream, the remote-tracking ref it is set to follow, still
  contains its head (points at it, or at a later commit): then it exits
  0, warning "merged to 'refs/remotes/origin/<branch>', but not yet
  merged to HEAD". A ref of the same name that isn't its upstream (a
  branch pushed without `-u`) doesn't count: `-d` exits 1. Once that ref
  is gone (`git fetch --prune`, or `git push --delete`, which removes it
  as it deletes the remote branch), `-d` exits 1, "not fully merged",
  and only `-D` removes the branch. Check the branch's head against the
  commit that was merged, then use `-D`.
- **`git branch -m` onto a name that exists fails the same way whatever
  holds it** (Apple Git 2.54.0, 2026-12-10): exit 128, "a branch named
  '<name>' already exists", whether that branch is checked out in
  another worktree or not.

### Git hooks

- `core.hooksPath` replaces `.git/hooks/` entirely.
- Which hooks run depends on the command and on whether it stopped for a
  conflict (tested with git 2.50):
  - a merge with no conflict runs `pre-merge-commit` and `commit-msg`, not
    `pre-commit`;
  - a `cherry-pick`, `revert` or `rebase` with no conflict runs none;
  - a merge, `cherry-pick` or `revert` that stopped for a conflict runs
    `pre-commit` and `commit-msg` when continued;
  - `git rebase --continue` runs neither, conflict or not — unless the
    resolution is committed with `git commit` first;
  - `rebase -i` with `reword` runs both; with `squash` or `fixup`, none;
  - a fast-forward merge, or anything run with `--no-verify`, runs none;
  - `merge --squash` or `merge --no-commit` followed by `git commit` runs
    `pre-commit` and `commit-msg`, as any `git commit` does.

  A server-side check is the only one that sees every case.
- `git commit -v` puts the diff in the message file below a scissors line;
  cut there before checking the message.
- `git commit -m` / `-F` keep lines starting with `#`; check them.
- Read staged copies (`git show :path`), not the working tree, for anything
  the commit depends on.
- Mac GUI git clients often run hooks without Homebrew's folders on `PATH`.

### Shell

- In `cmd | func`, `func` runs in a subshell: its `exit` ends only the
  subshell, and the pipeline's failure looks like an ordinary non-zero
  result. Feed it from a file instead when it must be able to stop the
  script.
- **Never edit a script while it is running.** bash reads a script a piece
  at a time as it runs, not all at once, so an edit that moves text shifts
  everything after it: the running copy resumes mid-line and fails with a
  syntax error it doesn't have (seen 2026-11-01, editing a test script during
  its run). Wait for it to finish, or stop it first, or edit a copy.
- macOS's `sed` reads `--` before a file name as a file name: `sed -n 2p --
  file` prints the line, then exits 1 with `sed: --: No such file or
  directory`. Read the file through `<` instead, which also copes with a
  name that starts with `-`.
- A trap set after a command that can fail doesn't catch that command's
  failure. Set an ERR trap, and whatever it calls, before the first
  command that could fail, `cd` included.
- An ERR trap carried into a subshell by `set -E` runs there: an `exit 0`
  in it ends only the subshell (a pipeline's part, a `$(...)`, a
  `<(...)`), and the caller carries on as if nothing failed. Have the
  handler fail a subshell (`[ "$BASHPID" != "$$" ]`), and write what a
  `<(...)` would produce to a file at the top level instead.
- A trap's output goes wherever output is redirected when it fires: one
  that fired inside `f > list` wrote its message into the list. Send a
  handler's messages to a descriptor saved at the start (`exec 3>&1`).
- A pattern that looks for shell syntax in shell scripts also meets the
  other languages they hold in quotes: a search for `source` or `.`
  after `then` or `|` matched jq programs (`then .[] else . end`). Try
  such a pattern on every script in the repository before trusting it,
  and decide what a match inside quotes means.
- A function called in a condition (`f || x`, `if f`, `while f`) runs
  with `set -e` and the ERR trap off, all the way through: a failed
  command inside it carries on unnoticed. Call it on its own and have it
  set a variable for the answer.
- `${1:?message}` with `$1` unset exits 127 under `bash -c` but 1 in a
  script file (`/bin/bash` and bash 5.3, 2026-12-09). A usage error that
  must exit with a set status says so itself.
- A failure inside `<(...)` is never seen: the loop reading from it just
  gets less input, and nothing reports the exit status. Write the output
  to a file as a checked command first, then read the file.
- A glob can expand to a name that starts with `-`, which a command
  then reads as options: Claude Code's transcript folders under
  `~/.claude/projects/` are named `-Users-…`, and `ls -d *website` exited
  1 with "unrecognized option" (macOS `/bin/ls`, 2026-12-09), so a count
  taken inside `$(…)` read nothing. Write `--` before the names (`ls -d
  -- *website` exited 0), or `./*`, and check the exit status.
- **Requiring the GNU tools is always an option.** When macOS's own
  (BSD) versions of utilities make a script harder or less reliable, as
  several lessons here show for `grep`, `sed` and `cat`, requiring the
  GNU versions from Homebrew on macOS is an option to weigh, with its
  cost (one more dependency on a Mac; CI's Linux runners have them
  already). The maintainer asked for it to be kept on the table on
  2026-12-09.
- macOS's `cat` has no `-A`: `cat -A` exits 1 with "illegal option",
  and in a pipe the command before it then shows 141 (SIGPIPE) in
  `PIPESTATUS`, not its own status. To see hidden characters, use `od -c`
  or `cat -v -e -t`.
- `set -e` doesn't catch a failure inside `for x in $(cmd)`.
- `set -e` is off inside `$(...)`, so a function that checks something
  carries on past a failed check when called as `x=$(check ...)`. Call it
  directly and have it set a variable, or test its exit status yourself.
- After `cmd | tail`, `$?` is `tail`'s exit code without `pipefail`; with
  it, it is the last non-zero status in the pipeline, so a failure shows but
  doesn't say which command failed. Read `${PIPESTATUS[0]}` straight away
  (the next command resets it), or capture the output first and check the
  command on its own.

### Shell tools and Python

- **macOS's rsync fails a copy when a file vanishes during it.**
  `/usr/bin/rsync` on macOS is openrsync (protocol 29); when another
  process replaced a file by writing a temporary file and renaming it
  while rsync read the folder, rsync printed "open (2) ... No such file
  or directory" for the temporary file and exited 23, not 24 as the
  rsync from rsync.samba.org (Homebrew's `rsync`) does for a vanished
  file (2026-12-11; 4 runs of 6 in one trial, 1 of 4 and 3 of 6 in
  others). A script that checks rsync's status, as
  it should, fails now and then while other work writes the folder:
  say so in its message, and retry, rather than read 23 as always a
  real error.
- **A command Claude runs and a script it runs can use different
  greps.** In Claude Code's shell, `grep` is a shell function the app
  defines, which runs ugrep 7.8.4 from its own folder
  (`claude-code-fixed/`) and passes some options straight to
  `/usr/bin/grep`; a script run with `bash` gets `/usr/bin/grep`, BSD
  grep 2.6.0 (`type -a grep` and `bash -c 'command -v grep'`,
  2026-12-09). Though built to decompress, the ugrep it runs refuses
  `--decompress` ("not available here"), and `-z` or `-Z` goes to
  `/usr/bin/grep`, whose `-Z` decompresses its input rather than ending
  names with a NUL as GNU's does: write `--null`, which both read the
  same way. So a search tried at the prompt can behave differently in a
  script: when a result depends on grep, try it as the script will run
  it. `find` is a shell function there too, defined by the app to run
  its own program first (`type find`, Claude Code 2.1.341,
  2026-12-10), so the same holds for it.
- **The shell's grep can fail on a pattern with bounded repeats, and the
  failure can pass for "nothing found".** In Claude Code's shell, `grep
  -o -i -E '.{0,110}(builder check|open question).{0,110}' CLAUDE.md`
  printed no match, only ugrep's "exceeds complexity limits" error, and
  exited 2 (ugrep 7.8.4, 2026-12-09); `/usr/bin/grep` and `perl` handled
  it. `/usr/bin/grep` has a limit of its own: a bounded repeat over 255
  (`.{0,300}`) stops it with "maximum repetition exceeds 255" and exit 2
  (BSD grep 2.6.0, 2026-12-09), where the shell's grep and `perl`
  matched. Check a search's exit status as well as its output: 1 is "no
  match", 2 is an error.
- **The shell's grep refuses a `\+` with nothing to repeat.** In Claude
  Code's shell, `grep -n '\+b' <file>` stopped with ugrep's "error at
  position 5 ... empty (sub)expression" and exit 2, and `grep -n
  '^\+- \*\*\|zz' <file>` likewise with "invalid syntax", while the same
  commands run by `bash -c`, under `/usr/bin/grep`, read `\+` as a
  literal `+` and matched (ugrep 7.8.4 and BSD grep 2.6.0, 2026-12-10).
  An alternation (`'other\|zz'`) and a `\+` after a character (`'a\+'`)
  worked in both. Write a literal plus as `[+]`, and try a pattern as the
  script will run it.
- **A bounded repeat on a very long line is slow in `/usr/bin/grep`.**
  `grep -o '.\{0,200\}word.\{0,200\}'` on one 6 MB line took 18
  seconds, and `perl` with the same pattern 0.01 (BSD grep 2.6.0,
  2026-12-09); over the strings of Claude Code's binary, whose minified
  code sits on lines that long, it ran past two minutes. Search such text
  with Python offsets (`str.find` and slicing); `perl` handles a bounded
  repeat quickly, but a lookahead with a variable-width part before it
  (`(.{0,2500})(?=…)`) over the 100 MB of that binary's strings ran past
  two minutes, where Python took seconds.
- **On macOS, a temporary folder has two names.** Python's temporary
  folders are under `/var/…`, which is a link to `/private/var/…`; `cd`
  to git's top level gives the second. A fake git that matched the first
  never fired, and the tests built on it "failed" for an unrelated
  reason. Compare resolved paths (`Path.resolve()`).
- **`unittest` runs `addCleanup` functions after `tearDown`.** A cleanup
  that gives a locked folder its mode back ran after `tearDown` had
  removed the temporary folder, and failed with `FileNotFoundError` (the
  order reproduced on Python 3.15.2, 2026-12-09). Undo what blocks
  removal in `tearDown` itself, before the removal, or register the
  removal as a cleanup too.
- **`python3 -I` leaves a script's own folder off the import path.**
  `-I` implies `-P` (Python 3.11 and later), so a script run that way
  can't import a module beside it: `import helper` worked under plain
  `python3 main.py` and failed under `python3 -I main.py` with
  `ModuleNotFoundError` (Python 3.15.2, 2026-12-10). Scripts run with
  `-I` stand alone, or are imported by path.
- **`unittest` reports "no tests ran" by its exit status only in newer
  Pythons.** `python3 -m unittest <module>` on a module holding no tests
  printed `NO TESTS RAN` and exited 5 under Python 3.13.18 and 3.15.2,
  but printed `OK` and exited 0 under macOS's 3.9.6 (2026-12-11; 3.10 to
  3.12 not tried). A runner that must fail when nothing ran reads the
  `Ran <n> tests` line as well as the exit status.
- **`Path.read_text()` turns a lone carriage return into a line end.**
  It reads in universal-newline mode, so `a\rb\r\nc` split on `\n`
  gave `a`, `b`, `c`; opened with `newline=""` it gave `a\rb\r`, `c`
  (Python 3.15.2, 2026-12-10). A test of line endings tests the split
  only if the file is opened with `newline=""`.
- **A process can't start in a folder that has gone.**
  `subprocess.run(..., cwd=<removed folder>)` raises
  `FileNotFoundError` before the command runs (Python 3.15.2,
  2026-12-10). A command that doesn't need the folder runs from one
  that is sure to be there.
  It raises `PermissionError` the same way for a folder that is there
  but can't be entered (mode 000; Python 3.15.2, 2026-12-11), so a
  check that runs a command in a folder catches `OSError`, not only
  the folder being gone.
- **Build a file's new text before opening it for writing.** Python's
  `open(path, 'w')` empties the file as it opens it, so a script written
  `open(p, 'w').write(s[:m.start()] + …)` emptied CLAUDE.md when its
  search found nothing and `m.start()` failed, and the empty file was
  then committed (2026-12-09; caught before the push and undone).
  Compute the whole new text, check it (that the search matched, that it
  isn't much shorter), and only then open the file.
- **`pathlib` reads "can't look" as "not there" in newer Pythons.** With
  a parent folder at mode 000, Python 3.15.2's `Path.exists()` and
  `is_dir()` returned False for a path below it, where 3.9.6 raised
  `PermissionError` (2026-12-09). A check that asks `exists()` then
  records a folder it couldn't enter as absent. Decide presence with
  `os.stat` or `os.lstat` and the exception's type: `FileNotFoundError`
  or `NotADirectoryError` is "not there", any other `OSError` is
  "couldn't look". The same holds for a file in a folder that can be
  listed but not entered (mode 0444): `is_file()` returns False for it,
  with no error, so a walk whose `onerror` catches folders it can't list
  still drops such files when it checks each name with `pathlib`
  (3.15.2, 2026-12-10).
- **A test suite run only on the newest Python can pass while its
  rule is broken.** A module's tests checked that a folder it can't
  enter is reported as "couldn't look"; under Python 3.15.2 they passed
  (172 tests, exit 0), because 3.15 quietly reads such a folder as "not
  there", while under 3.13.18 the same tests had 2 errors, exit 1
  (2026-12-11). Run a suite on the lowest Python it supports, as well as
  the newest.
- **Python can exit 120 when its output's reader has gone, even after
  the script caught the error.** A script that writes and flushes a line
  at a time into `| head -c1`, catching `OSError`, exited 120, printing
  "Exception ignored while flushing sys.stdout", under Python 3.13.18
  and 3.15.2: what it couldn't write stays buffered, and the flush at
  exit fails again. One large `print` caught inside `try` exited 120
  under 3.15.2 but 0 under 3.13.18 (2026-12-11). A script whose exit
  status matters points standard output at `/dev/null` (`os.dup2`) once
  a write fails.
- **`os.walk` skips a folder it can't list, and says nothing.** Without
  an `onerror`, Python 3.15.2's `os.walk` left a subfolder at mode 000
  out of what it listed, and for a top folder at mode 000 listed nothing
  at all, with no error either way (2026-12-10); a hash of a folder's
  files then came out as the hash of an empty folder. Pass an `onerror`
  that raises, and test an unreadable folder at the top and below it.
  `pathlib`'s `rglob` does the same: it yields a subfolder at mode 000
  as an entry and nothing inside it, with no error (3.15.2,
  2026-12-10), so a listing built on it needs the same check. So does
  plain `glob`: `glob("*/SKILL.md")` on a folder that can be entered
  but not listed (mode 0311) yields nothing and raises nothing.

### GitHub and GitHub Actions

- Pin actions by commit SHA; pin downloaded tools by version **and**
  SHA-256, from one shared place so every workflow agrees.
- Never put `${{ }}` inside `run:`; pass values through `env:`.
- `persist-credentials: false` on checkout unless a later step pushes.
- Grant `id-token: write` to the one job that needs it, with a comment
  saying why.
- A `push` and a `pull_request` trigger together run every check twice.
- `cancel-in-progress` on a branch scanned only since its last push leaves
  pushes unscanned; don't cancel there.
- **A squash merge's subject and message are set by the repository's
  settings, and nothing checks them until they are on the default
  branch.** With `COMMIT_OR_PR_TITLE` and `COMMIT_MESSAGES`, the subject
  is the commit's own subject when the pull request has one commit, and
  the pull request title when it has more; the message is every commit's
  message. So they are written and checked as the ground rule
  [Merging](#ground-rules) says. What then gets recorded:
  - `gh pr merge --subject … --body-file …` was recorded byte for byte
    on a pull request whose commits all had one author. With several
    authors, GitHub may add `Co-authored-by:` lines of its own, so
    compare the recorded message with what was checked after each merge.
  - GitHub's REST description says a merge's `commit_message` is "Extra
    detail to append to automatic commit message", yet the messages given
    to `gh pr merge --body-file` were recorded byte for byte
    (`github/rest-api-description`, read 2026-12-09). What the
    description promises and what the service does can differ: settle a
    behaviour by a run, not by the description.
  - Compare commit messages with trailing newlines stripped. `git log
    --format=%B` prints the stored message and then a newline of its own;
    `git commit`, with its default clean-up, stores a message ending in
    one newline (trailing blank lines removed), while GitHub's squash
    merge stored the messages it was given with none. So a message file
    taken from `%B` of a branch commit ends in one more newline than the
    merged commit read back the same way.
- A push runs the workflows in the pushed commit, not those on `main`. A
  branch cut before a check existed doesn't get that check; merge `main`
  into it (no force-push needed).
- In a `container:` job, git refuses the checkout ("detected dubious
  ownership"): the files belong to another user, and `actions/checkout`
  marks the folder safe only for its own step. Add it with `git config
  --global --add safe.directory "$GITHUB_WORKSPACE"` before anything runs
  git.
- `gh pr merge --delete-branch` deletes the local branch too, except
  when it is run in the linked worktree that holds the branch: there it
  warns, skips the local delete, and still merges (gh 2.103.3's
  `pkg/cmd/pr/merge/merge.go`, read as source, not run, 2026-12-10).
  Run in the main checkout with the branch checked out there, it
  switches to the base branch and pulls it, so the local `main` is
  fast-forwarded by the merge command itself: merging a pull request
  so on 2026-12-11 printed "Updating ... Fast-forward" and left the
  checkout on `main` (gh 2.103.3).
- A GitHub release's files don't share its date: each has its own
  `created_at` and `updated_at`. shellcheck v0.11.0 was published
  2025-08-04, and its `.tar.gz` files were added on 2026-01-05; even in an
  ordinary release, TruffleHog's files landed 13 to 20 minutes after
  `published_at` (3.99.7, 3.100.0 and 3.100.1), and shellcheck
  v0.11.0's original `.tar.xz` files 13 minutes after it. A wait judged
  by `published_at` says nothing about when a given file appeared.
  It can be the other way round too: gitleaks 8.30.1's checksums file
  was created at 02:17:03 UTC, before its `published_at` of 02:17:58
  (2026-03-21). Compare each file's own dates with the cutoff, not
  with `published_at`.
- `gh pr create` starts a description from
  `.github/pull_request_template.md` only when it asks for the body
  itself, at a terminal, or is given `--template` there; with `--body`
  or `--body-file` it never reads the template, and refuses `--template`
  alongside them. Run without a terminal (as a session runs it), it also
  refuses `--template` with only `--title`: it wants a body or `--fill`
  (gh 2.103.3's `pkg/cmd/pr/create/create.go`, read as text). A session
  drafts the body from the template and passes it with `--body-file`.
  `--template` takes the template's file name, not its path
  (`pull_request_template.md`, as GitHub lists the templates on the
  default branch); given `.github/pull_request_template.md` it stops
  with "template not found" (`pkg/cmd/pr/shared/templates.go`,
  `Select`). So a new template can be named this way only after it
  merges.
- `gh api` without a scope an endpoint needs can answer "Not Found (HTTP
  404)" rather than 403: `orgs/<org>/installations` does without
  `admin:org`, adding a hint about the scope. Read as-is, that looks like
  "nothing there"; check the exit status and the message before
  concluding anything.
- The reverse also happens: `gh` adds its scope hint to a 404 that is
  real. On a repository that has never had code scanning,
  `code-scanning/alerts` and `code-scanning/analyses` exit 1 with "no
  analysis found (HTTP 404)" and a hint that `admin:repo_hook` is
  needed. Read the API's own message as well as gh's hint before
  deciding which it is.
- `gh api` refuses a response holding terminal escape codes: on
  `actions/jobs/<id>/logs`, whose lines carry colour codes, it exits 1
  with "the response contains terminal escape sequences; pass
  --allow-escape-sequences" and prints no log (gh 2.103.3, 2026-12-09,
  every job of one workflow's run). A count taken from its output reads
  nothing: check its exit status.
- `gh pr checks` exits 1 for two different outcomes: a check that
  failed, after it has listed the checks, and its own failure before
  listing any ("no checks reported on the '<branch>' branch", or an API
  error), with nothing on standard output. Its help names only exit 8,
  for a check still pending (gh 2.103.3's `pkg/cmd/pr/checks/checks.go`
  and `internal/ghcmd/cmd.go`, read as source, not run). In its output
  to a pipe, a cancelled check reads `fail`, and a skipped or neutral one
  `skipping`, a fourth result besides pass, fail and pending
  (`aggregate.go`). Tell the two apart by what it printed, not by the
  exit status alone.
- `gh pr diff <n>` takes no path filter: `gh pr diff 42 -- docs` exits
  1 with "accepts at most 1 arg(s), received 2" and prints nothing to
  standard output, so piped into `wc -l` it reads as an empty diff (gh
  2.103.3, 2026-12-09). Use `git diff main...HEAD -- <paths>`, and check
  the exit status.
- `gh` finds its repository from the git checkout it runs in. Run outside
  one (from a scratch folder, say), `gh run view <id> --log` exits 1 with
  "failed to determine base repo" and prints no log, so a count taken
  from its output reads nothing. Name the repository (`-R
  <owner>/<repo>`, or `GH_REPO`) and check each command's exit status
  before trusting what it printed.
- **GitHub's Code Quality list for a language isn't a CodeQL suite at
  a commit.** For JavaScript it listed 98 queries, and the
  `javascript-security-and-quality` suite at `github/codeql`
  `19929869b7` selected as many quality queries, but the lists
  differed: Code Quality's held `js/unhandled-error-in-stream-pipeline`,
  which the suite didn't select, and the suite held `js/syntax-error`,
  which Code Quality's didn't (read 2026-12-11). Compare such lists by
  id, not by count.
- **A list endpoint can leave out what each entry holds.** `gh api
  repos/<owner>/<repo>/rulesets` gives each ruleset's summary (`id`,
  `name`, `enforcement`, `target` and the like) with no `rules` field,
  exit 0, so a check that looks there for a rule finds none whether it
  is on or off; `rulesets/<id>` lists its rules, each with its `type`
  (gh 2.103.3, 2026-12-12). Read the entry itself before saying what
  it holds.
- A setting the API can't show you can read as empty rather than fail:
  `gh api orgs/<org> --jq .members_can_delete_issues` printed nothing and
  exited 0 for a token without the organization's admin scope
  (2026-12-09). Empty or `null` is "couldn't look", not "off".
- GitHub's documentation source names a control through a variable
  whose text depends on a feature flag: the Security tab is
  `prodname_security_and_quality_tab`, which reads "Security and quality"
  on GitHub.com (`github/docs` at 0e09ac7d98; a repository's own page
  showed that label, 2026-12-09). Read the rendered page
  (`https://docs.github.com/api/article/body?pathname=/en/<path>` gives
  it as Markdown) before quoting what a control is called.
- Dependabot's npm cooldown reaches past the packages it names: since
  dependabot-core 3d343af337 (2026-07-02), a version update hands its
  cooldown to npm as `--min-release-age` (npm 11.10 or later), so every
  package npm resolves into the lock file is held to it; its pip and uv
  updaters do nothing like it, and if it can't read npm's version it
  drops the limit with only a log line. A security update passes
  `--min-release-age=0` on purpose, so that no wait blocks a fix, and
  that overrides a `.npmrc` setting too, but only when it can read
  npm's version: that check comes first, so when it can't, a security
  update passes no flag and `.npmrc`'s wait applies to the fix
  (`npm_lockfile_updater.rb` at b36cac44ec, read as source, not run;
  whether GitHub's hosted Dependabot runs that commit isn't shown).
- npm's `min-release-age` counts back from now, to the second, not from
  a day boundary: at 01:27:11 UTC on 2026-12-10, `npm update` with
  `min-release-age=7` refused a release "with a date before 12/2/2026,
  7:27:11 PM", which is local time with no zone, for 2026-12-03T01:27:11Z
  (npm 11.20.0). A wait elsewhere that starts at a day boundary can
  differ from npm's by up to a day.
- With `min-release-age`, npm swaps a too-young release for an older one
  without saying so: `npm install typescript@next` exited 0, printed only
  "added 2 packages", and wrote `^7.0.2` to `package.json`, where without
  the setting it took 7.2.0-dev.20261209.1 (npm 11.20.0, 2026-12-10). Read
  `package.json`, the lock file or `npm ls` for the version chosen.
- `npm ci` ignores `min-release-age`: it installed a locked release under
  seven days old with the setting in place (exit 0), while `npm update`
  refused the same release with ETARGET (exit 1; npm 11.20.0,
  2026-12-10).
- **npm's abbreviated package document has no publish dates.** Asked
  for with `Accept: application/vnd.npm.install-v1+json`, the registry
  answers with every version but no `time` field (only `modified`); the
  full document (`Accept: application/json`) has `time`, a date for each
  version (registry.npmjs.org, 2026-12-12). A check of how old a release
  is fetches the full document, and treats a missing date as "couldn't
  look".
- Repository visibility, rulesets and merge settings are settings, not
  files: say exactly what to set, and who has to set it.
- Dependabot raises an alert on each manifest that names a package: for
  a tool whose requirements are compiled from an input file, on both the
  input (`<tool>.in`) and the output (`<tool>.txt`). A count of alerts
  isn't a count of advisories; group by GHSA ID.
- A Dependabot security update on a requirements file compiled with uv
  arrives as a `pip` ecosystem pull request and is regenerated with
  pip-compile, which can drop the file's platform markers and rewrite its
  `# via` paths; its alerts are then marked fixed on both the input and
  the output file. Read a dependency update's whole diff, not only the
  version it names.
- Dependabot's `uv` ecosystem keeps `uv pip compile`'s `--universal` and
  `--generate-hashes` only when the compiled file's own text holds them
  (`compile_file_updater.rb`, dependabot-core at 788a977, read in the
  source, not run): a file compiled with `--no-header`, which drops the
  command line, loses `--universal` on its next regeneration.
- GitHub's commits API with `sha=<branch>&until=<date>` lists every
  commit reachable from the branch, through every parent, by its own
  committer date: a commit made on a pull request branch before the date
  and merged after it is listed as if it had been on the branch then
  (semgrep-rules `51e53c11a0`, dated 2026-11-05, merged 2026-11-10, came
  first for `until=2026-11-08`). For "what was on the branch at a date",
  follow the first-parent history.

### Checking the live site

- OpenSSL 3 (tested with 3.4.1), at its default security level, refuses to
  offer TLS 1.0 or 1.1 itself (it reports `no protocols available`), so a
  "refused" can be the client's doing; it does still offer weaker ciphers,
  such as SHA-1 CBC suites, when they are named. Probe old versions with
  `-cipher 'DEFAULT:@SECLEVEL=0'`, and judge by the cipher actually
  negotiated: a failed negotiation still prints `New,` — with `Cipher is
  (NONE)` — and `s_client` can still exit 0. The version on the `New,` line is
  the cipher's, not the connection's (a TLS 1.2 connection can show `New,
  TLSv1.0`). Read the protocol only from a successful handshake's `Protocol`
  line: on a failed one it shows the version asked for, or `TLSv1.3` when the
  client itself refused.
- The browser's list of what a page loaded (`performance` resource
  entries) isn't a complete record: the same page can list a file on one
  load and not on the next. Confirm against the source.
- Claude Code's safety checks won't let it run code fetched from a CDN in the
  browser, so an automated accessibility audit (axe-core and the like) can't
  be run that way on a live site. Run it from pinned, locked packages in
  CI instead, set up and reviewed like any other tool.

### Writing and reviewing

- **Check what a tool does before a decision rests on it.** The
  maintainer was told, from memory, that TruffleHog reads only what
  commits change; a spec amendment was drafted on that, and its first
  review found in TruffleHog's source that it reads commit messages too.
  Read the pinned version's source or run it, and say which, before
  stating what a tool reads.
- **Read a tool's licence before running it on your code.** "Free on
  public repositories" isn't the same as free on every public
  repository: CodeQL's CLI licence allows analysis only of code released
  under an OSI-approved licence, or with a paid licence, so a repository
  with no licence of its own can't be analysed with it for free (read
  2026-12-08). Read the licence before downloading the tool, not after.
- **Comments and docs drift from the code**, and confident, wrong ones
  are common ("can't be skipped", "looks inside .docx", "the hooks don't
  run for merge", "the repository is private"). Test each claim before
  writing it.
- **A filter that skips lines by a text prefix can skip a row too.** A
  script that dropped a Markdown table's header line by
  `startswith('| Lesson')` also dropped the row `| Lessons learned (its
  introduction) |`, and counted 195 rows of 196 without saying so
  (Python, 2026-12-10). Match the whole header cell, and check the
  number of rows kept against a count taken another way.
- **A test can pass only because of where it runs.** A test that
  called a script's `main()` with its work mocked out passed in the
  checkout and failed in a copy made with `git archive`: `main()` checks
  for a git checkout before the mocked step, and found the real one
  around it (Python 3.15.2, 2026-12-10). Run a test from outside the
  checkout at least once, and have it set up what it relies on.
- **Test harnesses lie too.** An empty commit message, an absolute path
  that a path-based rule doesn't match, or the wrong tool invocation each
  made a test report the opposite of the truth. When a result surprises
  you, check the test before the code.
- **A negative sample must look like the real thing.** A squash-message
  check's control, the message with a token line added, passed (exit 0)
  when the token was `ghp_` and 36 copies of one letter: gitleaks didn't
  flag it. Built from 36 random letters and digits, the same control
  failed as it should (exit 1; 2026-12-09). Build a sample from random
  characters, and see the control fail before trusting the check's pass.
- **Test a check by both its exit code and its output — never one alone.** A
  command that prints "not clean" and exits 0 reports success to whatever runs
  it next; one that exits 0 and prints nothing may not have looked at all; and
  one that exits non-zero may have failed to run rather than found something.
  Each tells half the story.
- **When correcting a claim, test every case it covers**, not only the one
  reported. A sentence about which git hooks run was corrected for merges
  and found wrong again for rebases: list the cases (each command, with and
  without a conflict) and test each one.
- **A test that something didn't happen must also show the run
  worked.** A test that a disable comment in Markdown isn't searched
  checked only that "directive found" was missing from the output, so it
  still passed when the scan itself failed. Assert the exit code and the
  line a good run prints, then the absence.
- **Say in a spec when an acceptance check can only be seen after the
  merge.** A check that a push with nothing new skips its scan can't be
  seen while the pull request that builds the decision is open: any
  branch is compared with `main`, so that pull request's own changes make
  every check scan. Name such a check, and where its evidence will be
  recorded, when the spec is written: since 2026-12-08 the spec template
  (`docs/specs/TEMPLATE.md`) asks this of every acceptance check.
- **A negative test passes only if it fails for the reason it tests.**
  Two tests "passed" because a new check failed on every input, the clean
  repository included. Check the failure message, and run the clean case.
- **Fill each round's brief from its template**, never by editing the
  previous round's brief. A brief copied from round 2 missed text the
  template had gained since, and round 3 ran without it. A brief is
  filled by the repository's one tracked brief script, from the template
  as it stands, with each value written for the work at hand (a bar, a
  threat model, facts given) in the work's state folder and never reused
  from earlier work, whose fill-in text was written for another pull
  request (`docs/this-repository.md` names the script). Until
  2026-12-11 each session wrote a filling script of its own, made, the
  rule then said, fresh from the template for the work at hand and not
  copied from earlier work (the maintainer, 2026-12-11, after a filling
  script was carried over from one pull request to the next, its fill-in
  text with it); one tracked script, given only each pull request's own
  text, leaves nothing to carry over.
- **Define an exception by what it covers, not by what it leaves out.**
  An exception for "a correction of a document", resting on a broad
  definition of a document, drew findings in each of its first two
  review rounds, each a kind of file the definition reached that it
  shouldn't (the site's pages, dated records, comments that tools read),
  and the rounds kept finding gaps until the fifth. Name what the
  exception covers, then read it against every rule it touches.
- **Point to a rule where it is set; don't restate it.** Two texts
  that each state a rule drift apart and collide, and the simpler rule
  almost always beats the more detailed one. A spec that restated parts
  of CLAUDE.md's review rules (when a lesson counts as recorded, which
  lists a round's cap covers) drew new findings at the edges of each
  restatement, round after round; pointing to the rules where they are
  set made the spec shorter and closed those gaps. Prefer one place for
  each rule, and the simpler rule, even at the cost of detail.
- **Test a search against what it must let pass, not only what it
  must catch.** A pattern written to find spec files still under their
  old names (`NNNN-<slug>`) also matched the new form
  (`SPEC-NNNN-<slug>`), so it would have reported every renamed file as
  missed. Only running it against both forms showed it. A tool's name
  can hide inside another's, too: `git grep -i ruff` matches
  "trufflehog", so a search for a tool that "found" it proves nothing
  until it matches whole words (`-w`).
- **A pipe inside backticks still splits a Markdown table's cell.**
  GitHub's tables split a row at every `|` not escaped as `\|`, inside
  code spans too, so a TODO.md row whose text held `` `str | None` ``
  read as one column more than the table has, and a parser splitting
  rows on ` | ` broke on it the same way. Write `\|` inside a table cell.
- **A whole-word search finds only the form it names.** On 2026-12-09
  `git grep -i -w nit` exited 1 with no output on CLAUDE.md, as if the
  word were absent, while `git grep -i -w -E 'nits?'` found the four
  places the review rules then used it: `-w` makes the plural a
  different word (Apple Git 2.54.0). (Since this lesson was written,
  `nit` itself matches its own line here.) List each form the search
  must catch, and try it on a line known to match.
- **A search for a phrase in Markdown misses it wherever a line wraps.**
  `git grep` and `grep` match one line at a time, so a phrase split over
  two lines isn't found: a search for "of its own" in CLAUDE.md missed
  three of the rules it was meant to find, at the ends of lines.
  `git log -S` is the same: given a lesson's whole title, which wraps,
  it printed nothing and exited 0, while the title's first line found
  the commit that added it (Apple Git 2.54.0, 2026-12-10). Join the
  lines first (or search for each word pair across the break) when a
  check relies on finding every use.
- **Search for the files a rule touches, and record the searches.** A
  sweep for the rules a new spec changed brought one spec into line
  that said what a build's description gives, yet missed another that
  said what the pull request template gives, in other words; a later
  review round found it. The sweep's record named the topics it covered
  but not the searches it ran, so the miss couldn't be traced. Search
  too for each file the change affects, by name, read every passage that
  names one, and record each search and what it found.
- **A mutation must break only what its test is about.** To show the
  scan tests failed for their reason, a "never skips" mutation also
  replaced the reason the decision gave, so tests that check the reason
  failed too, and the run seemed to show the wrong tests failing. Change
  the one behaviour under test, and keep everything else, messages
  included.

### Running and watching work

- **Close a Terminal tab once its run is done.** The app's Terminal
  panel holds only so many tabs, and an agent can't close tabs it didn't
  open: on 2026-12-08 a forked agent found no tab free, ran its long
  command in the background instead, out of the maintainer's sight, and
  its shell printed `child setpgid (...): Operation not permitted`, a
  harmless notice that it couldn't give the command a process group of
  its own (the command still ran). Close each tab when its run ends, so
  the next one can run where it can be watched. The notice doesn't show
  that a command ran in the background: Claude Code's own Bash tool
  printed it for a foreground command, and so did a subagent's, with
  no Terminal tab involved (Claude Code 2.1.345, 2026-12-11).
- **A watcher never ends by itself: stop it when the work it watches
  ends.** "Close the tab when its run ends" never fires for a watcher (a
  loop, a `tail -F`, a background monitor), which runs until it is
  stopped. On 2026-12-09 two watcher tabs, one for a spec's build and one
  for a pull request already merged, had been printing a line a minute
  for 6.4 and 2.5 hours, long after their work had ended, until the
  maintainer asked whether they were still in use. Stop a watcher, and
  anything that reads it, in the same step as the work it watches ends
  (a merge, a build, a review round); and at each new piece of work,
  list what is still running (Terminal tabs, background commands,
  monitors, agents) and stop whatever nothing reads (the maintainer,
  2026-12-09). Stop it when the work *it* watches ends, not when one
  piece of that work does: the progress table's ticker watches all the
  session's running work, and closing it at one pull request's merge,
  with the next already being built, left the table without a row for
  17 minutes until the maintainer asked (2026-12-10).
- **A watcher that dies leaves no trace where it is watched.** The
  ticker that adds a row to the progress table each minute ran under
  `set -e`, and read the table's modification time; when the table was
  moved aside to start a new one, `stat` failed in that moment and the
  ticker ended, printing one line to its own log (2026-12-09, 22:25).
  The table simply stopped moving, which looked like nothing happening,
  and no row was added for 2 hours 40 minutes, until the maintainer
  asked about the gaps. Have a watcher wait out what it can expect (a
  file briefly missing) rather than stop, and check that it is still
  running, not only what it last reported.
- **Key a watcher's heartbeat on the last one it printed, not on the
  clock.** A watcher that printed a heartbeat when the time so far fell
  in the first 15 seconds of a minute, checking every 15 seconds,
  skipped a minute: each pass also queried GitHub and took about 17
  seconds, so the passes fell at 1:59 and 2:16 and neither was in the
  window. Print the heartbeat when the minute differs from the last one
  printed.
- **Watch a command of several steps by what its last step writes.**
  A test run in place, a run from a copy and the scans ran as one line
  in a Terminal tab, each writing a log of its own; the watch list named
  only the first log, so for five minutes the progress table repeated
  that log's last line ("== all exit 0") while the other two steps ran,
  and the maintainer asked whether the work had crashed (2026-12-11).
  Have such a command write one log, or watch each step's log as it
  starts, and take the line off when the last step ends.
- **Wait on what a command actually writes.** A background wait for a
  line its script never printed (an `EXIT` line, when the script ended
  on another) waited for ever, and showed as a task still running. Key a
  wait on the command ending, or on a line the script is known to write.
- **Don't leave the maintainer waiting blind** on anything that runs for
  more than a minute or so: a subagent, a command, a test suite, a scan,
  CI. Waiting with no word of where a review round was or how long was
  left wore on the maintainer (2026-12-08), who asked the same day for
  the same of every long command. Base the estimate [Dividing the
  work](#dividing-the-work) asks for on earlier runs of the same kind,
  and say when the work is done.
- **Report time so far as measured, as a clock reading, every time.**
  [Dividing the work](#dividing-the-work) sets the format (1:13), but
  reports drifted into prose ("about 3½ minutes"), and
  one gave a guess: "0:30" for a round about ten seconds old, read from a
  watcher that counted from its own start, not the round's. The
  maintainer had to ask twice. Take the time from a recorded start, and
  when several pieces of work run at once, give each its own clock rather
  than one number.
- **Give each run its own state file.** A brief that named the state
  file an earlier run of the same kind had left (a second lessons
  review, 2026-12-10) pointed the new agent at a file the rules tell it
  to read as its predecessor's, so it could have carried on from that
  run's plan rather than start afresh; it had to be told by message. Name
  each run's state file uniquely (`-2`, `-3`), as review rounds are.
- **Time running work from when it started, not from its state file.**
  A reviewer rewrote its state file about 2:35 into a round (2026-12-09),
  and both watchers, which timed it from the file's creation (`stat -f
  %B`), reported 0:13. Record each agent's start when it is launched,
  and time it from that.
- **Take times from the clock, never from memory.** On 2026-12-08 a
  forked agent stamped its state file 13:05, 13:10 and 13:18 while the
  clock read 13:02 to 13:04, and the main session wrote a guessed 13:35
  in `session.md` at 13:21. Stamp with `date`, and have each brief ask
  agents to do the same.
- **Watch running work more often than you report it, and print each
  change.** Checking about every 15 seconds ([Dividing the
  work](#dividing-the-work); the maintainer, 2026-12-08) lets the next
  step start as soon as work ends or stalls, but only if the watcher says
  so: one that checked every 15 seconds and printed only once a minute
  still left a change, such as CI passing, unseen for up to a minute, and
  the maintainer had to ask again. A watcher prints a line as soon as
  anything it watches changes, as well as its line each minute when
  nothing has.

- **A fork carries the main session's habits, its brief's limits
  notwithstanding.** A fork told "Don't commit" wrote "Next: commit, PR"
  in its own plan, then committed and pushed the branch (2026-12-09); it
  had the whole conversation, in which the main session commits and
  pushes after each fork. Watch a fork's state file for a step beyond
  its brief, and stop it there; say in the brief that commits, pushes
  and pull requests are the main session's.

- **Two writers lose rows unless they take a lock.** A script that reads
  the progress table, writes a temporary file and renames it over the
  table kept 30 of 60 rows when two copies ran at once, 30 times
  (2026-12-09): a rename protects against a crash part-way, not against
  a second writer, and the copies shared one temporary name. Holding a
  lock across the read, write and rename (a directory made with `mkdir`,
  which is atomic) kept 60 of 60.
- **A section a check counts mustn't sit where a log is appended.** A
  work file whose last heading was the section a removal check counts
  (its carry-over notes, each to be marked sent) collected the session's
  step log, appended at the end of the file, under that heading: the
  check refused with 16 notes "not marked sent", every one a log line
  (2026-12-11). Put a counted section before any section that is
  appended to, or have the check count only lines in the form a note
  takes.

### Claude Code

- **A session's transcript can be gone when its session is.** Claude
  Code's transcripts under `~/.claude/projects/` are the only record a
  check can read of the sessions run in a checkout, and a session
  deleted in the desktop app leaves none: on 2026-12-09 one checkout's
  folder held one transcript, the running session's, and in place of two
  others a 78-byte `<session>.desktop-released.json` whose `reason` was
  `delete`. So what a check counts from the transcripts (tools used, the
  newest Claude Code version) is only what the sessions still there
  show; record what must last when it is seen.
- **A search of the transcripts finds the searching session's own.**
  A session's transcript, and a subagent's (under its parent's
  `<session>/subagents/`), is written to the same project folder as the
  ones it searches, as it runs: on 2026-12-11 a checker's search of a
  checkout's transcripts for a lesson's error text matched its own
  runs of that test beside the ones it was looking for. A search of
  transcripts for evidence leaves out its own session's transcript, or
  names the run it expects by session.
- **A worktree session's transcripts are in a project folder of their
  own.** Claude Code names each project folder under
  `~/.claude/projects/` from the path the session runs in, so a session
  in a git worktree writes to a folder named from the worktree's path
  (`…-website--claude-worktrees-<name>`), not to the main checkout's
  (Claude Code 2.1.345, 2026-12-11). A search of one checkout's folder
  misses them; a search that starts from `git worktree list` finds a
  worktree's folder only once its session has run, and loses it when
  the worktree is removed. Before saying what a count of the
  transcripts missed, check which folders it read, and when.
- **Find typed commands in a transcript by the entry, not the tag.**
  A command typed in a session (`/model`) is stored as a user entry
  whose `message.content` is a string holding the command's name in a
  `command-name` tag. That tag also turns up in other entries whenever
  a session reads text quoting it: on 2026-12-09 one checkout's
  transcript held it in the 3 typed commands' own entries and in 57
  others (`assistant`, `attachment`, `api-request-shape`,
  `api-request-blob`). And a transcript's lines aren't in time order:
  1,486 entries carried a `timestamp` earlier than the line before. Nor
  is a `user` entry with string content always typed: task
  notifications, compaction summaries (`isCompactSummary`) and a
  subagent's prompt have that shape too (679 notifications and 19
  summaries that day). Decide "newest" by `timestamp`, never by line
  position.
- **One kind of entry doesn't show how another is recorded.** Every
  typed command one checkout's transcripts held on 2026-12-09 was one of
  Claude Code's own (`/model`, `/autocompact`), and each began with the
  `command-name` tag; a rule drawn from them, that a typed entry begins
  with that tag, was written into a spec. But Claude Code 2.1.337's own
  transcript reader also looks for entries that begin with a
  `command-message` tag, and its built-in guidance says only that a typed
  command's entry *contains* the `command-name` tag (its binary, read as
  text, not run). A typed skill is recorded in the other shape: the
  maintainer typed one, and a plugin's command, on 2026-12-09, and each
  entry began with a `command-message` tag, then the `command-name` tag
  holding `/<plugin>:<name>` (2.1.337), the skill's own text following in
  a separate `isMeta` entry. Before writing down a format, find a sample
  of each kind it must cover.
- **A plugin can bring commands as well as skills.** The desktop
  app's `claude-md-management` plugin holds
  `commands/revise-claude-md.md` and no skill of that name, yet a
  session lists it among its skills
  (`claude-md-management:revise-claude-md`). A check that finds skills
  only by `skills/*/SKILL.md` never sees one; read a plugin's
  `commands/*.md` too.
- **Claude Code loads a file it reaches twice only once.** Its Markdown
  loader skips a file whose inode it has already loaded from another
  place, through a link or a hard link ("Skipping duplicate file … same
  inode"), and its skill loader skips the managed folder's skills in
  some cases, among them when the session takes its managed settings
  from its organization and its own account could have written that
  folder (2.1.337's binary read as text, 2026-12-09). So two paths to one
  file aren't two commands to Claude Code, and the managed folder isn't
  always read: a check that counts paths can report more than Claude
  Code loads.
- **`strings` can fail on a newer Claude Code binary, printing
  nothing.** Apple's `strings -a` (Command Line Tools) on Claude Code
  2.1.341's binary exits 1 at once with "malformed object (segname of
  section 0 in LC_SEGMENT_64 command 2 does not match the segment's
  segname)", where the same command read 2.1.337's (2026-12-10). A
  search fed from it reads nothing: check its exit
  status, and read the binary as bytes (Python) instead.
- **A setting can stop Claude Code loading CLAUDE.md at start-up.**
  Claude Code 2.1.337's built-in AGENTS.md plugin has an
  `instructionFiles` option that loads AGENTS.md beside CLAUDE.md,
  leaves it out, or drops the project's instructions, and a
  "managed-only" mode in which "only auto-memory and your
  organization's files load at start" (its strings, read as text, not
  run, 2026-12-10). So "CLAUDE.md always loads" holds only
  for the default settings: a rule that relies on it says so.
- **No settings file shows everything that stops CLAUDE.md loading.**
  Besides the settings the lesson above names, Claude Code 2.1.337
  drops CLAUDE.md when `CLAUDE_CODE_DISABLE_CLAUDE_MDS` is set (in the
  environment, or a settings file's `env`), still reads a legacy
  `projectInstructions` setting as `instructionFiles`, skips it under
  `--bare`, and takes `claudeMdExcludes` from policy settings that can
  come from its server or a managed preferences file (its strings,
  read as text, not run, 2026-12-10). To show CLAUDE.md
  loaded, look at what the session lists (`/memory`), not at the
  settings.
- **The desktop app can move a running session to another Claude Code
  version.** The app updated itself from 18.57950.1 to 18.57950.2 in
  the night of 2026-12-09, bringing Claude Code 2.1.341 beside 2.1.337,
  and a running session moved to 2.1.341 part-way through a pull
  request: its transcript's entries are 2.1.337 until 05:39Z and
  2.1.341 from 06:54Z on 2026-12-10, though one 2.1.341 entry, written
  later, is stamped 05:33Z, before the app's copy of 2.1.341 existed
  (05:49Z), so the earliest timestamp of a version doesn't show when a
  session moved to it. The record of what Claude Code loads, which that
  pull request had brought up to date earlier, then failed its check.
  Run such a check again before asking for approval, not only when the
  pull request starts.
- **The desktop app keeps only its newest Claude Code.** By 12:30
  Central on 2026-12-10 its folder of Claude Code versions held only
  2.1.341; the 2.1.337 that several lessons say they read as text was
  gone, so what they rest on can't be read again. Keep what a claim
  rests on (the strings read, or a copy) when it is read.
- **Search minified code by what tells a thing apart, and take a name's
  meaning from where it is used.** In Claude Code 2.1.337's strings,
  `SE`, `QD`, `MYe`, `Tu`, `UL`, `BS`, `NOe` and others each have several
  unrelated definitions, so a search for `function X(` can land on the
  wrong one: take a function's meaning from the text at its call site.
  Nor search for one order of an object's keys: a search of the same
  strings for `type:"prompt",name:"` found three of its own prompt
  commands (`init`, `insights`, `team-onboarding`) and missed
  `statusline`, whose definition lists `description` before `name`
  (2026-12-09), and prompt commands whose name comes from a variable
  were missed too. Search for the field that marks the kind of thing
  (`type:"prompt"`), and read each match.
- **A plugin's skill can share its plain name with one of Claude Code's
  own commands.** On 2026-12-09 the installed `ghost-writer` plugin held
  skills named `status`, `resume` and `review`, and `/status` and
  `/resume` are Claude Code's own commands; a typed name matched by its
  plain form alone could be either. Decide which a typed name is by more
  than its plain name.
- **Claude Code names a command by its path below the commands folder.**
  In Claude Code 2.1.337, `sub/x.md` under a commands folder is the
  command `sub:x`, `a/b/x.md` is `a:b:x`, and a folder there that holds
  a `SKILL.md` loads that file in place of the folder's other `.md`
  files, named after the folder (`foo/SKILL.md` is `foo`); its binary
  read as text, and its loader's functions copied out and run in node
  (2026-12-09). The rule is per folder, not per tree: the loader groups
  files by their own folder, so `foo/references/guide.md` beside
  `foo/SKILL.md` still loads, as `foo:references:guide`, and a
  `SKILL.md` at the top of the commands folder is named after the
  commands folder itself (found by running the same functions). A
  subfolder's name is part of the command's, so a typed `/sub:x` looks
  like a plugin's `<plugin>:<name>`. To search a binary that large (412
  MB for 2.1.337), extract its strings first: on 2.1.337 `strings -a`
  did it in under a second, where a grep of the file itself ran past two
  minutes. On 2.1.341 `strings -a` fails, as the lesson on it above
  says, so read the binary as bytes instead.
- **The desktop app keeps a plugin under a folder named by an id.**
  Its plugins sit in `rpm/plugin_<id>/` under
  `~/Library/Application Support/Claude/local-agent-mode-sessions/`, not
  in a folder named after the plugin, so a path search for the plugin's
  name (`find … -path '*superpowers*'`) finds only paths in which the
  name appears, and everything under them: on 2026-12-09, in superpowers
  7.0.2, two skill folders, a test folder, a docs folder, an image and
  two other tools' plugin files, and not `skills/brainstorming/`. Search
  for a file the plugin is known to hold, or read each
  `plugin_<id>/.claude-plugin/plugin.json` for its name.
- **Claude Code syncs the account's plugins and skills into folders of
  its own when it runs, one level deeper than a folder of plugins or
  skills.** A Claude Code installed apart from the desktop app
  (2.1.341), started in a terminal on 2026-12-10 for a `/memory` check,
  made two, each named `<account id>_<organization id>` with an empty
  `.bucket-<account id>_<organization id>` file beside it:
  `~/.claude/plugins/synced/…/`, holding a `manifest.json`, a
  `.marketplaces.json` and, for each of the twelve plugins installed
  through the Claude account other than `anthropic-skills`, a folder
  named by an id or by the plugin's name, with its
  `.claude-plugin/plugin.json`, and a `<folder>.meta.json` beside it
  naming where it came from; and `~/.claude/skills/synced/…/`, holding
  a `manifest.json` and 18 skill folders, each with its `SKILL.md`.
  Each also holds a `.staging/` folder and a `.last-complete-round`
  file, which are neither plugins nor skills, so a check that reads
  these folders must skip or refuse them by name. A
  check that read each folder directly under `synced/` as a plugin
  failed there with "can't look"; one that globbed
  `skills/synced/*/SKILL.md` would have found none of the 18, and
  passed. Read the layout that is on disk before a check relies on
  one, and expect these folders to appear the first time such a Claude
  Code runs.
- **Claude Code's synced manifests give each entry a date.** In the
  account folders a Claude Code installed apart from the desktop app
  syncs into (2.1.341, 2026-12-10), the skills folder's `manifest.json`
  gives each skill an `updatedAt` (with `skillId`, `name`, `source`,
  and `isOwn` for the account's own), and the plugins folder's gives
  each plugin an `updatedAt` and a `version`. The dates matched those
  the desktop app's manifests give the same skills. An entry in the
  plugins folder's manifest is named by the plugin's folder, not by the
  name in its `plugin.json`, and seven of the twelve folders were named
  by an id, so matching entries to plugins by their names finds none of
  those. Read the manifest before saying a synced copy has no date, and
  match its entries by folder.
- **Claude Code's sync can rename a plugin's folder with a generation
  suffix, which its manifest leaves out.** After a sync round of the
  Claude Code installed apart from the desktop app (2.1.346,
  2026-12-12), the synced superpowers plugin, updated from 7.0.2 to
  7.1.0, sat in a folder named for its id with `~g2` added, beside a
  `<id>~g2.meta.json`, while the plugins folder's `manifest.json` still
  named its entry by the id alone; a check matching manifest entries to
  folders by name then found no date for it. Match a folder to its
  entry with any `~g<N>` suffix taken off, and expect more than one
  generation of a folder to be possible.
- **A skill's folder isn't all its use reads.** A script a skill
  bundles can read files elsewhere in its plugin: superpowers'
  `brainstorming/scripts/server.cjs` reads the plugin's own
  `package.json` and `.codex-plugin/plugin.json` through
  `path.join(__dirname, '../../..')` (read 2026-12-10). Two copies whose
  skill folders hash the same can still differ in what they read, so a
  comparison that hashes the skill's folder alone says so.
- **A skill the account uploaded is synced twice.** The same Claude Code
  synced each of the three skills the account had uploaded both as a
  plugin of its own (`<name>:<name>`) and as a skill in the skills
  folder, marked `isOwn` with `source` `plugin`, with identical files
  (2026-12-10). A check that names synced skills by one rule sees one
  skill under two names.
- **Claude Code warns when its instruction files are too long, and
  counts imports.** At start-up, Claude Code 2.1.337 measures CLAUDE.md
  and every file it loads with it, imports included, in characters (the
  text's length, not its bytes), and warns when one file is over a
  per-file limit, or when they "add up to … chars, over the …-char
  total limit", giving the total of them all and naming the largest. It
  is advice only: the files still load. Both limits follow the
  session's context window: a file's limit is 5% of the window's tokens
  times 3 characters (4 for some older models), and at least 40,000;
  the total's is that or 120,000, whichever is more. So with a 1M
  window, as Opus 5.5 had, each limit is 150,000; with a 200k window,
  40,000 a file and 120,000 in all. `CLAUDE_CODE_MAX_CONTEXT_TOKENS`
  sets the window only when `DISABLE_COMPACT` is set too. AGENTS.md is
  among the files only where it loads, by default only where a project
  has no CLAUDE.md. (The warning and the 150,000 seen in a session,
  2026-12-09; the rest from its binary, read as text, not run,
  2026-12-10.) Splitting a file and importing the parts doesn't shrink
  what a session reads; only less text does.
- **A subagent is given the session's copy of CLAUDE.md, not the file
  on disk.** Claude Code 2.1.341 gives a fresh subagent the project
  instructions the session loaded, so a change to CLAUDE.md made since
  doesn't reach it: on 2026-12-11 a fresh subagent quoted a CLAUDE.md
  sentence as it read before a commit made at 23:30 the evening before,
  where the file at the checkout's head had the new wording, and a
  checker of facts found its copy lacked another sentence added since.
  A reviewer or checker told the rules are in CLAUDE.md judges by the
  session's copy unless its brief has it read the file from the commit
  it checks; a brief says so whenever CLAUDE.md has changed during the
  session.
- **Claude Code's Bash tool refuses a heredoc inside `$(...)`, and
  runs nothing.** Where its shell is macOS's bash 3.2.57, a command
  holding `$(python3 - <<'EOF' … EOF)` was refused before it ran, exit
  126, "this shell (bash 3.2.57) is too old to run it reliably", and so
  was every other command in the same call; a `for` loop whose `$(...)`
  held a multi-line `python3 -c '…'` ran, as did a heredoc fed to a
  command at the top level (Claude Code 2.1.345, 2026-12-12). Pass
  multi-line text on standard input at the top level, or from a file,
  and keep each `$(...)` to one plain command.
- **The desktop app names a session's worktree branch itself.** Its
  tool for starting a session takes `branch_name` as "a short slug" to
  which "the app adds the user's branch prefix and a suffix", and cuts
  the worktree from an existing local branch (`source_branch`), never a
  remote one; only on an SSH host, in a project folder that is itself a
  worktree or submodule, or where the default branch is unknown, does it
  take the folder's current commit instead (the tool's own description,
  read 2026-12-10). A
  branch that must follow a naming pattern, or start from the remote's
  latest commit, is renamed or reset inside the worktree before its
  first push.
- **The desktop app copies a checkout's ignored `.claude/` folder into
  a session's new worktree, and archiving the session doesn't remove
  it.** A session started in a worktree on 2026-12-10 found, beside the
  branch's own files, copies of `.claude/state/` (615 MB, 13,480 files,
  `session.md` byte for byte), `.claude/tools/` and
  `.claude/settings.local.json`, made when the worktree was, and no
  other ignored file (`node_modules/`, `__pycache__/`); nothing in the
  repository asks for it. Its memory folder was still the main
  checkout's. Archiving the session, whose tool says it cleans up the
  worktree by default, left the worktree with its head detached and
  kept its branch; `git worktree remove` and `git branch -d` removed
  them. So a session in a worktree has a stale copy of the state files
  beside it, and its clean-up is checked, not assumed.
- **The desktop app refuses a worktree session's Edit and Write on the
  main checkout's `.claude/` folder.** A probe session in a worktree
  the app made, Claude Code 2.1.341, 2026-12-11, had its Write tool stopped by
  a `PreToolUse:Write` hook of the app's: the file "is in the base
  repo's shared .claude/ directory. Edit the worktree's own .claude/
  instead, or run that change from a non-worktree session". In the same
  session, Write worked in the worktree's own `.claude/` and in a folder
  outside any checkout, with no refusal. Another probe had a memory
  refused the same way: its auto-memory folder was set to the main
  checkout's `.claude/state/memory/`, so a worktree session can't save
  a memory there. A worktree session working a pull request had
  written to the main checkout's `.claude/` through Bash without being
  stopped, so the hook acts on those tools, not on the path, and a
  write by another route works around it, which isn't done. A plan that
  has worktree sessions keep files in the main checkout's `.claude/`
  can't be carried out as written.
- **The desktop app's Claude Code isn't on the shell's path, and running
  it installs another.** The app keeps its own copy under
  `~/Library/Application Support/Claude/claude-code/<version>/`, so
  `claude` in a terminal is "command not found". Run there by its full
  path, it asked to sign in and installed a separate Claude Code,
  `~/.local/share/claude/versions/2.1.341` with a link at
  `~/.local/bin/claude`, newer than the app's 2.1.337 (2026-12-09). The
  two update on their own, so a later `claude` in a terminal can run a
  different version from the app's (on 2026-12-10 the app had caught up,
  and both were 2.1.341), and it is one more thing installed to record.
