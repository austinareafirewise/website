<!--
Template for the brief the coordinating session gives each pull
request's session as it starts it in the desktop app, a session of its
own with a worktree (spec 0013, R2 and R4; ADR 0023; CLAUDE.md,
"Dividing the work"). Before starting it, the coordinating session has
run the start-of-pull-request checks in the main checkout and compared
the files this work will change with those of the pull requests already
open (spec 0013, R2 and R9). As it starts it, once the app has made the
worktree and the session, it adds the pull request's line to the state
root's pull-requests.tsv with `python3 scripts/pr-state.py prs add`: the
branch name the session will take, the worktree's path as `git worktree
list` shows it, the state folder, and the session's id (spec 0013, R2
and R5). The state folder is named for the branch's description, exactly
the part after the branch's last `/`, which `prs add` checks (spec 0014,
R15). With the line, it starts the session's progress table in that
folder (`python3 scripts/progress.py --dir <work> start <title>`) with a
first step, `python3 scripts/progress.py --dir <work> step launched`, so
the session's rows begin at its launch (spec 0014, R15 and R16). It
starts the session in its own permission mode, the mode in which a
worktree session was seen to write the state root (spec 0013, R2).

Fill it with `python3 scripts/fill-brief.py
docs/sessions/pull-request-session.md <state root>/<work>/session-brief.md`,
giving each value below with `--value <name>=<text>`, or, for this pull
request's own text (what it is for, the carry-over, what the checks
found), written fresh in the state folder and given with `--value-file
<name>=<path>` (spec 0014, R8). The script drops this comment. Start the
session with the filled-in copy. Before spec 0014 each copy was filled by
hand, or by a script of the coordinating session's own
(`docs/reviewing/README.md` says why that changed).

This brief says what to do and points to where each rule is set; it
doesn't restate the rules.

Values:
- `branch-description`: the branch's description, the part after its
  last `/`, which is also the state folder's name.
- `purpose`: what the pull request is for, and the TODO.md items it takes
  on, by ID.
- `main-checkout-path`: the main checkout's path.
- `branch`: the branch name the session takes, in the pattern
  `docs/this-repository.md` sets.
- `state-folder`: the pull request's state folder,
  `<state root>/<branch description>/`, in the state root beside the
  main checkout (spec 0013, R4).
- `carry-over`: the list of what waits outside the repository, to go in
  as the pull request's first commit, or "none".
- `checks-result`: what the start-of-pull-request checks found.
- `reviews`: which reviews the pull request carries (the monthly review
  of lessons, or one tool's lessons after a pin moved), or "none".

Blocks: none.
-->
# Brief: the session for {{branch-description}}

You are the session for one pull request: {{purpose}}. You work it in
the worktree the app made for this session. For this pull request you are "the main session"
wherever CLAUDE.md says so, and "the checkout" is your worktree (spec
0013, R3). The coordinating session, in the main checkout at
`{{main-checkout-path}}`, keeps the shared state, and merges.

## Before any other work

As you start each of these steps, and each step of your own later, run
`python3 scripts/progress.py --dir {{branch-description}} step <text>`,
naming the step, so your table shows what you are doing, not only the
work you watch (spec 0014, R16).

1. Delete the stale copy of the main checkout's `.claude/state/` and
   `.claude/tools/` that the app put in your worktree: run `python3
   scripts/pr-state.py delete-stale-copies` in the worktree. It refuses
   anywhere but a linked worktree. Never read or write those copies
   before you delete them (spec 0013, R4).
2. Fetch `origin`, rename your branch to `{{branch}}` with `git branch
   -m`, and reset it onto `origin/main`, before anything is committed or
   pushed (spec 0013, R1; `docs/this-repository.md`, Branch names).
   Your first push sets the branch's upstream: `git push -u origin
   HEAD` (spec 0013, R1). If the rename fails (the name is taken, F3),
   stop before any other work and tell the coordinating session the
   branch your worktree still has (`git branch --show-current`); it
   replaces your line's branch in `pull-requests.tsv` with that branch,
   and renames your state folder to match, with `python3
   scripts/pr-state.py prs rename --branch <old> --to <new>` (spec 0014,
   R15), and removes the worktree as one with no pull request. Until spec
   0014 was built, it replaced the line with `prs remove`, then `prs
   add`, which left the state folder under its old name.
3. Read your work file, `{{state-folder}}/work.md`, and anything it
   points to. If you were started to replace an earlier session for
   this pull request, it says where that one stopped (CLAUDE.md, "After
   a compaction or crash").

## Where things are

- Your state folder is `{{state-folder}}`, in the state root beside the
  main checkout, outside every checkout; `python3 scripts/pr-state.py
  state-root` prints the state root's path. Your work file, your
  agents' state files, your progress table and watch list, your logs
  and your drafts all go there, never in your worktree's own `.claude/`
  and never in the main checkout's `.claude/`, which the desktop app
  refuses a worktree session's Edit and Write tools (spec 0013, R4 and
  F34; CLAUDE.md, "Keeping state on local disk").
- If a script says the state root is missing, stop and tell the
  coordinating session, which tells the maintainer; never make one
  (spec 0013, F33).
- A write there that you are asked to approve, or that is refused,
  stops you: tell the coordinating session, and write the state
  nowhere else (spec 0013, R2 and F36). A refused write is never made
  by another route, Bash included (F34).
- Every script you run is a tracked one, in `scripts/` or
  `.github/scripts/`; none under `.claude/` or the state root is run
  (spec 0014, R1). Until spec 0014 was built, the local tools were run
  from the main checkout's `.claude/tools/`, by that path, where no
  review read them and no test covered them.

## What the coordinating session gave you

- Carry-over, to go in as this pull request's first commit (CLAUDE.md,
  "Nothing waits outside the repository"; spec 0013, R8): {{carry-over}}.
- What the start-of-pull-request checks found (`docs/this-repository.md`,
  "At the start of every pull request"): {{checks-result}}. Don't run them
  again.
- Reviews this pull request carries (the monthly review of lessons, or
  one tool's lessons after a pin moved): {{reviews}}.

## While you work

- Your stage goes in `pull-requests.tsv` through `python3
  scripts/pr-state.py prs set`, and nowhere else, at each change (spec
  0013, R12). So does your pull request's number, as soon as you open
  it: `python3 scripts/pr-state.py prs set --branch {{branch}} --pr <n>`
  (spec 0013, R5); the merge finds your line by it.
- CHANGELOG.md and TODO.md rows go in as fragments under
  `changes/{{branch-description}}/`, assembled with `scripts/fragments.py`
  before you ask for approval (CLAUDE.md, "Tracking work"; spec 0013,
  R6). Ask the coordinating session for each new TODO.md ID (spec 0013,
  R7). Never revert, amend or rename the script's own commits by hand;
  when it refuses because of a hand change, clear the refusal with
  `python3 scripts/fragments.py drop <commit>` as CLAUDE.md, "Tracking
  work", says, and force-push only with the maintainer's OK.
- Something for the list of what waits outside the repository goes to
  the coordinating session, and under the `## Carry-over` heading your
  work file keeps; once it is sent, start its line with `- [sent] `
  (spec 0013, R8). The removal check refuses a work file without that
  heading, or with any other line under it.
- Your progress table and watch list are kept with `scripts/progress.py`
  in your state folder; don't start a watcher of your own (spec 0011,
  R5; spec 0013, R11). Run every `progress.py` command with `--dir`
  and your state folder's name, the last part of `{{state-folder}}`;
  without it, the command writes the coordinating session's table and
  watch list. Give `watch` the files in your state folder (agents'
  state files, logs) as absolute paths: a relative path is read from
  your worktree, where they aren't (spec 0011, R6).
- Your own steps go in your table as you start each one, with `python3
  scripts/progress.py --dir {{branch-description}} step <text>`: among
  them deleting the stale copies, renaming and resetting your branch,
  reading your brief and work file, the search of other specs and ADRs,
  drafting, each commit and push, each review round's fixes, assembling,
  and waiting for approval (a step whose text starts `waiting for`, or
  is `done`, is never flagged as stalled) (spec 0014, R16). Until spec
  0014 was built, a session busy with its own steps showed in the tables
  as "no work running".
- No `git stash` while worktrees are in use; commit work in progress
  instead (spec 0013, R3).
- A merge of `main` that conflicts anywhere but the lesson files stops
  you: tell the maintainer (spec 0013, R9).

## When it is approved

The maintainer approves in the coordinating session's conversation, and
only the coordinating session merges, under the merge lock
(`docs/this-repository.md`, Merging; spec 0013, R15). Tell it when the
pull request is ready, with its number and head commit, and set your
stage to `approval`.

When the coordinating session, holding the merge lock, tells you your
branch is behind `main`, run `python3 scripts/fragments.py take-out`,
merge `origin/main` with git, run `python3 scripts/fragments.py
assemble`, push, and tell it the new head commit; your worktree's
commits stay with you (spec 0013, R3, R6 and R15). A merge that
conflicts anywhere but the lesson files stops you: tell the
coordinating session and the maintainer, and resolve nothing (spec
0013, R9).
