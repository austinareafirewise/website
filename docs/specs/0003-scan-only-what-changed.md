# Spec 0003: Scan only what changed

- **Status:** implemented
- **Asked for by:** the maintainer, 2026-12-08 (TODO.md, T106)
- **Decisions** (all by the maintainer, 2026-12-08):
  - No CI check scans when there is nothing new for it to scan. This
    applies to every check, today's and any added later, and the rule
    goes into CLAUDE.md. It is about the time people spend waiting on
    checks, cycle after cycle, for changes that give a check nothing to
    read.
  - A check with nothing new still runs, as the ruleset requires its
    result: it ends early, says why in its log, and passes. The scanners
    stay one matrix of jobs in **Security scan**.
  - On a branch, "new" means what the whole branch changes against
    `main`, not only the latest push.
  - On `main`, the same rule applies, against the commit before the push.
  - Every check also runs in full once a week on `main`, whatever
    changed, as a safety net against a mistake in the skipping.
  - The Accessibility check decides before it pulls its container
    image: its job runs on the runner itself, and runs the pinned image
    in a step only when there is something to check (the maintainer,
    after round 3).
  - Each scanner decides for itself whether it has anything new, inside
    its own job, through a script that wraps it; no job reads another
    job's decision, and nothing depends on reading the matrix (the
    maintainer, during round 4).
  - shellcheck searches for its disable directive only in the files it
    reads, so it skips when no shell script has changed (the maintainer,
    during round 5).

## Problem

Every push runs every check but `gitleaks` in full (`gitleaks` already
scans only the commits the branch, or a push to `main`, brings). Most of
today's pushes change only Markdown: specs, TODO.md, CHANGELOG.md,
CLAUDE.md and the guides. Of the ten required checks (the ruleset on
`main`), only the secrets checks (`gitleaks`, and `trufflehog (gate)`,
which reads every commit), shellcheck (which today searches every text
file for a way of silencing it) and, for a file under `.github/`, zizmor
have anything new to read in such a push. The others install their tools and
scan files no commit on the branch has touched: cfn-lint reads
CloudFormation templates, bandit Python, shellcheck shell scripts,
actionlint and zizmor workflows, Semgrep code, scripts, HTML and YAML,
exiftool pictures, videos and documents with metadata, and the
Accessibility check the site's pages. A pull request whose review asks for
several pushes waits on all of them each time, and the maintainer waits
with it.

`deploy.yml` already runs only when `src/` changes on `main`. Nothing else
does.

## Goals

- **G1.** A check with nothing new to scan passes in seconds, saying
  why; a check with anything new runs its whole scan, as today (apart
  from where shellcheck searches for its disable directive, R3).
- **G2.** No change a check would read goes unscanned because of this:
  when a check can't tell what changed, it scans in full.
- **G3.** The rule holds for every check, including ones added later, and
  is written down where work here is governed (CLAUDE.md, and an ADR).

## Non-goals

- Making a scan that does run faster (a smaller install, caching). Not
  tracked; a TODO.md item if wanted.
- Changing what any check looks for, its rules, its allow-lists or its
  pinned versions (T50, T103), apart from where shellcheck searches for
  its disable directive (R3).
- The deploy workflow: it already runs only when `src/` changes on
  `main`, and the secrets check it makes before publishing is unchanged.
- Running the tests of `scripts/` in CI (T93).

## Requirements

Each requirement has an ID that later pull requests cite, and an acceptance
check: how a reviewer tells it is met.

- **R1. The rule.** CLAUDE.md states that no CI check scans when there is
  nothing new for it to scan; that "new" is what the requirements below
  define; that a check which can't tell scans in full; that every check
  added later defines what it reads (R3) before it is required; and that
  a weekly full run (R8) is the safety net. ADR 0006 records the decision
  and the options weighed.
  - *Check:* CLAUDE.md says each of those; ADR 0006 exists, is listed in
    `docs/decisions/README.md`, and names this spec.
- **R2. What is new.** For each check, a push has something new when a
  file of the kinds it reads, or a file the check itself is made of
  (R3), differs between the push's commit and its base, or appears in any
  commit between them. The base is:
  - on a branch other than `main`: the merge base of the commit and
    `main` as it is on GitHub when the run starts;
  - on `main`: the commit `main` pointed at before the push.
  A run that isn't a push (the weekly run, a run started by hand) has no
  base: every check scans in full. Whenever a check scans, it runs its
  whole existing scan, unchanged apart from where shellcheck searches
  for its disable directive (R3): this spec decides only whether it
  scans, never what it reads once it does.
  - *Check:* the tests of R9 show each case.
- **R3. What each check reads, in one place.** Each check has one
  definition of the files it reads, used both by the scan and by the
  decision whether to scan, so the two can't drift apart. A check's own
  files are part of what it reads: its workflow, the scripts it runs,
  its configuration, allow-lists, pinned versions and requirement files,
  and the code that makes the decision. So are the files its scan
  refuses or searches for a way of silencing it: a configuration file the
  tool would load by itself (`refuse_file` in
  `.github/scripts/security-scan.sh`) and every file a `refuse` reads.
  shellcheck's search for its disable directive covers only the files
  shellcheck reads: shell scripts (by extension or first line) and the
  files they source, which it follows (`--external-sources`; it reads no
  settings file, `--norc`). The sourced files are found on each run from
  the scripts themselves (their `source` and `.` lines, and their
  `# shellcheck source=` directives), never kept as a list; a source
  that can't be resolved to a tracked file is a can't-tell case (R4).
  Today these are `.githooks/file-types` and `.github/scan/tools.env`.
  Today it
  covers every tracked text file, so it would scan whenever any text
  file changed, a Markdown file included. zizmor searches text files
  under `.github/` for its ignore comment, so it scans when one changes.
  A check reads every file its scan can load, not only those
  it lists: the Accessibility check lists the pages (`.html` under
  `src/`), but the pages load the rest of `src/` (styles, scripts,
  pictures, and the training lessons in `src/admin/training/`), so it
  reads every file under `src/`, whatever its type. A file whose kind is
  known only from its content (a script without an extension, known by
  its first line) counts as that kind when changed.
  - *Check:* reading the workflows and scripts shows a single definition
    per check, used by both; a test changes a file of each kind, one of
    each check's own files, and each file a check refuses, and sees the
    check scan; for the Accessibility check, a change to a style sheet
    under `src/` and one to a training lesson each scan; for shellcheck,
    a disable directive in a file a script sources, without an extension,
    still fails it, and a change to that file scans; so does a change to
    a file that a script newly starts to source, alone, in a later push.
- **R4. When it can't tell, it scans.** Any failure to establish the base
  or the files between it and the commit (the base can't be fetched or
  found, the history is shallow, `main` was rewritten so the old commit
  isn't an ancestor, a git command fails, an event the decision doesn't
  know) makes the check scan in full, and its log says why.
  - *Check:* the tests of R9 show each case scanning, with the reason in
    the log.
- **R5. A skip says why, and costs little.** A check with nothing new
  decides in its first step after checkout, before any step that
  installs or runs a tool, writes one line naming the base commit, the
  commit checked and that nothing it reads changed, and passes. Its job
  summary says the same. A check that scans says what was new. No
  check's job declares a container, which GitHub would pull before any
  step: a check that needs one (the Accessibility check, today) starts
  its pinned image from a `run:` step after the decision, so a skip
  pulls nothing.
  - *Check:* a run on a branch changing only Markdown outside `src/`
    shows each such check ending after its decision step, with that
    line, and no image pulled; each skipped job takes under a minute.
- **R6. Every check.** The rule covers each job of **Security scan**
  (required or not), the Accessibility check and **Check for secrets**.
  The secrets checks read every commit and every file, so any push with a
  commit has something new for them; they never skip such a push. A
  check with no definition (R3) scans every time.
  - *Check:* reading the workflows shows the decision in front of every
    check, and a check without a definition takes the full-scan path.
- **R7. No run on `main` is cancelled.** Each run on `main` reads only
  what its own push brought (R2), so every push to `main` gets a run of
  every check of its own, which no later push or scheduled run cancels,
  whether it is running or still waiting. This holds for **Check for
  secrets** too. On other branches a newer run may still replace an older
  one, as each compares the whole branch.
  - *Check:* in each workflow, a run on `main` is in a concurrency group
    no other run shares (one holding the commit's SHA, say), or in none;
    reading the three workflows shows it.
- **R8. A weekly full run.** Once a week, every check that can skip
  runs in full on `main` (a scheduled run), whatever changed. Its
  failure shows on `main` like any other. The secrets checks, which
  never skip a push with a commit (R6), are left as they are. GitHub
  turns off a public repository's scheduled workflows after 60 days with
  no activity in it; docs/08 §4.3 says so, how to tell, and how to turn
  them back on.
  - *Check:* **Security scan** and the Accessibility check each have a
    weekly schedule, and the decision treats a scheduled run as "scan in
    full" (R2).
- **R9. Tests.** The decision has tests, run on the maintainer's computer
  with the other tests of `scripts/`, in throwaway repositories, that show
  for each check: a change only to files it doesn't read skips; a change
  to a file it reads scans; a change to one of its own files scans; a file
  added and removed again within the branch scans (it is in the history);
  a file whose name has an accent or a space, in a path the check reads,
  scans; and each can't-tell case of R4 scans. Each negative test fails
  for the reason it tests. A job whose decision step gives no answer, or
  one under another name, scans: its steps are skipped only on an explicit
  `skip`. In CI, the decision proves itself before it is trusted: given a
  sample change of a kind the check reads, it must say "scan", or the
  check scans in full and fails.
  - *Check:* the tests pass, with their output; the CI self-test is seen
    to fail when the decision is broken on purpose.
- **R10. Documents.** docs/08 §4.3 and §4.4, `.github/scan/README.md` and
  `.github/a11y/README.md` say when each check scans and how to read a
  skip, and docs/08 §4.1's table and §5's troubleshooting say what each
  check reads and how to tell a skip, and a failed self-test of the
  decision (R9), from a finding. Every other place that says a check runs
  in full on every push says what is true once this is built: CLAUDE.md's
  table under "Where the site stands" (row 1), TODO.md's rows that say so
  (T6 and T71 today), and the comments in the workflows.
  - *Check:* each says so, and agrees with the workflows.

## Threat model

Honest mistakes by a maintainer or by Claude: a file kind left out of a
check's definition, a check's own file left out, a run cancelled by a
newer push (R7), a base that can't be found, a decision that is wrong and
passes. Each of these must end in a scan, not a skip (R2 to R9). A
deliberate attacker is out of scope: a branch can already change the
checks that judge it (CLAUDE.md, "A branch runs its own copy of the
checks"), and this change gives no new way to do so.

## Principles and rules touched

- CLAUDE.md's lessons "A check that reports success must have looked" and
  "Take what a check expects from the record, never from what is there":
  a skip is a success that hasn't looked, so it is allowed only when the
  decision has shown there is nothing to look at, and it says so (R4,
  R5, R9). The rule in R1 makes that an explicit, recorded exception.
- "cancel-in-progress on a branch scanned only since its last push leaves
  pushes unscanned": R2 compares the whole branch with `main`.
- "Name configuration explicitly": R3's single definition per check.
- None of the website's principles is touched; nothing in `src/`
  changes.

## Design

- A script, `.github/scripts/scan-needed.sh` (name to be settled in the
  build), takes a check's name and the event, finds the base (R2), lists
  the files changed and those in every commit between (with
  `--no-renames`, `--remerge-diff` for merges, and names read
  NUL-separated with `core.quotePath=false`, so a name with an accent
  isn't quoted and missed), and prints `scan` or `skip`, with the
  reason. Any error prints `scan` (R4).
- The definitions of what each check reads move into one file the scan
  script and the decision both read (R3), extending what
  `.github/scripts/security-scan.sh`'s `pick` patterns and
  `.githooks/file-types` hold today.
- Each job runs the decision for its own check, and only its own, as
  its first step after checkout, fetching `main` and enough history to
  find the base; its later steps are skipped only when it positively
  says `skip`, so a missing or misspelled answer means a scan (R4, R5). In
  **Security scan** each matrix job passes its tool's name to the same
  wrapping script, so every scanner decides on its own; nothing is
  decided at the job level or across jobs.
- The Accessibility check's job loses its `container:` and runs on the
  runner: after the decision, a `run:` step starts the Playwright image
  with `docker run`, still pinned by digest, with the checkout mounted
  (never `uses: docker://`, whose image the runner pulls when the job
  starts, before any decision), and installs the pinned
  tools and checks the pages inside it, as the job's steps do today
  (R5). The pages are checked exactly as before.
- On `main`, each workflow's runs stop sharing a concurrency group (R7).
- **Security scan** and the Accessibility check gain `schedule:`
  (weekly; a scheduled run is always on `main`) (R8).
- ADR 0006 (created with this spec) records the rule and the options
  weighed: run everything always; GitHub's `paths:` filters (which leave
  required checks waiting for ever); a check per job skipped by a
  job-level `if:`; ending early inside the job (chosen).

## Files and documents affected

In this pull request: this spec; `docs/specs/README.md`; ADR 0006 and
`docs/decisions/README.md`; TODO.md (T106 widened, as its first commit);
CHANGELOG.md.

In the pull request that builds it: `.github/workflows/security-scan.yml`,
`accessibility.yml` and `secrets-scan.yml`; `.github/scripts/` (the
decision, and `security-scan.sh` reading the shared definitions);
`.githooks/file-types` if the definitions move; tests in
`scripts/tests/`; CLAUDE.md (the rule, R1, and row 1 of "Where the site
stands"); docs/08 §4.1, §4.3, §4.4 and §5; `.github/scan/README.md`;
`.github/a11y/README.md`; CHANGELOG.md; TODO.md (T106 removed, and T6
and T71 brought in line); this spec's status.

## Test plan

- R2, R3, R4, R9: the tests in throwaway repositories, one per case, each
  run first against a decision broken on purpose to see it fail for the
  reason it tests.
- R5, R6: a pull request changing only Markdown outside `src/` shows
  every check but the secrets checks, and zizmor when the file is under
  `.github/`, skipping, each with its line; a push changing one
  CloudFormation template shows cfn-lint, Checkov, Semgrep (which reads
  YAML) and the secrets checks scanning, and the others not.
- R8: a run started by hand (treated like the weekly run) scans
  everything.
- R1, R10: reading CLAUDE.md, ADR 0006 and the guides.

## Rollout and rollback

No site publish, no AWS access, no setting changed: the ruleset's
required checks keep their names and still report. Rollback: revert the
building pull request; every check then scans in full again.

## Open questions

None.

## Follow-ups

- T93: run the tests of `scripts/`, including R9's, in CI.
- T50 and T103: keeping the scanners' pins current.
