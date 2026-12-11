# Spec 0004: Record every surprise as a lesson, and do the work in forked agents

- **Status:** implemented
- **Asked for by:** the maintainer, 2026-12-08 (TODO.md, T112 during #25,
  T113 during #24)
- **Decisions** (each with who made it and when):
  - Anything a tool, script or service does that we didn't expect is a
    lesson, recorded in CLAUDE.md as soon as it is found, without waiting
    to be asked (the maintainer, 2026-12-08, during #25).
  - Work is done in agents forked with the session's full context:
    independent steps in parallel, and single-threaded work in a fork too
    where feasible, while the main session mostly watches them and reports
    their progress (the maintainer, 2026-12-08, during #24).
  - The main session checks running work about every 15 seconds and
    reports to the maintainer about once a minute (the maintainer,
    2026-12-08, after #24's checks of facts).
  - Answered by the maintainer on 2026-12-08, before the first review
    round, each as Claude recommended:
    - T112 and T113 are specified together, in this one spec.
    - T112 needs no ADR: it sharpens an existing rule, with no
      alternatives weighed; T113 gets ADR 0007.
    - "Before other work" means before the next step of the work starts;
      a command already running isn't interrupted.
    - A lesson includes what our own scripts do that we didn't expect,
      not only other people's tools and services.
    - Work of more than a few tool calls goes to a fork; quick things
      stay in the main session.
    - The maintainer may tell a session to do a step itself.
    - The 15-second and one-minute intervals become a rule in "Claude
      Code sessions"; the ground rule on watching long work points to it,
      and the two existing lessons stay as lessons.
    - A fork reports a lesson to the main session, which records and
      commits it.
    - The auto-memory notes are left as they are once this is built:
      they are working aids.
  - A report gives the time a piece of work has run as a clock reading
    (1:13, minutes and seconds), and an estimate of how long it will run
    in whole minutes (the maintainer, 2026-12-08, during this pull
    request).
- **Later decisions:**
  - 2026-12-08, in the pull request of spec 0005, with review rounds, as
    spec 0001's R8 asks of a change that alters requirements: what the
    main session watches shows the work's real state (R7; TODO.md, T117,
    the maintainer's request during #26), and the checkout isn't changed
    while a reviewer reads it (R1, R5; T118, from review of #27). This
    spec's status goes back to *approved* when that change merges, and to
    *implemented* when the pull request that builds spec 0005 merges.
  - While a fresh reviewer reads the checkout, any commit waits until
    its round ends, rather than each reviewer getting a clone of its own
    (the maintainer, 2026-12-08, before the first review round of that
    change, as Claude recommended).
  - 2026-12-09, in the pull request of spec 0008 (ADR 0019), with review
    rounds, as spec 0001's R8 asks of a change that alters requirements
    (the maintainer, after that pull request's review round 3): R3, R5,
    R6 and R7 point to spec 0008, whose builder check, run before a
    spec's first review round, is a fresh subagent like a reviewer: it
    keeps a fresh subagent, the checkout isn't changed while it reads,
    it is watched as a reviewer is, and its report ends with a
    "Lessons" heading. Spec 0008 holds those rules. This spec's status
    goes back to *approved* when that change merges, and to
    *implemented* when the pull request that builds spec 0008 merges.
  - 2026-12-09, in the pull request of spec 0012 (ADR 0022): R1 points to
    spec 0012 for which file a lesson goes in; and R5, R6 and R7 point
    to spec 0012, whose regular review of lessons is a fresh subagent
    like a reviewer: it keeps a fresh subagent, the checkout isn't
    changed while it reads, and it is watched as a reviewer is. Spec
    0012 holds those rules, as spec 0008 does for its builder check. No
    requirement here is added, removed or altered, so the status stays
    *implemented*.
  - 2026-12-10, in the pull request of spec 0013 (ADR 0023; TODO.md,
    T173 and T119), with review rounds, as spec 0001's R8 asks of a
    change that alters requirements: R5 says that, with several pull
    requests, a hold covers one pull request's worktree and a lesson
    noted under it goes in that pull request's work file; R7 says what
    watching and reporting
    mean when several pull requests are worked at once, each in a
    worktree and session of its own: one watcher on the computer, run
    from the main checkout, watches every pull request's work in that
    pull request's worktree and state folder, and prints a line a minute
    for each (spec 0013's R11). Spec 0013 holds the rules for worktrees;
    this spec's "What it relies on" and "Failure cases" cover what R5
    and R7 alter. This spec's status goes back to *approved* when that change
    merges, and to *implemented* when the pull request that builds spec
    0013 merges.
  - From the builder check of that amendment (Claude, 2026-12-10; open
    to review), each a call a builder could make without changing what
    gets built: the rules for worktrees hold whenever pull requests are
    worked in worktrees, which spec 0013's R1 makes always, not only
    when several are open; branch refs and the stash are shared by every
    worktree, so a hold covers a worktree's files, index and `HEAD`, and
    briefs pin commits (spec 0013's R3); a note a pull request's session
    can't commit reaches the coordinating session before the pull
    request is done (spec 0013's R8 and R10); a removed worktree gives
    "couldn't look" in its fork and reviewer rows only, with a test of
    its own (spec 0011's R6); the one watcher prints a line as soon as
    anything changes, as well as each minute, and shows the coordinating
    session's own work too; and the ground rule "Record every lesson
    learned", where it says a lesson waiting under a hold is noted in
    `session.md`, is brought into line with R5.

## Problem

CLAUDE.md asks for every lesson to be recorded "as soon as possible", but
doesn't say what counts as a lesson or what "as soon as possible" means
against the work in hand. On 2026-12-08 the maintainer had to ask whether
the tools' surprises found that day had been recorded yet. A rule that leaves the timing and the trigger to judgment lets a lesson
wait until a session is compacted or ends, and then it is lost.

CLAUDE.md also says nothing about how a session divides its work between
itself and its agents, except that review rounds and checks of facts use
fresh subagents. On 2026-12-08 the maintainer decided that work is done in
forked agents, with the main session watching them, and how often the main
session checks and reports; those decisions live today only in one
session's notes and one computer's auto-memory, which CLAUDE.md says are
working aids, not records.

## Goals

- **G1.** A behaviour nobody expected is recorded as a lesson before the
  work moves on, in every session, without the maintainer asking.
- **G2.** Every session divides its work the same way: forks do it, the
  main session watches, checks often and reports, and nothing two agents
  could both change is left to both.
- **G3.** Both rules are in CLAUDE.md, with the reasons, so they don't
  depend on one session's memory.

## Non-goals

- Changing how review rounds and checks of facts are run: they keep fresh
  subagents, not forks (CLAUDE.md, "Reviewing a pull request", step 1).
- Changing what a lesson must look like (written as the general rule, in
  its topic) or the rule that a lesson describing a weakness that isn't
  fixed waits until it is.
- A script that checks lessons are recorded, or that a session used forks:
  neither can be told from the repository alone.

## Requirements

- **R1. What a lesson is, and when it is recorded.** CLAUDE.md's ground
  rule "Record every lesson learned" says that anything a tool, script or
  service does that we didn't expect — ours or anyone else's, found by
  us, a reviewer or a security tool — is a lesson, and that it is
  recorded as soon as it is found, before the main session's next step
  and without waiting to be asked; one an agent finds reaches the main
  session as R3 says. One that someone else reports (a reviewer, an
  agent) is reproduced first, as every finding is (step 5). It goes by
  the routes the ground rule, "Nothing waits outside the repository" and
  "When to stop" already give, which this spec doesn't change, except
  while a fork holds CLAUDE.md or a reviewer reads the checkout, when R5
  says where it waits. The
  exception for a weakness that isn't fixed stays. Which file a lesson
  goes in, CLAUDE.md or the repository's file it imports, is set by spec
  0012 (ADR 0022); "CLAUDE.md" in R1 to R3 means whichever of the two
  that spec places it in.
  - *Check:* the ground rule says the new parts and points to those
    routes, and to R5's part for a fork's hold and a reviewer's round,
    rather than restating
    them; steps 5 and 8, "When to stop" and
    "Nothing waits outside the repository" agree with it; the words "as
    soon as possible" no longer appear in it or in the opening of
    "Lessons learned"; the exception is still there. Seen in the repository as the pull request that builds it leaves it.
- **R2. One wording.** The opening of "Lessons learned" says the same as
  R1 in brief, pointing to the ground rule, rather than wording the rule a
  second way.
  - *Check:* read both; they agree, and only the ground rule gives the
    rule in full.
- **R3. Lessons an agent finds.** An agent that meets such a behaviour
  says so in its report, under a heading of its own ("Lessons"), and
  doesn't edit CLAUDE.md itself; the main session records it as R1 says.
  A fork that finds one partway through its work also notes it in its
  state file at once and carries on, and the main session records it at
  its next check of that file (R7), before starting its own next step.
  For a reviewer the report is the only channel, as the author doesn't
  read a reviewer's state file. "Reviewing a pull request", step 4, names
  the "Lessons" list beside the "Elsewhere in the repository" list as
  outside a round's cap of five, and says a lesson is a behaviour nobody
  expected, never a finding against the pull request; the brief
  templates in `docs/reviewing/` and its README follow step 4. Spec
  0008's builder-check brief asks for a "Lessons" heading too (its R1).
  - *Check:* CLAUDE.md says so, where it describes agents (R4) and in
    step 4; each of `spec-review.md`, `adr-review.md`, `code-review.md`
    and `fact-check.md` asks for a "Lessons" heading, and the templates
    and README agree with step 4.
- **R4. Forks do the work.** "Claude Code sessions" gains a part on
  dividing the work, saying: work of more than a few tool calls, except
  what R6 keeps for fresh subagents, is done in agents forked with the
  session's full context; independent steps run in
  parallel forks; and the main session mostly watches them and reports
  their progress. Quick things (a question, a read, a single edit) stay in
  the main session, and the maintainer may tell a session to do something
  itself.
  - *Check:* the part says each of these.
- **R5. What stays with one agent.** The same part says that commits and
  pushes stay with the main session, and that a file two agents could both
  change is given to one of them, the main session counting as one: while
  a fork holds a file, the main session doesn't change it, and a lesson
  meant for CLAUDE.md while a fork holds it is noted in
  `.claude/state/session.md` and committed once the fork is done. Git
  commands that change the checkout's working tree, index or current
  branch (switching branches, `stash`, `restore`, `reset` and the like)
  stay with the main session too: a fork that needs one asks the main
  session to run it. A throwaway clone under the scratch folder, which no
  one else uses, is outside this rule. While a fresh reviewer reads the
  checkout (a review round or a check of facts), no one changes it: no
  commit, no edit to a tracked file, and none of those git commands;
  files under `.claude/state/`, which git ignores, are outside this. The
  same holds while spec 0008's builder check reads it (its R1), and
  while spec 0012's regular review of lessons reads it (its R6). A
  lesson or TODO.md item found
  meanwhile is noted in `.claude/state/session.md` and committed once
  the round ends, as under a fork's hold. When pull requests are worked
  in worktrees (spec 0013; added 2026-12-10), each pull request's
  session is its main session and "the checkout" is its worktree (spec
  0013's R3): a hold covers that worktree's files, index and `HEAD`
  only, branch refs and the stash being shared by every worktree (spec
  0013's R3 says what follows from that), and a lesson or item noted
  while it holds is noted in that pull request's work file, in its
  state folder in the state root beside the main checkout (spec 0013's
  R4; in the main checkout's `.claude/state/` until 2026-12-11), rather
  than in
  `session.md`; one it can't commit reaches the coordinating session as
  spec 0013's R8 says. The ground rule "Record every lesson learned",
  where it names `session.md` for a lesson waiting under a hold, points
  to this part.
  - *Check:* the part says each of these, the git commands and the
    reviewer's round included, and, since 2026-12-10, what they mean
    with worktrees; and the ground rule "Record every lesson learned"
    points to it. Seen in the repository as the pull request that builds it leaves it.
- **R6. What fresh subagents keep.** The same part says that review
  rounds and checks of facts are not forked, pointing to "Reviewing a pull
  request", step 1, rather than restating its rule, and that reading a
  large third-party copy in full stays with fresh subagents too, where a
  small, independent context is the point. Spec 0008's builder check,
  before a spec's first review round, stays with a fresh subagent too
  (its R1), as does spec 0012's regular review of lessons (its R6).
  - *Check:* the part says both and points to step 1; step 1 is
    unchanged.
- **R7. How often to watch, what to show, and when to report.** The
  same part says that the main session checks running work about every
  15 seconds, and that what it reports shows the work's real state:
  - a fork: its diff so far (files, lines added and removed) and the
    last step its state file records;
  - a fresh reviewer: that it is still running, the time so far, its
    state file's length in lines and bytes and how long since it last
    wrote, how many scratch files it has made, whether the checkout has
    changed, and whether the pull request's head has moved; never what
    its state file says ("Keeping state on local disk"; spec 0014's R13
    lets the watcher test its last line for the end marker, showing
    nothing of it; added 2026-12-11); spec 0008's
    builder check is watched the same way (its R1), and so is spec
    0012's regular review of lessons (its R6);
  - a command: the last lines of its log;
  - CI: each check's result as it finishes.

  It reports to the maintainer about once a minute, with an estimate at
  the start. A report gives the time so far as a clock reading (1:13) and
  an estimate in whole minutes.

  When pull requests are worked in worktrees (spec 0013), "the main
  session" in this requirement is each pull request's own session, and
  "the checkout" is that pull request's worktree (spec 0013's R3): a
  fork's diff is taken in its pull request's worktree, a reviewer's
  "whether the checkout has changed" and "whether the pull request's
  head has moved" are about its own pull request's worktree and branch,
  and each session reports about its own work. One watcher on the
  computer, run from the main checkout by the coordinating session,
  shows all of it, a line a minute for each open pull request whether or
  not anything changed, a line as soon as anything it watches changes,
  and a line for the coordinating session's own work, which is watched
  and reported like any session's, as spec 0013's R11 and spec 0011's
  R6 say; a
  session's report to the maintainer is no longer the only place its
  work's state can be seen while it is busy with another step (T119). The ground rule "Let the maintainer watch
  anything long" points to it. The lessons that taught these ("Don't leave
  the maintainer waiting blind", "Watch running work more often than you
  report it") stay as lessons, and where they name "a subagent's state
  file" they are brought into line with this; where "Don't leave the
  maintainer waiting blind" lists what is passed on while work runs, the
  list gives way to a pointer to "Dividing the work".
  - *Check:* the part says so, each kind of work's list and the time
    formats included; the ground rule points to it; no other place in
    CLAUDE.md gives a different interval, format or list, or has the
    main session read a reviewer's state file; and, since 2026-12-10,
    the part says what each item means with worktrees, and that
    one watcher shows every pull request's work and the coordinating
    session's, printing each change as well as a line a minute. Seen in the repository
    as the pull request that builds it leaves it (for the 2026-12-10
    change, the pull request that builds spec 0013).
- **R8. Forks keep state too.** "Keeping state on local disk", under
  "Agents do the same", says it covers forks: each fork's directive names
  its own state file, which it writes before it starts.
  - *Check:* the bullet names forks.
- **R9. Why, and what came before.** Each new or changed rule says what
  was done before and why it changed ("Keeping the documents right"):
  until the pull request that built spec 0004 (dated the day the text is
  written, as a changelog entry is), the rule said "as soon as possible"
  and named no trigger, and a session did most work itself, using agents
  mainly for review.
  - *Check:* the text says so, with that date.
- **R10. Documents in step.** `docs/claude-code-setup.md`'s row for the
  `fork` agent points to the new part of CLAUDE.md instead of to T113.
  TODO.md loses T112 and T113. The setup record's `general-purpose` row
  and TODO.md's T95, which give fresh subagents the reading of copies in
  full, already agree with R6 and are unchanged. No other document
  describes either rule: a search of the repository for "as soon as
  possible", "fork" and "subagent" finds nothing out of step.
  - *Check:* the row says so; the rows are gone; the `general-purpose`
    row and T95 agree with R6; the search, run and quoted, finds nothing
    out of step.
- **R11. A fork's work is checked.** The part on dividing the work (R4)
  says that the main session confirms what a fork reports before relying
  on it: a result the fork claims (tests pass, a search finds nothing) is
  confirmed from its state file, its log or a re-run, by exit code and
  output, before it is reported to the maintainer or committed.
  - *Check:* the part says so.

No requirement's check needs the merge to be seen: each is read in the
repository as the pull request leaves it.

## Failure cases

Added 2026-12-10, for what the change of that date alters in R5 and
R7.

- **F1.** A pull request's worktree has been removed while its line is
  still watched, so a fork's diff or a reviewer's checkout check can't
  be taken. Under R7, as spec 0013's F15 and spec 0011's R6 say: that
  pull request's fork and reviewer rows say "couldn't look", its other
  rows are added as usual, and the watcher goes on.
  - *Check:* spec 0011's R6 tests, with a removed worktree (its F30).
- **F2.** A pull request's session is busy with another step and sends
  the maintainer no report for several minutes. Under R7: the one
  watcher's line for that pull request still prints each minute.
  - *Check:* spec 0013's R11 check covers it.
- **F3.** A fresh reviewer reads one pull request's worktree while
  another pull request's session commits in its own. Under R5: the hold
  covers the first worktree only, so the other session's commit is
  allowed, and the reviewer's "whether the checkout has changed" looks
  at its own worktree alone (git reports each worktree's status apart);
  a ref it compares against may move meanwhile, which is why its brief
  names commits (spec 0013's R3).
  - *Check:* spec 0013's R3 check covers it.

## Threat model

None: these are rules for how work is done, not a safety check. They
guard against honest loss of what was learned or decided (a compaction, a
crash, a session that ends), not against anyone acting in bad faith.

## Principles and rules touched

None of "How the website is run". In CLAUDE.md: the ground rules "Record
every lesson learned" (R1) and "Let the maintainer watch anything long"
(R7); "Keeping state on local disk" (R8); "Claude Code sessions" (R3–R7,
R11); "Lessons learned", its opening (R2) and its two lessons on watching
long work (R7); "Nothing waits outside the repository" and "When to stop",
which R1 points to and doesn't change; "Reviewing a pull request", step 4
(R3), steps 5 and 8, brought into line with R1, and step 1, which is
pointed to and not changed (R6).

## Design

R1 and R2 sharpen a rule already in CLAUDE.md, with no option weighed
against another, so they need no ADR. R4–R8 and R11 are a rule for how we
work, chosen from real alternatives, and rest on ADR 0007, which this spec
creates.

## What it relies on

Added 2026-12-10, for what the change of that date alters in R5 and
R7.

- **Each worktree has its own files, index and `HEAD`, and shares the
  rest.** `git status`, `git diff` and `git rev-parse HEAD` run in a
  linked worktree report that worktree's files and branch, not the main
  checkout's, so a fork's diff and a reviewer's checks are taken in the
  pull request's own worktree; branch refs and the stash are shared
  with every other worktree. Evidence, 2026-12-10: run in a throwaway
  worktree (Apple Git 2.54.0); and the builder check of this amendment:
  a commit to `main` in the main checkout changed `git diff
  main...HEAD` in the worktree at once, and a stash made in the worktree
  was listed in the main checkout.
- **The watcher can find each pull request's worktree and state
  folder.** It reads them from `pull-requests.tsv` in the state root
  beside the main checkout (spec 0013's R4, R5 and R11; in the main
  checkout's `.claude/state/` until 2026-12-11). Evidence: spec 0013's
  design;
  seen once that spec is built.

## Files and documents affected

- `CLAUDE.md`: the sections named under Principles and rules touched.
- `docs/claude-code-setup.md`: the `fork` row (R10).
- `docs/reviewing/spec-review.md`, `adr-review.md`, `code-review.md`,
  `fact-check.md`, and `docs/reviewing/README.md`: the "Lessons" heading,
  as step 4 sets it (R3).
- `TODO.md`: T112 and T113 removed.
- `CHANGELOG.md`: the building pull request's entry.
- `docs/specs/README.md`, `docs/decisions/README.md`: this spec and ADR
  0007, and their status.
- Later, in the pull request of spec 0008: R3, R5, R6 and R7 point to
  it, with a later decision, and this spec's status goes back to
  *approved* (and to *implemented* when the pull request that builds
  spec 0008 merges).
- Outside the repository: the auto-memory notes that hold these rules
  today are working aids (CLAUDE.md, "Claude Code sessions") and are left
  as they are.

## Test plan

Each check above is a reading of the named text, made by the reviewer of
the building pull request; R10's search is run and its output quoted.

## Rollout and rollback

Changes only documents: nothing is published, and no setting or AWS
access is needed. It takes effect for every session that loads CLAUDE.md
after the merge. To undo it, revert the building pull request, and
supersede ADR 0007 with a new ADR.

## Open questions

None.

## Follow-ups

None.
