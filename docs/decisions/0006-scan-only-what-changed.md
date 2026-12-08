---
status: proposed
date: 2026-12-08
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# No CI check scans when there is nothing new for it to scan

## Context and Problem Statement

Every push runs in full every check the ruleset on `main` requires, and
Checkov, except `gitleaks`, which already scans only the new commits. Most
pushes change only Markdown, which most of the checks don't read, yet each
installs its tools and scans files no commit on the branch has touched. A
pull request that needs several pushes waits on all of them each time
(spec 0003, Problem). Should a check scan when nothing it reads has
changed, and if not, how is it kept from scanning without weakening what
the checks guarantee?

## Decision Drivers

- The time people spend waiting on checks that have nothing new to read
  (the maintainer, 2026-12-08).
- The ruleset requires each check's result; a check that never reports
  leaves the pull request waiting for ever.
- A check that reports success must have looked (CLAUDE.md, lessons): a
  skip may only follow a decision that there was nothing to look at, and
  must say so.
- No change a check would read may go unscanned because of the skipping,
  including when the decision itself goes wrong.
- The rule should hold for checks added later without anyone remembering
  to apply it.

## Considered Options

- Run every check in full on every push (as now)
- GitHub's `paths:` filters on each workflow
- Skip a job with a job-level `if:` decided by an earlier job
- Each check decides at its start, and ends early with a pass when it has
  nothing new

## Decision Outcome

Chosen option: "Each check decides at its start, and ends early with a
pass when it has nothing new", because it is the only option that both
spares the wait and still reports every required result, and it keeps the
decision next to the scan, reading the same definition of what the check
reads. "New" means what the whole branch changes against `main` (on
`main`, what the push changes), counting the check's own files; when the
decision can't tell, the check scans in full; a check that scans runs its
whole scan, as today (apart from shellcheck's search for its disable
directive, which spec 0003 narrows to the files shellcheck reads); every
push to `main` gets a run of its own that nothing cancels, running or
waiting; and every check that can skip runs in full once a week on `main`
as a safety net. A check with no definition of what it reads scans every
time. CLAUDE.md carries the rule (spec 0003, R1).

### Consequences

- Good, because a push that changes only documents passes most checks in
  seconds.
- Good, because each required check still reports, and says why it
  skipped.
- Bad, because the decision is code that can be wrong, and a wrong "skip"
  passes without looking. Scanning when in doubt, a self-test in CI, tests
  of every case and the weekly full run stand against it.
- Bad, because a check now depends on finding `main` and enough history;
  when it can't, it is no faster than today.
- Bad, because a fault the scanners only start to report later (a new
  rule, a new advisory) shows on `main` at the next weekly run rather
  than on the next push; and GitHub turns the weekly run off after 60
  days without activity in a public repository, until someone turns it
  back on.

### Confirmation

Spec 0003's acceptance checks: CLAUDE.md states the rule; each workflow
runs the decision before installing anything; the tests of every case
pass; a pull request changing only Markdown shows the skips.

## Pros and Cons of the Options

### Run every check in full on every push (as now)

- Good, because nothing can be skipped by mistake.
- Bad, because people wait, push after push, on scans with nothing new to
  read.

### GitHub's `paths:` filters on each workflow

- Good, because GitHub does the filtering and nothing runs at all.
- Bad, because a required check that doesn't run never reports, and the
  pull request waits on it for ever.
- Bad, because the filter is a second list of what a check reads, kept
  apart from the scan, so the two can drift.

### Skip a job with a job-level `if:` decided by an earlier job

- Good, because a skipped job counts as passed for a required check,
  where the job isn't one of a matrix.
- Bad, because a job-level `if:` can't read the `matrix` context, so for
  **Security scan**, one matrix of jobs, it can't skip one tool and not
  another: each tool would need a job of its own. Deciding inside each
  job, as the chosen option does, lets every scanner decide for itself.
- Bad, because the job shows only as skipped, with no log to say why.
- Bad, because the decision runs in a job of its own, apart from the scan
  it governs.

### Each check decides at its start, and ends early with a pass when it has nothing new

- Good, because every required result is reported, with the reason.
- Good, because the decision and the scan read one definition.
- Bad, because each skipped job still starts a runner, for a few seconds.
- Bad, because a check that runs in a container can't declare it for its
  job, which GitHub would pull before the decision: it runs its image in
  a step instead (the Accessibility check, spec 0003).

## More Information

Spec 0003 carries this out. Look again if GitHub lets a required check be
satisfied by a workflow that a `paths:` filter didn't run, or if a skip is
ever found to have hidden a change a check would have caught.
