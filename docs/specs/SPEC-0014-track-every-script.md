# Spec 0014: Track every script the work runs, with tests, and keep only data and one computer's settings local

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-11, during #54 (TODO.md,
  T189); with the items taken on below
- **Decisions** (each with who made it and when):
  - Every script the work runs is tracked under `scripts/`, with tests,
    and only data is kept locally: the merge check (T14) becomes a
    tracked script; the helper that runs scans folds into
    `.github/scripts/scan-locally.sh`; one script fills any brief
    template from its arguments, with only each pull request's own text
    written fresh; settings particular to one computer (the backup's
    iCloud folder, paths) are kept out of the repository but backed up
    to iCloud; CLAUDE.md's rule on what lives locally is rewritten to
    say so; and the setup check refuses a script under `.claude/` that
    the setup record doesn't list (the maintainer, 2026-12-11, T189).
  - The end of a piece of work is a distinct marker that only the end of
    the whole job writes (a wrapper's last line, such as `WORK COMPLETE:
    <name> exit <status>`), never a step's own "done" or "exit 0";
    seeing it starts a check that the job has really ended (its process
    gone, its tab at the prompt, the agent's report in) before its line
    comes off the watch list; and a piece of work that reports the same
    state in three report lines in a row is flagged for a check that it
    is still running, three being the maintainer's threshold for now
    (the maintainer, 2026-12-11, T188).
  - The items this spec takes on, under ADR 0021, as sharing its files
    or rules: T14 and T19 (one script checks every text Claude publishes
    against the secrets rules: the squash message, and a pull request's
    title and description); T55's merge steps only (checking the head's
    checks, merging pinned to it, and checking what GitHub recorded),
    the rest of T55 staying in its row; T157, T93 and T150 (one tracked
    way to run the scripts' tests, run in CI too, on the lowest Python
    version the scripts need); T137 (the header of the scans script that
    the scans helper folds into); and T188 (the end marker the tracked
    runners write, and what the watcher does with it), set here, with a
    pointer from spec 0011, whose watcher it changes (Claude,
    2026-12-11; open to review).
  - Not taken on: T186 (a flaky test of `scripts/progress.py`, with a
    cause of its own), though R10's check can't be made required while
    it fails now and then (Rollout); T163, T174, T145 and T149 (other
    passages of `scripts/check-claude-setup.py`); T15 (automating the
    review in Actions, which needs an API key) (Claude, 2026-12-11; open
    to review).
  - The merge script is run from the main checkout's copy, on `main`,
    never from the pull request's branch, since a branch that changed it
    would otherwise judge its own merge (CLAUDE.md's lesson "A branch
    runs its own copy of the checks that judge it"); the rule files and
    the fragments script it reads are the merged commit's own, as today
    (Claude, 2026-12-11; open to review).
  - The per-computer settings live in one JSON file in the state root,
    which every session finds and the backup already copies to iCloud
    (Claude, 2026-12-11; open to review).
  - A brief template's placeholders become named markers, `{{name}}`,
    each described once in the template's leading comment, so one
    script can fill them all and refuse one left unfilled (Claude,
    2026-12-11; open to review).
  - This spec creates ADR 0024 (Claude, 2026-12-11; open to review).

## Problem

The work runs scripts no review has read and no test covers. On
2026-12-11 the main checkout held, outside git:

- `.claude/tools/merge-check.sh`, which every merge runs to check the
  squash subject and message against the secrets rules
  (`docs/this-repository.md`, Merging, which names it as the stand-in
  until T14's tracked script exists), and
  `.claude/tools/backup-to-icloud.sh`, the local backup, with the
  maintainer's own folders written into it;
- about 100 scripts in the folders of past and current work under
  `.claude/state/<work>/`, most of them doing one of four jobs again for
  each pull request: filling a reviewer's, checker's or builder's brief
  from its template (about 50, named `fill-brief.py`,
  `fill-factcheck.py`, `fill-code-brief.py` and the like), running the
  scripts' tests in the checkout or from a copy (`tests.sh`,
  `tests-copy.sh`, `c-tests.sh`), running two scans one after the other
  (`scans.sh`), and searching documents for a rule (`search.py`);
- and a cache of installed scanners, `.claude/state/tools/`, which is
  rebuilt by `.github/scripts/install-scanner.sh` and isn't ours.

Each of the per-work scripts was written, or copied and changed, by the
session that ran it. A filling script carried from one pull request to
the next took its fill-in text with it (CLAUDE.md's lesson "Fill each
round's brief from its template", 2026-12-11). A test runner exited 0
whatever its steps did until it was fixed by hand in #54, and its log's
"== all exit 0" was read, for five minutes, as the end of work that was
still running (CLAUDE.md's lesson "Watch a command of several steps by
what its last step writes"). Nothing runs the scripts' tests in CI
(T93), no document says how to run them (T157), and nothing states the
lowest Python version they need (T150), while one test module fails to
import under macOS's own Python 3.9.6.

The merge check gates every merge and has no tests of the ways it must
fail (TODO.md's note on T14). A pull request's description is public as
soon as it is posted, and nothing checks it first (T19). The merge steps
themselves are commands written in `docs/this-repository.md` (T55).

## Goals

- **G1.** Every script the work runs is tracked, tested and reviewed
  like the repository's other code.
- **G2.** What stays local is data: notes, drafts, filled-in briefs,
  logs, samples, caches, and one file of settings particular to the
  computer, backed up with the state.
- **G3.** Every text Claude publishes to GitHub from a draft (a squash
  message, a pull request's title and description) is checked against
  the secrets rules before it is published, by a check that fails
  closed.
- **G4.** A long job's end can be told from its middle, by the watcher
  as well as by a person, and a job that seems to have stopped is
  flagged.
- **G5.** The scripts' tests run the same way everywhere: by one
  command, locally and in CI, on the lowest Python version they need.

## Non-goals

- Moving the command blocks in `docs/` 01–08, `docs/README.md`,
  `README.md`, `infra/README.md` and `src/admin/training/README.md`, and
  CLAUDE.md's force-push step, into scripts: they stay in T55.
- Checking comments Claude posts on GitHub, or commit messages before
  they are pushed: the secrets check's hooks and CI already read every
  pushed commit; comments are T19's widening, not in its text, and are
  left for a later item if wanted.
- Measuring the scripts' code coverage (T93's second part), unless the
  maintainer answers otherwise (Open questions).
- Fixing T186's flaky test; R10's check isn't made required until it
  passes reliably (Rollout).
- Automating the review rounds in GitHub Actions (T15).
- Scripts in the user's own `~/.claude/` (the status line), which the
  setup record already records under "The maintainer's own settings".

## Requirements

- **R1. Scripts are tracked; only data is local.** CLAUDE.md's "Keeping
  state on local disk", where it says what the work runs on lives in the
  state ("What the work runs on lives there too"), says instead: every
  script the work runs is tracked, in `scripts/` (with
  `.github/scripts/` for what CI runs), with tests in `scripts/tests/`,
  and goes through a pull request like any code; the state holds only
  data: work files, notes, drafts of text to be published, filled-in
  briefs, plans, logs, samples, agents' state files, the per-computer
  settings file (R3), and caches a tracked script rebuilds. A *script*
  here is any file run as a program, by an interpreter named on the
  command line or by its own `#!` line, whatever its name. Outside the
  rule are a command typed once in a session's shell, and a reviewer's,
  checker's or builder's throwaway test made in its own scratch folder
  and run within that one reading (CLAUDE.md, "One round", step 1). Work
  that needs a script no tracked one provides gets it through a pull
  request whose spec or scope names it, recorded in TODO.md when found;
  until then the commands are run one by one, each long one through
  R7's wrapper. The rule "Let the maintainer watch anything long" says a
  long job runs through a tracked script (R7, R9, R11) rather than "a
  script first", and CLAUDE.md's lesson "Fill each round's brief from
  its template" says a brief is filled by R8's script, with values
  written for the work at hand, never reused from earlier work. Each
  place says what was done before and why it changed.
  - *Check:* CLAUDE.md and `docs/this-repository.md` say so, and no
    rule, brief or template in the repository names a script under
    `.claude/` or the state root as one to run
    (`git grep -n -E '\.claude/(tools|state)/[^ ]*\.(sh|py)'` lists
    only history notes and lessons' evidence). Seen in the repository
    as the building pull request leaves it.

- **R2. What is there now is moved, replaced or deleted.** The build
  lists, in its plan, every script under the main checkout's
  `.claude/tools/` and `.claude/state/` and in the state root, apart
  from the scanner cache (R12), each with what becomes of it: moved
  into the repository (the merge check, R4; the backup, R6), replaced
  by a tracked script that does its job (brief filling, R8; test runs,
  R9; scan runs, R11; a long command watched, R7), or deleted, with the
  answer the maintainer gives for the scripts of finished work (Open
  questions). Its pull request's description gives the counts by kind.
  The local copies are deleted only after the building pull request
  merges and `main` is fast-forwarded, by the coordinating session, so
  a merge before then still has the old merge check (Rollout).
  - *Check:* R12's check, run after the deletion, reports no local
    script, and its output is recorded in the next pull request's
    changelog entry. Seen only after the merge.

- **R3. One file of per-computer settings.** Values that differ from
  one computer to another, and that a tracked script needs, are kept in
  `<state root>/local-settings.json` (spec 0013, R4), outside every
  checkout, so no commit can take it, and copied to iCloud with the rest
  of the state root by the backup (R6). Today they are the backup's two
  destination folders (the checkout's copy and the state root's copy);
  a later key is added by the pull request whose script needs it. The
  repository holds `scripts/local-settings.example.json`, with every
  key and a placeholder value and no personal data, and the setup record
  lists each key under "The maintainer's own settings". A script reads
  only the keys it needs, never makes or changes the file, and stops
  with its "couldn't look" status (2) when the file is missing,
  unreadable, not a JSON object, or lacks a key it needs, or a value
  isn't a string naming an absolute path, saying which key, with the
  home folder written as `~` in every message.
  - *Check:* R6's tests run the backup against a settings file in a
    temporary folder: each of these cases gives exit 2 and a message
    naming the key, and none prints the temporary folder's home part;
    the example file has the keys the scripts read (a test compares
    them). Seen in the repository as the building pull request leaves
    it.

- **R4. A tracked merge script.** `scripts/merge.py`, run by the
  coordinating session from the main checkout (on `main`, up to date
  with `origin/main`), with the pull request's worktree named, does the
  merge steps `docs/this-repository.md` sets, under the merge lock that
  `scripts/pr-state.py` keeps (spec 0013, R15), and refuses unless that
  lock is held for this pull request. Its steps, each refusing, with a
  message and exit 1, when it fails, and stopping with exit 2 when it
  can't look:
  1. *The checks.* From `gh pr view <n> --json
     headRefOid,statusCheckRollup`: the head is the commit given, a
     40-character SHA; and every check `docs/this-repository.md` lists
     as one that must pass (the `gitleaks` job of **Check for secrets**,
     and every job of **Security scan** and **Accessibility check**,
     report jobs included, and from R10's build, **Script tests**) is
     there for that head and completed with success. The list of
     required checks is data the script holds, by workflow and job name,
     and a test shows each name is a job the workflows define. A check
     missing, pending, failed, cancelled, skipped or neutral is a
     refusal.
  2. *The message.* R5's squash check of the subject (with its `
     (#<n>)`) and the message file, at that head.
  3. *The merge.* `gh pr merge <n> --squash --delete-branch
     --match-head-commit <sha> --subject "<subject> (#<n>)" --body-file
     <file>`, run in the pull request's worktree, only when steps 1 and
     2 passed in the same run.
  4. *What GitHub recorded.* The merged commit's subject and message,
     read back from GitHub, compared with what step 2 checked, trailing
     newlines stripped (CLAUDE.md's lesson on squash merges); any
     difference, a `Co-authored-by:` line GitHub added included, is
     printed and exits 1, after the merge, for the coordinating session
     to report.
  `check` runs steps 1 and 2 only, to show before the maintainer is
  told the pull request is ready; `merge` runs all four. The subject and
  message come from files in the pull request's state folder, never
  from the command line's own text, so what is checked is byte for byte
  what is merged.
  - *Check:* tests with `gh` and `git` stubbed show: a pass on a
    recorded rollup of a merged pull request (the sample under "What it
    relies on"); a refusal for each check missing, pending, failed,
    cancelled or skipped, a head other than the one given, a short or
    unknown SHA, the lock free or held for another pull request; no
    merge command run when step 1 or 2 fails; a difference in what was
    recorded reported with exit 1. Seen in the repository as the
    building pull request leaves it; the first real merge through it is
    seen only after the merge, recorded in the next pull request's
    changelog entry.

- **R5. One check of the text Claude publishes.** `scripts/text-check.py`
  checks a text against both secrets rule files (`.gitleaks.toml` and
  `.gitleaks-standard.toml`) as they are at a commit it is given, and
  passes only by having read all of it and found nothing. It does
  what `.claude/tools/merge-check.sh` does today, and, for the squash,
  runs the commit's own `scripts/fragments.py verify` first (spec 0013,
  R6). Its two uses: `squash`, the final subject line, a blank line and
  the message, as the merge will record them (R4); and `pr`, a pull
  request's title and description, run on the exact files before `gh pr
  create`, and before each `gh pr edit` that changes the title or the
  description, the review log's updates included (T19). It fails
  closed: it runs gitleaks from an empty temporary folder (so no
  `.gitleaksignore` is read), with copies of the rule files taken from
  the commit and held outside the repository (CLAUDE.md's gitleaks
  lessons), `--ignore-gitleaks-allow`, `--exit-code 3`, no baseline
  and no ignore file; it first shows each rule file catches a sample it
  must catch, made afresh from random characters at each run (CLAUDE.md's
  lesson "A negative sample must look like the real thing"); and it
  reads both gitleaks' exit status and its output, passing only on exit
  0 with "no leaks found" and a count of bytes scanned above zero.
  CLAUDE.md's ground rule on pull request descriptions (where "Treat the
  repository as public" says what may go in them) and
  `docs/this-repository.md` name it as the check to run before posting.
  - *Check:* a test that fails the check for each case in TODO.md's
    note on T14: no message file, or an empty one; an empty or unknown
    commit SHA; a rule file missing, empty, or holding only rules that
    match nothing in the samples or are switched off; a `gitleaks:allow`
    marker in the text; a `.gitleaksignore` in the folder it is run
    from; a baseline file (`-b`); `--exit-code 0` (the script refuses to
    be given options for gitleaks); and a text holding a sample token,
    which fails with the rule and line but not the token. Each test
    checks the exit status and the output. A clean text passes. Seen in
    the repository as the building pull request leaves it.

- **R6. The backup is tracked.** The backup becomes a tracked script in
  `scripts/`, doing what `.claude/tools/backup-to-icloud.sh` does on
  2026-12-11 (its header and checks: run only in the main checkout,
  clean with untracked files shown whatever the user's config says,
  every commit pushed, `git fsck` passing; the state root copied first,
  then the checkout without `.claude/worktrees/`, the scanner cache and
  `.github/a11y/node_modules/`; rsync's exit status checked, 23 and 24
  tried three times; a dry run; a log line in the main checkout's
  `.claude/state/logs/`), with its two destinations read from R3's
  file. It refuses, as today, when a destination is missing; it never
  makes one.
  - *Check:* tests against temporary folders standing in for the
    checkout, the state root and both destinations show each refusal
    (not the main checkout, not clean, an untracked file under
    `status.showUntrackedFiles=no`, unpushed, no upstream, a missing
    destination or state root, R3's cases), a copy, a dry run that
    copies nothing, an rsync exit of 23 retried then passed, and one of
    another status failing at once (rsync stubbed). Seen in the
    repository as the building pull request leaves it.

- **R7. A wrapper for any long command, and the end marker.**
  `scripts/run-logged.py <name> <log> -- <command> [<argument>…]` runs
  one command, its standard output and error shown and written to the
  log as they come, and when the command ends writes, to both, a last
  line `WORK COMPLETE: <name> exit <status>`, and exits with the
  command's status. `<name>` is letters, digits, `.`, `_` and `-`
  only. The log must not exist yet (an old log's marker would read as
  this run's end), and must be under the main checkout's
  `.claude/state/logs/` or the state root. A command that can't be
  started gives the marker with exit 127 and the wrapper exits 2. The
  marker is written only by R7's wrapper, R9's runner and R11's scans,
  each once, as the last line of the whole job; no step of a job writes
  a line beginning `WORK COMPLETE:`.
  - *Check:* tests show the marker as the log's last line for a command
    that passes, fails and can't be started; the exit statuses above; a
    refusal, writing nothing, for an existing log, a log elsewhere, and a
    name with other characters; the output in the log matching what was
    shown. Seen in the repository as the building pull request leaves
    it.

- **R8. One script fills any brief.** `scripts/fill-brief.py <template>
  <output> [--value <name>=<text>]… [--value-file <name>=<path>]…`
  fills a template in `docs/reviewing/` or `docs/sessions/`. In each
  such template, every placeholder is written `{{<name>}}`, `<name>`
  being lower-case letters, digits and `-`, and the template's leading
  comment lists each name once with what it is to hold, the guidance
  the placeholders carry today moving there; an optional part of
  today's templates (written `<, and …>`) becomes a placeholder whose
  value may be empty. The script drops the leading comment, puts each
  value in place of every `{{<name>}}` for its name, in one pass, so a
  value that holds `{{` is left as it is, and writes the output. It
  refuses, writing nothing: a name given that the template doesn't
  hold; a name the template holds with no value given (an empty value
  only when given as `--value <name>=`); a name given twice; a value
  file missing or unreadable; an output that exists already (each round
  gets a fresh brief); an output outside the state root and the main
  checkout's `.claude/state/`; a template outside those two folders, or
  without its leading comment. Each pull request's own text (a
  yardstick, the facts given) is written fresh in its state folder and
  given with `--value-file`.
  - *Check:* tests show each refusal and a filled brief; a test fills
    every template in `docs/reviewing/` and `docs/sessions/` with a
    value for each of its names and finds no `{{` left that the values
    didn't bring, and the leading comment of each names exactly the
    placeholders its body holds. Seen in the repository as the building
    pull request leaves it.

- **R9. One way to run the scripts' tests.** `scripts/run-tests.py`
  runs every module `scripts/tests/test_*.py`, one at a time, each with
  `python3 -m unittest scripts.tests.<module>`, from the top of the
  checkout, or, with `--copy`, from a copy of the files git tracks at
  the commit given (or, without one, in the working tree), made under a
  temporary folder outside any checkout (CLAUDE.md's lesson "A test can
  pass only because of where it runs"). It prints each module's name
  and exit status, and ends with R7's marker, `WORK COMPLETE: run-tests
  exit <status>`. It exits 0 only when every module passed and each ran
  at least one test (unittest's "NO TESTS RAN", exit 5, is a failure),
  1 when any failed or ran none, and 2 when it couldn't run (no modules
  found, a copy that failed, a Python older than the lowest version).
  Before anything else it checks that the Python running it is at least
  the lowest version the scripts and their tests need, stated once, in
  the script, and named in `docs/this-repository.md` (T150; the version
  is an open question). `docs/this-repository.md` names it as how the
  scripts' tests are run (T157), and specs that say tests run "as the
  repository's other script tests are" mean through it from then on.
  - *Check:* tests (with stubbed test modules in a throwaway checkout)
    show exit 0 for passing modules, 1 for a failing one and for one
    that ran no tests, 2 for no modules and for an older Python
    (stubbed version), the marker last in every case, and a copy run
    from outside any checkout. Seen in the repository as the building
    pull request leaves it.

- **R10. The tests run in CI.** A workflow, **Script tests**, runs R9's
  runner on every push and pull request event the other checks run on
  (ADR 0013), on the lowest Python version R9 states, failing the check
  when the runner exits other than 0. It follows the rules for
  workflows (actions pinned by commit SHA, `permissions: contents:
  read`, `persist-credentials: false`, a timeout) and spec 0003's for a
  new check: `.github/scripts/check-reads.sh` defines what it reads
  (`scripts/`, its own workflow, and `.github/scripts/` files it runs),
  it skips a push with nothing new for it, and it runs in full once a
  week on `main`. It is added to the list of checks that must pass at a
  merge in `docs/this-repository.md` and in R4's script once the
  maintainer has made it required in the ruleset (Rollout).
  - *Check:* the workflow passes actionlint, zizmor and the other
    scans; its run on the building pull request's head shows each
    module's status and the marker, and fails on a branch made to break
    one test (shown in a throwaway branch, its run's link in the pull
    request's description). Seen in the repository and its CI runs as
    the building pull request leaves it; made required only after the
    merge.

- **R11. Scans run by one tracked script.** `.github/scripts/scan-locally.sh`
  takes one or more tools, then the mode (`<tool>… [gate|report]`),
  runs each in turn even after one fails, prints each one's name and
  exit status, and ends with R7's marker, `WORK COMPLETE: scan-locally
  exit <status>`, exiting with the worst status (2 over 1 over 0). Its
  header says that zizmor needs `GH_TOKEN`, and that its cache folder is
  shared by every checkout, so a run from one replaces the tools another
  installed (T137).
  - *Check:* run with two tools, one made to fail (a tool name it
    doesn't install), it runs both, prints both statuses and the marker
    last, and exits 2; with both passing, 0. Seen in the repository as
    the building pull request leaves it.

- **R12. The setup check reports local scripts.**
  `scripts/check-claude-setup.py` also looks, under the main checkout's
  `.claude/` and in the state root, for scripts (R1's meaning: a file
  whose first bytes are `#!`, or whose name ends in `.sh`, `.bash`,
  `.zsh`, `.py`, `.js`, `.mjs`, `.cjs`, `.ts`, `.rb`, `.pl` or `.ps1`),
  and reports each one the setup record's new table of local scripts
  doesn't list as a difference, "local script not recorded", handled as
  the record's "Keeping this record right" says (removed, or moved into
  the repository by a pull request). It doesn't look in `.claude/skills/`
  (tracked, and checked already), `.claude/worktrees/` (checkouts), or
  the caches the setup record lists (the scanner cache), and it reads
  each folder or stops with its "couldn't look" status, never skipping
  one it can't list (CLAUDE.md's lessons on `os.walk` and `pathlib`).
  The table is empty once R2's deletion is done; a row there needs a
  reason the maintainer gave.
  - *Check:* tests in a throwaway tree show a script by name and by `#!`
    reported, a listed one not, the skipped folders skipped, a folder it
    can't list giving exit 2, and a file that isn't a script ignored.
    Seen in the repository as the building pull request leaves it; the
    empty result, only after the merge (R2).

- **R13. The watcher reads the end marker and flags a stall.** Spec
  0011's tick (R5 and R6 there; `scripts/progress.py`) changes so that:
  - a `command` line whose log's last line that isn't blank is R7's
    marker gets the state `ended (exit <status>): check it has stopped`;
  - a `fork` or `reviewer` line whose state file's last line that isn't
    blank begins `WORK COMPLETE:` gets the state `ended: check its
    report is in`; every brief template asks its agent to write that
    line, `WORK COMPLETE: <its state file's name> exit 0`, as the last
    thing it does;
  - a `ci` line whose checks have all finished (`gh pr checks` exits 0,
    or 1 having listed checks with none pending) gets `all checks
    finished: <counts>`;
  - a line whose `State` is the same in its last three rows (the
    `Time so far` aside) gets `no change in 3 rows: check it is still
    running`, until the state changes.

  The tick never takes a line off the watch list itself. On a row with
  one of these states, the session checks what the state names (the
  command's process gone and its Terminal tab at the prompt; the
  agent's report arrived; the checks' results read) and only then runs
  `unwatch`; for "no change in 3 rows", it checks that the work is
  still running and says so in its next report. Spec 0011's R5, R6 and
  F13 point here.
  - *Check:* `scripts/tests/test_progress.py` shows each state from a
    log, a state file and stubbed `gh` output, the marker recognised
    only as a last line and only in its exact form (a step's own `exit
    0` or `done` not), the stall flag at the third unchanged row and not
    the second, and no line removed by the tick. Seen in the repository
    as the building pull request leaves it.

- **R14. Documents in step, and what came before.** Every document that
  names a script under `.claude/`, the way briefs are filled, how tests
  are run, the merge steps, the backup, the progress watcher's states,
  or the settings particular to one computer is brought into line in
  the building pull request ("Change one, check them all"): among them
  CLAUDE.md ("Keeping state on local disk", "Let the maintainer watch
  anything long", "Dividing the work", the lesson "Fill each round's
  brief from its template"), `docs/this-repository.md` (Merging, the
  local backup, "Keeping state on local disk", the start of every pull
  request), `docs/claude-code-setup.md`, every template in
  `docs/reviewing/` and `docs/sessions/`, `.gitignore`'s comment on
  `.claude/`, and the specs the search of other specs and ADRs listed.
  Each retired practice says what was done, what is done now, and why.
  - *Check:* `git grep -n -i -E 'merge-check\.sh|backup-to-icloud|fill
    in every|\.claude/tools'` over the pull request's head finds only
    history notes and records of earlier dates; the fact check reads
    each change against this spec. Seen in the repository as the
    building pull request leaves it.

## Failure cases

- **F1.** The merge script's copy in the main checkout is older than
  the pull request being merged, which changes it: the main checkout's
  copy runs, as R4 says; the change takes effect from the next merge
  after it. Under R4.
  - *Check:* R4's check covers it; `docs/this-repository.md` says so.
- **F2.** The merge lock is held for this pull request but `main` moved
  since it was taken (another pull request merged by hand on GitHub):
  `gh pr merge` refuses because the branch is behind, and the merge
  script exits 1 having merged nothing, saying so; the coordinating
  session releases the lock as spec 0013's R15 says. Under R4.
  - *Check:* a test with `gh pr merge` stubbed to refuse shows exit 1
    and the message.
- **F3.** The merge succeeds but reading back what GitHub recorded
  fails (a network error): the script exits 2 saying the merge is done
  and the comparison couldn't be made, and the coordinating session
  compares by hand before releasing the lock. Under R4.
  - *Check:* a test with the read-back stubbed to fail.
- **F4.** gitleaks isn't installed or isn't the pinned version: the text
  check stops with exit 2 before reading the text. Under R5.
  - *Check:* a test with gitleaks missing from `PATH`.
- **F5.** A rule file at the commit given is the secrets rules of an
  older shape that no longer catches the sample: the check fails, as
  any rule file that catches nothing must. Under R5.
  - *Check:* R5's check, a rule file matching nothing.
- **F6.** The settings file holds a key a script doesn't know: it is
  ignored; one it needs is missing: exit 2 naming it. Under R3.
  - *Check:* R3's check.
- **F7.** The backup runs while another session writes the state root:
  rsync exits 23 or 24 and is tried again, as today; three failures exit
  1 with today's message. Under R6.
  - *Check:* R6's check.
- **F8.** A command run through R7's wrapper is stopped (its tab closed,
  `Ctrl-C`): the wrapper writes the marker with the signal's exit status
  (128 plus its number) if it still runs; if the wrapper itself is
  killed, no marker is written, and R13's stall flag is what shows it.
  Under R7 and R13.
  - *Check:* a test sends the command an interrupt and finds the marker
    with exit 130.
- **F9.** A command's own output contains a line beginning `WORK
  COMPLETE:` (a test that prints one, a log being shown): the watcher
  reads only the log's last line that isn't blank, which the wrapper
  writes after the command ends, so a line in the middle is never read
  as the end. Under R7 and R13.
  - *Check:* R13's check, a marker line followed by other output.
- **F10.** A template holds a `{{` that isn't a placeholder (text
  showing the syntax): a template may not; R8's test of every template
  shows none. A value may, and is left as it is. Under R8.
  - *Check:* R8's check.
- **F11.** A test module hangs: the runner gives each module a time
  limit (the builder sets it from the slowest module's time, with room),
  stops it, counts it failed, and says so. Under R9.
  - *Check:* a test with a stubbed module that sleeps past the limit.
- **F12.** A test passes on macOS and fails on CI's Linux (a path under
  `/private/var`, a BSD tool's behaviour): the test is fixed to hold on
  both, never skipped on one. Under R10.
  - *Check:* R10's run on the building pull request.
- **F13.** A scan tool named isn't one the script installs: it is a
  failure for that tool (exit 2, as today), and the others still run.
  Under R11.
  - *Check:* R11's check.
- **F14.** The setup check meets a folder under `.claude/` or the state
  root it can't list, or a file it can't read the first bytes of: exit
  2, naming the path with the home folder as `~`. Under R12.
  - *Check:* R12's check.
- **F15.** An agent never writes the marker (it crashed, or its brief is
  older than R13): its row keeps its state until the stall flag shows,
  and the session checks it as R13 says. Under R13.
  - *Check:* R13's check, a state file left unchanged.

## Threat model

Honest mistakes by one or two trusted maintainers and the Claude Code
sessions working for them: a script changed in one pull request and not
the next, a check that passes without having looked, a brief filled with
another pull request's text, a long job's middle read as its end, a
secret pasted into a description. Not a determined insider, who could
change the scripts in a reviewed pull request, and not the computer's
own security: the settings file and the state root are as private as the
maintainer's account and backup.

## Principles and rules touched

- CLAUDE.md's standard, "Keeping state on local disk", "Keeping the
  documents right" ("No code in documents"), "Let the maintainer watch
  anything long", "Treat the repository as public", Merging, "Dividing
  the work" (the watch list), and the lessons "Fill each round's brief
  from its template", "A negative sample must look like the real
  thing", "Watch a command of several steps by what its last step
  writes" and "A branch runs its own copy of the checks that judge it":
  R1 to R14.
- `docs/this-repository.md`: Merging (R4, R5, R10), the local backup
  (R3, R6), "Keeping state on local disk" (R1, R3), the start of every
  pull request (R12).
- None of the website's principles: nothing here is published with the
  site.

## Design

ADR 0024 records the choice to track every script and keep only data
locally, against keeping the local tools and only tidying them. The
spec adds to ADR 0013 (a new check that every push must pass, once
required), ADR 0006 (what a new check reads, and when it skips), ADR
0014 (squash merges, now by a script), ADR 0023 (the coordinating
session merges; the state root holds the settings file) and ADR 0009
(no hosted service: the tests run in our own Actions), and edits none.

The scripts follow the repository's other scripts: Python with
`unittest` tests in `scripts/tests/`, a hyphen-named script loaded with
`importlib`, exits 0 for a pass, 1 for a refusal or a finding and 2 for
"couldn't look", messages with the home folder as `~`, and every error
caught at the top (CLAUDE.md's lesson "Any failure in a check is
'couldn't look'"). `scan-locally.sh` stays a shell script. R4 calls R5's
check as a module, not by copying it.

The order of the merge steps is spec 0013's R15's: the merge script is
one of the steps under the lock, and the lock's taking and release stay
with `scripts/pr-state.py`.

## What it relies on

- **gitleaks 8.30.1's `stdin` command.** It reads a text on standard
  input, takes `-c`, `--ignore-gitleaks-allow`, `--exit-code`, `-b`
  and `-i` (default `.`, the current folder), and prints "no leaks
  found" with the bytes scanned. Relied on by R5. Evidence, 2026-12-11:
  `gitleaks version` printed `8.30.1`, and `gitleaks stdin --help`
  listed those options; the merge of #54 used `merge-check.sh`, which
  runs it so.
- **gh 2.103.3's `gh pr view --json headRefOid,statusCheckRollup`.**
  Each check run is an object with `__typename` `CheckRun`,
  `workflowName`, `name`, `status` and `conclusion`. Relied on by R4.
  Evidence, 2026-12-11: `<work>/samples/gh-pr-view-54-rollup.json`, the
  rollup of #54: eleven `CheckRun`s, each `COMPLETED` and `SUCCESS`,
  named as the workflows' jobs (`gitleaks`, `semgrep (gate)`, `checkov
  (report)`, `accessibility (gate)` among them).
- **GitHub's squash merge recording the given subject and message.**
  Relied on by R4's step 4, which reports any difference rather than
  assuming none. Evidence: CLAUDE.md's lesson on squash merges.
- **Python's `unittest` exit statuses.** A module that runs no tests
  exits 5 with "NO TESTS RAN"; one that passes exits 0 with "Ran <n>
  tests". Relied on by R9. Evidence, 2026-12-11, Python 3.15.2:
  `<work>/samples/unittest-none.txt` (a module with no tests, exit 5)
  and `<work>/samples/unittest-run.txt` (a module of 17 tests, exit 0).
- **rsync's exit statuses on macOS.** Relied on by R6, as today's
  backup does. Evidence: CLAUDE.md's lesson "macOS's rsync fails a copy
  when a file vanishes during it".
- **GitHub Actions' `actions/setup-python`** installing the version a
  workflow names. Relied on by R10, as **Security scan** already uses
  it (`python-version: "3.12"`).

## Files and documents affected

- New: `scripts/merge.py`, `scripts/text-check.py`,
  `scripts/run-logged.py`, `scripts/fill-brief.py`,
  `scripts/run-tests.py`, the backup script (R6),
  `scripts/local-settings.example.json`, their tests in
  `scripts/tests/`, and `.github/workflows/script-tests.yml`.
- Changed: `scripts/progress.py` and `scripts/tests/test_progress.py`
  (R13); `scripts/check-claude-setup.py` and its tests (R12);
  `.github/scripts/scan-locally.sh` (R11);
  `.github/scripts/check-reads.sh` and `.github/scripts/scan-needed.sh`
  (R10); every template in `docs/reviewing/` and `docs/sessions/` (R8,
  R13); CLAUDE.md; `docs/this-repository.md`; `docs/claude-code-setup.md`;
  `docs/lessons-evidence.md` (rows of the rules and lessons changed);
  `.gitignore`'s comment; `docs/08-making-changes.md` where it says how
  tests or merges are run; specs 0001, 0002, 0011, 0012 and 0013 where
  the search found them naming `.claude/tools/` or a filled-in brief's
  form (pointers, in this pull request); TODO.md and CHANGELOG.md.
- Outside the repository: the merge check and backup in the main
  checkout's `.claude/tools/`, and the scripts in `.claude/state/`,
  deleted after the merge (R2); `<state root>/local-settings.json`,
  made by the maintainer from the example (Rollout).

## Test plan

Each requirement's check, above. Every refusal and failure case is a
test that fails for the reason it names, its message read as well as its
exit status. Before the building pull request asks for approval, R9's
runner passes in the checkout and with `--copy`, on the lowest Python
version and the newest installed, and R10's run passes on its head.
`text-check.py` is shown to fail on a real-looking token made at random
(R5), and the merge script runs `check` on the building pull request
itself before it is merged by the old merge check (Rollout).

## Rollout and rollback

Nothing is published with the site, and nothing needs AWS. In order:

1. The building pull request merges by the old local merge check, as
   today, since the new script isn't on `main` until it has merged.
2. The maintainer makes `<state root>/local-settings.json` from the
   example, with the backup's two folders, and the coordinating session
   runs the new backup once.
3. The coordinating session deletes the local scripts R2 lists (and
   the scripts of finished work, as the maintainer answers), then runs
   R12's check, and records both in the next pull request's changelog
   entry.
4. Once **Script tests** has passed on `main` and on each pull request
   for a week (T186 fixed or shown not to recur), the maintainer makes
   it a required check in the ruleset, and the next pull request adds it
   to the list of checks that must pass at a merge (R4, R10).

Rollback: revert the building pull request; the local merge check and
backup are kept, unchanged, until step 3, so a revert before then needs
nothing more. After step 3, they are in the iCloud backup's history
only if that copy is versioned; otherwise a revert restores the tracked
scripts' last state, which does the same jobs.

## Open questions

For the maintainer, before the first review round:

1. **The scripts of finished work.** T189 says each local script is
   moved into the repository or deleted. About 100 of them sit in the
   folders of finished pull requests, as a record of what was run there.
   Delete them all (R12 then finds nothing), or keep finished work's
   folders as records that no rule runs, and have R12 skip them?
2. **The lowest Python version** the scripts and their tests need (T150),
   which CI runs on and R9 checks. CI's scanners use 3.12; the tests
   need 3.10 or later; the maintainer's computer has 3.15.2.
3. **Code coverage** (T93's second part): measure it in this build,
   which brings a new pinned tool (`coverage`) under ADR 0018's rules,
   or leave it in T93?
4. **The settings file's place**: the state root (backed up with it,
   per clone), or a folder of the computer's own outside the state root
   (per computer, which the backup would then also copy)?

## Follow-ups

- T55: the rest of its command blocks, and CLAUDE.md's force-push step.
- T93: code coverage, unless taken on (Open questions).
- T186: the flaky test of `scripts/progress.py`, before R10's check is
  made required.
- T15: running the review rounds in Actions, which can use R8's script.
