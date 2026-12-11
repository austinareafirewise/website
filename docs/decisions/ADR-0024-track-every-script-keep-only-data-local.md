---
status: accepted
date: 2026-12-11
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Track every script the work runs, and keep only data and one computer's settings local

## Context and Problem Statement

CLAUDE.md let the scripts the process depends on (a merge check, a test
harness) live in the local state, which git ignores, "in a local tools
folder or the work's own folder". By 2026-12-11 that meant a merge check
run at every merge and a backup tool in `.claude/tools/`, and about 100
scripts in the folders of past and current work, most of them a fresh
copy, for each pull request, of one of four jobs: filling a brief,
running the tests, running scans, searching documents. None was reviewed
or tested; a filling script carried from one pull request to the next
took its text with it, and a test runner's log looked finished while it
still ran. Where should the scripts the work runs live, and what may
stay local?

## Decision Drivers

- CLAUDE.md's standard: the way you'd want it copied, applied to the
  tools the work runs as much as to the site.
- A check that gates a merge is reviewed and tested like any check.
- Nothing a new computer or a new maintainer needs is held only on one
  computer.
- No personal data in the repository: some settings name one person's
  folders.
- As few scripts as do the jobs, each written once.

## Considered Options

- Track every script the work runs in `scripts/`, with tests; keep only
  data, and one file of per-computer settings, locally
- Keep the local tools, and only document and back them up
- Track the process's own tools, and leave each pull request's helpers
  local

## Decision Outcome

Chosen option: "Track every script the work runs in `scripts/`, with
tests; keep only data, and one file of per-computer settings, locally",
because it is the only option under which every script that affects a
merge, a brief or a reading of progress is reviewed, tested and the same
on every computer, and because the four jobs the local helpers do are
the same each time, so one tracked script for each replaces dozens of
copies. The values that differ by computer (the backup's folders) go in
one file in the state root, outside every checkout and copied with the
state to iCloud, so the tracked scripts hold no personal data. A
temporary untracked helper may bridge the gap for a short time, until a
tracked script takes over what it does ("We have to get that pump
primed from somewhere", the maintainer, 2026-12-11): it is listed, with
the TODO.md item for the script that replaces it, in the setup record's
table of local scripts, and deleted with that script's build.

### Consequences

- Good, because the merge check, the backup and every helper get review
  rounds and tests, and a fix reaches every pull request at once.
- Good, because a brief is filled from its template by one script, with
  only the pull request's own text written fresh, so another pull
  request's text can't be carried along.
- Good, because long jobs end in one known marker, which the watcher can
  read.
- Bad, because work that needs a script no tracked one provides waits
  for a pull request to add it, runs its commands one by one until then,
  or uses a temporary helper that no review has read, for the short
  time until its replacement is built.
- Bad, because the templates change form (named placeholders), and the
  finished work's local scripts are deleted or set aside.

### Confirmation

Spec 0014's checks: the setup check finds no script under the main
checkout's `.claude/` or in the state root that its record doesn't list,
its table of local scripts holds only temporary helpers, each with what
replaces it, and no rule or brief names one to run.

## Pros and Cons of the Options

### Track every script the work runs in `scripts/`, with tests; keep only data, and one file of per-computer settings, locally

- Good, because every script is reviewed and tested.
- Good, because a second computer or maintainer has the same tools.
- Bad, because a script is a pull request away rather than a file away.

### Keep the local tools, and only document and back them up

- Good, because nothing changes in how work is done.
- Bad, because the merge check stays untested, and each pull request's
  helpers are still written, or copied, afresh.

### Track the process's own tools, and leave each pull request's helpers local

- Good, because the two scripts that matter most are reviewed.
- Bad, because the helpers, which wrote the briefs and read the test
  runs that misled in #54, stay unreviewed and copied from one pull
  request to the next.

## More Information

Spec 0014, TODO.md's T189 with T14, T19, T55, T93, T137, T150, T157 and
T188. It adds to ADR 0013 (a new check every push must pass), ADR 0006
(what a new check reads), ADR 0014 (squash merges, made by a script),
ADR 0023 (the coordinating session merges; the state root holds the
settings) and ADR 0009 (the tests run in our own Actions, not a hosted
service). Look at it again if a job turns up that needs a script often
enough that waiting for a pull request holds work up.
