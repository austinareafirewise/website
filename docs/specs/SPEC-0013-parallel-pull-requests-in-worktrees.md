# Spec 0013: Work on several pull requests at once, each in a worktree of its own, and watch them all in one place

- **Status:** implemented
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
  - CHANGELOG.md and TODO.md fragments are assembled on the branch, by a
    script, before approval is asked, and applied again after a merge of
    `main`; the two files stay one file each, as today (the maintainer,
    2026-12-10; open question Q1).
  - An approval stands across a push that only merges `main` and
    assembles the fragments again, when nothing else conflicted, CI
    passes again and a script confirms the pull request's own changes
    are as they were at approval; the session says so before merging
    (the maintainer, 2026-12-10; Q2).
  - Worktrees are made where the app puts them by default,
    `<repo>/.claude/worktrees`; the local backup leaves that folder out,
    and keeps its rule of copying only a clean, pushed main checkout (the
    maintainer, 2026-12-10; Q3).
  - Lessons aren't written as fragments: a merge of `main` that
    conflicts only in the lesson files is resolved by the pull request's
    session keeping both sides, in a commit that touches only those
    files, checked as facts like any lesson commit (the maintainer,
    2026-12-10; Q4).
  - Once R10's checks pass, the coordinating session removes the
    worktree, deletes the local branch and archives the session without
    asking each time, never with `--force`, and says it did (the
    maintainer, 2026-12-10; Q5). "Without asking" means without asking
    in the conversation: the app's own prompt to approve each archive
    still applies outside auto and bypass permissions modes (Claude,
    2026-12-10, after review round 4; open to review; F29).
  - After a squash merge the local branch is deleted with `git branch
    -D`, but only once R10's script has shown that its head is the pull
    request's merged `headRefOid`; anything else stops the removal and
    is reported. `--force` stays forbidden for `git worktree remove`
    (the maintainer, 2026-12-10, after review round 1).
  - At most three pull requests are worked at once (the maintainer,
    2026-12-10; Q6).
  - Shared auto-memory in a worktree session is checked now, in one
    throwaway session started in a worktree, then archived and its
    worktree removed (the maintainer, 2026-12-10; Q7). Done the same
    day: see "What it relies on".
  - T119 is taken on here, since its watcher and this spec's watcher of
    several pull requests are one thing (Claude, 2026-12-10; ADR 0021;
    open to review).
  - Every pull request is worked in a worktree, even when it is the only
    one open, so that there is one way of working, not two (Claude,
    2026-12-10; open to review).
  - The app names a worktree's branch itself (its prefix, a slug and a
    suffix) and cuts it from a local branch, so the pull request's
    session renames its branch to the repository's pattern with `git
    branch -m`, and resets it onto `origin/main`, fetched first, before
    any work or push (Claude, 2026-12-10; open to review).
  - The coordinating session doesn't cut worktrees from a `main` it has
    updated; after each merge it only fast-forwards the main checkout's
    `main` to `origin/main`, so that the scripts and tools it runs from
    there are current (Claude, 2026-12-10; open to review).
  - The open pull requests are listed in a file of their own,
    `pull-requests.tsv` in the state root (R4; under the main checkout's
    `.claude/state/` until 2026-12-11, T184), written only through R5's
    script
    (one line each: branch, worktree, state folder, pull request number,
    session, stage); `session.md` stays prose. A pull request's session
    writes its own number and stage through the script (Claude,
    2026-12-10; open to review).
  - A TODO.md fragment gives each row it changes both as `main` has it
    and as it is to be; the assembly refuses when `main`'s row
    differs from the first (F7), and sorts the table again by TODO.md's
    stated order rather than placing rows by an anchor (Claude,
    2026-12-10; open to review).
  - TODO.md's prose (its opening and notes) and corrections to earlier
    CHANGELOG.md entries are still edited in the files themselves, being
    rare; they reach `main`'s copies through git's own merges (R6), and
    a conflict there stops as F5 says. An entry goes at the top of
    its own date's list, even when that date is older than `main`'s
    newest (Claude, 2026-12-10; open to review).
  - `.github/scripts/scanner-pins.py` keeps reading TODO.md alone: a
    pin hold that names an item still only in a fragment can show as
    stale until the assembly, which comes before approval, when CI runs
    on the assembled head (Claude, 2026-12-10; open to review).
  - There is no `changes/` folder on `main`. The fragment script has a
    `verify` command that fails when git tracks any file under
    `changes/`; the merge check calls it, and no CI job does (Claude,
    2026-12-10; open to review). Every merge is the coordinating
    session's, through the merge check (R15); a maintainer merging on
    GitHub themselves is out of the norm, and runs `verify` first (the
    maintainer, 2026-12-10; amended 2026-12-11, T180). Until that
    amendment this decision said only that a maintainer merging on
    GitHub runs `verify` first, which read as a second way to merge
    that the workflow planned for.
  - The app copies the main checkout's ignored `.claude/` content into a
    new worktree; the pull request's session deletes the copies of
    `.claude/state/` and `.claude/tools/` at its start, so nothing can
    be written there by mistake and the space is freed (Claude,
    2026-12-10; open to review).
  - The ignored paths a worktree may still hold when it is removed are
    `__pycache__/` folders, `.DS_Store` files,
    `.github/a11y/node_modules/` and `.claude/settings.local.json`
    (spec 0016's build adds `.github/eslint/node_modules/` and
    `.github/eslint/known-bad/`); any
    other ignored path, a copy of `.claude/state/` or `.claude/tools/`
    among them, stops the removal (Claude, 2026-12-10; open to review;
    after review round 5, R10 no longer lets an untouched copy pass by
    its files' times).
  - R10's checks of git (merged, clean, pushed, ignored paths, and that
    the worktree and branch are gone afterwards) are a
    tracked script with tests; its check that nothing runs is a
    procedure in CLAUDE.md using the app's session and Terminal tools,
    which no script can see. "The commit merged" is the pull request's
    `headRefOid` when it merged (Claude, 2026-12-10; open to review).
  - `.claude/state/dashboard.md` is rewritten in place each minute by
    spec 0011's tick, under a lock of its own, one row per open pull
    request, with the columns spec 0011's R6 sets; the coordinating
    session stops the watcher when no pull request has work running
    (Claude, 2026-12-10; open to review).
  - The ID counter starts from one more than the highest `T` followed
    by digits anywhere in TODO.md and CHANGELOG.md on `origin/main`,
    fetched first (Claude, 2026-12-10; open to review).
  - From the builder checks of the amendments to specs 0004 and 0011
    (Claude, 2026-12-10; open to review), each a call a builder could
    make without changing what gets built: `pull-requests.tsv` has the
    form R5 sets; a pull request's stage is kept only there, with no
    stage file; the watcher prints a line as soon as anything it
    watches changes, as well as its line each minute, and shows the
    coordinating session's own work too; branch refs and the stash are
    shared by every worktree, so every reviewer's, check of facts' and
    builder check's brief pins its base and head as commits, never
    `main`, and no session runs `git stash` while worktrees are in use;
    a note a pull request's session can't commit is sent to the
    coordinating session before the pull request is done, and R10
    checks none is left; the worktree rules hold whenever pull requests
    are worked in worktrees, which R1 makes always; and the build
    changes CLAUDE.md's ground rule "Record every lesson learned" where
    it says a lesson waiting under a hold is noted in `session.md`.
  - From review round 2 (Claude, 2026-12-10; open to review): R14
    compares, for every file the pull request changes, CHANGELOG.md and
    TODO.md included, the lines it adds and the lines it removes against
    `main`, each as a sorted list without line numbers or context, at
    the approved head and at the new head; other pull requests' entries
    and rows are `main`'s on both sides, so they don't show. Round 2
    also had the assembly carry the branch's own edits across with a
    three-way merge of each file; review round 3 found that merge lost
    `main`'s new entries once the branch had merged `main`, and it was
    replaced (next).
  - After review round 3 (the maintainer, 2026-12-10, choosing a simpler
    R6 over a third patch to it): the assembly runs only on a branch up
    to date with `origin/main`; each run takes out what the branch's
    earlier assemblies put in, then applies all the branch's fragments
    again to CHANGELOG.md and TODO.md as the branch has them. `main`'s
    entries and the branch's own direct edits reach those files through
    git's own merge; there is no hand-built merge (R6, F26).
  - Merges happen one at a time: only the coordinating session merges,
    holding a merge lock from the final merge of `main` into the pull
    request until GitHub's record of the merge is checked; a lock left
    behind is the maintainer's to clear (the maintainer, 2026-12-10,
    after review round 3; R15, F27).
  - So the maintainer approves a pull request in the coordinating
    session's conversation, since a message from another session isn't
    the maintainer's approval (Claude, 2026-12-10; open to review; R15).
  - From review round 4 (Claude, 2026-12-10; open to review): the
    assembly adds a date's `## <date>` heading when CHANGELOG.md has
    none and the take-out removes it, and R14 leaves headings and blank
    lines out of its lists; a take-out committed alone has a fixed
    subject the script finds it by, and each assembly holds its own
    run's take-out (R6, R14); the stale copies are deleted by a script
    that refuses outside a linked worktree (R4, F28); and an archive the
    app refuses or the maintainer doesn't approve stops the removal
    (R10, F29).
  - From review round 5 (Claude, 2026-12-10; open to review; five rounds
    had run, and the maintainer chose to fix these and run a sixth): the
    coordinating session releases the merge lock itself when its own
    attempt stops for a reason it knows, and only a lock with no attempt
    behind it goes to the maintainer (R15, F27); the take-out sorts
    TODO.md's table again (R6); open pull requests are counted below
    `pull-requests.tsv`'s header (R9); R10 refuses a worktree still
    holding a copy of `.claude/state/` or `.claude/tools/` rather than
    judging the copy by its files' times (R10, F23); and the check of
    facts on a lesson-conflict resolution runs under the merge lock and
    is one of R14's conditions (R14, R15).
  - From review round 6 (Claude, 2026-12-10; open to review; the
    maintainer chose to fix these and go to the check of facts): the
    commit that brings in what waited outside the repository, and a
    correction's own commits, add and change TODO.md rows and the
    changelog entry through fragments like any other commit, and only
    corrections to earlier changelog entries stay direct (R6, R8); the
    merge lock is taken before every merge attempt, and under it `main`
    is merged first only when the branch is behind `origin/main` (R15);
    a closed pull request's branch is deleted with `git branch -d`, and
    left and reported when `-d` refuses (R10).
  - Amended after approval (the maintainer, 2026-12-10, choosing to
    amend R6 before the build goes on): the build of R6 found that an
    assembly run after a take-out and a merge of `main` deletes no file
    under `changes/`, so a rule that found assembly commits by the
    files they delete would miss it, and the next run would apply its
    fragments twice. Assembly commits are now found by their fixed
    subject, as a take-out is (R6, F30), and R1's first push sets the
    branch's upstream, which R10's `git branch -d` relies on (R1). The
    same amendment corrects the note on `git branch -d` in "What it
    relies on" (TODO.md, T175).
  - From the builder check of that amendment: a commit F30 refuses is
    cleared by rewriting that one commit (dropping the files it
    shouldn't touch, or giving it another subject) and force-pushing
    with the maintainer's OK, then running the script again; a test
    shows the rewrite clears it (the maintainer, 2026-12-10). Claude's
    calls (2026-12-10; open to review): the files a commit touches are
    its changes against its first parent, and a commit with more than
    one parent that carries either subject is refused (F30); the whole
    subject, as `git log --format=%s` gives it, must equal the fixed
    text; the assembly and the take-out apply F30, as they walk the
    branch's first-parent history, while the approval check (R14),
    which compares two heads' own changes, and `verify`, which reads
    only the head, walk no history and don't, a commit given a subject
    after the last assembly being refused by the next assembly or
    take-out; and F30's file check is the whole of its guard, an
    assembly edited within those files being caught by the take-out's
    own refusal.
  - From review rounds 1 to 3 of that amendment: rounds 1 and 2 added
    refusals and clearing steps, case by case, for an assembly or a
    take-out undone by hand (reverted, amended, renamed, or its subject
    given to another commit), and round 3 found more such cases; the
    rounds' stop rule was hit twice (should-fix findings two, three,
    four), and the maintainer chose to narrow the scope (2026-12-10).
    This replaces round 1's decision on reverts and round 2's choice to
    fix each case, and narrows the builder check's decision on F30's
    clearing step to the commits F30 refuses: the script's commits are
    never changed by hand, what was assembled is changed only by later
    fragments and another assembly, and every refusal names the one step
    that clears it (R6); a subject given by hand to a commit that
    touches only the allowed files isn't detected, and is out of scope
    (F30, Threat model). Claude's calls (2026-12-10; open to review):
    the assembly refuses an entry already in its date's list word for
    word, and an added row whose ID the table already holds, telling an
    ID `origin/main` holds from one it doesn't; a later fragment for a
    row replaces an earlier one whatever their kinds, and a withdrawn
    row cancels every earlier fragment for that ID, while the entry is
    only replaced.
  - From review round 4 of that amendment: round 4 found four more
    should-fix gaps, among them that F30's clearing step turned on
    whether the script made the refused commit, which the script can't
    tell, so the stop rule was hit a third time; the maintainer chose
    one clearing step for every refusal a hand change causes, and a
    final round (2026-12-10). That step is the drop (R6), tested with
    the build's script (What it relies on). It replaces the builder
    check's decision that a refused commit is cleared by rewriting it,
    and its narrowing after round 3.
    Claude's calls (2026-12-10; open to review): an ID `origin/main`
    gained after the row was assembled is cleared by a withdrawn row for
    it and an added row under a new ID; and a withdrawn row that no
    earlier fragment names is refused (F31).
  - From review round 5 of that amendment, the fifth and last the rules
    allow without a person's say: round 5 found that a drop by rebase
    flattens a merge of `main` made after the dropped commit; the
    maintainer chose to fix it and run a sixth round (2026-12-10). The
    drop (R6) now resets the branch to the dropped commit's parent and
    makes again what came after.
  - From review round 6 of that amendment: round 6 found three
    should-fix gaps (the drop didn't make again the dropped commit's own
    wanted change, the other specs and ADRs weren't searched for the
    rules rounds 1 to 5 added, and the drop, a procedure, wasn't a
    script); the maintainer chose to fix them and go to the check of
    facts, not a seventh round (2026-12-10). Claude's call (2026-12-10;
    open to review): the drop is the fragment script's `drop <commit>`
    command, which checks the commit, prints the commits to make again
    and resets; the session makes them again and brings the branch up to
    date (R6).
- **Later decisions:**
  - 2026-12-11, in a pull request of specs and ADRs (TODO.md, T180 to
    T183), with review rounds, as spec 0001's R8 asks of a change that
    alters a requirement: R15 says every merge is expected to be the
    coordinating session's, and that a maintainer's merge on GitHub is
    out of the norm, an exception the workflow doesn't plan for (F32).
    The maintainer decided this on 2026-12-10, during #52, calling such
    a merge "out of spec, out of context, and extra-ordinary", and
    keeping the allowance as an exception. It adds to ADR 0014, whose
    ruleset still lets a lone maintainer merge, and to ADR 0023, whose
    coordinating session merges, and edits neither. The same amendment
    brings wording into line with what was built, changing nothing
    built: F1 and "What it relies on" say `git worktree remove` refuses
    untracked files only while `status.showUntrackedFiles` isn't `no`
    (T181); R6, its decision and the Design give a fragment's row as
    `main` has it, not "as the branch found it" (T182); and R15 has the
    pull request's session, not the coordinating session, merge `main`
    into the branch under the lock, as R3 keeps a worktree's commits
    with its own session (T183). This spec's status goes back to
    *approved* when that pull request merges, and to *implemented* when
    the pull request that brings CLAUDE.md's ground rule "Merging" and
    `docs/08-making-changes.md` into line with R15 merges.
  - 2026-12-11, in the same pull request (TODO.md, T184), with review
    rounds, as a change that alters a requirement: the state the pull
    requests share and each pull request's state folder move out of the
    main checkout's `.claude/state/` into one folder beside the main
    checkout, outside any git checkout, the state root (R4, R2, R5, R7,
    R15, F9, F23, F33, F34). The maintainer decided this on 2026-12-11,
    choosing "one folder outside" over keeping each pull request's state
    in its worktree's own `.claude/` and copying it back before removal,
    and over giving up worktree sessions, after the first two pull
    requests worked in worktrees were stopped: the desktop app refuses a
    worktree session's Edit and Write on the main checkout's `.claude/`,
    and writing there another way would work around it. The maintainer
    answered the amendment's open questions on 2026-12-11: the state
    root's place is derived from the main checkout's, the main
    checkout's folder name with `-state` added, in the same parent
    folder, found through `--git-common-dir` as the main checkout is,
    not set by a setting (Q8); a missing state root stops every script
    that needs it until one explicit command of R5's script makes it
    (Q9); the maintainer adds the state root to the coordinating
    session's folders, so the app's file pane opens each pull request's
    progress table as well as the dashboard (Q10); and the local backup
    copies the state root to a sibling of its copy of the main checkout,
    `…/Austin Area Firewise Alliance/website-state/` on the maintainer's
    computer. Claude's calls, from the builder check (2026-12-11; open
    to review): the main checkout's `.claude/state/` keeps what the
    coordinating session alone writes, the dashboard among it; the
    command that
    makes the state root writes `pull-requests.tsv`'s header, and inside
    a state root that is there a missing `pull-requests.tsv` is "nothing
    listed", as before; the state moves across by a tested command of
    R5's script, which the coordinating session runs only when no pull
    request is open and no merge lock is held, after the build has
    merged (a pull request worked under R1's exception has no line in
    `pull-requests.tsv` and takes no merge lock, so none is left by the
    build); only the shared files (`pull-requests.tsv`, the ID counter
    and
    their locks) move, and the folders of finished work stay where they
    are, so the evidence paths approved specs name stay true;
    `docs/specs/TEMPLATE.md`, which names the samples' place, is brought
    into line in this pull request, and the briefs in `docs/reviewing/`,
    `docs/sessions/pull-request-session.md` and
    `docs/08-making-changes.md` in the build (R13); the merge check
    (`.claude/tools/merge-check.sh`) doesn't change, as it reads no
    state; and a merge `gh pr merge` refuses because the branch is
    behind `main` is among R15's known reasons, on which the
    coordinating session releases the lock (F32). It adds to ADR 0023,
    whose state lived in the main checkout, and edits it not. This
    spec's status, already going back to *approved* with T180's change,
    goes to *implemented* only when the build of this change has merged
    too. The maintainer chose on 2026-12-11 to try a worktree session's
    memory write first, and to move the memory folder to the state root
    too if it was refused (Q11); a probe session's Write to the main
    checkout's `.claude/state/memory/` was refused by the same hook, so
    the auto-memory folder is the state root's `memory/`, every
    session's `autoMemoryDirectory` names it, and the migration moves it
    with the shared files; spec 0002's R4 and R5 and spec 0012's R6
    point to R4 for its place. After review round 1 the maintainer
    decided on 2026-12-11 that every pull request, the build of this
    amendment included, is worked in the main checkout, one at a time,
    until that build has merged and the state has moved, an exception
    to R1 (Rollout and rollback gives the order), and that the details
    files a spec keeps out of public text live in the state root's
    `specs/`, private because outside any repository, rather than in
    the main checkout's `.claude/state/specs/`, which a worktree
    session can't write; spec 0001's R5 and spec 0005's R3 point to R4
    for their place.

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

- Changing who approves (CLAUDE.md, Merging; ADR 0014). Which session
  merges, and that merges happen one at a time, is R15's; when an
  approval stands across a merge of `main` is R14's; and the merge
  check gains `verify` (R6).
- Running two pull requests that change the same file, other than
  through the fragments: such work is still done one after the other
  (R9).
- Working on more than one computer: the ID counter and the state
  folders are on the maintainer's computer only (Threat model).
- Building spec 0011's progress script, which T147 tracks; this spec
  changes what that script is to do (R11) and its build takes both.
- Moving the lessons in CLAUDE.md and `docs/this-repository.md` into
  fragments (the maintainer decided against it, 2026-12-10).

## Requirements

- **R1. One worktree per pull request.** Every pull request is worked in
  a git worktree of its own, made when its session starts, where the
  app puts it by default (`<repo>/.claude/worktrees`). Before any work,
  its session fetches `origin`, renames its branch to the repository's
  pattern (`docs/this-repository.md`, Branch names) with `git branch -m`
  and resets it onto `origin/main`, so the branch starts from `main` as
  GitHub has it, whatever the app named it or cut it from. Its first
  push sets the branch's upstream (`git push -u origin HEAD`), which
  R10's `git branch -d` relies on. The main checkout stays on `main` and
  holds no pull request's work. The one exception: until the build of
  this spec's amendment of 2026-12-11 (T184) has merged and the state
  has moved to the state root (Rollout and rollback), every pull
  request, that build included, is worked in the main checkout, one at
  a time, on its branch there, as before this spec (the maintainer,
  2026-12-11). Such a pull request is worked in full as one was before
  this spec: it has no line in `pull-requests.tsv` and takes no merge
  lock (R15); it edits CHANGELOG.md and TODO.md directly, with no
  fragments (R6 doesn't apply); it takes each new TODO.md ID as the next
  unused one in TODO.md (R7's counter doesn't apply); what waits outside
  the repository goes in as its own first commit (R8's routing doesn't
  apply); and its progress table is the main checkout's
  `.claude/state/progress.md`, kept without `--dir` (R11's folder for
  each pull request doesn't apply). It is merged by CLAUDE.md's ground
  rule "Merging" as it stood before this spec: every required check
  passed on the head commit; the subject and message checked by the
  merge check against that commit; a squash merge pinned to it; and the
  message GitHub recorded compared with the one checked. R10's removal
  and R4's deletion of the app's stale copy don't apply to it, as it
  has no worktree. Until the build changes CLAUDE.md and
  `docs/this-repository.md`, which then carry it, this exception is
  recorded only here and in T184's row in TODO.md.
  - *Check:* `docs/this-repository.md` and CLAUDE.md say so, the push
    with `-u` among it. Seen in the
    repository as the pull request that builds this leaves it; that it is
    followed is seen after the merge, in `git worktree list` and the
    branch names while two pull requests are open, recorded in the
    build's changelog entry.
- **R2. A coordinating session.** One Claude Code session, in the main
  checkout, coordinates: it starts each pull request's session (in the
  desktop app, a session of its own with a worktree, and a brief naming
  the branch name to take, the state folder and any carry-over), adds
  that pull request's line to `pull-requests.tsv` in the state root
  (R4) through R5's script as it starts the session, keeps that file
  (R5) and the main checkout's `.claude/state/session.md`,
  holds the list of what waits outside the repository (R8), hands out
  TODO.md IDs (R7), runs the one watcher (R11), runs the backup, and
  removes each worktree when its pull request is done (R10). It changes
  no tracked file itself: its own changes go through a pull request in a
  worktree, like any other (in the main checkout until the state has
  moved, R1's exception). Its one git change in the main checkout is
  to fast-forward `main` to `origin/main` after each merge.
  Before starting each pull request's session, it runs the
  start-of-pull-request checks in the main checkout
  (`docs/this-repository.md`, "At the start of every pull request", and
  the check of which TODO.md items are done, CLAUDE.md, "Nothing waits
  outside the repository"), and puts what they find in that session's
  brief as carry-over, with the list R8 keeps; the pull request's
  session doesn't run them again. When one can't look, it stops and
  tells the maintainer before starting the session. It starts each
  pull request's session in its own permission mode, the mode in which
  a worktree session was seen to write the state root ("What it relies
  on"); a session in another mode that is asked before, or refused, a
  write to the state root stops and tells the coordinating session,
  rather than writing elsewhere (F36; Claude's call, 2026-12-11; open
  to review).
  - *Check:* CLAUDE.md's "Dividing the work" says so; for the
    permission mode and the stop on a write asked or refused (F36),
    `docs/sessions/pull-request-session.md` and CLAUDE.md's "Several
    pull requests at once" say so. Seen as R1's.
- **R3. Each pull request's session is its main session.** Wherever
  CLAUDE.md says "the main session", it means, for a pull request, the
  session working that pull request in its worktree: its commits,
  pushes, forks, reviewers and checks of facts stay with it (its merge
  is the coordinating session's, R15), and
  "the checkout" in a rule about one pull request means its worktree.
  "One agent each" and "while a fresh reviewer reads the checkout, no
  one changes it" hold within each worktree; another pull request's
  worktree, and the main checkout, are outside that hold. The hold
  covers a worktree's files, index and `HEAD`; branch refs and the
  stash are shared by every worktree and may move while it holds, so
  every reviewer's, check of facts' and builder check's brief names its
  base and head as commits, never as `main` or a branch; and no session
  runs `git stash` while worktrees are in use, a commit of work in
  progress taking its place.
  - *Check:* CLAUDE.md says so where it names "the main session" and
    "the checkout", and the briefs in `docs/reviewing/` ask for commits.
    Seen as R1's.
- **R4. State lives in one folder outside every checkout.** The state
  the pull requests share (`pull-requests.tsv`, R5; the ID counter, R7;
  the merge lock, R15) and each pull request's state folder, `<work>/`
  (its work file, its agents' state files, its progress table and watch
  list, its logs and its drafts), are kept in one folder beside the main
  checkout and outside any git checkout, the *state root*:
  `<parent>/<name>-state/`, `<parent>` and `<name>` being the main
  checkout's parent folder and its folder's name (on the maintainer's
  computer, `~/src/austinareafirewise/website-state/`). A session or
  tracked script finds the main checkout from wherever it runs as the
  parent folder of `git rev-parse --path-format=absolute
  --git-common-dir` (without the option, the main checkout gets a
  relative path), and the state root beside it. So the state survives a
  worktree's removal, every session can write it with any of its tools
  (the desktop app refuses a worktree session's Edit and Write on the
  main checkout's `.claude/`, F34), and the local backup copies it to a
  sibling of its copy of the main checkout (on the maintainer's
  computer, `…/Austin Area Firewise Alliance/website-state/` beside
  `…/website/`), so neither copy's deletions reach the other. The
  maintainer adds the state root to the coordinating session's folders,
  so the app's file pane opens each pull request's progress table. The
  main checkout's `.claude/state/` keeps only what the coordinating
  session alone writes: `session.md`, its own progress table and watch
  list, the dashboard (R11) and its logs. The details file a spec keeps
  out of public text (spec 0001, R5) is
  `<state root>/specs/SPEC-NNNN-details.md`: private, being outside any
  repository, so no commit can take it, and written by whichever
  session works the spec. Where another spec, a
  brief or CLAUDE.md names a place under `.claude/state/` for one pull
  request's files (its plan, its samples, its filled-in briefs), a pull
  request worked in a worktree keeps them at the same place under its
  own folder in the state root. No script makes the state root as a side
  effect: it is made once, by a command of R5's script that the
  coordinating session runs, which also writes `pull-requests.tsv`'s
  header, and a script that finds it missing or unreadable stops with
  its "couldn't look" status (F33); inside a state root that is there, a
  missing `pull-requests.tsv` is "nothing listed", as before. The
  auto-memory folder is `memory/` in the state root: every session's
  `autoMemoryDirectory` names it, since the app refuses a worktree
  session's Write to the main checkout's `.claude/state/memory/` too
  (F34). For that folder, the part of spec 0002's R4 check that asks
  `git check-ignore` whether git ignores it, and
  `scripts/setup-claude-memory.py`'s matching safeguard, become a check
  that the folder is outside every checkout: `git check-ignore` can't
  judge a path outside the repository and exits 128 there (CLAUDE.md's
  lesson on it). That script stops with its "couldn't look" status
  when the state root is missing, and makes at most `memory/` inside a
  state root that is there. The shared files already under the main
  checkout's `.claude/state/` (`pull-requests.tsv`, the ID counter and
  their locks), the memory folder and the details files in
  `.claude/state/specs/` move to it through another command of that
  script, which reads the old `pull-requests.tsv` and the old lock's
  place to decide, and refuses while a pull request is open there or
  the merge lock is held there; it runs in the order Rollout and
  rollback gives. The folders of finished work stay where they are.
  The local tools are run from the main checkout's `.claude/tools/` by
  the main checkout's path (until spec 0014 is built, which moves them
  into `scripts/`, the merge script still run from the main checkout;
  added 2026-12-11). Until 2026-12-11 the state lived under the
  main checkout's `.claude/state/`, which a worktree session's Edit and
  Write can't reach, so the first two pull requests worked in worktrees
  were stopped (T184). Nothing needed is kept in a worktree's own
  `.claude/`, which git ignores and `git worktree remove` deletes
  without a word (F2). The app copies the main checkout's
  `.claude/state/` and `.claude/tools/` into a new worktree when it
  makes it (about 615 MB and 13,480 files on 2026-12-10); that copy is a
  stale snapshot, which no session reads or writes, and the pull
  request's session deletes it at its start, before any other work
  (F23), through a tracked script that refuses unless it runs in a
  linked worktree (`git rev-parse --git-dir` differs from
  `--git-common-dir`) and the folders it deletes are under `git
  rev-parse --show-toplevel`, which isn't the main checkout's top (F28).
  - *Check:* CLAUDE.md's "Keeping state on local disk" says so; the
    tracked scripts that find the state root find the same one from a
    worktree, from the main checkout and from a folder below its top,
    tested in a throwaway clone; a missing state root gives each
    script's "couldn't look" status and creates nothing, and the
    command that makes it makes it, with `pull-requests.tsv`'s header,
    and refuses one already there; a state root with no
    `pull-requests.tsv` lists nothing; the command that moves the shared
    files, the memory folder and the details files moves them and
    leaves other folders where they are; it accepts a target
    `pull-requests.tsv` that holds only the header the make command
    wrote, and refuses, moving nothing, on any other target already
    there (a `pull-requests.tsv` with rows, an ID counter, or a
    `memory/` or `specs/` with anything in it), on any of its sources it
    can't read, and while a pull request is open or the lock is held;
    `setup-claude-memory.py`'s and `check-claude-setup.py`'s
    tests: a memory folder outside every checkout is accepted without
    `git check-ignore`, a missing state root gives "couldn't look" and
    creates nothing, and at most `memory/` is made inside one that is
    there; the local backup's copy of the state root, a sibling of its
    copy of the main checkout, and a memory written in a worktree
    session landing in the state root's `memory/`, and a details file
    written by a worktree session landing in its `specs/`, are seen
    after the merge,
    recorded in the build's changelog entry; the deletion script's
    tests: it deletes
    a linked worktree's copies, and refuses, deleting nothing, in the
    main checkout and from a folder below its top; the brief a pull
    request's session is started with names the deletion of the copies.
    Seen in the repository as the build leaves it; that the copies are
    deleted is seen after the merge, in the first worktree, recorded in
    the build's changelog entry.
- **R5. Shared state files are written through a lock.** Files more than
  one session writes (`pull-requests.tsv` and the ID counter, in the
  state root, R4) are changed only through a tracked, tested script
  that holds
  a lock across its read, write and move into place, as the progress
  script does (CLAUDE.md, "Two writers lose rows unless they take a
  lock"); `.claude/state/dashboard.md` is written only by spec 0011's
  tick, under its own lock (spec 0011's R6). `pull-requests.tsv` is
  UTF-8 text: line 1 the header `branch`, `worktree`, `state`, `pr`,
  `session`, `stage`, separated by single tabs; then one line per open
  pull request with those six fields, separated by single tabs: its
  branch; its worktree, an absolute path; its state folder, the bare
  `<work>` name that spec 0011's `--dir` takes (named for the branch's
  description once spec 0014's R15 is built; added 2026-12-11); its pull request number,
  or `-` before it has one; its session's id, or `-`; and its stage,
  one of R12's. It holds no comments or blank lines. A line with other
  than six fields, a field holding a tab or a line break, or a stage not
  in R12's list is refused. A pull request's session writes its own
  number and stage. A pull request's own files under its state folder
  are written by its session and by the one tick (R11), under the
  folder's lock.
  - *Check:* the script's tests run two writers at once and keep every
    change, add a line and remove it again, and refuse a line of each
    wrong shape above. Seen as R4's.
- **R6. CHANGELOG.md and TODO.md through fragments.** A pull request
  writes its CHANGELOG.md entry and its TODO.md rows (added, changed or
  removed) as files in a tracked folder of its own,
  `changes/<branch description>/`, not in CHANGELOG.md or TODO.md: its
  entry with the date it was written, a changed row both as `main` has
  it and as it is to be, a removed row by its ID and as `main` has it
  (never, for either, as an earlier assembly left it), and a withdrawn
  row by its ID alone. TODO.md's prose and
  corrections to earlier changelog entries
  are still edited in the files themselves, and reach `main`'s copies
  through git's own merges. A tracked, tested script assembles the
  fragments, only on a branch up to date with `origin/main`, fetched
  first; on one behind it, it refuses, saying to merge `main` first.
  Each run first takes out what the branch's earlier assemblies since
  its last take-out put in (the *take-out*): it removes each entry and
  row they added, and each `## <date>` heading they added, and puts
  back each row they changed or removed as its fragment gives it, as
  `main` has it, and
  sorts TODO.md's table again by its stated order, since a row an
  assembly added or changed can move rows no fragment names; it
  refuses, with what it found, when one isn't as that assembly left
  it (cleared as below). The last take-out is the latest commit, on the
  branch's first-parent history since it left `main`, that is either an
  assembly commit (each holds its own run's take-out) or a take-out
  committed alone, which the script makes with the fixed subject
  "Take-out of assembled fragments" and finds by that subject; with
  neither, there is nothing to take out. It then applies all the
  branch's fragments to CHANGELOG.md and TODO.md as the branch has them,
  the entry at the top of its own date's list (CLAUDE.md, "When an item
  is done"), adding that date's `## <date>` heading, in date order, when
  CHANGELOG.md has none, and TODO.md's table sorted again by its stated
  order, and removes the folder, in a commit that touches only those
  files and
  `changes/`, with the fixed subject "Assembly of fragments". The
  branch's fragments are those in `changes/` and those of every assembly
  commit on the branch, in branch order: the assembly commits are the
  commits in `git rev-list --first-parent --reverse origin/main..HEAD`
  with that subject, found by it as a take-out is by its own, each one's
  fragments read from its parent commit; a later fragment for the same
  entry or row takes the place of any earlier one, whatever their kinds,
  and a withdrawn row cancels every earlier fragment for that ID, so the
  branch's last word on each is what is applied; the entry is only ever
  replaced, as every pull request has one. An assembly run after a
  take-out and a merge of `main` has no fragment left to delete and is
  still found; a commit that deletes a fragment by hand isn't an
  assembly commit, so that fragment isn't read again. The script's
  assembly and take-out commits are never reverted, amended or renamed
  by hand, nor their subjects given to other commits (F30 refuses what
  it can see of that): what was assembled is changed only by later
  fragments and another assembly, whose take-out removes the earlier one
  first. Every refusal that a hand change causes, here and in F30, is
  cleared by one step, the *drop*, which the fragment script's `drop
  <commit>` command starts. Given the commit the refusal names, or,
  where it can name none, the commit that changed by hand what the
  script wrote (a take-out reverted, an assembled entry edited), it
  checks that the commit is on the branch's first-parent history since
  it left `main` and that nothing is uncommitted, refusing otherwise;
  prints the hash and subject of that commit and of every later one that
  is neither the script's own commit nor a merge of `main`; and resets
  the branch to the commit's parent, so that commit and every later one
  go. The session then makes again, each under a subject of its own,
  what those printed commits held that is still wanted, the dropped
  commit's own change among it (a commit given a fixed subject by
  mistake, the file an amended assembly or take-out also touched);
  brings the branch up to date in R6's order (a take-out alone if it
  holds an assembly, a merge of `main`, an assembly); and, if it was
  pushed, force-pushes as CLAUDE.md's ground rule "Force-pushing" says
  (the maintainer's OK each time, `--force-with-lease`). A merge of
  `main` after the dropped commit is so made again rather than flattened
  by a rebase. Resetting to before a whole assembly or take-out leaves
  the branch as it was then (What it relies on), so the script needn't
  tell who made a commit. The assembly
  refuses an entry already in its date's list word for word, and an
  added row whose ID the table already holds. When
  `origin/main` holds that ID, it says to take a new ID (R7) and write a
  withdrawn row for the old ID and an added row under the new one, or,
  for a fragment still in `changes/`, to rewrite it; otherwise it names
  the drop, as the take-out does when what it takes out isn't as the
  assembly left it. It refuses a withdrawn row that no earlier fragment
  on the branch names, naming the ID (F31). The assembly
  is made before approval is asked, so the check of facts reads the
  assembled entry and rows, and the maintainer approves them. Any change
  to the entry or rows after an assembly (a claim the check of facts
  finds false, say) is written as a fragment in `changes/` again and
  assembled again, never as an edit to CHANGELOG.md or TODO.md. Before
  merging `main` into a branch it has
  assembled, the pull request's session runs the take-out alone, in a
  commit that touches only CHANGELOG.md and TODO.md, with the subject
  above, so that those files
  differ from `main`'s only by the branch's own direct edits; it then
  merges `main` with git, and assembles again. A conflict in those two
  files in that merge is a direct edit that `main` also changed, and
  stops as F5 says (F26). It refuses, with what to do, a fragment it
  can't apply (F7). There is no `changes/` folder on `main`: the
  script's `verify` command fails when git tracks any file under
  `changes/`, and the merge check runs it. Wherever a rule
  names a commit or a pull request that changes only TODO.md, or only
  TODO.md and its changelog entry (a TODO.md-only commit, the exceptions
  in CLAUDE.md's "Specifying a change" and "Reviewing a pull request"),
  or lists TODO.md and CHANGELOG.md among the only files a commit or
  pull request may touch (the commit that brings in what waited outside
  the repository, CLAUDE.md's "Nothing waits outside the repository";
  what a correction's pull request holds, CLAUDE.md's "Specifying a
  change"), a change to the matching fragment counts as that change,
  and the assembly commit counts as one too: the rows and the entry
  such a commit adds or changes go in as fragments under `changes/`,
  and only a correction to an earlier changelog entry is made in
  CHANGELOG.md itself. A pin hold in `pin-holds.txt` that
  names an item still only in a fragment may show as stale until the
  assembly; that is accepted.
  - *Check:* CLAUDE.md, `docs/this-repository.md` and
    `.github/pull_request_template.md` say so where they name such
    commits (the carry-over commit and a correction's commits among
    them), the changelog entry before approval, the merge, and the
    drop by its command; and the script's tests: two branches that
    each add an entry and a row, merged one after the other, give both
    entries and both rows in order with no hand edit; a changed row
    whose base differs from `main`'s is refused; an added row is sorted
    into place; a fact-check fix written as a fragment and assembled
    after the first assembly, then a take-out, a merge of `main` and a
    re-run, keeps the fix (F25); across a take-out, a merge of `main`
    and a re-run, an entry and a row `main` gained are kept, as are a
    direct edit to TODO.md's prose and a direct edit made after the
    first assembly, and a direct edit that `main` also changed stops the
    merge (F26); the assembly refuses on a branch behind `origin/main`;
    the first entry of a date adds its heading, and the take-out removes
    it again, so that a merge of `main` that brings the same date's
    heading doesn't conflict; a take-out alone, a merge of `main`, an
    assembly, then a second assembly, gives the same entry and rows as
    the first assembly and no take-out refusal, the second assembly
    having no fragment left to delete; a fragment deleted by hand in a
    commit of its own isn't applied by the next assembly; a later
    fragment for a row replaces an earlier one of another kind, and a
    withdrawn row cancels the branch's earlier addition, change or
    removal of it, the row gone or put back as `main` has it after the
    next assembly; and, for each refusal, its message and that its
    clearing step clears it: an added row whose ID `origin/main` holds,
    with its fragment still in `changes/` (rewritten) and already
    assembled (a withdrawn row and a new ID); a withdrawn row that no
    earlier fragment names (fixed or deleted, F31); and, each cleared by
    the drop, after which the assembly and the take-out give what they
    gave before: an entry and an added row already in place after a
    take-out reverted by hand, an assembled entry edited by hand, and
    F30's commits, one given either subject by hand that touches another
    file, a merge given either subject, and an assembly and a take-out
    each amended to touch another file (F30), and a take-out amended to
    touch another file with a merge of `main` after it, which gives the
    same CHANGELOG.md and TODO.md as a run with no amendment; `drop`
    refuses a commit not on the branch's first-parent history and a
    checkout with uncommitted changes, and prints the commits to make
    again, after which a refused commit's own extra change and a later
    hand commit, made again, are both on the branch; an added row that
    moves another row by the sort, then a take-out, leaves TODO.md byte
    for byte as `main` has it when the branch made no direct edit;
    `verify` fails on a head with a tracked file under `changes/` and
    passes without. Seen as R4's.
- **R7. TODO.md IDs from one counter.** A new TODO.md item takes its ID
  from a counter the coordinating session keeps in the state root
  (R4), through R5's script, which starts from
  one more than the highest `T` followed by digits anywhere in TODO.md
  and CHANGELOG.md on `origin/main`, fetched first, and never hands out
  an ID twice. The assembly (R6) refuses an added row whose ID `main`
  already has.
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
  session's brief. A pull request session that finds something for the
  list sends it to the coordinating session, which notes it straight
  away. It keeps each such note under a `## Carry-over` heading in its
  work file too, marked `sent` once sent; before it reports its pull
  request done, every note there is marked `sent`, and R10 checks it.
  - *Check:* CLAUDE.md's "Nothing waits outside the repository" says so,
    and says that the carry-over commit adds and changes TODO.md rows
    and the changelog entry as fragments (R6). Seen as R1's.
- **R9. Only work that doesn't overlap runs at once.** Before starting a
  pull request beside others, the coordinating session compares the
  files each will change (from its spec's "Files and documents
  affected", or its scope statement) and starts it only while fewer than
  three pull requests are open, counted as the lines below the header
  of `pull-requests.tsv` (R5), a merged or closed pull request counting
  until R10 removes its line, and only if none but the fragments and
  the lesson files is shared; otherwise it waits. Under R1's exception
  only one pull request is open at a time, and it has no line. A merge
  of `main` that
  conflicts only in CLAUDE.md, `docs/this-repository.md` or
  `docs/lessons-evidence.md` is resolved by the pull request's session
  keeping both sides, in a commit that touches only those files, whose
  claims are checked as facts like a lesson commit's. A merge of `main`
  that conflicts anywhere else stops that pull request's session, which
  tells the maintainer (F5).
  - *Check:* CLAUDE.md says so. Seen as R1's.
- **R10. A worktree is removed once its pull request is done.** After its
  pull request merges or closes, the coordinating session, before
  removing its worktree, runs `scripts/check-claude-setup.py` (a removed
  worktree's transcripts are no longer read, F11), and a tracked script
  that checks, refusing with what it found: the pull request is merged
  or closed; its branch's head is the pull request's `headRefOid` when
  it merged, or for a closed one is on `origin`; `git status
  --porcelain` in the worktree lists nothing; and `git status
  --porcelain --ignored` lists no ignored path but `__pycache__/`
  folders, `.DS_Store` files, `.github/a11y/node_modules/` and
  `.claude/settings.local.json` (with spec 0016's two folders, as
  spec 0016's "Files and documents affected" says), and no `.claude/state/` or
  `.claude/tools/` at all, since R4's script deletes the app's copies
  at the session's start, so one still there is reported (F2, F23);
  and the pull request's work file holds no note under `## Carry-over`
  not marked `sent` (R8).
  It
  then checks, as CLAUDE.md's procedure says, with the app's session and
  Terminal tools, that nothing still runs there (the session idle, no
  agent, Terminal tab or background command working in it). Then it
  archives the session (an archive the app refuses or the maintainer
  doesn't approve stops the removal, F29), and only then runs `git
  worktree remove` without
  `--force` and deletes the local branch itself: archiving isn't relied
  on to remove either (F24). It deletes a branch that is part of `main`
  with `git branch -d`; a squash-merged one, which `-d` refuses once its
  remote-tracking ref is gone, with `git branch -D`, only once the
  script has shown its head is the merged `headRefOid` (the maintainer,
  2026-12-10); a closed pull request's branch, which `main` doesn't
  hold, with `git branch -d`, and when `-d` refuses, the branch is left
  and reported. It confirms that `git worktree list` and the list of
  local branches no longer show them, and, as its last step, removes
  the pull request's line from `pull-requests.tsv` through R5's script.
  It tells the maintainer it did, as a standing approval allows.
  Anything that fails
  stops the removal and is reported.
  A worktree whose session never opened a pull request (its branch
  rename failed, F3, or its work was given up) is removed the same way,
  except that in place of the first two checks the script checks that
  every commit on its branch is on a remote-tracking branch of `origin`
  (`git rev-list <branch> --not --remotes=origin` prints nothing), and
  the local branch is deleted with `git branch -d`; when `-d` refuses,
  the branch is left and reported.
  - *Check:* CLAUDE.md says so; the script's tests refuse a worktree
    with an untracked file, one with an ignored path not on the list,
    one still holding a `.claude/state/` or `.claude/tools/` folder, one
    whose work file has a note not sent, and
    one whose branch has a commit not pushed, and pass one that is
    clean; after a removal, neither the
    worktree nor its branch is listed, and `pull-requests.tsv` has no
    line for it; a squash-merged branch whose head is the merged
    `headRefOid` is deleted, and one whose head differs is refused; a
    closed pull request's branch is deleted with `-d` while its
    upstream, the remote-tracking ref it follows, points at its head,
    and left and reported once `-d` refuses, as it does for a branch
    with no upstream; a
    worktree with no pull request whose branch has no commit off
    `origin` passes, and one with a commit on no remote is refused. Seen
    as R4's; a real removal is seen after the merge,
    recorded in the build's changelog entry.
- **R11. One watcher for all the work (T119).** One watcher runs on the
  computer, from the main checkout, started by the coordinating session
  in the app's Terminal panel and stopped by it when no pull request has
  work running. Every minute, whether or not anything changed, it prints
  a line for each open pull request in `pull-requests.tsv` (number or
  branch, stage, each piece of work running with its time so far and its
  state as spec 0004's R7 lists it, and the time of its progress table's
  last row), and one for the coordinating session's own work when it
  has any; it prints a line as soon as anything it watches changes; and
  it rewrites `.claude/state/dashboard.md`, which the maintainer can
  open in the app's file pane, as spec 0011's R6 says. It reads each
  pull request's stage from `pull-requests.tsv`, and its watch list and
  progress table from its state folder (R4), and runs a fork's diff and a reviewer's checks of the
  checkout in that pull request's worktree, as `pull-requests.tsv` names
  it. Each pull request session keeps its watch list and progress table
  as spec 0011's R5 and R6 say, in its own folder, and the watcher adds
  a pull request's progress rows when none was added for 50 seconds, as
  spec 0011's R6 tick does. Spec 0004's R7 and spec 0011's R5 and R6
  are amended in this pull request to match. (Spec 0014's R13, R15, R16
  and R17 add to what the watcher shows and writes; added 2026-12-11.)
  - *Check:* specs 0004 and 0011 say so (this pull request's changes to
    them); the watcher's tests: two pull requests' watch lists give two
    rows each minute, a pull request with nothing running still gets its
    line, a change is printed at the pass it is seen, a missing state
    folder gives "couldn't look" for that pull request without stopping
    the watcher (F15), and a second watcher is refused (spec 0011's R6
    lists them all). Seen as R4's; that the maintainer can follow it is seen
    after the merge.
- **R12. Each pull request records its stage.** Each pull request
  session writes its stage (building, review round N, check of facts,
  waiting for approval, merging, done; written `building`, `round-<N>`,
  `fact-check`, `approval`, `merging`, `done`) to `pull-requests.tsv`
  through R5's script, at each change, and nowhere else (the
  coordinating session writes `merging` and `done`, R15); the watcher
  shows it.
  - *Check:* CLAUDE.md says so; R11's tests read it. Seen as R4's.
- **R13. The documents follow.** CLAUDE.md, `docs/this-repository.md`,
  `docs/08-making-changes.md`, `.github/pull_request_template.md`, spec
  0004's R7 and spec 0011's R5 and R6 say what R1 to R15 set, and nothing
  else in the repository still describes one checkout as the only way of
  working without saying it was the practice until this spec was built,
  and why it changed.
  - *Check:* this pull request's search of other specs and ADRs, and the
    build's search of every document, by pattern, recorded in a table;
    each place found is changed or said to need none. Seen as R1's.
- **R14. An approval stands across a merge of `main`.** When `main`
  moves after the maintainer approved a pull request, its session runs
  the take-out, merges `main` and runs the assembly again (R6), under
  R15's lock when it is the merge before the pull request's own. The
  approval still stands when that merge conflicted nowhere but the
  lesson files, the check of facts on the commit that resolved any such
  conflict (R9) has found nothing false or unsettled, CI passes again on
  the new head, and a tracked script
  confirms that the pull request's own changes against `main` are what
  they were at the approved commit: for every file the pull request
  changes, CHANGELOG.md and TODO.md included, the lines it adds and the
  lines it removes against `main` (`git diff <merge base> <head>`), each
  taken as a sorted list without line numbers or context, and without
  `## <date>` heading lines or blank lines, are the same at the new head
  as at the approved head. The entry, rows and direct
  edits are read from the two files, not from the fragments; other pull
  requests' entries and rows are `main`'s on both sides, so they don't
  show. The coordinating session tells the maintainer, before merging,
  which commit
  was approved, which merged `main`, and that the script passed.
  Otherwise the pull request is approved again.
  - *Check:* CLAUDE.md's Merging says so; the script's tests: a merge of
    `main` that changes nothing of the pull request's own passes, as
    does one that changes another part of a file the pull request also
    changes, as does one in which another pull request's entry brought
    the date's heading, which the pull request had added itself; one
    that changes a line of it, an entry or row as assembled, or loses a
    direct edit to CHANGELOG.md or TODO.md, fails; CLAUDE.md's Merging
    makes a lesson-conflict resolution's check of facts a condition of
    the approval standing. Seen as R4's.
- **R15. Merges happen one at a time.** Only the coordinating session
  merges a pull request, once the maintainer has approved it in that
  session's conversation (CLAUDE.md, Merging); an approval reported by
  another session isn't the maintainer's. Every merge is expected to be
  made this way. A maintainer can still merge a pull request on GitHub
  themselves, as GitHub's ruleset allows (ADR 0014), but that is out of
  the norm: an exception the workflow doesn't plan for, not a second way
  to merge (the maintainer, 2026-12-10; F32). Before every attempt to
  merge a pull request (one worked under R1's exception takes none,
  R1), it takes the merge lock: a folder in the
  state root (R4) made with `mkdir`, which succeeds for one taker only,
  holding the pull request's number and the time it was taken, from
  `date`. Under the lock it fetches `origin/main` and, only when the
  branch is behind it, has the pull request's session take out the
  assembled fragments, merge `main` into the branch, assemble again and
  push, since a worktree's commits stay with its own session (R3, R6,
  R14, F6), and goes on once that session reports; a branch already up
  to date goes on without that merge, still under the lock. It holds
  the lock, in this order, through that merge of `main` and the
  assembly when there is one, the check of
  facts on a commit that
  resolved a conflict in the lesson files (R9, R14), run by a fresh
  reviewer who then holds the worktree, CI on the new head, the merge
  check, `gh pr merge --match-head-commit`, run in the pull request's
  worktree, and the check of what GitHub recorded, and releases it then.
  When its own attempt stops for a reason it knows (CI fails, R14's
  script fails, the check of facts finds a claim false or unsettled,
  the merge of `main` conflicts as F5 says, or `gh pr merge` refuses
  because the branch is behind `main`, F32), the coordinating session
  releases the lock itself, says why, and the pull request goes back to
  the step that reason calls for. Another pull request that finds the
  lock held waits for its release. A lock found held when no merge
  attempt of this session's is under way (one left by a run that
  stopped part-way) is never removed by a script or a session on its
  own: the session stops and tells the maintainer its holder and time,
  and the maintainer decides. A tracked, tested script takes, reports
  and releases the lock.
  - *Check:* CLAUDE.md's Merging and `docs/this-repository.md`'s Merging
    say so, CLAUDE.md's Merging and `docs/08-making-changes.md` calling
    a maintainer's merge on GitHub an exception, out of the norm; the
    script's tests: a second take while the lock is held
    fails, naming its holder; release by the holder succeeds and by
    another pull request is refused; an attempt that stops for a known
    reason (a failed CI run, or a merge refused because the branch is
    behind `main`) releases the lock; a lock left behind
    stops with a message naming its holder and time, and is still there
    afterwards; while the lock is held, the merge step of a second pull
    request doesn't start; a pull request already up to date with
    `origin/main` still takes the lock before it merges, and merges no
    `main`. Seen as R4's.

## Failure cases

- **F1.** A worktree to be removed holds modified or untracked files.
  `git worktree remove` refuses it (exit 128, "contains modified or
  untracked files", Apple Git 2.54.0), but only while
  `status.showUntrackedFiles` isn't `no`: with that set in a user's
  config, `git status --porcelain` lists no untracked file and `git
  worktree remove` removes the worktree, deleting the file, exit 0
  (CLAUDE.md's git lesson on it). Under R10: the removal check runs git
  with `status.showUntrackedFiles` set to `normal`, whatever the user's
  config, so it lists the file and refuses; the removal stops and the
  coordinating session tells the maintainer what is there; it never
  uses `--force`. Until 2026-12-11 this case said only that `git
  worktree remove` refuses such a worktree, which a user's config can
  make untrue (T181).
  - *Check:* R10's check covers it, with the removal check's test of an
    untracked file under `status.showUntrackedFiles = no`.
- **F2.** `git worktree remove` deletes, without a word, a worktree whose
  only files outside git are ignored ones (a `.claude/state/` in it,
  exit 0). Under R4 and R10: nothing needed is kept there, and the
  removal stops when `git status --porcelain --ignored` lists anything
  beyond what the repository's build leaves.
  - *Check:* R10's check covers it.
- **F3.** The branch name a new pull request is to take already exists,
  checked out in another worktree or not, so the new session's `git
  branch -m` fails (exit 128, "fatal: a branch named '<name>' already
  exists"). Under R1: the session stops before any work and tells the
  coordinating session, which removes its worktree as R10 says for a
  worktree with no pull request. (Once spec 0014 is built, the line is
  first replaced with `prs rename`, which renames the state folder with
  it, its R15; added 2026-12-11.)
  - *Check:* R10's test of a worktree with no pull request covers it.
- **F4.** Two pull requests add a TODO.md item at the same time. Under
  R7: each gets its own ID; an ID `main` already has is refused at
  assembly.
  - *Check:* R7's check covers it.
- **F5.** A merge of `main` conflicts outside the lesson files (in
  CHANGELOG.md or TODO.md, a direct edit `main` also changed, F26).
  Under R9: the pull request's session stops and tells the maintainer;
  it doesn't resolve the conflict on its own.
  - *Check:* R9's check covers it.
- **F6.** `main` moves after the maintainer approved a pull request, so
  it is no longer up to date. Under R6 and R14: its session runs the
  take-out, merges `main`, runs the assembly again, and waits for CI;
  the approval stands only as R14 says.
  - *Check:* R14's check covers it.
- **F7.** A TODO.md fragment changes or removes a row that another pull
  request has since removed or changed, so `main`'s row isn't the one
  the fragment found. Under R6: the assembly refuses, naming the row,
  and the session writes a later fragment for that row, or rewrites one
  still in `changes/`, in a commit touching only fragments.
  - *Check:* R6's check covers it.
- **F8.** The coordinating session stops or crashes. Under R2 and R11: the
  pull request sessions carry on; the watcher's line stops moving, which
  shows in the Terminal panel; a new coordinating session reads
  `session.md` and starts the watcher again (a second watcher is refused
  while the first runs, as spec 0011's R6 tick is).
  - *Check:* R11's tests refuse a second watcher.
- **F9.** A pull request's session stops or crashes. Under R4: its state
  folder is in the state root, outside its worktree; a new session is
  started in the same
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
  CLAUDE.md, or rows next to each other in `docs/lessons-evidence.md`,
  so a merge of `main` conflicts there. Under R9: the session keeps both
  sides, in a commit touching only those files, checked as facts.
  - *Check:* R9's check covers it.
- **F15.** The watcher finds a pull request's state folder, watch list or
  line in `pull-requests.tsv` missing or unreadable, or its worktree
  gone (spec 0011's R6 says which rows then say so). Under R11: that pull request's line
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
  assembled. Under R6: the merge check runs `verify`, which refuses it.
  - *Check:* R6's check covers it.
- **F19.** After a merge of `main`, the pull request's own changes differ
  from those approved (the merge resolved a lesson conflict differently,
  or touched a line of its own). Under R14: the script fails, and the
  pull request is approved again.
  - *Check:* R14's check covers it.
- **F20.** A fourth pull request is ready to start while three are open,
  or one shares a file other than the fragments and lesson files with an
  open one. Under R9: it waits, and the coordinating session says why.
  - *Check:* R9's check covers it.
- **F21.** The app names the new worktree's branch with its prefix and a
  suffix, or cuts it from a `main` behind GitHub's. Under R1: the
  session renames the branch and resets it onto `origin/main` before any
  work; it pushes nothing under the app's name.
  - *Check:* R1's check covers it.
- **F22.** A worktree holds an ignored path not on R10's list (a `.env`,
  a `src/content/` preview). Under R10: the removal stops and the
  coordinating session reports the path.
  - *Check:* R10's check covers it.
- **F23.** A session wrote into its worktree's copy of `.claude/state/`
  or `.claude/tools/` (it didn't delete the copy, or a tool found its
  folder from the worktree's top rather than through
  `--git-common-dir`), so work would be lost with the worktree. Under
  R4: the copy is deleted at the session's start, and scripts find the
  state root; under R10: any copy still there stops the removal, and
  the coordinating session reports it so that what it holds can be
  moved to the pull request's state folder in the state root first.
  - *Check:* R10's check covers it.
- **F24.** Archiving a session in the app leaves its worktree (its HEAD
  detached) and its branch in place, although the archive is described
  as cleaning the worktree up. Under R10: the coordinating session
  removes both itself after archiving, and checks they are gone.
  - *Check:* R10's check covers it.
- **F25.** The check of facts finds the assembled entry or a row wrong
  after the assembly, and `main` then moves. Under R6: the fix is
  written as a fragment and assembled again, so the next run after the
  merge of `main` applies it with the earlier fragments; under R14: the
  script compares the entry and rows as assembled at the approved head
  and at the new head, so a fix the merge lost fails it.
  - *Check:* R6's and R14's checks cover it.
- **F26.** A branch edits TODO.md's prose or corrects an earlier
  CHANGELOG.md entry in the file itself, or `main` gains entries and
  rows, while the branch's assembly is in those files. Under R6: the
  take-out leaves only the branch's own edits before `main` is merged,
  git's merge keeps both sides, and the assembly runs again on the
  result; a direct edit that `main` also changed conflicts in that merge
  and stops as F5 says; under R14: a lost edit changes the lines the
  pull request adds and removes, so the script fails.
  - *Check:* R6's and R14's checks cover it.
- **F27.** Two pull requests are approved at about the same time; a
  merge attempt stops for a reason the session knows (CI fails on the
  merged head, say); or a run stops part-way and leaves the merge lock
  behind. Under R15: the second waits for the lock, then merges `main`
  and is checked again (R14); an attempt that stops for a known reason
  releases the lock itself; a lock left with no attempt behind it stops
  the next merge, and the maintainer is told its holder and time.
  - *Check:* R15's check covers it.
- **F28.** The deletion of a worktree's stale copies of `.claude/state/`
  and `.claude/tools/` runs in the main checkout, or resolves its target
  through `--git-common-dir` as R4 teaches for the real state, and so
  would delete the main checkout's state and tools, which git doesn't
  hold. Under R4: the script refuses, deleting nothing, unless it runs
  in a linked worktree and its target is under that worktree's top.
  - *Check:* R4's check covers it.
- **F29.** The app refuses to archive the pull request's session (it is
  still working, pinned, or open on screen or running a command in its
  Terminal), or the maintainer doesn't approve the archive in the app's
  own prompt. Under R10: the removal stops there and is reported, or
  waits until the session is closed; the refusal is never worked
  around, and nothing after the archive runs.
  - *Check:* CLAUDE.md's procedure says so (R13).
- **F30.** A commit on the branch carries the assembly's subject,
  "Assembly of fragments", or the take-out's, "Take-out of assembled
  fragments", but isn't as the script made it: given the subject by
  hand, a merge given it (`git merge -m`), or an assembly or a take-out
  amended to touch more files. Under R6: the assembly and the take-out,
  which walk the branch's first-parent history, read a commit as an
  assembly only when its whole subject is that text, it has one parent,
  and its changes against that parent touch CHANGELOG.md, TODO.md and
  `changes/` alone, and as a take-out likewise with CHANGELOG.md and
  TODO.md alone. Any other commit with either subject is refused, naming
  it and the drop (R6) as what clears it. The approval check (R14) and
  `verify` walk no history and don't apply it. A subject given by hand
  to a commit that touches only the allowed files isn't detected (Threat
  model).
  - *Check:* R6's check covers it.
- **F31.** A withdrawn row names an ID that no earlier fragment on the
  branch names (a typo, or an ID from another branch). Under R6: the
  assembly refuses, naming the ID, rather than ignore it, so a row the
  session meant to withdraw isn't left added, changed or removed unseen;
  the session fixes or deletes that fragment.
  - *Check:* R6's check covers it.
- **F32.** A maintainer merges a pull request on GitHub themselves,
  outside the coordinating session (amendment, 2026-12-11; T180). Under
  R15: this is out of the norm, an exception the workflow doesn't plan
  for; the maintainer runs the fragment script's `verify` first (the
  decision on `verify`). The merge takes no lock, so an attempt of the
  coordinating session's under way at that moment finds its branch
  behind `main`, which GitHub's ruleset refuses to merge ("What it
  relies on"): the attempt stops for a reason it knows, and the lock is
  released, as R15 says. The pull request merged on GitHub is then
  merged like any other for R10, whose checks don't ask who merged it.
  - *Check:* R15's check covers it.
- **F33.** The state root is missing (never made, moved or renamed with
  the checkout, or a different clone's), or can't be read. Under R4:
  every script that needs it stops with its "couldn't look" status,
  naming the path it looked for, and makes nothing, so a session never
  starts afresh on an empty state that hides the real one; the session
  tells the coordinating session, which tells the maintainer. Only the
  command that makes the state root makes it, and it refuses when the
  folder is already there. The watcher (R11) goes on for the
  coordinating session's own files in the main checkout's
  `.claude/state/`, and prints "couldn't look" for the state root
  each minute until it is there (amendment, 2026-12-11; T184).
  - *Check:* R4's check covers it.
- **F34.** A pull request's session, in its worktree, goes to change a
  file in the main checkout's `.claude/` (its state where it used to
  be, or the coordinating session's files) with its Edit or Write tool,
  and the desktop app's hook refuses it. Under R4: nothing a pull
  request's session writes is there. A refused write is never made
  another way (a shell command reaching the same file works around the
  hook, which CLAUDE.md forbids); the session stops and tells the
  coordinating session (amendment, 2026-12-11; T184).
  - *Check:* CLAUDE.md's "Claude Code sessions" says a hook is never
    worked around; the session brief says where its state goes. Seen
    after the merge, when a pull request is worked in a worktree,
    recorded in the build's changelog entry.
- **F35.** The build's own pull request, worked in the main checkout
  before the state root exists, runs the setup check or the backup,
  and its new copies meet the missing state root (F33). Under Rollout
  and rollback: until the build merges, both are run as they stood
  before the build: the setup check as `main` has it, and the backup
  tool, which git ignores and so has no copy on `main`, from a copy
  the build takes before it first edits the tool. After the merge the
  state root, and the backup's new destination, are made first,
  before any backup or setup check (amendment, 2026-12-11; T184).
  - *Check:* the build's pull request records each setup check and
    backup it ran, with the copy it ran and a pass: the setup check
    by `origin/main`'s commit, the backup tool's copy by its SHA-256;
    after the merge, the coordinating session's log shows the state
    root and the backup's new destination made before the first
    backup. Seen during and after the build, recorded in its changelog
    entry.
- **F36.** A pull request's session, in a permission mode other than
  the coordinating session's, is asked before, or refused, a write to
  the state root (R2). It stops, tells the coordinating session, and
  writes the state nowhere else: not in its worktree, and not by
  another tool or route (amendment, 2026-12-11; T184).
  - *Check:* `docs/sessions/pull-request-session.md` and CLAUDE.md's
    "Several pull requests at once" say so. Read in the build.

## Threat model

Honest mistakes by one maintainer and the Claude Code sessions working
for them, on one computer: two sessions writing one file, a fragment
left unassembled, a worktree removed with work in it, an ID taken twice,
a pull request merged on an approval its last push made stale. Not a
determined insider, and not several people's computers: the counter and
the state folders are local, and the assembly's refusal of an ID `main`
already has is the guard that reaches past one computer. The script's
own commits are changed only by the script: one reverted, amended or
renamed by hand, or its subject given by hand to a commit that touches
only the files it may touch, is out of scope beyond what F30 and R6's
refusals catch.

The amendment of 2026-12-11 (T184, T180) adds, within the same honest
mistakes on one computer: a session writing state where another can't
see it, or where the app's hook refuses it (F34); the state root
missing, or replaced by an empty one (F33); the backup leaving the
state root out; a merge lock left behind by the move (Rollout and
rollback); and a maintainer's merge on GitHub treated as the normal
path (F32).

## Principles and rules touched

None of the website's principles: nothing under `src/` changes. Rules
touched: CLAUDE.md's "Keeping state on local disk" (R4, R5), "Tracking
work" (R6, R7, R8), "Dividing the work" (R2, R3, R9, R11, R12), the
ground rules "Merging" (R6, R14, R15, F6), "Let the maintainer watch anything
long" (R11) and "Record every lesson learned" (R9's lesson conflicts), and "Reviewing a
pull request", One round, step 1 (R3: the hold is per worktree);
`docs/this-repository.md`'s Branch names, Merging, the local backup,
"At the start of every pull request" and Keeping state (R1, R2, R4,
R10, R14, R15); the pull request template's "Before approval" note (R6);
spec 0004's R7 (R11) and spec 0011's R5 and R6 (R11). The amendment
of 2026-12-11 (T184, T180) also touches CLAUDE.md's "A weakness that
isn't fixed" and "A spec about a weakness that isn't fixed" (the
details file's place, R4), "Claude Code sessions" (the auto-memory
folder's place, R4, and not working around a hook, F34) and the ground
rule "Merging" (a merge on GitHub as the exception, R15, F32); spec
0001's R5, spec 0002's R4 and R5, spec 0005's R3 and spec 0012's R6
(their pointers to R4); and `docs/specs/TEMPLATE.md` (a sample's
place, R4).

## Design

How the pieces fit, as far as the requirements need; ADR 0023 (proposed
here) records the choices and the options weighed.

- The coordinating session runs in the main checkout, on `main`. For
  each pull request it starts a session with the app's own worktree,
  and a brief naming the branch name to take, the state folder and any
  carry-over. The new session renames its branch and resets it onto
  `origin/main` (R1), then works as CLAUDE.md describes a main session
  today, inside its worktree, with its state folder in the state root
  beside the main checkout (R4).
- Fragments: `changes/<branch description>/changelog.md` (the date and
  the entry, as it will stand in CHANGELOG.md) and
  `changes/<branch description>/todo.md` (rows to add, in full; rows to
  change, each as `main` has it and as it is to be; rows to remove,
  each by its ID and as `main` has it; rows withdrawn, each by its ID alone). One tracked
  script, in `scripts/`, with tests, assembles them, verifies that none
  are left, hands out IDs, writes the shared
  state files under its lock, checks an approval across a merge of
  `main`, and checks a worktree before its removal (R5, R6, R7, R10,
  R14); the builder may split it.
- The watcher is spec 0011's R6 script, amended (R11): it reads every
  open pull request in `pull-requests.tsv`, rather than one watch list.
- Spec 0004's R7, which says what the main session watches and reports,
  is amended to say the watcher does it for every pull request.
- Each pull request's session deletes its worktree's copies of
  `.claude/state/` and `.claude/tools/` first (R4).
- The local backup (`.claude/tools/backup-to-icloud.sh`, which git
  ignores) leaves out `.claude/worktrees/` and copies the state root
  (R4) to a sibling of its copy of the main checkout, in a run of its
  own, so neither run's deletions reach the other's copy; the merge
  check
  (`.claude/tools/merge-check.sh`) runs the fragment script's `verify`.

ADRs it relies on: 0007 (forks do the work; each pull request session
still forks), 0014 (squash merges through pull requests), 0015 (review
rounds), 0021 (related items together). It creates ADR 0023. ADR 0014
says a squash merge needs no force-push; that is unchanged, as the drop
(R6) force-pushes a pull request's own branch, never `main`, and only
under CLAUDE.md's ground rule "Force-pushing". Spec 0005 brings a branch
behind `main` up to date by merging `main`, with no force-push; the drop
does the same after its reset, and its force-push comes from the reset.

## What it relies on

- **git worktree, Apple Git 2.54.0 (Apple Git-157).** A new worktree
  holds only the tracked files (of `.claude/`, only `.claude/skills/`);
  `remove` refuses modified or untracked files (untracked ones only
  while `status.showUntrackedFiles` isn't `no`, F1) and a locked
  worktree, deletes ignored files without a word, and doesn't look at
  unpushed commits; a branch checked out in one worktree can't be checked out in
  another, nor deleted; `rev-parse --git-common-dir` in a worktree gives
  the main checkout's `.git`; branch refs and the stash are shared by
  every worktree (a commit to `main` in the main checkout changed `git
  diff main...HEAD` in a worktree at once, and a stash made in a
  worktree was listed in the main checkout: the builder check of spec
  0004's amendment, 2026-12-10). Relied on by R1, R3, R4, R10, F1 to F3.
  Evidence, 2026-12-10: runs in a throwaway repository under the
  scratch folder, each command with its output and exit status
  recorded in the sample
  `.claude/state/t173/samples/git-worktree-runs.md` (spec 0008, R2);
  the `status.showUntrackedFiles` case, CLAUDE.md's git lesson on it
  (2026-12-10, in throwaway repositories), and the removal check's test
  of it (`scripts/tests/test_pr_state.py`). The app's copied files' modification times aren't relied on: R10
  refuses any copy still there (R4 deletes it).
- **The desktop app's session worktrees.** It makes a new session's
  worktree at `<repo>/.claude/worktrees/<name>` by default (its
  "Worktree location" setting), on a branch `claude/<name>` (the
  account's branch prefix, adding a suffix to any slug it is given), cut
  from the session's base branch, an existing local branch; it copies
  the main checkout's ignored `.claude/` content into it (`state/`,
  `tools/`, `settings.local.json`, `.DS_Store`), but no other ignored
  file (not `.github/a11y/node_modules/`, `__pycache__/` or the top
  `.DS_Store`), with nothing in the repository or its settings asking
  for it; plain `git worktree add` copies none. Archiving a session is
  described as cleaning up its worktree ("files Git doesn't track can be
  deleted"), but archiving one session left its worktree, HEAD
  detached, and its branch in place. Relied on by R1, R2, R4, R10, F17,
  F21, F23, F24. Evidence, 2026-12-10: the app's settings as its
  settings tool reported them; its session tool's description of
  `branch_name` and `source_branch`; and a throwaway session the app
  started in a worktree, whose worktree's path, branch, base and copied
  files the main session read (`session.md`'s copy matched the main
  checkout's byte for byte at that moment), and which, once archived,
  left its worktree and branch for `git worktree remove` and `git branch
  -d` to remove (each exit 0; that branch had no commits of its own).
- **The desktop app's hook on a worktree session's writes.** In a
  session the app runs in a worktree it made, a `PreToolUse` hook of
  the app's refuses the Edit and Write tools on a file in the main
  checkout's `.claude/` ("is in the base repo's shared .claude/
  directory. Edit the worktree's own .claude/ instead, or run that
  change from a non-worktree session"), while Write in the worktree's
  own `.claude/` and in a folder outside any checkout works; the hook
  acts on those tools, not on shell commands. Relied on by R4, F34.
  Evidence, 2026-12-11, Claude Code 2.1.341: the session started for
  T176 was refused on its work file; a probe session the coordinating
  session started repeated the refusal and wrote to its worktree's
  `.claude/` and to `~/src/austinareafirewise/website-state/`, each
  with the tool's own text recorded (CLAUDE.md's lesson on it); the
  session started for T180 wrote to the main checkout's `.claude/`
  through shell commands without being refused; a second probe
  session's Write of a memory note to the main checkout's
  `.claude/state/memory/`, its `autoMemoryDirectory`, was refused by
  the same hook (2026-12-11). Every one of these sessions ran in auto
  mode, the mode the coordinating session ran in, which a session it
  starts takes by default (the app's session list gave each one's
  `permissionMode` as `auto`); so the write to the state root with no
  question asked is shown for auto mode only, and R2 starts each pull
  request's session in the coordinating session's mode.
- **The app's file pane opens files in a session's folders.** It opens
  only files inside a session's folders: its working directory and any
  folder added to the session. So a pull request's progress table in
  the state root opens there once the maintainer adds the state root to
  the coordinating session. Relied on by R4. Evidence, 2026-12-11: the
  desktop app's own guidance to a session in its Code tab, read as
  text ("The app's file pane opens only files inside this session's
  folders (the working directory and any directory added to the
  session)").
- **The app's archive tool asks and can refuse.** It asks the user to
  approve each call, except in auto mode and bypass permissions mode;
  it doesn't archive a session that is still working or pinned, nor,
  unless the user allowed the call on the app's own card (or in bypass
  permissions mode), one that is open on screen or running a command in
  its Terminal. Relied on by R10, F29. Evidence: the tool's own
  description, read 2026-12-10.
- **`git branch -d` after a squash merge.** A squash-merged branch is
  never part of `main`: `-d` deletes it, exit 0 with a warning, only
  while its upstream, the remote-tracking ref it is set to follow,
  still contains its head (points at it, or at a later commit); a ref
  of the same name that isn't its upstream (a branch pushed without
  `-u`) doesn't count, and `-d` exits 1, "not fully merged", as it does
  once that ref is gone (`git push --delete` and `git fetch --prune`
  remove it); `-D` deletes it either way. Relied on by R10. Evidence,
  2026-12-10: reproduced in throwaway repositories, Apple Git 2.54.0
  (review round 1, #50's checks of facts, and the main session);
  CLAUDE.md's git lesson on it.
- **Git keeps a commit's subject as written.** `git log -1
  --format=%s <commit>` prints the subject the script gave the commit,
  and `git rev-list --first-parent` lists a merge of `main` by the
  merge commit alone, whose subject git writes ("Merge …") unless one
  is given by hand (`git merge -m`), which is why F30 refuses a merge
  with either subject. `%s` is the message's whole first paragraph,
  joined into one line, so a message with a second line and no blank
  line before it isn't matched; and `git diff-tree --name-only` shows
  nothing for a merge, so the files a commit touches are taken against
  its first parent (CLAUDE.md's git lessons). Relied on by R6, F30.
  Evidence, 2026-12-10: the build of this spec's fragment script finds
  both kinds of commit by subject, and its tests of a take-out, a merge
  of `main` and two assemblies pass (31 tests, exit 0, on the build's
  branch).
- **Dropping a whole assembly or take-out restores the branch.** With
  the branch reset to the commit's parent, its files and first-parent
  history are as they were before the script made it, so the assembly
  or take-out run again, and a merge of `main` made again after it,
  give what they gave before, whoever made the dropped commit. A rebase
  that drops it instead (`git rebase --onto <c>^ <c>`) flattens a later
  merge of `main`, which is then no longer an ancestor of the branch
  (review round 5, reproduced), so R6's drop resets and redoes. Relied
  on by R6's drop, F30. Evidence, 2026-12-10: with the build's fragment
  script and its tests' harness, in throwaway repositories (Apple Git
  2.54.0): an assembly, then a take-out amended to touch another file,
  then a merge of a `main` that had gained its own entry for the same
  date and a row; reset to the assembly, a take-out alone, the merge
  made again (exit 0, no conflict) and an assembly (exit 0) gave
  CHANGELOG.md and TODO.md byte for byte as a run with no amendment
  (assembly, take-out, merge, assembly), both entries and both rows in
  place; with no merge after it, a take-out amended the same way, reset
  to the assembly and run again, gave the same files as the first
  take-out, and an amended assembly, dropped with a later commit kept
  and assembled again, the same as the first assembly, exit 0.
- **gh 2.103.3's `pr merge --delete-branch` in a worktree.** Run in the
  linked worktree holding the head branch, it skips deleting the local
  branch, with a warning, and goes on. Relied on by R10, F13. Evidence,
  2026-12-10: `pkg/cmd/pr/merge/merge.go` at v2.103.3, lines 398 to 490,
  read as source, not run.
- **`mkdir` makes a folder for one caller only.** Of two processes
  making the same folder, one succeeds and the other fails, so a folder
  serves as a lock. Relied on by R5, R15. Evidence: CLAUDE.md's lesson
  "Two writers lose rows unless they take a lock" (2026-12-09).
- **GitHub's ruleset for `main`.** Required checks are strict: a branch
  must be up to date with `main` to merge. A pull request needs no
  approving review, so a maintainer can merge one on GitHub, and only
  by squashing; no one bypasses the ruleset. Relied on by R6, R15, F6,
  F32. Evidence, 2026-12-10: `gh api
  repos/<owner>/<repo>/rulesets/28977416`,
  `strict_required_status_checks_policy: true`; 2026-12-11, the same
  call: `required_approving_review_count: 0`, `allowed_merge_methods:
  ["squash"]`, `bypass_actors: []`.
- **Claude Code's auto-memory in a worktree.** From Claude Code 2.1.211
  a worktree reads its local settings from the main checkout's
  `.claude/settings.local.json`, so every session shares one memory
  folder. Relied on by R4. Evidence: Claude Code's settings
  documentation (code.claude.com, read 2026-12-07, as spec 0002's R4
  records); and seen on 2026-12-10 in a throwaway session the app
  started in a worktree, as the maintainer asked: its memory folder was
  the main checkout's `.claude/state/memory/`, and it loaded MEMORY.md
  from there, while CLAUDE.md and `docs/this-repository.md` came from
  the worktree's own copies (the session's report). The setting is
  shared; since the amendment of 2026-12-11 (T184) the folder it
  names is the state root's `memory/` (R4).
- **`git rev-parse --git-common-dir`.** It gives a relative path in the
  main checkout (`.git` at the top, `../.git` from a folder below) and
  an absolute one in a linked worktree; `--path-format=absolute` gives
  an absolute path in both. Relied on by R4, F10. Evidence, 2026-12-10:
  run in the main checkout, in `docs/` and in a throwaway worktree
  (Apple Git 2.54.0).

## Files and documents affected

- This spec, ADR 0023, and both folders' `README.md` indexes.
- Spec 0004 (R7) and spec 0011 (R5, R6, and its decisions): amended in
  this pull request, with pointers to this spec.
- CLAUDE.md: "Keeping state on local disk", "Tracking work: TODO.md and
  CHANGELOG.md", "Dividing the work", the ground rules "Merging", "Let
  the maintainer watch anything long" and "Record every lesson learned"
  (R9's lesson conflicts, and where a lesson waiting under a hold is
  noted, spec 0004's R5), "Reviewing a pull request" (step 1's hold), and the lessons about
  watchers that name one ticker.
- `docs/this-repository.md`: Branch names (the rename in the worktree),
  Merging (the assembly before approval, R14, `verify` in the merge
  check, the merge command run in the worktree by the coordinating
  session, under the merge lock, R15), the local backup (its
  exclusion of `.claude/worktrees/`), "At the start of every pull
  request", Keeping state.
- `.github/pull_request_template.md`: its "Before approval" note, which
  says CHANGELOG.md and TODO.md change "in the change itself"; with
  fragments they change through the assembly, before approval.
- `docs/08-making-changes.md`: how a change is made.
- `docs/reviewing/` briefs (code review, spec review, ADR review, check
  of facts, builder check, lessons review): their base and head named
  as commits (R3).
- `docs/lessons-evidence.md`: rows for any rule CLAUDE.md gains.
- TODO.md: T173 and T119 removed when built; T147 widened to build R11.
- New in the build: the fragment script (assembly, `verify`, `drop`,
  IDs, shared state files, the approval check, the removal check, the
  merge lock) and its tests in `scripts/`. No `changes/` folder is
  added to `main`.
- `.github/scripts/scanner-pins.py`: unchanged (R6 accepts a hold that
  shows stale until the assembly).
- `.claude/tools/backup-to-icloud.sh` (leaves out `.claude/worktrees/`)
  and `.claude/tools/merge-check.sh` (runs `verify`), which git ignores:
  changed in the build and recorded in `session.md`.
- Amendment, 2026-12-11 (T180 to T183): this spec and its row in
  `docs/specs/README.md`; its build changes CLAUDE.md's ground rule
  "Merging" and the passage of `docs/08-making-changes.md` on merging a
  pull request yourself, so that a maintainer's merge on GitHub reads
  as the exception R15 makes it, and `docs/lessons-evidence.md`'s row
  for that rule, which names R15.
- Amendment, 2026-12-11 (T184): this spec (R2, R4, R5, R7, R15, F9, F23,
  F33 to F36, the Design and "What it relies on"), pointers to R4's
  state root in spec 0004 (R5's hold, and "What it relies on") and
  spec 0011 (a decision, R5, R6, F27 and its files), spec 0002 (R4
  and R5: the memory folder's place), spec 0012 (R6: the memory folder
  the review reads), spec 0001 (R5) and spec 0005 (R3) (the details
  file's place),
  and `docs/specs/TEMPLATE.md` (the samples' and the details file's
  places); its build
  changes `scripts/pr-state.py` (finding the state root, the command
  that makes it and the one that moves the shared files and the memory
  folder), `scripts/setup-claude-memory.py` and
  `scripts/check-claude-setup.py` (the `autoMemoryDirectory` they write
  and check) and their tests, and `scripts/progress.py` and its tests
  (`scripts/fragments.py` reads no shared state, and doesn't change);
  CLAUDE.md's "Keeping
  state on local disk", "A weakness that isn't fixed" and "A spec about
  a weakness that isn't fixed" (the details file), and the rules that
  name `.claude/state/pull-requests.tsv`, the state folder, the memory
  folder or the merge lock's place; `docs/this-repository.md`'s
  "Keeping state on local disk", Merging and the local backup;
  CLAUDE.md's "Several pull requests at once" and
  `docs/sessions/pull-request-session.md` (R2's permission mode, and
  F36's stop on a write to the state root asked or refused);
  `docs/sessions/pull-request-session.md`, the briefs in
  `docs/reviewing/` and `docs/08-making-changes.md`, which name a pull
  request's state folder in the main checkout, and the four briefs that
  name the details file (code review, spec review, builder check, check
  of facts) (R13); `docs/claude-code-setup.md`'s "The maintainer's own
  settings" (its auto-memory bullet, which names the folder's place);
  `docs/lessons-evidence.md` (the row "Keeping state on local disk,
  With several pull requests at once", which names R4's state in the
  main checkout, and rows for the rules F33 and F34 bring); and the
  local backup in `.claude/tools/`, which git ignores: it copies the
  state root to its sibling destination, and, since the build changes
  it, two flaws found in review are fixed with it: its `rsync | grep
  || true` under `pipefail` hides an rsync failure, and its check that
  the checkout is clean must force untracked files to show (CLAUDE.md's
  lesson on `status.showUntrackedFiles`). The merge check doesn't
  change.

## Test plan

Each script requirement has unittest tests run as the repository's other
script tests are (`python3 -m unittest discover -s scripts/tests`), each
seen to fail on the code before it: R4's main checkout and state root
found from a worktree, from the main checkout and from a folder below
the top, a missing state root refused with nothing made, the command
that makes it with `pull-requests.tsv`'s header, a state root with no
`pull-requests.tsv` listing nothing, the command that moves the shared
files, the memory folder and the details files (a target
`pull-requests.tsv` holding only the header accepted), and its
refusals, each moving nothing: a target with rows, a counter, a
`memory/` or `specs/` with content, a source it can't read, a pull
request open, and the lock held, the memory scripts' state root (a
memory folder outside every
checkout accepted without `git check-ignore`, a missing state root
refused with nothing made, and at most `memory/` made), the watcher
with no state root, and its deletion of the stale
copies refused in the main checkout and below its top; R5's two writers
at once and a line of the wrong shape; R6's two branches merged one
after the other, a changed row whose base differs, an added row sorted
into place, a take-out, a merge of `main` and a re-run keeping `main`'s
new entry and row, a fix assembled after the first assembly, a direct
prose edit and a direct edit made after the first assembly, a
conflicting direct edit stopped, the refusals on a branch behind
`origin/main` and of a hand-edited assembled entry, a date's heading
added and taken out again, a take-out alone followed by a merge of
`main` and two assemblies, a row moved by the sort and put back by the
take-out, a fragment deleted by hand not applied again, a later
fragment of another kind and a withdrawn row, each refusal with its
message and its clearing step shown to clear it (an ID `origin/main`
holds, in `changes/` and already assembled; a withdrawn row with
nothing to cancel, F31; an entry and a row already in place after a
take-out reverted by hand, and an assembled entry edited by hand; F30's
commits, one given either subject by hand, a merge given either, and
an amended assembly and take-out, and an amended take-out with a
merge of `main` after it, each cleared by the drop), `drop`'s two
refusals and the dropped commit's own change and a later hand commit
both made again, and `verify`; R7's two requests at once and the
counter behind `main`; R5's line added and removed; R10's refusals, a
leftover `.claude/state/` copy among them, and its pass, its
squash-merged branch and a closed pull request's branch; R11's two pull
requests, the one with nothing running, the missing folder, and the
second watcher refused; R14's unchanged and changed cases, a change on
`main` elsewhere in a file the pull request changes, a date's heading
brought by `main`, and a lost direct edit; R15's second take, release by
the holder and by another, release after an attempt that stopped for a
known reason, the lock left behind, a second merge held back, and the
lock taken by a pull request already up to date. A test that needs
worktrees makes them in a throwaway clone, run once from outside the
checkout (CLAUDE.md, "A test can pass only because of where it runs").
The rules (R1 to R3, R8, R9, R12, R13) are checked by reading CLAUDE.md,
`docs/this-repository.md`, the pull request template and the specs
against them, and by the build's search, recorded in a table.

## Rollout and rollback

Nothing is published and no setting changes: the worktrees go where the
app puts them by default. Until the build merges, the one-checkout rules
stand and no pull request is worked in a worktree. The build comes in
this order: the fragment script with `verify` and the merge check's
call to it; the approval and removal checks; the watcher (with T147's
build of spec 0011); then the rules. Rolled back by reverting the
build's pull requests and removing any worktrees (each about 615 MB
while the app's copy of the state folder is in it); fragments not yet
assembled on an open branch would then be assembled by hand.

The amendment of 2026-12-11 (T184) is rolled out so that nothing has to
read state from two places at once. Until its build has merged and the
state has moved, every pull request, that build included, is worked in
the main checkout, one at a time (R1's exception), with no line in
`pull-requests.tsv` and no merge lock. The build is merged that way;
its squash merge, run in the main checkout, also fast-forwards `main`
(CLAUDE.md's lesson on `gh pr merge --delete-branch`). While the build
is worked, before it merges, the build's pull request runs the setup
check and the backup as `main` has them, not its own new copies, which
would stop at the missing state root (F35): the setup check from a copy
of `origin/main`'s `scripts/check-claude-setup.py` taken with `git
show` into the pull request's state folder and run from there; and the
backup tool, which git ignores, so `main` has no copy of it, from a
copy the build takes into its state folder
(`.claude/state/<work>/backup-to-icloud.before.sh`) before it first
edits `.claude/tools/backup-to-icloud.sh`, run until the merge, with
the copy's SHA-256 recorded at each run. Then, with no pull request
open and no lock held, in this order: the coordinating session's first
step is to make the state root with the new command, and the backup's
new destination beside its website copy
(`…/Austin Area Firewise Alliance/website-state/`), before any backup
or setup check, since the new tool refuses a missing destination as the
old one does; it then moves the shared
files, the memory folder and the details files with the move command,
which reads the old `pull-requests.tsv` and the old lock's place and
refuses unless both say nothing is open and nothing held; runs
`scripts/setup-claude-memory.py`, so `autoMemoryDirectory`
names the state root's `memory/`; and restarts every running session,
so none keeps writing the old memory folder. Worktrees are used from
the next pull request started after that. Rolled back by moving the
shared files, the memory folder and the details files back to the main
checkout's `.claude/state/`, reverting the build, and running
`setup-claude-memory.py` from the reverted `main`, so
`autoMemoryDirectory` names the old folder again, then restarting the
sessions.

## Open questions

The maintainer answered the seven the draft left open on 2026-12-10
(the decisions above); the check of shared memory they asked for was
made the same day and is recorded under "What it relies on". The
amendment of 2026-12-11 (T184) left four, which the maintainer
answered the same day (the decisions above). None is open.

## Follow-ups

- T147: build spec 0011, with R11's changes to it.
