# Spec 0014: Track every script the work runs, with tests, and keep only data and one computer's settings local

- **Status:** implemented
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
  - The progress tables cover a session's whole life: the coordinating
    session's own `progress.md` in the main checkout carries every
    session's rows, each marked with its pull request, or its branch
    before it has one (T191); a session's own steps show, not only the
    work it watches (T192); rows start when the coordinating session
    launches a session, before any pull request exists, and cover every
    step from there to the merge, keyed by the session and its branch,
    since a session may end in no pull request; and the coordinating
    session's own work gets rows too: the start-of-pull-request checks,
    filling a brief, starting a session, recording its line, handing out
    IDs, merges and removals (the maintainer, 2026-12-11, 14:50 and
    14:55, relayed by the coordinating session). A narrow view of
    `pull-requests.tsv` as a Markdown table, rewritten by the tick at
    least once a minute: no worktree column, the branch cut to what
    follows its last `/`, the session id to what follows its last `-`,
    the pull request number and the stage kept, and only one of the
    branch and the state folder shown; the file itself unchanged, since
    the scripts read its full values (the maintainer, 2026-12-11, about
    15:00). The dashboard and that view become one: the dashboard's
    branch column keeps only what follows the last `/` (the maintainer,
    2026-12-11, 15:04), and the view leaves out the session column, its
    columns being the branch, the pull request, the stage, the work
    running and the last row (the maintainer, 2026-12-11, 15:10); the
    branch is shown without its leading date, and an agent's name in the
    work running without the branch's description it repeats (the
    maintainer, 2026-12-11, 15:13), cut only in the view, the names
    themselves unchanged (Claude, 2026-12-11; open to review). A
    fork's diff is shown again (T193; the maintainer, 2026-12-11, 14:50);
    T193 is an ordinary bug, not a weakness to keep out of the
    repository (the maintainer, 2026-12-11, about 15:08).
  - A temporary untracked helper is allowed for a short time, until a
    tracked script takes over what it does: "We have to get that pump
    primed from somewhere" (the maintainer, 2026-12-11, 15:05). The
    first is the main checkout's `.claude/tools/pr-view.py`, which
    rewrites `.claude/state/pull-requests-view.md` each minute until
    R15's build puts the view in the tick, and is deleted then (since
    review round 6, kept until Rollout's step 3, as R2 says).
  - The scripts of finished work are deleted, as T189 says; what each
    did stays in its pull request's review log and changelog entry
    (the maintainer, 2026-12-11, about 15:08).
  - The lowest Python version the scripts and their tests need is 3.12
    (the maintainer, 2026-12-11, about 15:08, T150).
  - Code coverage stays in T93, not in this build (the maintainer,
    2026-12-11, about 15:08).
  - The items this spec takes on, under ADR 0021, as sharing its files
    or rules: T14 and T19 (one script checks every text Claude publishes
    against the secrets rules: the squash message, and a pull request's
    title and description); T55's merge steps only (checking the head's
    checks, merging pinned to it, and checking what GitHub recorded),
    the rest of T55 staying in its row; T157, T93 and T150 (one tracked
    way to run the scripts' tests, run in CI too, on the lowest Python
    version the scripts need); T137 (the header of the scans script that
    the scans helper folds into); and T188, T191, T192 and T193 (the end
    marker the tracked runners write and what the watcher does with it;
    one table to watch, with a session's own steps; a view of the pull
    request list; a fork's diff), set here, with pointers from specs
    0011 and 0013, whose watcher and pull request list they change
    (Claude, 2026-12-11; open to review).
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
  - Each pull request's state folder is named for its branch's
    description, the part after the branch's last `/`, so the view
    shows the branch alone; after a failed rename (spec 0013, F3) the
    coordinating session renames the folder with the line (Claude,
    2026-12-11; open to review).
  - This spec creates ADR 0024 (Claude, 2026-12-11; open to review).
  - From review round 1 (Claude, 2026-12-11; open to review): only the
    tick copies a pull request's rows into the coordinating table, since
    a pull request's session writes nothing in the main checkout's
    `.claude/` (spec 0013, F34); the merge script's `check` runs from any
    checkout without the lock, `merge` from the main checkout under it;
    **Script tests** is defined in `check-reads.sh` as reading every
    tracked file, as spec 0003's R1 asks; R1's and R14's searches are
    narrowed to what they must find; and an old-form dashboard is
    rewritten once in the new form.
  - From review round 2 (Claude, 2026-12-11; open to review): step 3 of
    Rollout waits for the new merge script's first merge, and a revert
    after it checks merges with the reverted commit's scripts; R9 runs
    the tests with its own interpreter; R12 skips `samples/` folders;
    R5's `pr` use gets tests of its own, and a failed fetch is F20; and
    the coordinating session checks a flagged own step.
  - From review round 3 (Claude, 2026-12-11; open to review): `merge`
    checks its own file's path, not the current folder; after Rollout's
    step 3 a fault is fixed forward rather than reverted; R8 takes in
    another template's section by an include line; `prs add` compares
    the work file's `Branch: ` line; R4's reads of GitHub after a merge
    are named, with samples; the gitleaks pin is read from its one
    place; and **Script tests** runs on `push`, with a weekly `schedule:`,
    and no `pull_request` trigger.
  - From review round 4 (Claude, 2026-12-11; open to review): the tick
    may test a reviewer's last line for the end marker, never showing
    its text; R12's table keeps the three local tools Rollback needs
    until its step 3, and the scripts of finished work go at step 2;
    the coordinating table is titled once and never started afresh for
    a pull request; **Script tests** is added to `is_known_check`; and
    the Problem's count of modules that fail under 3.9.6 is corrected.
  - Five review rounds had run when round 5 reported, a stop rule; the
    maintainer chose to fix its four findings, refuse a check listed
    twice for one head, add the usage snapshot, and run a sixth round
    before the check of facts (the maintainer, 2026-12-11, about 15:52).
    The account's usage is shown under the dashboard, refreshed by the
    coordinating session at each update on any pull request, and marked
    stale when old (the maintainer, 2026-12-11, 15:46 and 15:49); it is
    also read again whenever the snapshot is 5 minutes old, and every 5
    minutes after, and marked stale past 5 minutes (the maintainer,
    2026-12-11, 15:56); the command that writes it is Claude's call
    (open to review).
  - From review round 5 (Claude, 2026-12-11; open to review): open pull
    requests' scripts are listed under them in R12's table until they
    are done; `progress.copied` holds the title and the newest row
    copied, and a mismatch copies the table once (F22); the list of
    specs this pull request changes is corrected; ADR 0024 records the
    temporary-helper exception.
  - From review round 6 (Claude, 2026-12-11; open to review): the
    record of copied rows keys on the newest row alone, so a retitle
    copies nothing again; R14's search joins lines; `pr-view.py` is
    kept until Rollout's step 3; the coordinating session may start its
    table when there is none, which clears F18, and retitles it at
    Rollout's step 2.
  - The scripts already tracked in `scripts/`, among them
    `scripts/fire-danger-signs.py` and `scripts/clean-hoa-export.ps1`,
    are the repository's own tools, kept, and given tests where they
    have none (TODO.md, T195 and T196), not local helpers to move or
    delete: `fire-danger-signs.py` stays and needs tests (the
    maintainer, 2026-12-11, 15:27), and so does `clean-hoa-export.ps1`
    (the maintainer, 2026-12-11, 15:30).
  - From the builder check (Claude, 2026-12-11; open to review), each a
    call a builder could make without changing what gets built:
    R9 fails a module whose `Ran <n> tests` line gives 0 whatever its
    exit status, since only newer Pythons exit 5 (CLAUDE.md's lesson);
    R9 and R11 take a log path and write the marker themselves, and are
    never run through R7's wrapper, so a log holds one marker;
    R13 compares states with their times of day and durations taken
    out, keeps the real state in each row with the flag added after it,
    and counts only the tick's rows for a line; **Script tests** joins
    R4's list only once it is required; R10's check reads everything
    (as reading every tracked file, since review round 1), since its
    tests read files across the repository;
    R4 checks its list of required checks against each merge's rollup
    from both sides rather than by parsing the workflows' YAML; R8
    keeps an optional part's text in the template, as a block kept or
    dropped by name, and reads templates from the checkout the session
    works in; R7 outlives the command's signals to write the marker;
    after `gh pr merge` fails, R4 asks GitHub whether the pull request
    merged before it says so; R5's `pr` check reads one text (the title,
    a blank line, the description) against the rules at `origin/main`
    and reports rule and line from gitleaks' JSON report; R4's
    arguments and its check that the main checkout is on an up-to-date
    `main` are set; R11's check is a test with the scan scripts
    stubbed; R6 keeps today's exclusions; a value in R3's file written
    `~/…` is refused; the end-marker line is asked of agents by the
    templates in `docs/reviewing/` and of forks by CLAUDE.md's
    "Dividing the work".
  - From the second builder check, of R15 to R17 (Claude, 2026-12-11;
    open to review): a session's own steps are added by a command of
    their own, `progress.py step`, which records the step and its start
    in the folder's `progress.step`; a row copied to the coordinating
    table doesn't count as that table's own row for the tick's 50
    seconds; a new `prs rename` replaces a line's branch and renames its
    state folder together; a refused copy leaves the pull request's own
    rows (since review round 1, only the tick copies them); the view shows
    "couldn't look" when it can't read the pull request list, and is
    checked before it is rewritten; a step waiting on someone, or done,
    isn't flagged as stalled; `prs add` checks the folder's name exactly;
    and `watch fork` compares resolved paths in the checkout
    `pull-requests.tsv` names.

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
- and an old cache of installed scanners, `.claude/state/tools/`, last
  changed on 2026-11-16 and no longer used: `scan-locally.sh` keeps its
  cache outside the repository (`~/.cache/aafa-scan` by default).

Each of the per-work scripts was written, or copied and changed, by the
session that ran it. A filling script carried from one pull request to
the next took its fill-in text with it (CLAUDE.md's lesson "Fill each
round's brief from its template", 2026-12-11). A test runner exited 0
whatever its steps did until it was fixed by hand in #54, and its log's
"== all exit 0" was read, for five minutes, as the end of work that was
still running (CLAUDE.md's lesson "Watch a command of several steps by
what its last step writes"). Nothing runs the scripts' tests in CI
(T93), no document says how to run them (T157), and nothing states the
lowest Python version they need (T150), while four of the seven test
modules fail to import under macOS's own Python 3.9.6.

The progress tables don't show what the maintainer needs to see. With
two pull requests running on 2026-12-11, the coordinating session's
`progress.md`, the table the maintainer watches, showed neither: each
pull request's rows go only to its own state folder, and the dashboard
sums each up in one line (T191). A session busy with its own steps
(reading, editing, committing) shows as "no work running" (T192). A
fork's rows read "couldn't look at its diff" (T193). A finished command
or agent is reported as running until the session takes it off the
watch list (T188).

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
- **G6.** One table shows every session's work, its own steps included,
  from its launch to its merge, and a narrow view shows the open pull
  requests.

## Non-goals

- Moving the command blocks in `docs/` 01–08, `docs/README.md`,
  `README.md`, `infra/README.md` and `src/admin/training/README.md`, and
  CLAUDE.md's force-push step, into scripts: they stay in T55.
- Checking comments Claude posts on GitHub, or commit messages before
  they are pushed: the secrets check's hooks and CI already read every
  pushed commit; comments are T19's widening, not in its text, and are
  left for a later item if wanted.
- Measuring the scripts' code coverage (T93's second part), which stays
  in T93 (the maintainer's decision above).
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
  R7's wrapper (R9's and R11's scripts write their own log and marker,
  and are never wrapped). A temporary helper may bridge the gap for a
  short time (the maintainer's decision above): it is named in its
  work's state file, in the setup record's table of local scripts, with
  the TODO.md item for the tracked script that replaces it, and is
  deleted in the pull request that builds that script. The rule "Let the maintainer watch anything long" says a
  long job runs through a tracked script (R7, R9, R11) rather than "a
  script first", and CLAUDE.md's lesson "Fill each round's brief from
  its template" says a brief is filled by R8's script, with values
  written for the work at hand, never reused from earlier work. Each
  place says what was done before and why it changed.
  - *Check:* CLAUDE.md and `docs/this-repository.md` say so, and no
    rule, brief or template in the repository names a script under
    `.claude/` or the state root as one to run: `git grep -n -E
    '\.claude/(tools|state)/[A-Za-z0-9_./-]+\.(sh|py)'` lists only
    history notes, lessons' evidence, records of earlier dates, and the
    setup record's table of temporary helpers (R12), each read and named
    in the building pull request's description. Seen in the repository
    as the building pull request leaves it.

- **R2. What is there now is moved, replaced or deleted.** The build
  lists, in its plan, every script under the main checkout's
  `.claude/tools/` and `.claude/state/` and in the state root, each
  with what becomes of it (the old scanner cache `.claude/state/tools/`
  is deleted whole, being rebuilt elsewhere now): moved
  into the repository (the merge check, R4; the backup, R6), replaced
  by a tracked script that does its job (brief filling, R8; test runs,
  R9; scan runs, R11; a long command watched, R7), or deleted, the
  scripts of finished work among them (the maintainer's decision
  above); `.claude/tools/pr-view.py`, the temporary helper R15 replaces,
  is kept with the merge check and the backup until Rollout's step 3,
  and deleted with them then. Its pull request's description gives the counts by kind.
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
  isn't a string naming an absolute path (one written `~/…` is refused,
  not expanded), saying which key, with the
  home folder written as `~` in every message.
  - *Check:* R6's tests run the backup against a settings file in a
    temporary folder: each of these cases gives exit 2 and a message
    naming the key, and none prints the temporary folder's home part;
    the example file has the keys the scripts read (a test compares
    them). Seen in the repository as the building pull request leaves
    it.

- **R4. A tracked merge script.** `scripts/merge.py`, run by the
  coordinating session from the main checkout, does the merge steps
  `docs/this-repository.md` sets, under the merge lock that
  `scripts/pr-state.py` keeps (spec 0013, R15). Its form: `merge.py
  check|merge --pr <n> --sha <sha> --worktree <path> --subject-file
  <file> --message-file <file>`, the two files in the pull request's
  state folder (the subject without its ` (#<n>)`, which the script
  adds). `merge`, before anything else, refuses unless the script's own
  file, its path resolved, is `scripts/merge.py` in the main checkout
  (found as spec 0013's R4 finds it, whatever the current folder), and
  the main checkout is on `main`, at the commit `origin/main` names
  after a fetch, and unless `scripts/pr-state.py lock status` names this pull
  request as the lock's holder; and the worktree must be the one
  `pull-requests.tsv` names for the pull request. `check` needs neither
  the lock nor the main checkout's copy, since it changes nothing and
  `merge` runs its steps again from the main checkout's copy: a pull
  request's session runs it from its own worktree before it asks for
  approval. Its steps, each
  refusing, with a message and exit 1, when it fails, and stopping with
  exit 2 when it can't look:
  1. *The checks.* From `gh pr view <n> --json
     headRefOid,statusCheckRollup`: the head is the commit given, a
     40-character SHA; every check `docs/this-repository.md` lists as one
     that must pass (the `gitleaks` job of **Check for secrets**, and
     every job of **Security scan** and **Accessibility check**, report
     jobs included) is there for that head and completed with success;
     and no check of those workflows is there that the list doesn't
     name, so a job added or renamed in a workflow stops the merge until
     the list is brought into line (CLAUDE.md's lesson "Compare from both
     sides"). The list is data the script holds, by workflow and job
     name. A check missing, pending, failed, cancelled, skipped or
     neutral is a refusal, and so is a workflow and job name that appears
     more than once for the head (a workflow run again by hand), the
     duplicates named (CLAUDE.md's lesson "Compare from both sides, and
     key on what tells things apart"). **Script tests** (R10) joins the list only
     once the maintainer has made it required (Rollout, step 4).
  2. *The message.* R5's squash check of the subject (with its `
     (#<n>)`) and the message, at that head.
  3. *The merge.* `gh pr merge <n> --squash --delete-branch
     --match-head-commit <sha> --subject "<subject> (#<n>)" --body-file
     <file>`, run in the pull request's worktree, only when steps 1 and
     2 passed in the same run. When it exits other than 0, the script
     asks GitHub (`gh pr view <n> --json state,mergeCommit`) whether the
     pull request merged: if it did, it goes on to step 4 and says the
     merge command failed after merging; if it didn't, it exits 1 with
     the merge command's message; if it can't tell, it exits 2 saying it
     couldn't tell whether the pull request merged.
  4. *What GitHub recorded.* The merged commit's subject and message,
     read back from GitHub (`gh api repos/<owner>/<repo>/commits/<oid>
  --jq .commit.message`, the commit `gh pr view <n> --json mergeCommit`
  names), compared with what step 2 checked, trailing
     newlines stripped (CLAUDE.md's lesson on squash merges); any
     difference, a `Co-authored-by:` line GitHub added included, is
     printed and exits 1, after the merge, for the coordinating session
     to report.

  `check` runs steps 1 and 2 only, to show before the maintainer is
  told the pull request is ready; `merge` runs all four. What is checked
  is byte for byte what is merged, since both come from the same files.
  - *Check:* tests with `gh` and `git` stubbed show: a pass on a
    recorded rollup of a merged pull request (the sample under "What it
    relies on"); a refusal for each check missing, pending, failed,
    cancelled or skipped, a check of those workflows the list doesn't
    name, a check listed twice for the head, a head other than the one given, a short or unknown SHA, the
    lock free or held for another pull request, a run outside the main
    checkout, off `main`, or behind `origin/main`, and a worktree other
    than the line's, each for `merge`; `check` passing in a worktree
    without the lock; no merge command run when step 1 or 2 fails; the
    three outcomes after a failed merge command; a difference in what
    was recorded reported with exit 1. Seen in the repository as the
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
  the message, as the merge will record them (R4), at the pull request's
  head; and `pr --title-file <file> --body-file <file>`, a pull
  request's title, a blank line and its description, checked as one
  text against the rule files at `origin/main` after a fetch (the rules
  already approved), run on the exact files before `gh pr create`, and
  before each `gh pr edit` that changes the title or the description,
  the review log's updates included (T19). A finding is reported by
  rule and line, read from gitleaks' JSON report with `--redact`, never
  with the matched text (CLAUDE.md's lessons on gitleaks' output). It fails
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
    which fails with the rule and line but not the token. For `pr`,
    tests show the rules read at `origin/main` (a rule changed only on
    the branch isn't used), a token in the title caught (the title and
    description read as one text), and a failed fetch stopping it with
    exit 2 before it reads anything. The tests run
    the pinned gitleaks itself (a stub couldn't show a rule catching its
    sample), and fail, never skip, where it isn't installed. Each test
    checks the exit status and the output. A clean text passes. Seen in
    the repository as the building pull request leaves it.

- **R6. The backup is tracked.** The backup becomes a tracked script in
  `scripts/`, doing what `.claude/tools/backup-to-icloud.sh` does on
  2026-12-11 (its header and checks: run only in the main checkout,
  clean with untracked files shown whatever the user's config says,
  every commit pushed, `git fsck` passing; the state root copied first,
  then the checkout with today's exclusions (`.claude/worktrees/`,
  `.github/a11y/node_modules/`, `.DS_Store` files, and the folders R2
  deletes until they are gone); rsync's exit status checked, 23 and 24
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
  started gives the marker with exit 127 and the wrapper exits 2. While
  the command runs, the wrapper ignores the interrupt, hang-up and
  terminate signals, which reach the command through its process group
  (the wrapper passes on a terminate signal sent to it alone); when the
  command ends by a signal, the marker gives 128 plus the signal's
  number, and the wrapper exits with that. When the terminal has gone,
  the marker still goes to the log. The marker is written only by R7's
  wrapper, R9's runner and R11's scans, each once, as the last line of
  the whole job, and by an agent as the last line of its own state file
  (R13); no step of a job writes a line beginning `WORK
  COMPLETE:`, and R9's and R11's scripts are never run through the
  wrapper.
  - *Check:* tests show the marker as the log's last line for a command
    that passes, fails and can't be started, and for one stopped by an
    interrupt (exit 130); the exit statuses above; a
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
  the placeholders carry today moving there. A template may take in a
  section of another template in the same folder with a line
  `{{> <file> <heading>}}`, which the script replaces with the body of
  that file's `## <heading>` section (up to its next `## ` heading),
  before it fills any value; so `spec-review.md` takes in
  `adr-review.md`'s "What to check in an ADR" inside a block kept for a
  pull request that holds ADRs, and the two templates' comments say so
  in place of today's "paste the section". An optional part of
  today's templates (written `<, and …>`) keeps its text in the
  template, as a block between `{{#<name>}}` and `{{/<name>}}`, kept
  when the script is given `--keep <name>` and dropped otherwise; a
  placeholder inside a block kept must be given a value, and one inside
  a block dropped must not. The script drops the leading comment and
  the blocks not kept, puts each value in place of every `{{<name>}}`
  for its name, in one pass, so a value that holds `{{` is left as it
  is, and writes the output. It
  refuses, writing nothing: a name given that the template doesn't
  hold; a name the template holds with no value given (an empty value
  only when given as `--value <name>=`); a name given twice; a value
  file missing or unreadable; an output that exists already (each round
  gets a fresh brief); an output outside the state root and the main
  checkout's `.claude/state/`; a `--keep` naming no block; a `{{>` line
  naming a file or heading that isn't there; a template
  outside `docs/reviewing/` and `docs/sessions/` of the checkout the
  session works in (its worktree, or the main checkout), or without its
  leading comment. Each pull request's own text (a
  yardstick, the facts given) is written fresh in its state folder and
  given with `--value-file`.
  - *Check:* tests show each refusal, a block kept and one dropped, a
    spec review's brief with its ADR section taken in whole and one
    without it, and a filled brief; a test fills every template in `docs/reviewing/` and `docs/sessions/` with a
    value for each of its names and finds no `{{` left that the values
    didn't bring, and the leading comment of each names exactly the
    placeholders its body holds. Seen in the repository as the building
    pull request leaves it.

- **R9. One way to run the scripts' tests.** `scripts/run-tests.py`
  runs every module `scripts/tests/test_*.py`, one at a time, each with
  the interpreter that runs the runner itself (`sys.executable -m
  unittest scripts.tests.<module>`), never the `python3` first on
  `PATH`, so the version it checks is the version the tests run on, from the top of the
  checkout, or, with `--copy`, from a copy of the files git tracks at
  the commit given (or, without one, in the working tree), made under a
  temporary folder outside any checkout (CLAUDE.md's lesson "A test can
  pass only because of where it runs"). It prints each module's name
  and exit status, to its output and, given `--log <path>` (a new file,
  under the places R7 allows), to that log too, and ends with R7's
  marker, `WORK COMPLETE: run-tests exit <status>`. It exits 0 only when
  every module passed and each ran at least one test, read from its
  `Ran <n> tests` line as well as its exit status, since only newer
  Pythons exit 5 when no test ran (CLAUDE.md's lesson),
  1 when any failed or ran none, and 2 when it couldn't run (no modules
  found, a copy that failed, a Python older than the lowest version).
  Before anything else it checks that the Python running it is at least
  the lowest version the scripts and their tests need, stated once, in
  the script, and named in `docs/this-repository.md`: Python 3.12
  (T150; the maintainer's decision above). `docs/this-repository.md` names it as how the
  scripts' tests are run (T157), and specs that say tests run "as the
  repository's other script tests are" mean through it from then on.
  - *Check:* tests (with stubbed test modules in a throwaway checkout)
    show exit 0 for passing modules, 1 for a failing one and for one
    that ran no tests (whether it exits 0 or 5), the modules run by the
    runner's own interpreter and not by a stub `python3` put first on
    `PATH`, 2 for no modules and for an older Python
    (stubbed version), the marker last in every case, and a copy run
    from outside any checkout. Seen in the repository as the building
    pull request leaves it.

- **R10. The tests run in CI.** A workflow, **Script tests**, runs R9's
  runner on `push`, as the other checks do (ADR 0013; a `pull_request`
  trigger as well would run it twice, CLAUDE.md's lesson), on the lowest Python version R9 states, failing the check
  when the runner exits other than 0. It follows the rules for
  workflows (actions pinned by commit SHA, `permissions: contents:
  read`, `persist-credentials: false`, a timeout). It installs the
  pinned gitleaks the way **Check for secrets** does, for R5's tests.
  Its tests read files across the repository (the templates, the
  workflows, the secrets rules, the scan configuration), so
  `.github/scripts/check-reads.sh` defines it, as spec 0003's R1 asks of
  a check added later before it is required: `script-tests` is added
  to `is_known_check`, reading every tracked file, so it scans on every
  push that brings a change; and its workflow has a weekly `schedule:`
  on `main` for a full run, as **Security scan** and **Accessibility
  check** do, and no `pull_request` trigger. Once the
  maintainer has made it
  required in the ruleset (Rollout), it is added to the list of checks
  that must pass at a merge in `docs/this-repository.md`, to R4's list,
  and to `docs/08-making-changes.md` §2.4's list of required checks
  (spec 0010, R4).
  - *Check:* the workflow passes actionlint, zizmor and the other
    scans; `scan-needed.sh`'s self-test shows the check scanning for a
    change to any tracked file; its run on the building pull request's head shows each
    module's status and the marker, and fails on a branch made to break
    one test (shown in a throwaway branch, its run's link in the pull
    request's description). Seen in the repository and its CI runs as
    the building pull request leaves it; made required only after the
    merge.

- **R11. Scans run by one tracked script.** `.github/scripts/scan-locally.sh`
  takes one or more tools, then the mode, and a log (`<tool>…
  [gate|report] [--log <path>]`, the log a new file under the places R7
  allows), runs each in turn even after one fails, prints each one's
  name and exit status (to the log too, when given), and ends with R7's
  marker, `WORK COMPLETE: scan-locally
  exit <status>`, exiting with the worst status (2 over 1 over 0). Its
  header says that zizmor needs `GH_TOKEN`, and that its cache folder is
  shared by every checkout, so a run from one replaces the tools another
  installed (T137).
  - *Check:* a test in a throwaway repository, with
    `install-scanner.sh` and `security-scan.sh` replaced by stubs, runs
    two tools, one made to fail, and finds both run, both statuses and
    the marker last, exit 2, and the same in the log; with both
    passing, 0. Seen in the repository as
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
  (tracked, and checked already), `.claude/worktrees/` (checkouts), or a
  folder named `samples/` (the evidence spec 0008's R2 keeps, which is
  data, R1, even when it holds a sample of a script), and it reads
  each folder or stops with its "couldn't look" status, never skipping
  one it can't list (CLAUDE.md's lessons on `os.walk` and `pathlib`).
  The table holds only temporary helpers (R1), each row naming the
  helper's path and either the TODO.md item for the tracked script that
  replaces it; or, for the three local tools Rollback keeps until its
  step 3 (`.claude/tools/merge-check.sh`, `.claude/tools/backup-to-icloud.sh`
  and `.claude/tools/pr-view.py`), "spec 0014, Rollout step 3"; or, for a
  script in the state folder of a pull request open when the build
  merges, that pull request ("open pull request #<n>"). A row whose item
  is no longer in TODO.md, or whose pull request is no longer open, is
  reported as a difference too, since its helper should have gone with
  that build or that pull request: the coordinating session deletes a
  pull request's listed scripts, and their rows, when it removes that
  pull request's worktree. The building pull
  request adds those three rows; the coordinating session removes them
  with step 3, after which the table is empty.
  - *Check:* tests in a throwaway tree show a script by name and by `#!`
    reported, a listed one not, a listed one whose TODO.md item is gone
    reported, the skipped folders skipped (a shell sample under a
    `samples/` folder not reported), a folder it
    can't list giving exit 2, and a file that isn't a script ignored.
    Seen in the repository as the building pull request leaves it; the
    empty result, only after the merge (R2).

- **R13. The watcher reads the end marker and flags a stall.** Spec
  0011's tick (R5 and R6 there; `scripts/progress.py`) changes so that:
  - a `command` line whose log's last line that isn't blank is R7's
    marker gets the state `ended (exit <status>): check it has stopped`;
  - a `fork` or `reviewer` line whose state file's last line that isn't
    blank begins `WORK COMPLETE:` gets the state `ended: check its
    report is in`. For a reviewer (a review round, a check of facts, a
    builder check, the review of lessons) this is the one exception to
    the rule that its row shows "never what its state file says"
    (CLAUDE.md's "Watching and reporting", spec 0004's R7, spec 0011's
    R6): the tick tests only whether that last line begins with the
    marker, and never shows or keeps any other text of the file, so
    nothing of the review's content reaches the author; every brief template in `docs/reviewing/` asks its
    agent to write that line, `WORK COMPLETE: <its state file's name>
    exit 0`, as the last thing it does, and CLAUDE.md's "Dividing the
    work" asks the same of every fork's brief;
  - a `ci` line whose checks have all finished (`gh pr checks` exits 0,
    or 1 having listed checks with none pending) gets `all checks
    finished: <counts>`;
  - a line whose state has been the same in the tick's last three rows
    for it gets `; no change in 3 rows: check it is still running` added
    after its state, until the state changes. States are compared whole,
    before a cell is cut to its 140 characters, with every clock time
    and duration taken out (`HH:MM`, `m:ss`, `h:mm:ss`, and an age such
    as "last written 2:10 ago"), so a stopped reviewer, whose age grows
    each row, is still seen as unchanged; the comparison never reads the
    flag itself. The tick keeps the last state it found for each line in
    the folder's `progress.stall`, beside `progress.last` and under the
    same lock, so a tick that restarts carries on counting; rows a
    session adds itself (R16) don't count.

  The tick never takes a line off the watch list itself. On a row with
  one of these states, the session checks what the state names (the
  command's process gone and its Terminal tab at the prompt; the
  agent's report arrived; the checks' results read) and only then runs
  `unwatch`; for "no change in 3 rows", it checks that the work is
  still running and says so in its next report. A flag on a session's
  own step (R16) is checked by the coordinating session, which sees it
  in its own table (R15): it asks the app's session tools whether that
  session is still working; if it is, the flag stands until the step
  changes and nothing more is done; if it has stopped or failed, the
  coordinating session tells the maintainer. Spec 0011's R5, R6 and
  F13 point here.
  - *Check:* `scripts/tests/test_progress.py` shows each state from a
    log, a state file and stubbed `gh` output, the marker recognised
    only as a last line and only in its exact form (a step's own `exit
    0` or `done` not), the stall flag at the third unchanged row and not
    the second, a reviewer whose only change is its age flagged, the
    count carried across a restarted tick, and no line removed by the
    tick. Seen in the repository
    as the building pull request leaves it.

- **R14. Documents in step, and what came before.** Every document that
  names a script under `.claude/`, the way briefs are filled, how tests
  are run, the merge steps, the backup, the progress watcher's states,
  the tables and the dashboard (R15, R16, R17), how state folders are
  named and renamed (`prs rename`), temporary helpers, or
  the settings particular to one computer is brought into line in
  the building pull request ("Change one, check them all"): among them
  CLAUDE.md ("Keeping state on local disk", "Let the maintainer watch
  anything long", "Dividing the work" with its sentences that a
  reviewer's row shows "never what its state file says" (R13's
  exception) and that each piece of work has a table of its own (R15's
  coordinating table), the lesson "Fill each round's brief from its
  template"), `docs/this-repository.md` (Merging, the
  local backup, "Keeping state on local disk", the start of every pull
  request), `docs/claude-code-setup.md`, every template in
  `docs/reviewing/` and `docs/sessions/`, `.gitignore`'s comment on
  `.claude/`, and the specs the search of other specs and ADRs listed.
  Each retired practice says what was done, what is done now, and why.
  - *Check:* a search of the pull request's head, with each file's lines
    joined (CLAUDE.md's lesson "A search for a phrase in Markdown misses
    it wherever a line wraps"), for `merge-check.sh`, `backup-to-icloud`,
    `fill in every` and `<placeholder>`, finds only history notes and
    records of earlier dates, and none in any template of
    `docs/reviewing/` or `docs/sessions/` (among them
    `docs/reviewing/lessons-review.md` and
    `docs/sessions/pull-request-session.md`, where today the phrase
    wraps) (the rules about the stale copy of
    `.claude/tools/` the app puts in a worktree stay, as this spec keeps
    them); each place it lists is read and named in the building pull
    request's description; the fact check reads each change against this
    spec. Seen in the repository as the
    building pull request leaves it.

- **R15. One table to watch, and one view of the open pull requests
  (T191).** The tick, which the coordinating session runs from the main
  checkout, copies into the coordinating session's `progress.md` in the
  main checkout every row added to a pull request's `progress.md`
  (spec 0011's R5 and R6; R16's steps included), at the pass after it
  is added, its `Work` cell starting with the pull request (`#55`), or
  before it has one with its branch's description, and a colon. Only
  the tick writes the coordinating table for a pull request: a pull
  request's session never writes anything in the main checkout's
  `.claude/` (spec 0013, F34). The tick records, in each pull request's
  folder, under that folder's lock, in `progress.copied`, the text of
  the newest row it copied, so a restarted tick copies each row once:
  at each pass it copies the rows above that row. A change to the
  title line alone (the retitle when the pull request is opened, spec
  0011's F10) copies nothing again. When that row is no longer in the
  table (the table was started afresh, or edited by hand), the tick
  copies every row of the table as it now is, once, and records it
  again (F22). A
  copied row doesn't change the coordinating folder's `progress.last`,
  so the tick still gives the coordinating session's own work its row
  when none of its own was added for 50 seconds. When the copy is
  refused (F18), the pull request's own rows stay, the tick prints the
  refusal, tries again at its next pass, and goes on. A session's
  rows start when the coordinating session launches it: as it adds the
  session's line to `pull-requests.tsv`, it starts the session's table
  in its state folder with a first step, "launched" (R16), which reaches
  the coordinating table too. The coordinating table's title is
  `# Progress: all sessions`, and it is never started afresh for a pull
  request or a launch: CLAUDE.md's rule that each piece of work has a
  table of its own, started afresh under its title with the previous
  file kept, holds for each pull request's own table; the coordinating
  session starts its own afresh (keeping the old one as
  `progress-<YYYY-MM-DD>.md`) only when no pull request is open, or when
  it has no table at all (nothing is lost then), which clears F18's
  missing table; a table there in another form is cleared by moving it
  aside and starting one, at any time.

  The dashboard the tick rewrites (`.claude/state/dashboard.md`, spec
  0011's R6) becomes the one view of the open pull requests: its header
  row `| Branch | PR | Stage | Work running | Last row |`, a row for each
  line of `pull-requests.tsv` in its order, the branch cut to what
  follows its last `/` and then without a leading `YYYY-MM-DD-` date
  (`spec-tracked-helpers`), the number (or `-`) and stage as they are,
  the work running as the dashboard gives it today but with each name
  shown without the branch's description and the `-` after it where
  the name starts with them (`builder-check-0014-2`; the names
  themselves, in watch lines and state files, are unchanged), the last
  row's time as today, and the coordinating session's row as today. With no line, a
  row saying no pull request is open; when the state root or the list
  can't be read, one row saying "couldn't look" and why; a line that
  can't be read, a row naming its number. Its title line stays as spec
  0011's R6 sets it, and the check of its lines 1, 3 and 4 before a
  rewrite compares line 3 with the new header; a file whose lines 1, 3
  and 4 are exactly spec 0011's old form is rewritten in the new form,
  once, rather than refused (F19). `pull-requests.tsv` itself is unchanged. The temporary
  `.claude/state/pull-requests-view.md` goes with its helper (R2).

  Under the dashboard's table the tick shows the account's usage: the
  5-hour limit, each weekly limit and the usage credits, each with its
  share used and when it resets, and the time it was read. No script
  can read these figures, which only the desktop app's `get_usage` tool
  gives a session, so the coordinating session reads them and writes
  them with a new command, `progress.py usage`, which takes one line
  per limit on its standard input (`<limit>	<used>	<resets>`),
  refuses a line not in that form, and writes `.claude/state/usage.md`
  whole, stamped with the time from the clock, under the dashboard's
  lock. The coordinating session refreshes it each time it has an
  update on any pull request (a session's report, a stage change, a
  merge), and whenever it hasn't been rewritten for 5 minutes, reading
  the usage again even when no pull request has changed, and again
  every 5 minutes after that (the maintainer's decisions above); how it
  is woken for that is the build's choice. The tick copies that table
  under the dashboard's, with "read <HH:MM>, <m> min ago", and adds
  "stale" once it is more than 5 minutes old; with no `usage.md`, a
  line saying the usage hasn't been read yet.

  Each pull request's state folder is named for its branch's
  description, exactly the part after the branch's last `/` (the whole
  name when it has none): `prs add` refuses a line whose state folder
  isn't, and one whose folder is there already holding a `work.md`
  whose `Branch: ` line (the line the coordinating session writes in
  every work file it makes, `Branch: <branch>`, as it does today) is
  missing or names another branch, compared exactly. After a failed rename (spec 0013, F3), the
  coordinating session runs a new command, `prs rename --branch <old>
  --to <new>`, which, holding `pull-requests.lock`, renames the state
  folder to the new branch's description and then rewrites the line's
  branch and folder; it refuses, changing nothing, when the new name is
  taken or the folder's `watching.txt` lists anything, and puts the
  folder back if writing the line fails. The brief template in
  `docs/sessions/` and `docs/this-repository.md` name it in place of
  "`prs remove`, then `prs add`".
  - *Check:* `test_progress.py` shows a pull request's rows copied by
    the tick to the coordinating table with their prefix (the number, or
    the branch description without one), each once across a restarted
    tick and across a pull request's table started afresh, none copied
    again by a retitle, `add` and `step` in a pull request's folder writing nothing in
    the main checkout, the coordinating `progress.last` unchanged by a
    copy, a table started at launch with its first step, a refused copy
    (a broken coordinating header) keeping the pull request's rows and
    tried again; `start` in the coordinating folder refused while
    `pull-requests.tsv` lists a pull request and its table is there, and
    allowed when it isn't; and the dashboard rewritten with the five columns, the
    branch without its date and the names without the branch's
    description, from a sample `pull-requests.tsv`, its "couldn't look"
    and unreadable-line rows, an old-form dashboard rewritten and another
    form refused, and the tsv unchanged; `usage` writing `usage.md` from
    three lines and refusing a line of another form, the dashboard
    showing the usage with its age, "stale" past 5 minutes, and the
    line for no `usage.md`. `test_pr_state.py` shows `prs add` refusing a
    folder named otherwise, one whose work file names another branch,
    and one whose work file has no `Branch: ` line,
    and `prs rename` renaming folder and line, refusing a name taken or
    a folder with work listed, and putting the folder back when the
    line can't be written. Seen in the repository as the building pull
    request leaves it.

- **R16. A session's own steps (T192).** Every session, the
  coordinating session included, runs `progress.py step <text>` (with
  `--dir` for a pull request's folder) as it starts each step of its
  own: for a pull request's session, among others, deleting the stale
  copies, renaming and resetting its branch, reading its brief and work
  file, the search of other specs and ADRs, drafting, each commit and
  push, each review round's fixes, assembling, and waiting for
  approval; for the coordinating session, the start-of-pull-request
  checks, filling a brief, starting a session, adding its line, handing
  out IDs, each merge and each removal. `step` adds a row (its `Work`
  cell `own step`, its `State` the text) and records the text and the
  time it started in the folder's `progress.step`, under the folder's
  lock. The brief template in `docs/sessions/` and CLAUDE.md's
  "Dividing the work" say so. When nothing the folder's watch list
  names is listed (a line in an "ended" state still counts as listed
  until it is taken off), the tick's row for the folder gives the last
  step and the time since it started (`own step: <text>, <m:ss> so
  far`), never "no work running" while a step is recorded; a step whose
  text starts `waiting for` or is `done` is shown without the `own
  step:` prefix, and isn't flagged by R13's count, which applies to
  every other step row as to a watched line. A missing or unreadable
  `progress.step` gives "no work running", as today.
  - *Check:* `test_progress.py` shows `step` adding its row and
    recording the step, the tick's row giving the step and its time when
    nothing is listed, a "waiting for …" step shown bare and never
    flagged, another step flagged after three unchanged rows, and a
    missing `progress.step` giving "no work running"; the two documents
    say so. Seen in the repository as the building pull request leaves
    it; that sessions add the rows is seen only after the merge, in the
    tables.

- **R17. A fork's watch line (T193).** A fork's watch line names its
  state file, which must be in the folder's own state folder, and one or
  more paths inside the checkout the fork works in: for a pull
  request's folder, the worktree `pull-requests.tsv` names when `watch`
  runs; for the coordinating session's, the main checkout. `watch fork`
  resolves each path (a relative one against that checkout, links
  followed, a path that doesn't exist yet allowed) and refuses any that
  doesn't fall inside the checkout's resolved top, naming it, writing
  nothing; the tick reads the fork's diff in that checkout. Spec 0011's
  R6 points here.
  - *Check:* `test_progress.py` shows `watch fork` refusing a path
    outside the checkout and a state file outside the state folder,
    accepting a relative path, a path through a link to inside the
    checkout and one not yet made, and the tick giving the diff for a
    path inside it. Seen in the repository as the building pull request
    leaves it.

## Failure cases

- **F1.** The merge script's copy in the main checkout is older than
  the pull request being merged, which changes it: the main checkout's
  copy runs, as R4 says; the change takes effect from the next merge
  after it. Under R4.
  - *Check:* R4's check covers it; `docs/this-repository.md` says so.
- **F2.** The merge lock is held for this pull request but `main` moved
  since it was taken (another pull request merged by hand on GitHub):
  `gh pr merge` refuses because the branch is behind, GitHub says the
  pull request is still open, and the merge script exits 1 having merged
  nothing, saying so; the coordinating session releases the lock as spec
  0013's R15 says. Under R4.
  - *Check:* a test with `gh pr merge` stubbed to refuse and `gh pr
    view` to say open shows exit 1 and the message.
- **F3.** The merge succeeds but reading back what GitHub recorded
  fails (a network error): the script exits 2 saying the merge is done
  and the comparison couldn't be made, and the coordinating session
  compares by hand before releasing the lock. Under R4.
  - *Check:* a test with the read-back stubbed to fail.
- **F4.** gitleaks isn't installed or isn't the pinned version: the text
  check stops with exit 2 before reading the text. The pin is read from
  `GITLEAKS_VERSION` in `.github/actions/install-gitleaks/action.yml`,
  the one place it is set, at the commit whose rule files are read (the
  head for `squash`, `origin/main` for `pr`); when it can't be read, the
  check stops with exit 2 too. Under R5.
  - *Check:* tests with gitleaks missing from `PATH`, a stub reporting
    another version, and an `action.yml` without the value.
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
- **F16.** A session's branch rename failed (spec 0013, F3): `prs
  rename` replaces the line's branch and renames its state folder to
  match; when that name is taken, it refuses, and the coordinating
  session tells the maintainer. Under R15.
  - *Check:* R15's check.
- **F17.** A session's work ends in no pull request (given up, or
  folded into another): its rows carry its branch's description to the
  end, and its line goes as spec 0013's removal of a worktree without a
  pull request says. Under R15.
  - *Check:* R15's check, a line with `-` for its number.
- **F18.** The coordinating table is missing or not in spec 0011's form
  when a pull request's row is added: the pull request's own table gets
  its row, and the tick's copy is refused as R15 says (it prints the
  refusal, tries again at its next pass, and goes on; spec 0011, F5). A
  time-out on the coordinating table's lock is handled the same way.
  What clears it: for a missing table, the coordinating session's
  `start`, allowed then (R15); for one in another form, moving it aside
  and `start`; a time-out clears itself. Under R15.
  - *Check:* R15's check, the coordinating table's header broken.
- **F19.** The dashboard on disk is in spec 0011's old form when the
  build first runs: the tick rewrites it in the new form, once, as R15
  says; a dashboard in any other form is refused, as today. Under R15.
  - *Check:* R15's check, an old-form dashboard.
- **F20.** The fetch of `origin/main` that `pr` needs fails (no
  network, a credential prompt refused): it stops with exit 2, saying
  it couldn't fetch, and the text isn't posted. Under R5.
  - *Check:* R5's check.
- **F21.** The setup check runs between the building pull request's
  merge and Rollout's step 3: the three local tools Rollback keeps are
  listed in R12's table as R12 says, so they aren't reported; the
  scripts of finished work are deleted at step 2, right after the
  merge; and those of pull requests still open are listed under their
  pull request until it is done. Under R12 and Rollout.
  - *Check:* R12's check, rows naming "spec 0014, Rollout step 3" and an
    open pull request, and one naming a pull request no longer open
    reported.
- **F22.** A pull request's table is started afresh, or edited by hand,
  after the tick has copied some of its rows: its record of the newest
  row copied no longer matches, so it copies the table's rows as they
  now are, once, as R15 says. Under R15.
  - *Check:* R15's check, a table started afresh after a copy.
- **F23.** The coordinating session doesn't refresh the usage (it is
  busy, or `get_usage` fails): the dashboard keeps the last snapshot
  with its age, marked stale past 5 minutes, so an old one is plain,
  and the coordinating session tries again every 5 minutes. Under R15.
  - *Check:* R15's check, a snapshot 6 minutes old.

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
  runs it so. Its JSON report (`-r - -f json`) gives each finding's
  `RuleID` and `StartLine`, and with `--redact` shows `Match` and
  `Secret` as `REDACTED`; without `-v` its own output gives only the
  count. Relied on by R5's report of a finding. Evidence, 2026-12-11:
  the main session ran it on a token made of random characters: exit
  3, `leaks found: 1`, and the report's `RuleID` `github-pat`,
  `StartLine` 1, `Secret` `REDACTED`.
- **gh 2.103.3's `gh pr view --json headRefOid,statusCheckRollup`.**
  Each check run is an object with `__typename` `CheckRun`,
  `workflowName`, `name`, `status` and `conclusion`. Relied on by R4,
  and by R4's test, which uses the sample below as its rollup.
  Evidence, 2026-12-11: `<work>/samples/gh-pr-view-54-rollup.json`, the
  rollup of #54: eleven `CheckRun`s, each `COMPLETED` and `SUCCESS`,
  named as the workflows' jobs (`gitleaks`, `semgrep (gate)`, `checkov
  (report)`, `accessibility (gate)` among them).
- **GitHub's squash merge recording the given subject and message.**
  Relied on by R4's step 4, which reports any difference rather than
  assuming none. Evidence: CLAUDE.md's lesson on squash merges.
- **gh 2.103.3's `gh pr view <n> --json state,mergeCommit`.** It gives
  `state` (`MERGED` once merged) and `mergeCommit.oid`. Relied on by R4's
  step 3, after a failed merge command, and step 4, which reads the
  merged commit's message with `gh api
  repos/<owner>/<repo>/commits/<oid> --jq .commit.message`. Evidence,
  2026-12-11: `<work>/samples/gh-pr-view-54-state.json` (`{"mergeCommit":
  {"oid":"e1ed34bd…"},"state":"MERGED"}`, exit 0) and
  `<work>/samples/gh-api-commit-message-54.txt` (#54's recorded subject
  and message, exit 0).
- **The desktop app's `get_usage` tool.** It gives a session the
  account's 5-hour limit, weekly limits and usage credits, each with its
  share used and when it resets. Relied on by R15's usage table, which
  the coordinating session writes from it. Evidence, 2026-12-11:
  `<work>/samples/usage-snapshot.md`, the coordinating session's
  snapshot read at 15:51 (four limits, each with its share and reset).
- **Python's `unittest` output.** A module prints `Ran <n> tests`, and
  exits 0 when they pass; one that runs no tests prints `Ran 0 tests`,
  and exits 5 with "NO TESTS RAN" in Python 3.13 and later but 0 with
  `OK` in 3.9.6 (CLAUDE.md's lesson), so R9 reads the count. Relied on
  by R9. Evidence, 2026-12-11: `<work>/samples/unittest-none.txt` (a
  module with no tests, Python 3.15.2, exit 5),
  `<work>/samples/unittest-run.txt` (a module of 17 tests, exit 0), and
  the run under `/usr/bin/python3` 3.9.6 the lesson records.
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
  (R13, R15, R16, R17); `scripts/pr-state.py` and its tests (R15's
  state folder names); `scripts/check-claude-setup.py` and its tests (R12);
  `.github/scripts/scan-locally.sh` (R11);
  `.github/scripts/check-reads.sh` and `.github/scripts/scan-needed.sh`
  (R10: `script-tests` added to `is_known_check`, reading every tracked
  file, and `scan-needed.sh`'s self-test covering it);
  every template in `docs/reviewing/` and `docs/sessions/` (R8, R13,
  R16); CLAUDE.md; `docs/this-repository.md`; `docs/claude-code-setup.md`;
  `docs/lessons-evidence.md` (rows of the rules and lessons changed);
  `.gitignore`'s comment; `docs/08-making-changes.md` where it says how
  tests or merges are run, and §2.4's list of required checks once
  **Script tests** is required; the pointers this pull request adds to specs 0002, 0004, 0011 and 0013
  stay as they are, and the build changes no other spec (specs 0001 and
  0012 were found to agree) where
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
runner passes in the checkout and with `--copy` on the newest Python
installed, and R10's run passes on its head, on the lowest version
(which needn't be installed locally).
`text-check.py` is shown to fail on a real-looking token made at random
(R5), and the building pull request's session runs the merge script's
`check` on it from its own worktree, as R4 allows, before it is merged
by the old merge check (Rollout).

## Rollout and rollback

Nothing is published with the site, and nothing needs AWS. In order:

1. The building pull request merges by the old local merge check, as
   today, since the new script isn't on `main` until it has merged.
2. The maintainer makes `<state root>/local-settings.json` from the
   example, with the backup's two folders, and the coordinating session
   runs the new backup once, and deletes the scripts of finished work
   and the old scanner cache (R2), retitles its own table `all
   sessions` (`progress.py retitle`), keeping the three local tools R12's
   table lists until step 3; the scripts in the state folders of pull
   requests still open are listed in that table under their pull
   request, and deleted when it is done.
3. Once the new merge script has made a merge, the coordinating
   session deletes the three local tools and removes their rows from
   R12's table, in the next pull request's first commit, then runs
   R12's check, and records both in the next pull request's changelog
   entry.
4. Once **Script tests** has passed on `main` and on each pull request
   for a week (T186 fixed or shown not to recur), the maintainer makes
   it a required check in the ruleset, and the next pull request adds it
   to the list of checks that must pass at a merge (R4, R10).

Rollback: revert the building pull request; the local merge check and
backup are kept, unchanged, until step 3, so a revert before then needs
nothing more. Step 3 waits until the new merge script has made at least
one merge. After step 3 the building pull request isn't reverted whole,
since a revert would remove the merge check with nothing to take its
place: a fault in the new scripts is fixed forward, in a pull request
merged by the merge script as it is, or, when it can't run, merged by
the maintainer on GitHub, the exception the ground rule "Merging" keeps
for a merge made by hand, with the subject and message checked by hand
to the same standard first.

## Open questions

None. The maintainer answered the draft's three on 2026-12-11 (its
decisions above).

## Follow-ups

- T55: the rest of its command blocks, and CLAUDE.md's force-push step.
- T93: code coverage.
- T186: the flaky test of `scripts/progress.py`, before R10's check is
  made required.
- T15: running the review rounds in Actions, which can use R8's script.
