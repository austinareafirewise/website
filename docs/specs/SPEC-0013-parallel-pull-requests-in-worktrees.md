# Spec 0013: Work on several pull requests at once, each in a worktree of its own, and watch them all in one place

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-10 (TODO.md, T173); and
  2026-12-08, during #29 (TODO.md, T119)
- **Decisions** (each with who made it and when):
  - Several pull requests are worked at once, each in a git worktree of
    its own, with its own branch, state folder and review hold, and its
    own Claude Code session (the maintainer, 2026-12-10).
  - CHANGELOG.md and TODO.md changes are written per pull request, as
    fragments, so that two pull requests never edit the same lines (the
    maintainer, 2026-12-10).
  - Each worktree is removed once its pull request is done (the
    maintainer, 2026-12-10).
  - Several pull requests can be watched at once, live, by the
    maintainer as well as by Claude (the maintainer, 2026-12-10).
  - T119 is taken on here, since its watcher and this spec's watcher of
    several pull requests are one thing (Claude, 2026-12-10; ADR 0021;
    open to review).
  - A pull request's branch is named by the repository's pattern when
    its session starts, by passing the name to the app as the worktree's
    branch, not by the app's branch prefix (Claude, 2026-12-10; open to
    review).
  - Every pull request is worked in a worktree, even when it is the only
    one open, so that there is one way of working, not two (Claude,
    2026-12-10; open to review).
  - <The open questions in `.claude/state/t173/open-questions.md`,
    answered before review round 1.>

## Problem

Today one Claude Code session works one pull request at a time in the
one checkout, `~/src/austinareafirewise/website`. CLAUDE.md's rules
assume it: commits, pushes and git commands that change the checkout
stay with "the main session"; while a fresh reviewer reads "the
checkout", no one changes it; `.claude/state/session.md` indexes the
work; "the next pull request we open" takes what waits outside the
repository. A review round, a check of facts or the wait for the
maintainer's approval holds the checkout, and every other TODO.md item
waits behind it. The maintainer has asked to stop being the bottleneck
and to have as many pull requests done as possible, still approving
each.

Three things stop two pull requests from simply running side by side:

- **Shared files.** Every pull request adds an entry at the top of
  CHANGELOG.md and most change TODO.md rows. Two branches that each
  insert at the same place conflict when either merges `main`, and the
  repository's ruleset requires a branch to be up to date with `main`
  before it merges (ruleset 28977416, `strict_required_status_checks_policy:
  true`, read with `gh api` on 2026-12-10), so every merge makes every
  other open pull request merge `main` again. Two pull requests that
  each add a TODO.md item would also each take the same next ID.
- **What lives only in the checkout.** `.claude/state/` and
  `.claude/tools/` are ignored by git, so a new worktree has neither (a
  worktree made in a throwaway clone held only `.claude/skills/`,
  2026-12-10). The progress scripts, the backup and the merge check find
  their files from their own folder or a fixed path.
- **Watching.** The progress table, its ticker and the watch list are
  one per checkout; the maintainer has no view of several pull requests
  at once. T119 adds that a watcher's lines reach the maintainer only
  through the main session's replies, which stop while it is busy, and
  that a watcher started and stopped per step leaves gaps between steps.

## Goals

- **G1.** Several pull requests whose work doesn't overlap move at the
  same time, each with its own reviews, CI and approval, without one
  waiting on another's review or approval.
- **G2.** No two pull requests edit the same lines of CHANGELOG.md or
  TODO.md, and no two take the same TODO.md ID.
- **G3.** Nothing needed to resume or check a pull request's work is lost
  when its worktree or session goes.
- **G4.** The maintainer can follow every running piece of work, of
  every open pull request, live, in one place, a line a minute even when
  nothing changes (T119).
- **G5.** Every rule that assumes one checkout says what it means when
  there are several.

## Non-goals

- Changing who approves or merges, or what a merge checks (CLAUDE.md,
  Merging; ADR 0014). Each pull request is still approved by number,
  after its last push.
- Running two pull requests that change the same file, other than
  through the fragments: such work is still done one after the other
  (R9).
- Working on more than one computer: the ID counter and the state
  folders are on the maintainer's computer only (Threat model).
- Building spec 0011's progress script, which T147 tracks; this spec
  changes what that script is to do (R11) and its build takes both.
- Moving the lessons in CLAUDE.md and `docs/this-repository.md` into
  fragments (open question Q4 decides).

## Requirements

- **R1. One worktree per pull request.** Every pull request is worked in
  a git worktree of its own, made when its session starts, with the
  branch named by the repository's pattern (`docs/this-repository.md`,
  Branch names) and cut from `main` as GitHub has it. The main checkout
  stays on `main` and holds no pull request's work. A worktree is made
  where the app's "Worktree location" setting puts it (Q3).
  - *Check:* `docs/this-repository.md` and CLAUDE.md say so. Seen in the
    repository as the pull request that builds this leaves it; that it is
    followed is seen after the merge, in `git worktree list` while two
    pull requests are open, recorded in the build's changelog entry.
- **R2. A coordinating session.** One Claude Code session, in the main
  checkout, coordinates: it starts each pull request's session (in the
  desktop app, a session of its own with a worktree, given the branch's
  name and a brief), keeps `.claude/state/session.md` as the index of
  every open pull request (its number, branch, worktree, session, state
  folder and stage), holds the list of what waits outside the repository
  (R8), hands out TODO.md IDs (R7), runs the one watcher (R11), runs the
  backup, and removes each worktree when its pull request is done (R10).
  It changes no tracked file itself: its own changes go through a pull
  request in a worktree, like any other.
  - *Check:* CLAUDE.md's "Dividing the work" says so. Seen as R1's.
- **R3. Each pull request's session is its main session.** Wherever
  CLAUDE.md says "the main session", it means, for a pull request, the
  session working that pull request in its worktree: its commits,
  pushes, forks, reviewers, checks of facts and merge stay with it, and
  "the checkout" in a rule about one pull request means its worktree.
  "One agent each" and "while a fresh reviewer reads the checkout, no
  one changes it" hold within each worktree; another pull request's
  worktree, and the main checkout, are outside that hold.
  - *Check:* CLAUDE.md says so where it names "the main session" and
    "the checkout". Seen as R1's.
- **R4. State lives in the main checkout.** A pull request's state folder,
  its work file, its agents' state files, its progress table and watch
  list, its logs and its drafts are under the main checkout's
  `.claude/state/<work>/`, found from a worktree as the parent folder of
  `git rev-parse --git-common-dir`, so they survive the worktree's
  removal and are in the backup. The local tools are run from the main
  checkout's `.claude/tools/` by that path. Nothing needed is kept in a
  worktree's own `.claude/`, which git ignores and `git worktree remove`
  deletes without a word (F2).
  - *Check:* CLAUDE.md's "Keeping state on local disk" says so; the
    tracked scripts that find the state folder find the main checkout's
    from a worktree, tested from a worktree made in a throwaway clone.
    Seen in the repository as the build leaves it.
- **R5. Shared state files are written through a lock.** Files more than
  one session writes (`session.md`'s index, the ID counter, the
  watcher's list of pull requests) are changed only through a tracked,
  tested script that holds a lock across its read, write and move into
  place, as the progress script does (CLAUDE.md, "Two writers lose rows
  unless they take a lock"). A pull request's own files under its state
  folder are written by its session alone.
  - *Check:* the script's tests run two writers at once and keep every
    change. Seen as R4's.
- **R6. CHANGELOG.md and TODO.md through fragments.** A pull request
  writes its CHANGELOG.md entry and its TODO.md changes (rows added,
  changed or removed) as files in a tracked folder of its own,
  `changes/<branch description>/`, never in CHANGELOG.md or TODO.md
  directly. A tracked, tested script assembles them: it applies the
  fragments to CHANGELOG.md and TODO.md as `main` has them, the entry
  under the date the fragment gives (CLAUDE.md, "When an item is done")
  and each TODO.md row where the fragment places it, and removes the
  folder, in a commit that touches only those files, made before the
  merge check (Q1 settles the scheme). After a merge of `main` that conflicts
  only in CHANGELOG.md and TODO.md, running the script again resolves
  them by taking `main`'s copies and applying the pull request's
  fragments again, read from the commit before its assembly. It refuses,
  with what to do, a fragment it can't place (F7). The merge check
  refuses a head that still holds a `changes/` folder. Wherever a rule
  names a commit or a pull request that changes only TODO.md, or only
  TODO.md and its changelog entry (a TODO.md-only commit, the exceptions in CLAUDE.md's "Specifying a
  change" and "Reviewing a pull request"), a change to the matching
  fragment counts as that change, and the assembly commit counts as one
  too.
  - *Check:* CLAUDE.md says so where it names such commits and pull
    requests; and the script's tests: two branches that each add an entry and
    a row, merged one after the other, give both entries and both rows
    with no hand edit; a fragment whose anchor row is gone is refused;
    the merge check fails on a head with `changes/`. Seen as R4's.
- **R7. TODO.md IDs from one counter.** A new TODO.md item takes its ID
  from a counter the coordinating session keeps under the main
  checkout's `.claude/state/`, through R5's script, which starts from
  one more than the highest ID named in TODO.md and CHANGELOG.md on
  `main` and never hands out an ID twice. The assembly (R6) refuses an
  added row whose ID `main` already has.
  - *Check:* the script's tests: two requests at once get two IDs; a
    counter behind `main` moves past `main`'s highest. Seen as R4's.
- **R8. What waits outside the repository.** The coordinating session
  keeps the list ("Nothing waits outside the repository") and gives it,
  whole, to the next pull request session it starts, in its brief, as
  that pull request's first commit; the list is then empty. The same
  holds for the other work a rule gives to "the next pull request we
  open" or "the first pull request we open each month" (the regular
  review of lessons, and of one tool's lessons after a Dependabot
  update): the coordinating session gives it to one pull request
  session's brief. A pull
  request session that finds something for the list sends it to the
  coordinating session, which notes it straight away.
  - *Check:* CLAUDE.md's "Nothing waits outside the repository" says so.
    Seen as R1's.
- **R9. Only work that doesn't overlap runs at once.** Before starting a
  pull request beside others, the coordinating session compares the
  files each will change (from its spec's "Files and documents
  affected", or its scope statement) and starts it only while fewer pull requests are open than Q6 allows, and only if none but the
  fragments is shared; otherwise it waits. A merge of `main` that
  conflicts outside CHANGELOG.md and TODO.md stops that pull request's
  session, which tells the maintainer (F5).
  - *Check:* CLAUDE.md says so. Seen as R1's.
- **R10. A worktree is removed once its pull request is done.** After its
  pull request merges or closes, the coordinating session, before
  removing its worktree: runs `scripts/check-claude-setup.py` (a removed
  worktree's transcripts are no longer read, F11); checks that the pull
  request is merged or closed, and its branch's head is the commit
  merged or the last one pushed; checks that `git status --porcelain
  --ignored` in the worktree lists nothing but what the repository's
  build leaves (F2); checks that nothing still runs in it (its session
  idle, no agent, Terminal tab or background command working there).
  Then it runs `git worktree remove` without `--force` and deletes the
  local branch, and asks the maintainer before archiving the session
  (Q5 settles whether a standing approval covers this). Anything that
  fails stops the removal and is reported.
  - *Check:* CLAUDE.md, or a tracked script it names, says so, each
    step with its refusal; if a script, its tests refuse a worktree with
    an untracked file, one with ignored state, and one whose branch has
    a commit not pushed. Seen as R4's; a real removal is seen after the
    merge, recorded in the build's changelog entry.
- **R11. One watcher for all the work (T119).** One watcher runs on the
  computer, started by the coordinating session in the app's Terminal
  panel and stopped only when no work of any pull request runs. Every
  minute, whether or not anything changed, it prints a line for each
  open pull request (number or branch, stage, each piece of work running
  with its time so far and its state as spec 0004's R7 lists it, and the
  time of its progress table's last row), and writes the same as a table
  in `.claude/state/dashboard.md`, one row per pull request, which the
  maintainer can open in the app's file pane. It reads each pull
  request's watch list and progress table from its state folder (R4);
  each pull request session keeps those as spec 0011's R5 says, in its
  own folder, and the watcher adds a pull request's progress rows when
  none was added for 50 seconds, as spec 0011's R6 tick does. Spec 0011's
  R5 and R6 are amended to match: one watcher per computer rather than
  per session, and a watch list and a progress table per pull request.
  - *Check:* spec 0011 says so (this pull request's change to it); the
    watcher's tests: two pull requests' watch lists give two rows each
    minute, a pull request with nothing running still gets its line,
    and a missing state folder gives "couldn't look" for that pull
    request without stopping the watcher (F15). Seen as R4's; that the
    maintainer can follow it is seen after the merge.
- **R12. Each pull request records its stage.** Each pull request
  session writes its stage (building, review round N, check of facts,
  waiting for approval, merging, done) to a file in its state folder at
  each change, which the watcher shows.
  - *Check:* CLAUDE.md says so; R11's tests read it. Seen as R4's.
- **R13. The documents follow.** CLAUDE.md, `docs/this-repository.md`,
  `docs/08-making-changes.md`, spec 0004's R7 and spec 0011's R5 and R6
  say what R1 to R12 set, and nothing else in the repository still
  describes one checkout as the only way of working without saying it
  was the practice until this spec was built, and why it changed.
  - *Check:* this pull request's search of other specs and ADRs, and the
    build's search of every document, by pattern, recorded in a table;
    each place found is changed or said to need none. Seen as R1's.

## Failure cases

- **F1.** `git worktree remove` refuses a worktree with modified or
  untracked files (exit 128, "contains modified or untracked files",
  Apple Git 2.54.0). Under R10: the removal stops and the coordinating
  session tells the maintainer what is there; it never uses `--force`.
  - *Check:* R10's check covers it.
- **F2.** `git worktree remove` deletes, without a word, a worktree whose
  only files outside git are ignored ones (a `.claude/state/` in it,
  exit 0). Under R4 and R10: nothing needed is kept there, and the
  removal stops when `git status --porcelain --ignored` lists anything
  beyond what the repository's build leaves.
  - *Check:* R10's check covers it.
- **F3.** The branch for a new pull request is already checked out in
  another worktree (exit 128, "already used by worktree"). Under R1: the
  session isn't started, and the coordinating session reports it.
  - *Check:* R1's check covers it.
- **F4.** Two pull requests add a TODO.md item at the same time. Under
  R7: each gets its own ID; an ID `main` already has is refused at
  assembly.
  - *Check:* R7's check covers it.
- **F5.** A merge of `main` conflicts outside CHANGELOG.md and TODO.md.
  Under R9: the pull request's session stops and tells the maintainer;
  it doesn't resolve the conflict on its own.
  - *Check:* R9's check covers it.
- **F6.** `main` moves after the maintainer approved a pull request, so it
  is no longer up to date. Under R6: its session merges `main`, runs the
  assembly again, and waits for CI; the approval then follows Q2's answer.
  - *Check:* CLAUDE.md's Merging says so. Seen as R1's.
- **F7.** A TODO.md fragment changes or places a row next to one another
  pull request has since removed or changed. Under R6: the assembly
  refuses, naming the row, and the session fixes the fragment in a
  commit touching only it.
  - *Check:* R6's check covers it.
- **F8.** The coordinating session stops or crashes. Under R2 and R11: the
  pull request sessions carry on; the watcher's line stops moving, which
  shows in the Terminal panel; a new coordinating session reads
  `session.md` and starts the watcher again (a second watcher is refused
  while the first runs, as spec 0011's R6 tick is).
  - *Check:* R11's tests refuse a second watcher.
- **F9.** A pull request's session stops or crashes. Under R4: its state
  folder is in the main checkout; a new session is started in the same
  worktree and told to read its work file first.
  - *Check:* CLAUDE.md's "After a compaction or crash" says so. Seen as
    R1's.
- **F10.** A tracked script can't find the main checkout from where it
  runs (not in a git checkout, or `git rev-parse --git-common-dir`
  fails). Under R4: it stops with its "couldn't look" status.
  - *Check:* each script's tests.
- **F11.** A skill or tool used only in a worktree's sessions was never
  recorded. Under R10: the setup check runs before the worktree is
  removed, and a difference is recorded before removal goes on.
  - *Check:* R10's check covers it.
- **F12.** Two pull request sessions are started at once while something
  waits outside the repository. Under R8: the list goes whole to one
  brief, the first started, and the other gets none.
  - *Check:* R8's check covers it.
- **F13.** `gh pr merge --delete-branch`, run in the pull request's
  worktree, merges and deletes the branch on GitHub but skips the local
  branch, with a warning (gh 2.103.3, `pkg/cmd/pr/merge/merge.go`). Under
  R10: that is expected; the removal deletes the local branch.
  - *Check:* R10's check covers it.
- **F14.** Two pull requests record lessons in the same part of
  CLAUDE.md, or rows next to each other in `docs/lessons-evidence.md`.
  Under Q4's answer.
  - *Check:* set by Q4's answer.
- **F15.** The watcher finds a pull request's state folder, watch list or
  stage file missing or unreadable. Under R11: that pull request's line
  says "couldn't look" and the watcher goes on.
  - *Check:* R11's check covers it.
- **F16.** The app's Terminal panel has no free tab. Under R11: the one
  watcher takes one tab for all pull requests; a session that needs a
  tab for a long command and finds none tells the maintainer (CLAUDE.md,
  "Close a Terminal tab once its run is done").
  - *Check:* R11's check covers the one tab.
- **F17.** The app archives a session, which cleans up its worktree and
  can delete files git doesn't track (its "Auto-archive after PR merge
  or close" and "Archive inactive sessions" settings, both off on
  2026-12-10). Under R4: nothing needed is lost; under R10: the
  coordinating session finds the worktree already gone and records it.
  - *Check:* R10's check covers it.
- **F18.** A pull request reaches its merge check with its fragments not
  assembled. Under R6: the merge check refuses it.
  - *Check:* R6's check covers it.

## Threat model

Honest mistakes by one maintainer and the Claude Code sessions working
for them, on one computer: two sessions writing one file, a fragment
left unassembled, a worktree removed with work in it, an ID taken twice,
a pull request merged on an approval its last push made stale. Not a
determined insider, and not several people's computers: the counter and
the state folders are local, and the assembly's refusal of an ID `main`
already has is the guard that reaches past one computer.

## Principles and rules touched

None of the website's principles: nothing under `src/` changes. Rules
touched: CLAUDE.md's "Keeping state on local disk" (R4, R5), "Tracking
work" (R6, R7, R8), "Dividing the work" (R2, R3, R9, R11, R12), the
ground rules "Merging" (R6, F6), "Let the maintainer watch anything
long" (R11) and "Record every lesson learned" (Q4), and "Reviewing a
pull request", One round, step 1 (R3: the hold is per worktree);
`docs/this-repository.md`'s Branch names, Merging, the local backup,
"At the start of every pull request" and Keeping state (R1, R4, R10);
spec 0004's R7 (R11) and spec 0011's R5 and R6 (R11).

## Design

How the pieces fit, as far as the requirements need; ADR 0023 (proposed
here) records the choices and the options weighed.

- The coordinating session runs in the main checkout, on `main`. For
  each pull request it starts a session with the app's own worktree
  (in the desktop app, a new session with a worktree, given the branch
  name, `main` as its base, and a brief naming the state folder and any
  carry-over).
- Each pull request session works as CLAUDE.md describes a main session
  today, inside its worktree, with its state folder in the main
  checkout.
- Fragments: `changes/<branch description>/changelog.md` (the date and
  the entry, as it will stand in CHANGELOG.md) and
  `changes/<branch description>/todo.md` (rows to add, each with the row
  it goes before; rows to change, each in full; IDs to remove). One
  tracked script, in `scripts/`, with tests, assembles them, and also
  hands out IDs and writes the shared state files under its lock (R5,
  R6, R7); the builder may split it.
- The watcher is spec 0011's R6 script, amended (R11): it reads every
  pull request's state folder listed in `session.md`'s index, rather
  than one watch list.
- Spec 0004's R7, which says what the main session watches and reports,
  is amended to say the watcher does it for every pull request.

ADRs it relies on: 0007 (forks do the work; each pull request session
still forks), 0014 (squash merges through pull requests), 0015 (review
rounds), 0021 (related items together). It creates ADR 0023.

## What it relies on

- **git worktree, Apple Git 2.54.0 (Apple Git-157).** A new worktree
  holds only the tracked files (of `.claude/`, only `.claude/skills/`);
  `remove` refuses modified or untracked files and a locked worktree,
  deletes ignored files without a word, and doesn't look at unpushed
  commits; a branch checked out in one worktree can't be checked out in
  another, nor deleted; `rev-parse --git-common-dir` in a worktree gives
  the main checkout's `.git`. Relied on by R1, R4, R10, F1 to F3.
  Evidence, 2026-12-10: runs in a throwaway clone under the scratch
  folder, each command and its exit status recorded in
  `.claude/state/agent-173-draft.md`.
- **The desktop app's session worktrees.** It makes a new session's
  worktree under `<repo>/.claude/worktrees` by default (its "Worktree
  location" setting, which the maintainer changes); it names the branch
  with an account-wide prefix ("claude") unless a branch name is given;
  archiving a session cleans up its worktree and "files Git doesn't
  track can be deleted". Relied on by R1, R2, F17. Evidence, 2026-12-10:
  the app's settings as its settings tool reported them, and its
  session tool's description (a branch name and a base branch can be
  given); no session was started.
- **gh 2.103.3's `pr merge --delete-branch` in a worktree.** Run in the
  linked worktree holding the head branch, it skips deleting the local
  branch, with a warning, and goes on. Relied on by R10, F13. Evidence,
  2026-12-10: `pkg/cmd/pr/merge/merge.go` at v2.103.3, lines 398 to 490,
  read as source, not run.
- **GitHub's ruleset for `main`.** Required checks are strict: a branch
  must be up to date with `main` to merge. Relied on by R6, F6.
  Evidence, 2026-12-10: `gh api repos/<owner>/<repo>/rulesets/28977416`,
  `strict_required_status_checks_policy: true`.
- **Claude Code's auto-memory in a worktree.** From Claude Code 2.1.211 a
  worktree reads its local settings from the main checkout's
  `.claude/settings.local.json`, so every session shares one memory
  folder. Relied on by R4. Evidence: Claude Code's settings
  documentation (code.claude.com, read 2026-12-07, as spec 0002's R4
  records); no session in a worktree has been seen to do it, so spec
  0002's R4 check in a worktree is still to be seen (Q7).

## Files and documents affected

- This spec, ADR 0023, and both folders' `README.md` indexes.
- Spec 0004 (R7) and spec 0011 (R5, R6, and its decisions): amended, with
  pointers to this spec.
- CLAUDE.md: "Keeping state on local disk", "Tracking work: TODO.md and
  CHANGELOG.md", "Dividing the work", the ground rules "Merging", "Let
  the maintainer watch anything long" and "Record every lesson learned",
  "Reviewing a pull request" (step 1's hold), and the lessons about
  watchers that name one ticker.
- `docs/this-repository.md`: Branch names, Merging (the assembly before
  the merge check; the merge command run in the worktree), the local
  backup (Q3), "At the start of every pull request", Keeping state.
- `docs/08-making-changes.md`: how a change is made.
- `docs/lessons-evidence.md`: rows for any rule CLAUDE.md gains.
- TODO.md: T173 and T119 removed when built; T147 widened to build R11.
- New in the build: the fragment script and its tests in `scripts/`;
  `changes/` (empty on `main`); the merge check's refusal of `changes/`.
- `.claude/tools/backup-to-icloud.sh` and the merge check, which git
  ignores: changed for R4 and R6 (Q3), recorded in session.md.

## Test plan

Each script requirement has unittest tests run as the repository's
other script tests are (`python3 -m unittest discover -s scripts/tests`),
each seen to fail on the code before it: R5's two writers at once; R6's
two branches merged one after the other, the anchor that is gone, the
re-run after a conflicting merge of `main`, and the merge check's
refusal; R7's two requests at once and the counter behind `main`; R10's
refusals; R11's two pull requests, the one with nothing running, the
missing folder, and the second watcher refused. A test that needs
worktrees makes them in a throwaway clone, run once from outside the
checkout (CLAUDE.md, "A test can pass only because of where it runs").
The rules (R1 to R3, R8, R9, R12, R13) are checked by reading CLAUDE.md,
`docs/this-repository.md` and the specs against them, and by the
build's search, recorded in a table.

## Rollout and rollback

Nothing is published and no setting changes, unless Q3's answer moves
the worktree location, which the maintainer sets in the app. Until the
build merges, the one-checkout rules stand and no pull request is worked
in a worktree. The build comes in this order: the fragment script and
the merge check's refusal; the watcher (with T147's build of spec
0011); then the rules. Rolled back by reverting the build's pull
requests and removing any worktrees; fragments not yet assembled on an
open branch would then be assembled by hand.

## Open questions

In `.claude/state/t173/open-questions.md`, answered before review round
1, each answer then a decision above.

## Follow-ups

- T147: build spec 0011, with R11's changes to it.
