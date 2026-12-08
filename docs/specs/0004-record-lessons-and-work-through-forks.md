# Spec 0004: Record every surprise as a lesson, and do the work in forked agents

- **Status:** draft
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
  recorded as soon as it is found: before the next step of the work, and
  without waiting to be asked. One that someone else reports (a reviewer,
  an agent) is reproduced first, as "Reviewing a pull request", step 5,
  has every finding reproduced, and is recorded once it is; step 8 says
  the same. *Recorded* means a commit touching only CLAUDE.md on the pull
  request the lesson came from, made before the next step and pushed to
  that pull request before the maintainer is asked to approve it (one
  pushed after the last review round gets the check of facts "When to
  stop" requires). Where the ground rule says it can't go in yet (no pull
  request open, or after approval), or while a fork holds CLAUDE.md (R5),
  it is a note in `.claude/state/session.md` straight away, which goes in
  once it can: on the same pull request, as above, once the fork is done;
  otherwise as "Nothing waits outside the repository" says. The exception
  for a weakness that isn't fixed stays.
  - *Check:* the ground rule says all of this, that a lesson is pushed
    before approval is asked for included; steps 5 and 8 agree with it;
    the words "as soon as possible" no longer appear in it or in the
    opening of "Lessons learned"; the exception is still there.
- **R2. One wording.** The opening of "Lessons learned" says the same as
  R1 in brief, pointing to the ground rule, rather than wording the rule a
  second way.
  - *Check:* read both; they agree, and only the ground rule gives the
    rule in full.
- **R3. Lessons an agent finds.** An agent that meets such a behaviour
  says so in its report, under a heading of its own ("Lessons"), and the
  main session records it as R1 says; the agent doesn't edit CLAUDE.md
  itself. A fork that finds one partway through its work notes it in its
  state file at once and carries on; the main session, at its next check
  of that file (R7) and before it starts its own next step, reproduces and
  records it as R1 says; and the fork's report repeats it. For a reviewer
  the report is the only channel, as the author doesn't read a reviewer's
  state file ("Keeping state on local disk"), so each brief template in
  `docs/reviewing/` asks for that heading. The "Lessons" list is separate
  from a round's cap of five findings, as the "Elsewhere in the
  repository" list is, and a check of facts, which has no cap, lists
  lessons too; `docs/reviewing/README.md`, where it says what a round
  reports, says the same.
  - *Check:* CLAUDE.md says so, where it describes agents (R4), what
    happens to a lesson a fork notes partway through included; each of
    `spec-review.md`, `adr-review.md`, `code-review.md` and
    `fact-check.md` asks for a "Lessons" heading in the report, and each
    template with a cap says the list is outside it; the README says
    so.
- **R4. Forks do the work.** "Claude Code sessions" gains a part on
  dividing the work, saying: work of more than a few tool calls is done in
  agents forked with the session's full context; independent steps run in
  parallel forks; and the main session mostly watches them and reports
  their progress. Quick things (a question, a read, a single edit) stay in
  the main session, and the maintainer may tell a session to do something
  itself.
  - *Check:* the part says each of these.
- **R5. What stays with one agent.** The same part says that commits and
  pushes stay with the main session, and that a file two agents could both
  change is given to one of them, the main session counting as one: while
  a fork holds a file, the main session doesn't change it, and a lesson
  meant for CLAUDE.md while a fork holds it waits as R1 says, and is
  committed once the fork is done. Git commands that change the
  checkout's working tree, index or current branch (switching branches,
  `stash`, `restore`, `reset` and the like) stay with the main session
  too: a fork that needs one asks the main session to run it. A
  throwaway clone under the scratch folder, which no one else uses, is
  outside this rule.
  - *Check:* the part says each of these, the git commands included.
- **R6. Fresh reviewers stay fresh.** The same part says that review
  rounds and checks of facts are not forked, pointing to "Reviewing a pull
  request", step 1, rather than restating its rule.
  - *Check:* the part says so and points there; step 1 is unchanged.
- **R7. How often to watch and report.** The same part says that the main
  session checks running work (a fork's state file, a command's log, CI's
  status) about every 15 seconds; for a fresh reviewer it checks only that
  the reviewer is still running, the time so far and the length of its
  state file, never what the file says ("Keeping state on local disk"),
  and reports to the maintainer about once a minute, with an estimate at
  the start. A report gives the time so far as a clock reading (1:13) and
  an estimate in whole minutes. The ground rule "Let the maintainer watch
  anything long" points to it. The lessons that taught these ("Don't leave
  the maintainer waiting blind", "Watch running work more often than you
  report it") stay as lessons, and where they name "a subagent's state
  file" they are brought into line with this.
  - *Check:* the part says so, the time formats included; the ground
    rule points to it; no other place in CLAUDE.md gives a different
    interval or format, or has the main session read a reviewer's state
    file.
- **R8. Forks keep state too.** "Keeping state on local disk", under
  "Agents do the same", says it covers forks: each fork's directive names
  its own state file, which it writes before it starts.
  - *Check:* the bullet names forks.
- **R9. Why, and what came before.** Each new or changed rule says what
  was done before and why it changed ("Keeping the documents right"):
  until the pull request that built spec 0004 (dated the day the text is
  written, as a changelog entry is), the
  rule said "as soon as possible" and named no trigger, and a session did
  most work itself, using agents mainly for review.
  - *Check:* the text says so, with that date.
- **R10. Documents in step.** `docs/claude-code-setup.md`'s row for the
  `fork` agent points to the new part of CLAUDE.md instead of to T113.
  TODO.md loses T112 and T113. No other document describes either rule:
  a search of the repository for "as soon as possible", "fork" and
  "subagent" finds nothing out of step.
  - *Check:* the row says so; the rows are gone; the search, run and
    quoted, finds nothing out of step.
- **R11. A fork's work is checked.** The part on dividing the work (R4)
  says that the main session confirms what a fork reports before relying
  on it: a result the fork claims (tests pass, a search finds nothing) is
  confirmed from its state file, its log or a re-run, by exit code and
  output, before it is reported to the maintainer or committed.
  - *Check:* the part says so.

No requirement's check needs the merge to be seen: each is read in the
repository as the pull request leaves it.

## Threat model

None: these are rules for how work is done, not a safety check. They
guard against honest loss of what was learned or decided (a compaction, a
crash, a session that ends), not against anyone acting in bad faith.

## Principles and rules touched

None of "How the website is run". In CLAUDE.md: the ground rules "Record
every lesson learned" (R1) and "Let the maintainer watch anything long"
(R7); "Keeping state on local disk" (R8); "Claude Code sessions" (R3–R7,
R11); "Lessons learned", its opening (R2) and its two lessons on watching
long work (R7); "Reviewing a pull request",
steps 5 and 8, brought into line with R1, and step 1, which is pointed to
and not changed (R6).

## Design

R1 and R2 sharpen a rule already in CLAUDE.md, with no option weighed
against another, so they need no ADR. R4–R8 and R11 are a rule for how we
work, chosen from real alternatives, and rest on ADR 0007, which this spec
creates.

## Files and documents affected

- `CLAUDE.md`: the sections named under Principles and rules touched.
- `docs/claude-code-setup.md`: the `fork` row (R10).
- `docs/reviewing/spec-review.md`, `adr-review.md`, `code-review.md`,
  `fact-check.md`: the "Lessons" heading in the report, outside the cap
  (R3).
- `docs/reviewing/README.md`: what a round reports, lessons included
  (R3).
- `TODO.md`: T112 and T113 removed.
- `CHANGELOG.md`: the building pull request's entry.
- `docs/specs/README.md`, `docs/decisions/README.md`: this spec and ADR
  0007, and their status.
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
