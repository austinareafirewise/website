---
status: proposed
date: 2026-12-10
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Work on several pull requests at once, each in a worktree and session of its own

## Context and Problem Statement

Until spec 0013, one Claude Code session worked one pull request at a time
in the one checkout, and every rule in CLAUDE.md about commits, reviews
and state assumed it. A pull request waiting on a review round or on the
maintainer's approval held the checkout, and every other TODO.md item
waited behind it. Every pull request also changes CHANGELOG.md and most
change TODO.md, and `main` requires a branch to be up to date before it
merges, so two branches open at once conflict in those files each time
one merges. How should several pull requests be worked at once, and how
should the files they all change be written?

## Decision Drivers

- The maintainer's wish to stop being the bottleneck, while still
  approving each pull request.
- Every rule CLAUDE.md sets for one pull request (one agent each, the
  review hold, state written before each step) still holding for each.
- No two pull requests editing the same lines, or taking the same TODO.md
  ID.
- Nothing needed to resume or check a pull request lost when its
  workspace goes.
- The maintainer able to see all the running work in one place.
- As little new machinery as does the job.

## Considered Options

Where the work happens:

- One git worktree per pull request
- One full clone per pull request
- One checkout, switching branches between pull requests
- Forks in worktrees under one main session

How the shared files are written:

- Per-pull-request fragments, assembled before the merge
- Permanent per-entry files, with CHANGELOG.md and TODO.md generated
- A `union` merge for CHANGELOG.md and TODO.md, no fragments

How new TODO.md IDs are given out:

- One counter on the maintainer's computer
- A range of IDs per pull request
- Placeholder IDs, numbered at the merge

How the work is watched:

- One watcher for every pull request
- A watcher per pull request session

What an approval means once `main` moves:

- An approval stands across a merge of `main`, when a script confirms
  the pull request's own changes are unchanged
- Approve again after every push
- Turn off the rule that a branch must be up to date with `main`

Where the worktrees live:

- Where the desktop app puts them by default, inside the checkout
- A folder beside the checkout

When two pull requests' lessons conflict:

- The pull request's session keeps both sides, checked as facts
- Lessons written as fragments too

## Decision Outcome

Chosen options, all the maintainer's on 2026-12-10 except where marked:
"One git worktree per pull request", each with its own session;
"Per-pull-request fragments, assembled before the merge", on the branch,
before approval is asked; "One counter on the maintainer's computer"
(Claude's, open to review); "One watcher for every pull request"
(Claude's, from T119 and the maintainer's wish to watch several at
once); "An approval stands across a merge of `main`, when a script
confirms the pull request's own changes are unchanged"; "Where the
desktop app puts them by default, inside the checkout", with the local
backup leaving them out; and "The pull request's session keeps both
sides, checked as facts". The maintainer also set at most three pull
requests at once, and a standing approval to remove a worktree once
spec 0013's R10 checks pass.

A worktree gives each pull request its own branch and files while sharing
one repository, so nothing is fetched or stored twice and git itself
refuses to check one branch out twice. A session of its own for each
keeps every one-pull-request rule as it is, with "the main session"
meaning that pull request's session, and lets the maintainer talk to each
apart. Fragments keep two pull requests off each other's lines and leave
CHANGELOG.md and TODO.md read as they always were. One counter on the
one computer that works this repository is the least machinery that
stops a duplicate ID, and the assembly's refusal of an ID `main` already
has guards past it. One watcher answers T119 and the maintainer's wish to
follow several pull requests at once, in one Terminal tab. Since `main`
requires a branch to be up to date before it merges, each merge makes
every other open pull request merge `main` again; an approval that
survives that push, when a script shows nothing of the pull request's
own changed, keeps the maintainer approving each pull request once,
without merging a combination no CI has run. Lessons are placed by
judgment, so a conflict between two pull requests' lessons is settled by
keeping both, and the facts check reads the result.

### Consequences

- Good, because pull requests that don't share files move at the same
  time, each through its own reviews, CI and approval.
- Good, because each pull request's rules are those CLAUDE.md already
  sets, applied to its worktree.
- Good, because the state of every pull request stays in the main
  checkout's `.claude/state/`, in the backup, whatever happens to its
  worktree.
- Bad, because every merge makes each other open pull request merge
  `main` again and wait for CI, and a script must decide whether its
  approval still stands.
- Bad, because the desktop app copies the main checkout's ignored
  `.claude/state/` and `.claude/tools/` into each new worktree (about
  615 MB on 2026-12-10), a stale copy each session must delete, and
  archiving a session doesn't remove its worktree, so the removal is
  ours.
- Bad, because there is a coordinating session to keep, a fragment
  script and a watcher to build and test, and more rules to read.
- Bad, because work that changes the same files still waits its turn.

### Confirmation

Spec 0013's requirements, each with its check: the fragment script's
tests (two branches merged one after the other give both entries and
both rows), the counter's (no ID twice), the watcher's (a line for each
pull request each minute), and CLAUDE.md and `docs/this-repository.md`
saying what each rule means with several worktrees. A reviewer asks of
any later change to how pull requests are worked whether it keeps one
worktree, one session and one state folder per pull request.

## Pros and Cons of the Options

### One git worktree per pull request

- Good, because the repository is shared: one fetch serves all, and a
  branch can't be checked out in two places by mistake.
- Good, because the desktop app makes a session's worktree itself.
- Bad, because archiving a session leaves its worktree (its head
  detached) and its branch, so their removal is ours.
- Bad, because a worktree's ignored `.claude/state/` and
  `.claude/tools/` aren't the main checkout's (`git worktree add`
  makes none, and the desktop app copies a snapshot), so state and
  tools must be found in the main checkout, and `git worktree remove`
  deletes ignored files without a word.

### An approval stands across a merge of `main`, when a script confirms the pull request's own changes are unchanged

- Good, because the maintainer approves each pull request once, and
  what was approved is what merges.
- Bad, because it is a new rule, and the script that compares must be
  right.

### Approve again after every push

- Good, because nothing changes in the rule.
- Bad, because with three pull requests open the last may be approved
  three times, which keeps the maintainer the bottleneck.

### Turn off the rule that a branch must be up to date with `main`

- Good, because no pull request has to merge `main` again.
- Bad, because a merge then lands a combination of changes no CI has
  run.

### Where the desktop app puts them by default, inside the checkout

- Good, because the app makes them there, and git already ignores the
  folder.
- Bad, because searches run with `grep -r` or `find` in the main
  checkout also search the worktrees, and the backup must leave them
  out.

### A folder beside the checkout

- Good, because the main checkout's searches stay its own.
- Bad, because it is an account-wide setting in the app, and one more
  folder to keep out of a sync service's reach.

### The pull request's session keeps both sides, checked as facts

- Good, because lessons stay where judgment puts them, and the check of
  facts reads the result like any lesson commit.
- Bad, because a conflict still has to be resolved by hand.

### Lessons written as fragments too

- Good, because lessons would never conflict.
- Bad, because a lesson's place is a judgment, and an anchor breaks
  whenever the text around it moves.

### One full clone per pull request

- Good, because each is wholly separate.
- Bad, because each fetches and stores the whole history, and nothing
  stops two clones holding the same branch.
- Bad, because the setup check and the memory folder are set up per
  checkout and would need doing for each.

### One checkout, switching branches between pull requests

- Good, because nothing changes.
- Bad, because a review round's hold on the checkout stops all other
  work, which is the problem.

### Forks in worktrees under one main session

- Good, because one conversation sees everything.
- Bad, because commits, pushes, reviewers and the maintainer's
  conversation for every pull request go through one session, which
  stays the bottleneck, and its context fills with all of them.

### Per-pull-request fragments, assembled before the merge

- Good, because CHANGELOG.md and TODO.md stay one file each, read as
  before, and nothing new stays on `main`.
- Bad, because the assembly must be re-run whenever `main` moves, and a
  fragment can name a row another pull request has since changed.

### Permanent per-entry files, with CHANGELOG.md and TODO.md generated

- Good, because no two pull requests ever touch the same file unless they
  change the same item.
- Bad, because it changes how every item is kept, and every rule that
  names a row of TODO.md, and doubles what is stored.

### A `union` merge for CHANGELOG.md and TODO.md, no fragments

- Good, because it is a line in `.gitattributes`.
- Bad, because it can leave a date's entries or TODO.md's order wrong
  without a word, and GitHub's own merges don't use it.

### One counter on the maintainer's computer

- Good, because it is small, and IDs stay in order of creation.
- Bad, because it works only on the one computer; a second contributor
  would need another way.

### A range of IDs per pull request

- Good, because no shared file is needed.
- Bad, because IDs come out of order and ranges are wasted.

### Placeholder IDs, numbered at the merge

- Good, because no ID is taken until it lands.
- Bad, because every mention of the item in the pull request must be
  rewritten at the merge, after review.

### One watcher for every pull request

- Good, because the maintainer watches one Terminal tab and one table,
  whatever each session is doing (T119).
- Bad, because it must read every pull request's state, and it stops if
  the coordinating session's tab is closed.

### A watcher per pull request session

- Good, because each is simple.
- Bad, because the maintainer must look in several tabs, the Terminal
  panel's tabs run out, and each watcher stops when its session is busy
  or done.

## More Information

Spec 0013, TODO.md's T173 and T119. It adds to ADR 0007 (forks do the
work: each pull request's session still forks its work) and ADR 0015
(review rounds: the hold is per worktree), and to ADR 0014 (squash merges
through pull requests). It narrows ADR 0014's rule that the maintainer
approves a pull request "after its last push": an approval can stand
across a later push that merges `main`, as spec 0013's R14 says.
Its "a Claude Code session merges" becomes the coordinating session,
one merge at a time under a lock, with the maintainer's approval given
in that session's conversation (spec 0013, R15).
Look at it again if a second
contributor's computer starts working the repository (the counter), or
if the desktop app's worktrees change how they are made or cleaned up.
