# Changelog

What has been done, newest first by the date each entry was written: one entry
per merged pull request (except Dependabot's dependency updates, which the git
history records), naming any [TODO.md](TODO.md) items it closed. How this file
is kept is in [CLAUDE.md](CLAUDE.md#tracking-work-todomd-and-changelogmd).
Work from before this file started is in the git history.

## 2026-12-12

- **Record follow-up items T212, T215 and T216**
  ([#65](https://github.com/austinareafirewise/website/pull/65)).
  TODO.md gains three items under spec 0014, each to be built through
  an amendment of it: T212, to show every piece of work going on in the
  dashboard, a session's own step and the coordinating session
  included, and to find why the app's file pane shows the dashboard
  late; T215, to stop `scripts/progress.py watch` adding a second line
  with a key already watched, which `unwatch` can't then clear; and
  T216, a documented route for merging a Dependabot pull request, which
  has no worktree or line in `pull-requests.tsv` for `scripts/merge.py`
  to use. Carried over from the merges of #62, #63 and #64.

## 2026-12-11

- **Build of spec 0016: lint with ESLint in a workflow of its own, as a
  report**
  ([#63](https://github.com/austinareafirewise/website/pull/63)). ESLint
  10.16.0 and its plugins, each pinned at an exact version past the
  seven-day wait and locked by hash, are installed from
  `.github/eslint/`, with Node 26.14.0 pinned by version and SHA-256,
  and configured with every rule of each plugin, through its strictest
  preset or every rule it offers, and typescript-eslint's strict
  type-checked set, at error, each rule left off with its reason beside
  it, with directive comments ignored and reported, and a page holding
  one of eslint-plugin-html's own refused. A new workflow, **Lint**,
  runs it as `eslint (report)` through Security scan's scripts: it
  decides first whether a push brings anything new for it, catches a
  known-bad sample of each kind of file, fails closed when ESLint
  couldn't look (when ESLint stops on a file, naming the error, and the
  file and the rule where ESLint gives them), and prints only the count
  of findings, each counted once by rule, file, line and column, alike
  in CI and locally. Its exceptions go in
  `.github/scan/eslint-allowed.txt`; `.github/scan/README.md` records
  what covers each query of CodeQL's JavaScript security-and-quality
  suite here; docs/08 names the check. Script tests installs ESLint, so
  the scan's tests run in CI. Spec 0016's status is now *implemented*.
  `.github/a11y/.npmrc` holds the accessibility check's packages to the
  same wait. Semgrep's exceptions list the new tests' subprocess calls.
  Closes T124 and T133; T201 and T204 no longer wait on T124, and T43
  counts Lint among a push's 13 jobs. Carried over: spec 0014's Rollout
  step 3 is done, so the setup record's table of local scripts loses its
  three rows for the local merge check, backup and pull-request viewer,
  which the coordinating session deleted on 2026-12-12 once
  `scripts/merge.py` had made two merges (#61, #60), and
  `docs/this-repository.md` no longer describes them as kept; the setup
  record also follows the desktop app's superpowers plugin, updated to
  7.1.0, and the sync round of the terminal Claude Code, which updated
  itself to 2.1.346 (four synced plugins' new hashes, and three synced
  skills the account now offers as plugins removed). T205 (new): the
  progress tick's line for a session's own step. T206 (new): the spec
  and ADR indexes as a shared file for pull requests open at once. T207
  (new): the progress table rolled by size. T208 (new): the setup check
  and synced generation folders. T210 and T211 (new): try again the
  rules turned off because they stop ESLint. T214 (new): Semgrep's
  findings counted alike in CI and locally. T162 records CLAUDE.md's
  length as Claude Code 2.1.346 measured it. Lessons: Claude Code's Bash
  tool refusing a heredoc inside `$(...)`; ESLint's report giving
  `fatal` only to messages with no rule, and `line` 0 or none; Claude
  Code's sync adding a `~g<N>` suffix to a plugin's folder that its
  manifest leaves out; eslint-plugin-html running every rule over the
  pages' HTML, and its directive comments outside `noInlineConfig`;
  ESLint's crash output naming its cause at the top; a rule stopping
  ESLint from its command line only; a rule that needs options stopping
  the whole run; a preset turning off another plugin's rules once its
  `files` are replaced; and npm's abbreviated package document having no
  publish dates.

- **Spec 0016: add a sixth reason to R4 for turning a rule off**
  ([#62](https://github.com/austinareafirewise/website/pull/62)). An
  amendment to spec 0016's R4, as the maintainer decided on 2026-12-12:
  a rule may be turned off when it can't run on a file as R4 sets it
  up, because it stops ESLint there (off only for the files and rules
  seen to fail, each named, with a TODO.md item for each cause to try
  it again when a package it names moves or one of its files changes)
  or because it needs options,
  or a file, the spec doesn't give it (off for every file, T201 to
  decide). In the same amendment, also the maintainer's decisions:
  every `@stylistic` rule is on, not only those its `all` preset turns
  on, each left off with an R4 reason; and a rule marked experimental
  stays off, as a deprecated one does. F15 to F18 and the evidence the
  build of spec 0016 found are added, and T201's row names the eight
  rules that wait on it. Seven lessons about ESLint and its plugins,
  found by the builder checks and review rounds, are recorded in
  CLAUDE.md.

- **Spec 0016 and ADR 0025: lint with ESLint, pinned and run in our own
  Actions** ([#60](https://github.com/austinareafirewise/website/pull/60)).
  Spec 0016 (*approved*) specifies ESLint for the JavaScript in `src/`
  and `lambda/`, and the pages, styles, data and documents around it,
  set up broadly with well-maintained plugins, pinned with hashes under
  the seven-day wait, and run in a workflow of its own, **Lint**, as
  `eslint (report)` until its findings are dealt with (T201, new); its
  build also takes on T133. ADR 0025 (*accepted*) records the choice,
  and that GitHub's CodeQL, Code Quality and the ruleset's two rules
  that require their results were weighed and left off for now (T125).
  T124 now points to the spec; T203 (new) records that
  `scripts/merge.py` can't take a new job in a workflow it lists, and
  T204 (new) that `scanner-pins.py` doesn't yet report Node's pin; T43
  counts Script tests among a push's jobs.
  Lessons: a section a check counts mustn't sit where a log is
  appended; ESLint 10 applying a suppressions file and a nested
  configuration by itself, exiting 0 for a file given but not linted
  (its "File ignored" messages carrying no line), carrying each file's
  text in its JSON report, and giving a finding at one point no
  `endLine`; eslint-plugin-html working beside `@html-eslint` only
  without `language`; a list endpoint leaving out what each entry
  holds; and GitHub's Code Quality list not being a CodeQL suite at a
  commit.

- **Correct docs/08 on how the site stack is deployed** ([#61](https://github.com/austinareafirewise/website/pull/61)). `docs/08-making-changes.md` §3.2 called the site stack, `aafa-site`, the "same shape" as the two stacks deployed with `aws cloudformation package` and `deploy`; it now says it isn't, since its template, `infra/site-stack.yaml`, holds no Lambda code for `package` to upload, and still points to `docs/02-deploy-stack.md`, which creates it in the CloudFormation console, as `docs/05-runbook.md` deletes it. Closes T121. Adds T202 (fresh sessions at natural breaks, and retiring the old ones when a fresh coordinating session starts).

- **Build of spec 0014: track every script the work runs, keep only data
  local** ([#59](https://github.com/austinareafirewise/website/pull/59)).
  Builds every requirement of spec 0014 (now *implemented*) and ADR
  0024. New tracked scripts, each with tests in `scripts/tests/`:
  `scripts/merge.py` (the merge steps: the head's required checks
  compared from both sides, the squash text checked, the merge pinned to
  the head under the merge lock, and what GitHub recorded compared; run
  from the main checkout's copy) and `scripts/text-check.py` (a squash
  subject and message, or a pull request's title and description,
  checked against both secrets rule files, failing closed) (T14, T19,
  and T55's merge steps); `scripts/backup.py`, with its destinations in
  the state root's `local-settings.json` (example:
  `scripts/local-settings.example.json`); `scripts/fill-brief.py`, which
  fills every brief template, now written with `{{name}}` values, named
  blocks and an include line; `scripts/run-logged.py`, a wrapper ending
  a long command's log with the `WORK COMPLETE:` marker; and
  `scripts/run-tests.py`, the one way to run the scripts' tests, from
  the checkout or a copy, on Python 3.12 or later (T157, T150). A new
  check, **Script tests** (`.github/workflows/script-tests.yml`), runs it
  on every push and weekly on Python 3.12, defined in `check-reads.sh` as
  reading every tracked file; it isn't yet required (T93's first part;
  code coverage stays in T93). `.github/scripts/scan-locally.sh` runs
  several tools, logs each status and ends with the marker, its header
  saying zizmor needs `GH_TOKEN` and the cache is shared (T137).
  `scripts/progress.py` reads the end marker, flags a line unchanged for
  three rows (T188), copies every pull request's rows into the
  coordinating table and rewrites the dashboard as the view of the open
  pull requests with the account's usage under it (T191), shows a
  session's own steps (`step`; T192), and reads a fork's diff again, its
  watch line now limited to paths inside its checkout (T193);
  `scripts/pr-state.py` checks a state folder's name and adds `prs
  rename`. `scripts/check-claude-setup.py` reports a script under the
  main checkout's `.claude/` or in the state root that the setup
  record's new table of local scripts doesn't list, and three of its
  `pathlib` calls now use its stat-based helpers, so its tests pass on
  Python 3.13 and 3.12. CLAUDE.md, `docs/this-repository.md`,
  `docs/claude-code-setup.md`, `docs/08-making-changes.md`, every brief
  template and `.gitignore` say so, each retired practice with what was
  done before and why it changed; three lessons are recorded (a test suite
  run only on the newest Python; Python's exit 120 after its output's reader has gone;
  git conflicting on neighbouring lines). The local
  merge check, backup tool and dashboard helper are deleted after this
  merge, once the new merge script has made a merge (spec 0014,
  Rollout). Adds T198 (making Script tests required) and T199 (rules on switching off the git hooks and on deleting throwaway branches). Closes T189, T14, T19, T150, T157, T188, T191, T192, T193
  and T137; T55 and T93 keep what remains.

- **Spec 0015: write every date and time the repository records in UTC,
  in ISO 8601** ([#58](https://github.com/austinareafirewise/website/pull/58)).
  Adds spec 0015 (`docs/specs/SPEC-0015-dates-in-utc.md`), approved by
  this merge, for T185 as the maintainer widened it: every date and time
  written into committed text from its build on is in UTC, in ISO 8601
  (a date as its UTC date, a time with `Z`), with nothing already
  written rewritten and short-lived local files left in local time; the
  rules that date CHANGELOG.md's entries and the monthly review of
  lessons by the maintainer's own time zone change to UTC; and a
  tracked script checks the lines each pull request adds to Markdown.
  The website's own dates stay in US Central for now. Spec 0012's R6
  points to spec 0015. Adds T197 to TODO.md, for perhaps letting a
  visitor choose their own time zone and format later, and T200, on how
  the merge lock gives its time; notes the spec on T185's row; and
  records on T155's row that it needs no spec of its own, being built
  against spec 0005's amended R1 after spec 0014's build. Closes none,
  since the spec's build closes T185. Also records three lessons in
  CLAUDE.md about git (an external diff or `diff.noprefix` replacing
  `git diff`'s patch while it still exits 0, a pathspec's case not
  following `core.ignorecase`, and a pathspec read from the folder git
  runs in, which `diff.relative` narrows even with `top`), and adds to
  the lesson on closing Terminal tabs that the setpgid notice also comes
  from foreground commands.

- **Spec 0014 and ADR 0024: track every script the work runs, keep only
  data local** ([#56](https://github.com/austinareafirewise/website/pull/56)).
  Adds spec 0014 (`docs/specs/SPEC-0014-track-every-script.md`), approved
  by this merge, and ADR 0024, accepted by it: every script the work runs
  is to be tracked in `scripts/` with tests, and only data and one file
  of settings particular to the computer kept locally, a temporary
  helper allowed only until a tracked script replaces it (T189); a
  tracked merge script and one check of the text Claude publishes
  against the secrets rules (T14, T19, and T55's merge steps); one
  runner for the scripts' tests, run in a new CI check on Python 3.12
  (T157, T93, T150); `scan-locally.sh` running several tools (T137);
  and, for the progress tables, an end marker the watcher reads with a
  flag for a stall, one table carrying every session's rows from its
  launch with its own steps, the dashboard as one narrow view of the
  open pull requests with the account's usage under it, and what a
  fork's watch line names (T188, T191, T192, T193). Specs 0002, 0004,
  0011 and 0013 point to it where its build will change their rules.
  Adds T191, T192, T193, T195 and T196 to TODO.md (the last two, tests
  for `scripts/fire-danger-signs.py` and `scripts/clean-hoa-export.ps1`,
  which stay), and notes spec 0014 on the rows it takes on; closes none,
  since its build does that. Also records six lessons in CLAUDE.md about
  gitleaks' `stdin` (what it prints without `-v`, its two output
  streams, its colours in a pipe, and the current folder's
  `.gitleaks.toml` it reads without `-c`), git refusing a path outside
  the repository in `diff` and `status`, and `unittest`'s exit status
  when no test ran.

- **Correct the setup record's Claude Code version and the runbook's
  sign-in page note**
  ([#57](https://github.com/austinareafirewise/website/pull/57)).
  The start-of-pull-request check's carry-over: `docs/claude-code-setup.md`
  now records Claude Code 2.1.345, run by the worktree sessions started
  that afternoon, in its used table and its Versions table, and its
  Versions prose says the check reads the version of whichever session
  wrote last. While the coordinating session runs 2.1.341 and the
  worktree sessions 2.1.345, the check can't be relied on to exit 0 at
  any given moment: it exited 0 in this pull request's worktree at 15:09
  Central, and at about 15:12, from the main checkout, the same record
  gave "version changed: Claude Code is 2.1.341" (T194).
  `docs/05-runbook.md`'s "The sign-in page's appearance" no longer says
  the page's look has no CloudFormation resource; it says the stack's
  template doesn't set it. T123's row now names only the comment in
  `infra/cognito-hosted-ui.css` and the choice of moving the CSS into
  the stack. Adds T194.

- **Correct docs/08's branch deletion after a squash merge**
  ([#55](https://github.com/austinareafirewise/website/pull/55)).
  `docs/08-making-changes.md` §2.3 now says that after a squash merge
  `git branch -d` deletes a branch while its upstream still contains its
  head, and refuses once that ref is gone, rather than always refusing;
  that the branch's head is checked against the commit that was merged
  before `-D`; and that `gh pr merge --delete-branch`, run in the linked
  worktree that holds the branch, leaves the local branch, which the
  worktree's removal deletes (CLAUDE.md's lessons on both, and
  `docs/this-repository.md`'s "Merging"; the first reproduced again in a
  throwaway repository with Apple Git 2.54.0). T177's row now says T176
  corrected docs/08 §2.3. Closes T176. Also records the move of the
  shared state to the state root, made after #54 merged (e1ed34b), at
  03:27 to 03:28 Central on 2026-12-11: `python3 scripts/pr-state.py
  make-state-root`, `move-state` (which moved `pull-requests.tsv`, the
  TODO.md ID counter and `memory/`; there was no `specs/` to move),
  `python3 scripts/setup-claude-memory.py`, `python3
  scripts/check-claude-setup.py` (no differences) and the backup each
  exited 0, `prs count` gave 0 and the merge lock was free; the
  coordinating session, the only one running, was restarted at 03:32,
  and the maintainer added the state root to its folders at 14:52.
  CLAUDE.md, `docs/this-repository.md` and `docs/08-making-changes.md`
  now say that R1's exception, which had every pull request worked in
  the main checkout until the state moved, ended then, and
  `docs/reviewing/README.md` that the state has moved. #54's entry below
  now names README.md among the files that mark a merge by hand as out
  of the norm. The setup record gives the desktop app as 19.9903.1, with
  Claude Code 2.1.341 in the coordinating session and 2.1.345 in the
  worktree sessions started that afternoon. Closes T184. Lesson: a
  worktree session's transcripts are in a project folder of their own.

- **Build of spec 0013's state root and T180**
  ([#54](https://github.com/austinareafirewise/website/pull/54)). Builds
  spec 0013's amendment of 2026-12-11. `scripts/pr-state.py` keeps the
  shared state (`pull-requests.tsv`, the TODO.md ID counter, the locks)
  in the state root beside the main checkout, which no script makes as
  a side effect: a missing one is "couldn't look" (F33). New commands
  make the state root with the list's header (`make-state-root`), move
  the old state into it once, refusing and moving nothing while
  anything is open or held or a target is in the way (`move-state`), and
  print its path (`state-root`); the removal check reads the work file
  there. `scripts/setup-claude-memory.py` points the auto-memory folder
  at the state root's `memory/`, refusing a state root inside a git
  checkout in place of the ignore check, and
  `scripts/check-claude-setup.py` expects that place.
  `scripts/progress.py` keeps each pull request's table and watch list
  in the state root, and its tick says "couldn't look" each minute while
  the state root is missing and goes on over the coordinating session's
  own files. The maintainer's local backup tool, which git ignores,
  copies the state root to a folder beside its copy of the checkout, and
  no longer hides an rsync failure or misses untracked files. CLAUDE.md,
  `docs/this-repository.md`, `docs/08-making-changes.md`,
  `docs/claude-code-setup.md`, the briefs
  in `docs/reviewing/` and `docs/sessions/pull-request-session.md` say
  where the state, the memory folder and the details files now live,
  R1's exception while the state moves, R2's permission mode and F36's
  stop. A merge made by hand on GitHub is marked as out of the norm in
  CLAUDE.md's "Merging", docs/08 and README.md, and a merge refused
  because the branch is behind `main` is a known reason to release the
  merge lock.
  Closes T180. T184 now holds only the move itself, made after this
  merges. While the state root didn't exist yet (F35), the build ran the
  setup check at its start and again before approval, each from `main`
  at dfbf359 (exit 0, no differences), ran no backup, and kept the backup tool as it stood
  before the change (SHA-256 `7596e72e…`) to run until the merge. Spec
  0013 is implemented. T186, T187, T188 and T189 added. Lessons:
  watch a command of several steps by what its last step writes; and a
  script that fills a brief is made fresh from the template too;
  macOS's rsync exits 23 when a file vanishes during a copy; and a
  process can't start in a folder it can't enter.

- **Spec 0013: state outside the checkout, merges outside Claude Code,
  wording** ([#53](https://github.com/austinareafirewise/website/pull/53)).
  A pull request of specs and ADRs amending spec 0013. The desktop app's
  hook refuses a worktree session's Edit and Write on the main
  checkout's `.claude/` folder, memory included, so the shared state
  (`pull-requests.tsv`, the merge lock, the ID counter), each pull
  request's state folder and the auto-memory folder move to one state
  root beside the main checkout (`<parent>/<name>-state/`), which every
  script refuses to use until one command makes it, a tested command
  moves the shared files into, the coordinating session adds to its
  folders, and the backup copies to a sibling folder (T184, the
  maintainer's decisions of 2026-12-11). Details files of unfixed
  weaknesses move there too, and until T184's build merges and the
  state is moved every pull request is worked in the main checkout, in
  the order the rollout gives. A merge made by hand on GitHub
  is marked as out of the norm, kept only as an exception (T180), and a
  merge GitHub refuses because the branch is behind `main` becomes a
  known reason to release the merge lock. F1 now says `git worktree
  remove` refuses untracked files only while `status.showUntrackedFiles`
  isn't `no` (T181), R6 gives a fragment's row as `main` has it (T182),
  and R15 has the pull request's session merge `main` under the lock
  (T183). Specs 0001, 0002, 0004, 0005, 0011 and 0012 and the spec
  template point to the state root. Closes T181, T182 and T183. T184
  and T185 added; T184 and T180 stay open for the build, which changes
  CLAUDE.md,
  `docs/this-repository.md`, `docs/08-making-changes.md`, the briefs,
  the scripts and their tests, the backup, and moves the state.
  Lessons: the desktop app refuses a worktree session's Edit and Write
  on the main checkout's `.claude/` folder, its memory folder included;
  `git check-ignore` can't judge a path outside the repository; and
  `gh pr merge --delete-branch` run in the main checkout fast-forwards
  `main` itself; and a search of a checkout's transcripts finds the
  searching session's own.

## 2026-12-10

- **Build specs 0013 and 0011: parallel pull requests and progress
  tables**
  ([#52](https://github.com/austinareafirewise/website/pull/52)). Builds
  spec 0013 (several pull requests at once, each in a git worktree and
  Claude Code session of its own, coordinated from the main checkout),
  spec 0011 as amended in #50 (records kept as tables, and one progress
  table per piece of work), and spec 0004's amended R5 and R7. Three
  tested scripts: `scripts/progress.py`, which keeps a progress table
  for each piece of work and adds a row each minute for all of them from
  one tick; `scripts/pr-state.py`, which keeps each pull request's state
  in the main checkout, hands out TODO.md IDs from one counter, checks a
  worktree before it is removed and holds the merge lock; and
  `scripts/fragments.py`, which assembles the CHANGELOG.md and TODO.md
  fragments a pull request writes under `changes/`, takes an assembly
  out before a merge of `main`, refuses a commit with the script's
  subjects that it didn't make as it stands (F30) and a withdrawn row
  with nothing to cancel (F31), clears every such refusal with its
  `drop` command, verifies that no fragment is tracked at merge, and
  shows whether an approval still stands after a merge of `main`. Their
  169 tests pass, as do all 436 in the seven test modules, and Semgrep
  and Bandit read them clean, with 17 audit findings recorded in
  `semgrep-allowed.txt`. CLAUDE.md,
  `docs/this-repository.md`, `docs/08-making-changes.md`, the pull
  request template, the review briefs in `docs/reviewing/` (which now
  pin the commits they read) and a new session brief,
  `docs/sessions/pull-request-session.md`, say how the work is done.
  Closes T173, T147 and T119; T175's row, done in #51, is removed. T176,
  T180, T181, T182 and T183 added. Lessons: `python3 -I` leaves a
  script's own folder off the import path, `Path.read_text()` turns a
  lone carriage return into a line end, a process can't start in a
  folder that has gone, `status.showUntrackedFiles = no` hides
  untracked files from `git status` and from `git worktree remove`, and
  a subagent is given the session's copy of CLAUDE.md, not the file on
  disk.

- **Spec 0013: assembly commits found by their subject**
  ([#51](https://github.com/austinareafirewise/website/pull/51)). A pull
  request of specs and ADRs amending spec 0013, from the build of its R6
  and the maintainer's decision of 2026-12-10 to amend R6 before the
  build goes on. R6 now finds the branch's earlier assembly commits by
  their fixed subject, "Assembly of fragments", as a take-out is found
  by its own, rather than as the commits that delete files under
  `changes/`, which missed an assembly run after a take-out and a merge
  of `main`. After the review rounds' stop rule was hit, the maintainer
  narrowed the scope and then chose one clearing step: the script's own
  commits are never changed by hand, and what was assembled is changed
  only by later fragments (a later fragment for a row replaces an
  earlier one, and a new withdrawn-row fragment cancels the branch's
  earlier ones for that ID) and another assembly; every refusal a hand
  change causes is cleared by the drop: the fragment script's new `drop`
  command resets the branch to the parent of the commit the refusal
  names and lists the commits to make again, and the session makes again
  what is still wanted, the dropped commit's own change and a merge of
  `main` among it. The assembly refuses an entry or row already in
  place, telling an ID `main` holds (take a new ID) from a hand change,
  and a withdrawn row with nothing to cancel (F31); a new failure case,
  F30, refuses a commit given either fixed subject that the script
  didn't make as it stands; and R1's first push sets the branch's
  upstream, which R10's `git branch -d` relies on. The same amendment
  corrects the note on `git branch -d` after a squash merge in "What it
  relies on", which T175 tracks on the build's branch, where its row is
  to be removed by the build after it merges `main`. T177, T178 and T179
  added. Lessons: `git diff-tree --name-only` shows nothing for a merge,
  `%s` is the whole first paragraph of a message, and a revert's subject
  isn't always `Revert "…"`.
- **Spec 0013 and ADR 0023: several pull requests at once, in
  worktrees** ([#50](https://github.com/austinareafirewise/website/pull/50)).
  A pull request of specs and ADRs, for T173 and T119, from the
  maintainer's request, seven answered questions and three later
  decisions of 2026-12-10. Spec 0013 (*draft* until its final check) sets one git worktree and one Claude
  Code session per pull request, with a coordinating session in the main
  checkout and every pull request's state kept there; CHANGELOG.md and
  TODO.md changes written as fragments, assembled on the branch before
  approval, with TODO.md IDs from one counter; an approval that stands
  across a merge of `main` only when a script shows the pull request's
  own changes unchanged; at most three at once; each worktree removed by
  tested checks once its pull request is done; merges one at a time,
  by the coordinating session alone, under a merge lock; and one
  watcher, with a dashboard, for all of them. ADR 0023 records the options weighed.
  Specs 0004 (R5, R7) and 0011 (R5, R6) are amended to match, and spec
  0004 goes back to *approved*. A throwaway session in a worktree showed
  it uses the main checkout's memory folder. T173 becomes spec 0013's
  build and T119 points to where it is now set; both depend on T147,
  whose row takes spec 0011's amended requirements. Two TODO.md rows (T1,
  T162) put back in the stated order. Lessons: `git worktree remove` deletes
  ignored files, and doesn't look for unpushed commits; `gh pr merge
  --delete-branch` in the branch's own worktree keeps the local branch;
  `git rev-parse --git-common-dir` is relative in the main checkout; the
  desktop app names and bases a session's worktree branch itself, copies
  the checkout's ignored `.claude/` folder into the worktree, and leaves
  the worktree when the session is archived; after a squash merge, `git
  branch -d` depends on a remote-tracking ref it doesn't own; and `git
  branch -m` onto a name that exists fails the same way whatever holds
  it; and the shell's grep refuses some patterns a script's grep reads.
- **Setup check: identical copies count as one, and dates from synced
  manifests** ([#49](https://github.com/austinareafirewise/website/pull/49)).
  Builds spec 0002's amendment of 2026-12-10 (#48).
  `scripts/check-claude-setup.py` now counts a used skill, or a plugin
  command counted as one, found in several places as one when its
  copies are identical and each place has a row in the setup record;
  copies that differ, two installs in one place, and two commands with
  one name stay differences. The hash it takes of a folder stops it with
  "can't look" on any folder it can't list, and a synced copy's
  "Updated" date comes from its account folder's `manifest.json`, read
  by folder name; a manifest of the wrong shape, in the synced folders
  or the desktop app's, is "can't look". The copies check and a plugin's
  skills and commands no longer skip a folder they can't list. On the
  maintainer's computer the check now finds no differences, where it
  found four skills in two places. `docs/claude-code-setup.md` says so.
  Closes T169, T170, T171 and T172. Adds T173 (several pull requests at
  once, in worktrees, as the maintainer asked) and T174 (the script's
  other globs). Review found the copies check passing without reading a
  file in a folder it could list but not enter, and a folder hash's
  "can't look" not saying which plugin or skill; both fixed. Lessons:
  stop a watcher when the work it watches ends, not when one piece of it
  does; `pathlib`'s `is_file()` reads a file it can't look at as absent.
- **Amend spec 0002: identical copies of a used skill count as one, and
  the synced folders' account layout**
  ([#48](https://github.com/austinareafirewise/website/pull/48)).
  A pull request of specs and ADRs, from the maintainer's decisions of
  2026-12-10 and review round 1 of #47. A used skill, or a plugin
  command counted as one, found in more than one place counts as one
  when its copies are identical, and stays a difference when they
  aren't; a plugin installed more than once, and two commands with one
  name, stay differences. R5 describes the layout a Claude Code
  installed apart from the desktop app uses for what it syncs from the
  account: a folder per account under `synced/`, the entries in it that
  are neither plugins nor skills, the cases in which the check can't
  look, and a skill synced into more than one account folder as a
  difference, even when its copies are identical. The hash the check
  takes of a folder stops it with "can't look" on any folder it can't
  list, wherever it is used. A synced copy's date comes from its
  folder's manifest. Adds R5's tests and failure cases F17 to F30, and
  ADR 0005 is one it adds to. It is the amendment T168 asks for; T168's
  row is on #47's branch, not on `main`, so #47 removes it before it
  merges. Records as known limits that "identical" judges a skill's own
  folder only, that a link is hashed by where it points and not
  followed, and that a typed name matching both copies of an uploaded
  skill is a difference no step is known to clear (F28). Adds T169, the
  build of the amendment, and T170 and T171, two places where the setup
  script reads a manifest or a folder it can't fully read as if it had
  read it. Lessons: Python's `os.walk` and `pathlib`'s `rglob` skip a
  folder they can't list without a word; Claude Code's synced manifests
  give each entry a date, and name a plugin's entry by its folder; a
  skill the account uploaded is synced twice; a skill's folder isn't all
  its use reads. (This entry was completed in #47: as merged, it left
  out the known limits, T170, T171 and the `rglob` lesson.)
- **Teach the setup check the synced plugin and skill folders**
  ([#47](https://github.com/austinareafirewise/website/pull/47)).
  Builds spec 0002's R5 for the folders a Claude Code run apart from the
  desktop app syncs the account into. `scripts/check-claude-setup.py`
  now reads `~/.claude/plugins/synced/` and `~/.claude/skills/synced/`
  both as Claude Code's docs describe them and as Claude Code 2.1.341
  lays them out, one level down in a folder named for the account and
  organization; it skips by name the entries that are neither plugins
  nor skills, can't look at any other, and reports a plugin or skill
  found in two account folders. Until now it stopped with "can't look"
  at the plugins folder, and globbed the skills folder one level too
  shallow, so it would have passed without reading its 18 skills; a test
  now fails on that. `docs/claude-code-setup.md` records the twelve
  synced plugins (Where: synced), the 18 synced skills, and the
  `ccd_session_mgmt` MCP server a session here used. Closes T165; adds
  T167 (weighing the accessibility-review skill), and adds and closes
  T168, the amendment of spec 0002 review round 1 found this needed,
  which #48 made. Review found the check passing without reading a
  `synced/` folder, or `~/.claude/skills/`, that it couldn't list; both
  are now "can't look". The setup record also says, as spec 0002's R6
  does, that whether Claude Code syncs a removed copy back hasn't been
  tried, and what follows if one comes back. Adds T172 (a test that passes only inside a
  checkout); T169 to T171 corrected. Lessons: `pathlib`'s `glob`, too,
  skips a folder it can't list; a test can pass only because of where it
  runs.
- **Amend spec 0012: a row for every lesson, rows for headings, and R4
  in characters** ([#46](https://github.com/austinareafirewise/website/pull/46)).
  A pull request of specs and ADRs, from round 3 of spec 0012's build
  (#44, still open). Every lesson under the `###` subsections of
  CLAUDE.md's "Lessons learned" owes an evidence row of its own, saying
  where the lesson came from as far as the records show, with no pull
  request required; a story a lesson tells stays in CLAUDE.md beside
  its row (R1, R6, R8). A row keyed to a heading covers every rule
  under it, its subsections included, but never a lesson in place of
  its own row; a key of titles joined by ";" covers each rule it
  names, and a three-part key covers that one rule or step, while a
  lesson's row has a key naming that lesson alone (R1, R6, R8). R4's "CLAUDE.md is shorter" counts
  characters, against `main`'s CLAUDE.md at the build's last merge of
  `main` (R4). Adds failure cases F17 to F19. The setup record now
  holds the plugins and skills a Claude Code started in a terminal
  synced into `~/.claude/plugins/synced/` and `~/.claude/skills/synced/`,
  and the entries beside them that are neither, which the setup check
  can't read yet (adds T165). Lessons: Claude Code syncs the account's
  plugins and skills into folders of its own, one level deeper than a
  folder of plugins or skills; the desktop app keeps only its newest
  Claude Code, so keep what a claim rests on when it is read; and `git
  log -S`, too, finds nothing for a phrase split across lines.
- **Amend spec 0012: lesson evidence in a file no session loads**
  ([#45](https://github.com/austinareafirewise/website/pull/45)).
  A pull request of specs and ADRs. The evidence table, which spec 0012
  puts in `docs/this-repository.md` (its build, #44, is still open), is
  to go in `docs/lessons-evidence.md`, which nothing imports, so no session pays
  for text it needs only when a lesson is checked (goal G6, R8): every
  CLAUDE.md lesson or rule whose evidence names this repository has a
  row there, including rules approved or implemented specs and accepted
  ADRs set; rows are added, changed, moved or removed in the commit that
  changes their lesson, a commit touching only the evidence file being
  a lesson commit too (R3); a lesson moved into
  `docs/this-repository.md` takes its evidence inline; the review
  compares rows and lessons both ways (R6); and a session on the
  build's branch shows, in one `/memory` listing, CLAUDE.md and
  `docs/this-repository.md` loaded and the evidence file not (R8).
  Measuring the instruction files against Claude Code's limits, drafted
  into the amendment, was taken out after review round 8 into T164.
  Specs 0001 and 0011 point to the change. The setup record is brought
  up to date (Claude Code 2.1.341, the desktop app 18.57950.2, the
  built-in browser's new hash, six built-in plugins). Adds T163, the
  setup check's Versions table, and T164. Lessons on stopping a watcher
  when its work ends, a watcher that dies unseen, `strings` failing on
  a newer Claude Code binary, settings that stop Claude Code loading
  CLAUDE.md, and the desktop app moving a running session to another
  Claude Code version.

## 2026-12-09

- **Build spec 0012: general lessons in CLAUDE.md, this repository's in
  docs/this-repository.md**
  ([#44](https://github.com/austinareafirewise/website/pull/44)).
  CLAUDE.md now holds the rules and lessons that would hold in another
  project, and imports `docs/this-repository.md`, which holds what is
  particular to this repository: how the website is run and its status
  table, the maintainers, the branch and merge settings, the scanning
  rule, the third-party copies, and this repository's own lessons, each
  with its evidence beside it. Where each general lesson and rule was
  found is in a table in `docs/lessons-evidence.md`, which nothing
  imports, so no session loads it until a task needs it (spec 0012's
  amendment, #45): 201 rows, from the 78 of the first sort, a row of
  its own for each of the 167 lessons, as the amendment in #46 asks,
  and 34 for rules, among them four set by spec 0001 and ADR 0001, with
  three pairs of rows that said the same thing made one; each lesson
  commit keeps it in step, and the review compares its rows with the
  lessons both ways. CLAUDE.md is 127,267 characters, against `main`'s
  130,754 when `main` was last merged in. Each new lesson is placed in one file or the other
  when it is recorded. A new brief,
  `docs/reviewing/lessons-review.md`, reviews both files and local
  memory once a month and whenever a tool's pin moves; the first review
  ran here, three times as the rules changed, and its findings were
  fixed or added to TODO.md; the third merged the lesson that a check
  is code into the rule "No code in documents". The first
  sort merged overlapping lessons, gave the grep, Python, Claude Code and
  watching lessons headings of their own, reworded the Semgrep parser
  lesson for 1.188.0, and recorded four rules held until then only in
  local memory (the maintainer starts deploys by hand, housekeeping
  first, the local backup, new linters set up broadly). "Dividing the
  work" states the once-a-minute progress row. Spec 0012 is
  *implemented*. Closes T158; adds T160, T161, T166 (a heading for the
  lessons about pins and package registries) and T162 (shortening the lessons, so the
  instruction files stay well within Claude Code's recommended limits), and brings T55, T82,
  T147, T155 and T159 up to date. Lessons: `git ls-files` exits 0 for a
  path git doesn't track; Claude Code warns when its instruction files,
  imports included, pass limits that follow the session's context
  window; and the desktop app's copy
  of Claude Code isn't on the shell's path, and running it there installs
  another; `find`, like `grep`, is a shell function in Claude Code's
  shell; each run of an agent gets a state file of its own; and a
  filter that skips lines by a text prefix can skip a row too. The
  desktop app's `built-in-browser` skill
  changed in place, recorded in `docs/claude-code-setup.md`.
- **Specs 0011 and 0012 and ADR 0022: records in tables, and general
  lessons apart from this repository's**
  ([#43](https://github.com/austinareafirewise/website/pull/43)).
  A pull request of specs and ADRs. Spec 0011 (T147) keeps review logs,
  checks of facts, builder checks, the search of other specs and ADRs,
  and progress reports in tables, and has a script keep the progress
  table, adding a row at least once a minute while work runs, showing
  each kind of work (a fork, a fresh reviewer, a command, CI) as spec
  0004's R7 lists it, under a lock. Spec 0012 (T158) and ADR 0022 keep
  general lessons and rules in CLAUDE.md, which can then be carried to
  another project, and those particular to this repository in
  `docs/this-repository.md`, which CLAUDE.md imports; each lesson is
  placed when it is recorded; a first sort moves the particular items
  and settles conflicts, obsolete items and duplicates; and a fresh
  subagent reviews both files, and the lasting rules held only in
  memory, once a month and whenever a tool's pin moves. Specs 0001,
  0002, 0003, 0004, 0005, 0009 and 0010 point to spec 0012 where their
  requirements name text it may move, and spec 0004's R5 to R7 name its
  regular review. Specs 0011 and 0012 are *approved* and ADR 0022 is
  *accepted*, until the specs are built. Adds T159, the references
  under `.github/` to the sections spec 0012 moves. Lessons on `gh pr
  checks`' exit statuses and results, macOS's `cat`, a fork committing
  and pushing though its brief says not to, and requiring the GNU tools
  on macOS.
- **Amend specs 0002, 0005 and 0006, and add ADR 0021**
  ([#42](https://github.com/austinareafirewise/website/pull/42)).
  A pull request of specs and ADRs. Spec 0006: `scanner-pins.py move
  <pin>` with no version named refuses to move to a release older than
  the pin, and the report says what to do instead (to wait, or to name a
  version); a pin whose release has vanished from its source is still
  judged by its parsed version; and `.github/a11y/.npmrc` is to set
  `min-release-age=7`, with what Dependabot's security updates do about
  it (T142, T133). Spec 0002: a typed skill or command since removed is
  reported as recorded but no longer installed, and cleared by listing
  it as removed in a new table; one of Claude Code's own commands is told
  from a plugin skill of the same name by the shape of its transcript
  entry, its own prompt commands being a known limit (T146, T151); and
  its wording on a folder holding a `SKILL.md`, which stops the loader
  only in that folder, is corrected (T148). A pull request takes on every related TODO.md item it can, even one
  that may have to be split back out, and says what became of each
  (spec 0005's R1 and ADR 0021, adding to ADR 0008); spec 0005's R1 also
  has a correction, a TODO.md-only pull request and a Dependabot update
  take on none (T155). Spec 0011 (records in tables,
  T147) was drafted here and moved, after review round 3, to a pull
  request of its own with the spec T158 asks for. Specs 0005 and 0006 are
  *approved* again, and spec 0002 stays *approved*, until their
  amendments are built, and ADR
  0021 is *accepted*. Closes T148.

- **Move Semgrep to 1.188.0 with every dependency refreshed**
  ([#41](https://github.com/austinareafirewise/website/pull/41)).
  Semgrep's pin moved from 1.182.1 to 1.188.0 with
  `.github/scripts/scanner-pins.py move`, at the cutoff
  2026-12-03T00:00:00Z, refreshing each of its dependencies that had a
  newer release past the wait that Semgrep allows (28 named): 29 packages
  moved, Semgrep included, 4 added and 3 dropped, the result the same as a
  compile from nothing at that cutoff (T103; the maintainer decided on 2026-12-09 to refresh them
  all). `opentelemetry-api` moved to 1.45.3, past both its advisories'
  fixed versions, so its row leaves the README's table of dismissed
  alerts; the `mcp` and `wcmatch` rows were judged again against
  1.188.0's installed source, which still pins `mcp==1.29.0` and allows
  only `wcmatch~=8.3`. In `semgrep-allowed.txt`, the new parser reads
  `install-scanner.sh` in full, so its entry was removed; it reads
  `security-scan.sh` and `src/admin/training/check.mjs` in part rather
  than not at all, so their entries now name the parts it skips; and its
  two new findings in `check.mjs`, a regular expression that can't
  backtrack badly and a message printed to the terminal, are listed with
  their reasons. Spec 0006 is *implemented*; the evidence it owes after
  the merge (a run of the **Scanner pins** workflow, and the alerts shown
  fixed) is T156. Closes T103.

- **Build spec 0002's last amendments: typed skills and commands,
  Claude Code's version from the transcripts, and the command folders**
  ([#40](https://github.com/austinareafirewise/website/pull/40)).
  `scripts/check-claude-setup.py` now counts a skill or command a user
  starts by typing its name, read only from the user's own entry that
  records it, matched to a plugin's skill or command, a skill in the
  repository's or the user's `.claude/skills/`, a bundled skill the record
  lists, or a command; one of Claude Code's own commands the record lists
  isn't counted, and a name matching nothing, or more than one thing, is a
  difference (T98). Claude Code's version is the one the newest transcript
  entry names, not the desktop app's `claude-code/` folder, which needn't
  hold the Claude Code sessions ran (T99). Every place Claude Code reads
  commands from for a session here is recorded as present or absent, and
  each command in one by the name Claude Code gives it and its file's
  SHA-256 (T140). The folder hash refuses a path that isn't a folder,
  rather than hashing nothing (T138). `docs/claude-code-setup.md` gains
  tables of the bundled skills used, Claude Code's own commands typed here,
  the command places and their commands, and records the skill and the plugin
  command the maintainer typed as samples. Spec 0002 stays *approved* until its
  `claude-api` copy (T95) is built. Closes T98,
  T99, T138 and T140.

- **Specs 0009 and 0010, ADR 0020, and amendments to specs 0001 and
  0002: a security policy, fork pull requests, command folders, review
  wording** ([#39](https://github.com/austinareafirewise/website/pull/39)).
  Spec 0009 sets what `SECURITY.md` will say: report a weakness only
  through GitHub's private vulnerability reporting, never in public;
  what is in scope; testing in good faith within limits; a first answer
  within 7 days, with no promise of a fix date; and no bounty (T64).
  ADR 0020 decides that a maintainer brings a pull request from a fork
  into the repository, reading it first, so it gets every check and
  review there and no workflow runs a fork's code before a maintainer
  has read it, and credits its author
  by GitHub username only; running the checks on
  forks' pull requests, `pull_request_target`, and turning such pull
  requests away were weighed and not chosen. Spec 0010 builds that, and
  has a check made required added to the ruleset when it is added, with
  a script comparing the checks GitHub requires on `main` with
  `docs/08-making-changes.md` §2.4 (T3). Spec 0002 now takes every place
  Claude Code reads commands from into the record and its check, like
  `~/.claude/skills/`, each recorded as present or absent (T140). Spec
  0001's R7 leaves out extraneous text that wouldn't make a change
  bigger, rather than calling it a nit, and its R11 and R20 no longer
  name places CLAUDE.md has stopped using the word; with nothing left
  to build, this closes T141. Specs 0009 and 0010 are *draft* and ADR
  0020 *proposed* until this merges; T3, T64 and T140 close when they
  are built.

- **Build spec 0006's amendments: refresh a named dependency, and judge
  a release file by its own dates**
  ([#38](https://github.com/austinareafirewise/website/pull/38)).
  `.github/scripts/scanner-pins.py move <tool> [<version>] --refresh
  <dependency>` (the option repeated for each) now moves a Python
  scanner's named dependencies to their newest releases past the
  seven-day wait that the tool's own requirements allow (uv's
  `--upgrade-package`, with the same cutoff), whether or not the tool's
  own version changes, so that the fix a closed Dependabot security
  update carried can be applied; every Python move lists the lines of
  `<tool>.txt` that changed, added, removed or moved, with old and new
  versions, or changed in their platform markers or their hashes
  alone. A name not pinned in `<tool>.txt`, the tool's own name, the
  option on a pin that isn't a Python tool, and a refresh that leaves its
  dependency where it was are refused, with nothing changed (spec 0006,
  R3). For a release on GitHub, the report and `move` now judge the wait
  by the `created_at` and `updated_at` of the file a move reads, and of
  its checksums file, as well as the release's `published_at`: a release
  with such a file too new is passed over for the next older one, or
  refused when named; the newest release past the wait lacking one of
  those files is "couldn't look" in the report and "couldn't" in a move;
  and a pin whose own file is too new, missing or undated is "couldn't
  look" (R1, R3). `.github/scan/README.md` ("Moving a pin" and
  "Dependabot's pull requests on these files") says so, and what each
  replaced (R6). `scripts/tests/test_scanner_pins.py` gains 16 tests (32
  cases).
  Spec 0006 stays *approved*: its R7 (T103) is not yet built. CLAUDE.md
  gains a lesson: `/usr/bin/grep` refuses a bounded repeat over 255.
  TODO.md gains T142 (whether a move may go to an older release). Closes
  T135 and T136.

- **Build spec 0008: check a spec as its builder would, name what it
  relies on, list its failure cases, and plan its build**
  ([#37](https://github.com/austinareafirewise/website/pull/37)). A new
  brief, `docs/reviewing/builder-check.md`, for the builder check a fresh
  subagent makes of each new spec and each amendment that adds or alters a
  requirement, before review round 1; CLAUDE.md says when it runs and how
  its questions are sorted (answered already, Claude's call, the
  maintainer's) and recorded, above round 1 in the review log (R1). The
  spec template gains "Failure cases" and "What it relies on" sections
  (R2, R3). Before building, a plan in the work's local state file gives
  each requirement and failure case its files and check, and the
  description's evidence list covers the failure cases too (R4). Before
  review round 1, a pull request of specs and ADRs searches every other
  spec and ADR, and lists the searches in a new pull request template
  section, "Other specs and ADRs", copied into each reviewer's brief (R6).
  The spec-review, ADR-review, code-review and fact-check briefs, the
  pull request template, `docs/08-making-changes.md`,
  `docs/reviewing/README.md`, `docs/README.md`, `docs/claude-code-setup.md`
  and the specs and decisions indexes say the same, each
  pointing to where the rule is set (R5). The spec-review and ADR-review
  briefs give only the maintainer's decisions as fact. Spec 0008 is
  *implemented*, and specs 0001, 0004 and 0005 are *implemented* again.
  Closes T139. Lesson recorded: the shell's grep can fail on a pattern
  with bounded repeats, in a way that can pass for "nothing found".

- **Spec 0008 and ADR 0019: check a spec as its builder would, name what
  it relies on, list its failure cases, and plan its build**
  ([#36](https://github.com/austinareafirewise/website/pull/36)). Spec
  0008 sets six rules for the pull request that builds it, and from its
  merge: a builder check, by a fresh subagent from a new brief, of every
  new spec and every amendment that adds or alters a requirement, before
  review round 1, its questions sorted into answered, the author's call
  and the maintainer's (R1); a section of the spec template naming each
  behaviour or format of another party's tool a requirement relies on,
  with its evidence (R2); a section listing the failure cases the author
  expects, each with its check (R3); a plan, in the work's local state
  file, giving each requirement and failure case its files and its check
  before the build starts (R4); every document that describes writing,
  reviewing or building a spec brought into step (R5); and, before the
  builder check, a search of every other spec and ADR for the rules a
  spec pull request sets or changes, each spec that would disagree
  pointing to it in the same pull request, the searches listed in the
  description and in each reviewer's brief (R6). ADR 0019 records why
  the builder check was chosen, and what it adds to ADRs 0002, 0004,
  0007 and 0015. Specs 0001 (R3, R6, R10, R11), 0004 (R3, R5, R6, R7)
  and 0005 (R5) now point to spec 0008 where it changes what they say,
  so all three are *approved* again until spec 0008 is built. Closes
  none: T139 waits for the build. T141 added (spec 0001's R7 still
  speaks of nits). Lessons recorded: the desktop app keeps a plugin in
  a folder named by an id, not by the plugin's name; a new or changed
  spec can change what other specs and ADRs say; search for the files a
  rule touches, and record the searches; build a file's new text before
  opening it for writing.

- **Amend specs 0006 and 0002: dependency refresh, release file dates,
  typed skills, Claude Code's version**
  ([#35](https://github.com/austinareafirewise/website/pull/35)). Spec
  0006: `.github/scripts/scanner-pins.py move` may refresh one or more
  named dependencies of a Python scanner within the seven-day wait
  (T135); a GitHub release file's own dates, and its checksums file's,
  count toward the wait in the report and in `move` alike, and a
  release that lacks our file, or a pinned file changed since the
  cutoff, is "couldn't look" (T136). Spec 0002: the setup check takes
  Claude Code's version from the newest transcript entry rather than
  the app's folders (T99), and counts a skill typed as `/name` against
  what is installed and the document's lists (T98). Each records the
  maintainer's decisions. Closes none: the four items wait for their
  build. T138 added (the setup check's folder hash, given a path that
  isn't a folder), T139 (four ideas for the spec process, from the
  superpowers plugin's skills) and T140 (command folders a user makes);
  T124 widened to CodeQL's security and quality checks, and more, in
  ESLint. Lessons recorded: a deleted session's transcript is
  gone; typed commands are found by their own entries, not by the tag,
  and a transcript isn't in time order; one kind of entry doesn't show
  how another is recorded (a typed skill's entry begins with another
  tag); a plugin can bring commands as well as skills; `uv pip compile
  --upgrade-package` changes nothing for an unknown name, and moves
  other lines to their newest release when the refresh needs it; a
  release's checksums file can predate its `published_at`, and
  shellcheck v0.11.0's own files came 13 minutes after it. A command
  Claude runs and a script it runs can use different greps.

## 2026-12-08

- **Move five scanner pins past the seven-day wait**
  ([#34](https://github.com/austinareafirewise/website/pull/34)). Each
  moved with `.github/scripts/scanner-pins.py move`, cutoff
  2026-12-02T00:00:00Z, and checked as spec 0006's R5 asks: TruffleHog
  3.99.7 to 3.100.1, cfn-lint 1.58.0 to 1.61.0, Checkov 3.3.30 to
  3.4.14, zizmor 1.31.1 to 1.33.1, and Semgrep's rules `16b9e6d` to
  `a5ad171`. Checkov's results are the same at both versions;
  `semgrep-allowed.txt` and the README's rows on the scanners'
  Dependabot alerts needed no change. Closes T134. T137 added (what
  `.github/scripts/scan-locally.sh`'s header leaves out).
  `docs/claude-code-setup.md` records Claude Code 2.1.337 and the
  desktop app 18.57950.1, carried over from the app's update.
- **Build spec 0006: a report and a script for the scanners' pins**
  ([#33](https://github.com/austinareafirewise/website/pull/33)). Builds
  spec 0006's R1 to R6 and R8; R7, Semgrep's move (T103), follows once
  1.188.0 is past the wait. `.github/scripts/scanner-pins.py report`
  lists each of the eleven scanner pins with the newest release past the
  seven-day wait and says whether it is current, behind, held or couldn't
  be looked at; `move` moves one pin, checking a release file's checksum
  against two records, and changes nothing when it refuses or fails. Its
  tests are in `scripts/tests/test_scanner_pins.py`. The **Scanner pins**
  workflow runs the report monthly and on demand, read-only, and fails
  when a pin is behind or it couldn't look. A pin can be held back in
  `.github/scan/pin-holds.txt`, with its reason and TODO.md item.
  `.github/scan/README.md`'s "Moving a pin" now names the script instead
  of giving uv's command, with what a move's pull request must show and
  that Dependabot's pull requests on the requirements are closed;
  `tools.env`, the gitleaks action and docs/08 §4.2 and §4.3 agree.
  `checkov.txt` is regenerated with uv at Checkov 3.3.30 (cutoff
  2026-12-02T00:00:00Z), restoring the platform markers and `# via`
  paths #16 dropped. Closes T50, T130, T131
  and T132; T55 updated (the README's command block is gone), T103 now
  names the script, and T134 added (the five other pins the first report
  found behind). Three lessons in CLAUDE.md: a cutoff set by the UTC date
  moves at midnight UTC; `uv pip compile` reads the file it replaces as
  preferences; and MetaCPAN's search API refuses `fields`. The lesson on
  testing a new check on the branch as it will be pushed now says the
  scans read only the files git tracks. The README also says that a move
  doesn't carry a closed Dependabot security update's fix. T135 added
  (letting `move` refresh one named dependency within the wait) and T136
  (judging a GitHub release file's wait by its own dates too), each
  needing an amendment to spec 0006; and three more lessons: regenerating
  with uv doesn't apply a closed Dependabot update's fix, a GitHub
  release's files have dates of their own, and a requirements file that
  a regeneration reproduces doesn't show which cutoff made it.
- **Specs 0006 and 0007, ADRs 0017 and 0018: keeping the scanners' pins
  current** ([#32](https://github.com/austinareafirewise/website/pull/32)).
  Spec 0006 asks for a report of how far behind each of the scanners' pins
  is, run monthly by a workflow that fails when one is, and a script that
  moves a pin within the seven-day wait, with Semgrep's move to 1.188.0 as
  its first; a pin may be held back with its reason and the TODO.md item that clears
  it, and `checkov.txt`, regenerated by pip-compile in Dependabot's #16,
  is regenerated with uv; it will clear T50, T103, T130 and T132 when
  built. ADR 0017 chooses that
  over Dependabot's `pip` or `uv` updates, which can't hold the tools' own
  dependencies to the seven-day wait and can't read the other pins; a Dependabot pull
  request on `.github/scan/requirements/` is closed and the move made with
  the script. Spec 0007, status *implemented*, and ADR 0018 record what
  #31 built as an urgent fix: a scanner's own dependency pins aren't
  overridden, and alerts our scans don't reach are dismissed with the
  reasons `.github/scan/README.md` records. Closes T128. Also closes T104:
  the maintainer dismissed the 22 alerts on GitHub on 2026-12-08 with those
  reasons. T130 added (what `tools.env` and the scan README say of
  shellcheck's checksum), and two lessons in CLAUDE.md: shellcheck
  publishes no checksums file, and Dependabot raises an alert on each
  manifest, so a count of alerts isn't a count of advisories. T50's row is
  brought up to date, and two more lessons: "seven days old" needs one
  definition, shared by every script; and Dependabot's `uv` ecosystem keeps
  `uv pip compile`'s options only when the compiled file records them.
  T131 and T132 added (`tools.env`'s claim that CPAN keeps every release;
  `checkov.txt` regenerated by pip-compile), and three more lessons: a
  Dependabot security update on a file we compile with uv regenerates it
  with pip-compile; CPAN's `CHECKSUMS` lists only the releases still on
  CPAN; and PyPI's upload order isn't its version order. The shellcheck
  lesson also says GitHub's record of its files exists only from v0.11.0.
  T133 added (whether Dependabot's npm cooldown holds the packages a
  grouped update re-resolves to the seven-day wait), and a lesson: GitHub's
  commits API lists commits through every parent by their own dates.
- **Record why the scanners' dependency alerts don't reach our scans**
  ([#31](https://github.com/austinareafirewise/website/pull/31)). An urgent
  fix, at the maintainer's say-so, without a spec (T128 is the spec and ADR
  it owes). The Dependabot alerts on Semgrep's and Checkov's Python
  dependencies can't be cleared by updating: the newest releases past the
  seven-day wait pin the affected packages themselves, and one has no
  fixed release. Forcing newer
  versions past those pins was tried and scanned identically, but isn't
  done, as it runs the tools on versions their makers don't declare.
  `.github/scan/README.md` now records, for each package, why our scans
  don't reach its affected code, the reason to dismiss its alert with, and
  what would clear it; and that moving a Python tool's pin needs uv. T103
  becomes moving Semgrep to 1.188.0 or later once past the wait, with the
  rework that needs; T104 becomes dismissing the alerts on GitHub with the
  recorded reasons, by auto-triage rules only if keyed on the advisories judged; T128 and T129 added. Also T124 (ESLint in our own checks), T125
  (GitHub's code scanning and code quality, revisited later), T126 (the
  Alliance's 501(c)(3) status) and T127 (a benchmark of the Fable model)
  added, with T5, T43 and T89 updated to match; and seven lessons in
  CLAUDE.md: `gh` adds its scope hint to a real 404 too; read a tool's
  licence before running it on our code; take times from the clock; a
  tool that pins its own dependencies can make an alert unfixable by
  updating; Semgrep's parser changes between minor releases; a package being imported isn't its code being run, with how to see what Semgrep imports; and what Checkov's `--skip-download` covers. The scan script's Semgrep and Checkov commands point to the record.
- **ADRs 0010–0016: record the decisions made before spec 0001**
  ([#30](https://github.com/austinareafirewise/website/pull/30)). Seven
  ADRs record, from what the repository shows, decisions made before
  ADRs were kept (spec 0001, R19): the site as static files with no build
  step on AWS Amplify Hosting, published by a workflow's upload (0010);
  the Lambdas and their stacks deployed by hand (0011); nothing a page
  needs loaded from others' servers (0012); the checks every push must
  pass (0013); every change through a pull request, squash-merged once
  the maintainer approves (0014); rounds of independent review (0015);
  and the infrastructure as CloudFormation templates, rather than CDK or
  Terraform (0016). Reasons the maintainer gave on 2026-12-08 are recorded as
  theirs (0010, 0011, 0014); where the record is silent on why a choice was
  made or what else was weighed, the ADR says so. Closes T90 and adds
  T120 (deploying the stacks from GitHub Actions). Also the lesson on
  `git grep -E` now says only `-E` loses `\b`, T119 asks for one watcher
  for the whole stretch of work, T121, T122 and T123 are added (the
  documents disagree on how the site stack is deployed; the board deck
  describes the publishing path wrongly; two places say the sign-in
  page's look has no CloudFormation resource), and two lessons in CLAUDE.md: a watcher
  prints as soon as anything it watches changes, and time so far is
  reported as measured, as a clock reading.
- **Build spec 0005: clear TODO.md items together; tidy specs and ADRs**
  ([#29](https://github.com/austinareafirewise/website/pull/29)). Builds
  spec 0005 and the requirements #28 amended or added in specs 0001
  (R1, R3, R4, R5, R8, R14, R17, R18, R19), 0002 (R5, R6, R8) and 0004
  (R1, R5, R7). CLAUDE.md's "Tracking work" now has a pull request take on
  as many TODO.md items as share its files or rules, naming each by ID
  (ADR 0008), and the standard, "How the website is run", "Nothing waits
  outside the repository", review step 2, the comments in the security
  scan's files and TODO.md's T46, T55, T90 and T111 follow it; a spec or
  ADR merges in a pull request of specs and ADRs, several to one. Spec and
  ADR files are renamed `SPEC-NNNN-<slug>.md` and `ADR-NNNN-<title>.md`,
  with every link, both indexes and templates and the review briefs; the
  spec template asks when each acceptance check can be seen; a pull
  request template, `.github/pull_request_template.md`, which docs/08
  §2.3 names in `gh pr create --template`; docs/08 §2.4 says why each
  ruleset setting is on, adds the extra approval for unattributed
  changes, and says how a branch is brought up to date; the weekly-run
  ground rule states spec 0003's R8; a correction's changelog entry and
  TODO.md rows are checked again when a change is taken out; while a
  fresh reviewer reads the checkout, no one changes it; what the main
  session watches shows each kind of work's real state; and
  `scripts/check-claude-setup.py` counts the models, Claude Code versions
  and effort levels sessions used, with tests, and
  `docs/claude-code-setup.md` records them. Specs 0001, 0004 and 0005 are
  now implemented; spec 0002 stays approved until its `claude-api` copy
  (T95). Closes T69, T94, T97, T101, T105, T108, T115, T116, T117 and
  T118. Also T99 no longer points to T94, T119 is added, and a lesson in
  CLAUDE.md (`git grep -E` doesn't read `\b` as a word boundary).
- **Spec 0005 and ADRs 0008 and 0009: clear TODO.md items together; tidy
  specs and ADRs** ([#28](https://github.com/austinareafirewise/website/pull/28)).
  Adds spec 0005: a pull request takes on as many TODO.md items as share
  its files or rules, naming each, and the rules that asked for "a pull
  request of its own" change to match, except where they keep work apart
  for a reason of their own. It also covers spec and ADR files named
  `SPEC-NNNN-…` and `ADR-NNNN-…` (T108), the spec template asking when
  each acceptance check can be seen (T115), a pull request template
  (T69), and docs/08 §2.4 saying why each ruleset setting is on (T101).
  Amends spec 0001 for T105, T108, T115 and the batching rule; spec 0002
  for T97 and T94; and spec 0004 for T117 and T118. Adds ADR 0008, the
  batching decision, and ADR 0009, which turns down hosted code-quality
  and coverage services in favour of pinned tools in our own Actions,
  closing T102. The rest is not in CLAUDE.md or the repository yet: a
  later pull request builds it. Also lessons in CLAUDE.md (clearing as
  many TODO.md items in one pull request as it can carry; testing a
  search against what it must let pass, whole words included; when `gh
  pr create` uses the pull request template; a search for a phrase
  missing it where a line wraps; `gh api` answering "Not Found" for a
  scope it lacks), and T118's source corrected to
  name both rounds of #27's review that raised it.
- **Build spec 0004: record lessons at once; work through forks**
  ([#27](https://github.com/austinareafirewise/website/pull/27)). Builds
  spec 0004, closing T112 and T113. CLAUDE.md's ground rule on lessons
  now says that anything a tool, script or service does that we didn't
  expect is a lesson, recorded before the main session's next step
  without waiting to be asked, by the routes CLAUDE.md already gives. A
  new part of "Claude Code sessions", "Dividing the work", says forks do
  the work while the main session watches about every 15 seconds and
  reports about once a minute; review rounds, checks of facts and
  reading a large copy in full keep fresh subagents; commits, pushes,
  shared files and git commands that change the checkout stay with one
  agent; and a fork's claimed results are confirmed before they are
  reported or committed. Review step 4 puts a "Lessons" list outside a
  round's cap, which every brief template in `docs/reviewing/` now asks
  for. `docs/claude-code-setup.md`'s `fork` row points to the new part,
  and spec 0004 is now *implemented*. Adds T117 (watchers that show the
  work's real state) at the maintainer's request and T118 (leaving a
  reviewer's checkout alone during its round) from its review, and
  lessons to CLAUDE.md (keying a watcher's heartbeat on the last one
  printed; not changing the checkout while a reviewer reads it; naming
  the repository when running `gh` outside a checkout).
- **Spec 0004 and ADR 0007: record lessons at once; work through forks**
  ([#26](https://github.com/austinareafirewise/website/pull/26)). Adds
  spec 0004, which specifies T112 (anything a tool, script or service
  does that we didn't expect is a lesson, recorded before the work moves
  on, without waiting to be asked) and T113 (work done in agents forked
  with the session's full context, the main session watching it about
  every 15 seconds and reporting about once a minute), and ADR 0007,
  which weighs how sessions divide work and records the maintainer's
  choice of forks. Neither rule is in CLAUDE.md yet: a later pull request
  builds the spec. Also records the `fork` agent in
  `docs/claude-code-setup.md`, which the setup check found used but not
  recorded, adds T116 (the wording of the weekly full run) from the last
  check of facts on #24, and adds a lesson to CLAUDE.md from its review
  (point to a rule where it is set rather than restating it). Its
  pushes, each changing only Markdown, were the first after #24, and
  each showed spec 0003's R5: nine checks logged `skip:` (nothing they
  read had changed), while gitleaks and TruffleHog scanned the push's
  commits, as R6 and R8 intend; on its last push all eleven passed in 34
  seconds.
- **Scan only what changed (spec 0003)**
  ([#24](https://github.com/austinareafirewise/website/pull/24)). Builds
  spec 0003, closing T106: every CI check still runs on every push, but
  each first decides whether the push brings anything new that it reads
  (`.github/scripts/scan-needed.sh`, from one definition per check in
  `.github/scripts/check-reads.sh`, which the scans use too). With nothing
  new it logs `skip:` and passes; when it can't tell, it scans in full.
  The decision tests itself on a sample before it may skip, and a job
  whose decision fails still scans and then fails. Security scan and the
  Accessibility check run in full once a week on `main`; no run on `main`
  is cancelled or replaced, in any of the three workflows. The
  Accessibility check pulls its browser image in a step after the decision
  (`.github/a11y/run-in-container.sh`) instead of at job set-up.
  shellcheck counts as reading every file except those of the kinds that
  can't be shell in spec 0003's R3, as amended in #25 (unless a file's
  first line runs a shell), and its disable directive is refused in those
  files and its own, not in every text file. Tests in
  `scripts/tests/test_scan_needed.py`. CLAUDE.md gains the rule, and
  docs/08, both READMEs, CLAUDE.md's row 1, T6 and T71 say when each check
  scans, actionlint included for the local actions it loads. Spec 0003 is
  now *implemented*. Also records the Monitor and TaskStop tools in
  `docs/claude-code-setup.md`, and adds T108 (name spec and ADR files by
  their kind), as the maintainer asked, brings T43's estimate of Actions
  minutes up to date, adds T110, T111, T114 and T115 from its review and
  T113 (work through forked agents) as the maintainer decided, and adds
  lessons to CLAUDE.md from its review (safety checks, shell, Semgrep,
  shellcheck, testing, and running long work where it can be watched).
  T109 (TruffleHog to skip a push whose commits change no file), added
  during its review, is removed: #25 found TruffleHog reads commit
  messages too, so it keeps scanning every push with a commit.
- **Amend spec 0003: what shellcheck reads**
  ([#25](https://github.com/austinareafirewise/website/pull/25)). As the
  maintainer decided while #24 built spec 0003, the spec now has
  shellcheck count as reading every file except those of a listed set of
  kinds that can't be shell (Markdown, web pages, Python and PowerShell,
  data and configuration, pictures, audio, video, fonts, documents,
  archives, plain lists and git's own files), unless a file's first line
  runs a shell, instead of the files the scripts source, which three
  review rounds of #24 each found a way to miss (R3). A script that
  sources a file of a listed kind is an accepted limit. The spec also
  records that TruffleHog keeps scanning every push with a commit, as it
  reads commit messages too; the change T109 asked for (added in #24: that
  TruffleHog skip a push whose commits change no file) is dropped. Also
  adds lessons to CLAUDE.md (TruffleHog reads commit messages; check what
  a tool does before stating it), and T112 (sharpening the rule on
  recording lessons), at the maintainer's request, and says that T101
  needs a spec.
- **Spec 0003: scan only what changed**
  ([#23](https://github.com/austinareafirewise/website/pull/23)). Specifies
  T106: no CI check scans when there is nothing new for it to scan, as the
  maintainer asked. A check with nothing new ends early, says why and
  passes; "new" is what the whole branch changes against `main`, counting
  the check's own files; a check that can't tell scans in full; and the
  checks that can skip run in full once a week on `main`. ADR 0006 records
  the rule and the options weighed. T106 is widened to every CI check, as
  its first commit, and T107 (pinning the runner image in every
  workflow) is added from its review. Also adds a lesson to CLAUDE.md, at
  the maintainer's request: say how long a subagent will take, and pass
  on its progress while it runs.
- **Correct docs/08, README.md and docs/03 (T87, T91, T92)**
  ([#22](https://github.com/austinareafirewise/website/pull/22)). The first
  corrections under spec 0001's R4, checked as facts rather than in review
  rounds. docs/08 §2.4 lists "Restrict creations" and "Require branches to
  be up to date before merging", which the ruleset has had since
  2026-12-07. docs/08 §2.3 and README.md's "How a change goes live" add the
  review and the maintainer's approval in the conversation that CLAUDE.md
  asks for before a merge, and docs/08 §2.2 no longer presents two of the
  kinds of pull request that get only a check of facts as the whole list.
  docs/03 lists every top-level folder and file the repository tracks,
  where it named six. Closes T87, T91 and T92; T101
  no longer waits on T87. Also adds T103 and T104 (the Dependabot alerts on
  the scanners' dependencies) and T106 (running the Accessibility check in
  full only when what it checks has changed), brought in under "Nothing
  waits outside the repository", and a lesson from its check of facts:
  check what an update fixes against releases we may use now.
- **Build spec 0001's corrections exception**
  ([#21](https://github.com/austinareafirewise/website/pull/21)). Builds
  spec 0001's R4 as changed in #20: CLAUDE.md's "Specifying a change" now
  says what a correction may change, what its source is, what its pull
  request holds, and what its check of facts reports; "Reviewing a pull
  request" names the kinds of pull request that get only a check of facts,
  and "When to stop" says when such a pull request is ready to merge.
  README.md's "How a change goes live", docs/08 §2.2 and the briefs in
  `docs/reviewing/` say the same, and `fact-check.md` gains the section a
  correction's checker is given. Spec 0001 is *implemented* again. Also
  adds T102, an ADR turning down hosted code-quality services, brought in
  under "Nothing waits outside the repository", and T105, from its review:
  re-checking a correction's records when a change is taken out.

## 2026-12-07

- **Spec 0001: corrections of documents need no spec**
  ([#20](https://github.com/austinareafirewise/website/pull/20)). Changes
  spec 0001's R4: a correction that brings the prose of a `.md` file
  into line with what it describes (the repository, a GitHub setting
  recorded here, or where a rule is set), without changing that source or
  adding guidance, needs no spec and is checked as facts rather than in
  review rounds; that check also reports any change that does more than
  correct. Files under `src/`, `.github/`, `.githooks/`, the pinned
  copies, specs, ADRs and dated records such as this file's entries are
  left out. Spec 0001 goes back to *approved* until the pull request that
  builds the change. Also adds a lesson to CLAUDE.md (define an exception
  by what it covers), narrows T87 to a correction, and adds T101 for the
  new guidance it held.
- **Build spec 0002: record what Claude Code uses, and copy the pdf skill**
  ([#19](https://github.com/austinareafirewise/website/pull/19)). Builds
  spec 0002's requirements except the `claude-api` copy (T95, left for a
  pull request of its own for its size). Adds `docs/claude-code-setup.md`,
  the record of what our work uses from outside the repository and of
  everything installed; a pinned reference copy of Anthropic's `pdf` skill
  in `vendor/claude/`, with its record `vendor/claude/ANTHROPIC-SKILLS.md`,
  and keyed exceptions for its two made-up example passwords
  (`.gitleaks.toml`) and six Semgrep findings in its scripts, which never
  run here; `scripts/setup-claude-memory.py`, which keeps Claude Code's
  auto-memory in the checkout's ignored `.claude/state/memory/`; and
  `scripts/check-claude-setup.py`, run at the start of every pull request,
  which compares what is installed and used with the record. Both scripts
  have tests in `scripts/tests/`, and two keyed Semgrep exceptions for
  the lines where those tests run the script under test; `.gitignore`
  now ignores Python's `__pycache__/`. CLAUDE.md gains "Claude Code sessions"
  (this repository's rules come first), the check in its carry-over step,
  and the same exceptions for `vendor/claude/` as for `.claude/skills/`;
  docs/08 §1 and §2.3 and `docs/README.md` link the record, and `.claude/skills/SENIORGATE.md` names the check.
  Adds T95 to T100.
- **Spec 0002: record, and keep copies of, what Claude Code uses in our
  work** ([#18](https://github.com/austinareafirewise/website/pull/18)). At
  the maintainer's request, spec 0002 and ADR 0005: every plugin, skill,
  agent, MCP server or tool from outside the repository that is used in our
  work is to be documented, and copied in as a pinned reference copy where
  its licence allows (to begin with, Anthropic's `pdf` and `claude-api`
  skills); nothing a
  developer has loaded is switched off; this repository's rules come first;
  the auto-memory folder moves into an ignored folder in the checkout; and a
  check runs at the start of every development cycle. Adds T93 (running the
  scripts' tests in GitHub Actions) and T94 (recording the models, Claude
  Code versions and effort levels used), and widens T86 and T88 to every
  copy.
  Also adds a lesson to CLAUDE.md, carried over from #17: fill each review
  round's brief from its template.
- **Build spec 0001: specify changes and record decisions before building
  them** ([#17](https://github.com/austinareafirewise/website/pull/17)).
  Puts spec 0001's process into force: CLAUDE.md gains "Specifying a change"
  and "Recording decisions", and its review rules now cap a round at five
  findings, most severe first, with no nits (checks of facts stay uncapped);
  templates for specs (`docs/specs/TEMPLATE.md`), ADRs
  (`docs/decisions/TEMPLATE.md`) and the four reviewer briefs
  (`docs/reviewing/`); SeniorGate's four skills and its licence copied into
  `.claude/skills/` at commit `acdba32`, with `SENIORGATE.md` recording the
  pin, and `.gitignore` now tracking that one folder of `.claude/`; docs/08
  §1.3 and §2.2, README.md and `docs/README.md` say how a change now starts
  and what its pull request carries. Spec 0001 is now *implemented*. Updates
  T15, T69 and T88, and adds T90 (ADRs for the decisions made before spec
  0001), T91 (the merge step in README and docs/08) and T92 (docs/03's list of files).
- **Spec 0001: specify a change, and record its decisions, before building
  it** ([#15](https://github.com/austinareafirewise/website/pull/15)). At the
  maintainer's request, the first spec, in a new folder `docs/specs/`, and the
  first four ADRs, in a new folder `docs/decisions/`: how a change will be
  specified, reviewed in rounds and approved before its code is written; how
  code is then reviewed against it; how architectural decisions are recorded
  as ADRs in MADR's format; that every spec and ADR is kept for good; and how
  SeniorGate's skills come in, pinned, with its cap of five findings a review
  round but without its hooks, gate script or benchmark (ADR 0004). It changes
  no process yet; the pull request that builds it will. Also brings in three
  corrections that #14's final check of facts found (T82 and T84 in TODO.md,
  and the wording of #14's own entry below); records the GitHub settings the
  maintainer applied on 2026-12-07 (the ruleset of docs/08 §2.4, with
  "Restrict creations" and "Require branches to be up to date before merging"
  besides; squash-only merges; deleting merged branches; private vulnerability
  reporting; content reports; secret scanning with push protection; Dependabot
  security updates; the dependency graph; malware alerts; Copilot Autofix
  off), closing T72 and narrowing T3 and T64; updates T50; and adds T85, T86
  (a check script for the pinned skills), T87 (docs/08 §2.4 in step with
  the ruleset), T88 (checking vendored skills for upstream updates)
  and T89 (a review benchmark built from our own history).

## 2026-11-02

- **Fail the security scan on any new Semgrep finding**
  ([#14](https://github.com/austinareafirewise/website/pull/14)). Semgrep's 64
  findings and the 3 files it can't parse were triaged with the maintainer:
  none is a security problem. The ones judged harmless are listed in
  `.github/scan/semgrep-allowed.txt`, each by rule, file and the SHA-256 of
  the lines it covers, with its reason, and Semgrep moves from report to gate:
  any time-out, and any finding or unparsed file not listed, fails the job,
  and so does any entry that no longer matches. A gate's findings, unparsed
  files and stale entries are all printed before the job fails. Two small
  items it found become T80 (an unused option that sets `innerHTML` in the
  admin page) and T81 (escaping settings and links in two emails, for
  consistency). A new script, `.github/scripts/scan-locally.sh`, runs a scan
  on your own computer, which is how to get the hash a new entry needs. Closes
  T47; adds T80 to T84 (T82: the three files Semgrep can't fully read; T83:
  keying entries on the full rule id; T84: saying where to clone, after a
  checkout in an iCloud-synced folder was damaged); docs/08 and the scan
  README say what changed.

- **Put work that unblocks other work first in TODO.md**
  ([#13](https://github.com/austinareafirewise/website/pull/13)). At the
  maintainer's request, an item that others depend on now comes before the
  rest of its importance level, whatever its difficulty, and the more it
  unblocks, the earlier it comes; CLAUDE.md and TODO.md's notes say so, and
  why. The table is re-sorted to match. New dependencies: T66 and T71 on T55,
  and T19 on T14. Items that block others now all say so in their text (T3,
  T6, T14, T20, T55, T63 and T64 gain a note; T36's names T65 too, and T4's
  names all sixteen). CLAUDE.md also gains a rule that nothing waits outside
  the repository: a change that couldn't go into the pull request it belongs
  to (a TODO.md item finished without a pull request of ours, an item or
  lesson learned after approval, a correction to an earlier entry) goes in
  as the first commit of the next pull request we open, rather than waiting
  for a docs pull request of its own; docs/08 says the same. And a lesson
  about comparing a recorded commit message.

- **Track crediting other sources' information on the site**
  ([#12](https://github.com/austinareafirewise/website/pull/12)). TODO.md
  gains T75, at the maintainer's request after looking at the home page's
  fire danger sign: wherever the site shows another source's information
  (the fire danger rating, the burn-ban status), say whose it is, how
  current it is, that our copy is for information only, and where the
  official source is. T59 now also asks that links to an official source
  say so. The entry for #11 below now lists T71, which it updated.

## 2026-11-01

- **Check every page for accessibility on every push**
  ([#11](https://github.com/austinareafirewise/website/pull/11)). A new
  workflow opens every page under `src/` in a real browser, with requests to
  other sites blocked, and fails on axe's WCAG 2.2 A and AA rules in four
  modes (normal, dark, a 320-pixel phone, no JavaScript) and on a keyboard
  check at desktop and phone widths (Tab reaches every control without a
  trap, focus visible on screen). Reflow on a
  phone and axe's best-practice rules are reported until T73, T74, T8 and T24
  are done. Pinned by an npm lock file and a container image digest, and
  each check must first catch a known-bad sample; a page that shows nothing
  to check fails too. Closes T17; updates T6, T43 and T71; adds T73,
  T74, T76, T77, T78 and T79.

- **Track the GitHub community-profile items**
  ([#10](https://github.com/austinareafirewise/website/pull/10)). TODO.md
  gains T64 to T72, at the maintainer's request after reading the
  repository's community profile: a security policy with private reporting,
  a code of conduct, a contributing guide, a licence, issue and pull request
  templates, an accessibility statement and guide, and content reports, each
  with what it should hold.

- **Keep the documents in sync, and say why practices changed**
  ([#9](https://github.com/austinareafirewise/website/pull/9)). CLAUDE.md
  gains three rules for every document: when one changes, check every other
  document for what must change with it; when a practice is retired, say
  what it was, what replaced it and why; and no code in documents (the
  existing command blocks move into scripts in T55). The docs are brought in
  line with the security scan (PR #8), with pull requests for every change,
  including rollbacks, with the costs and teardown of all three stacks, and
  with the content and members systems being built and live. Closes T38, T39
  and T40, and the docs parts of T26; rewrites T37 (sign-in on our own
  domain); updates T4, T33, T34, T47 and T49; and adds T55 to T63. T33, T57 and
  T61 record what test sign-ups on the live site showed. CLAUDE.md also now
  asks for every security scan job, not only gitleaks, to pass before a merge;
  dates changelog entries in the maintainer's own time zone; and has every
  reviewer's brief state the maintainer's own observations as given and the
  bar for each rank of finding.

- **Run security scanners on every push**
  ([#8](https://github.com/austinareafirewise/website/pull/8)). A new
  workflow runs nine scanners, each in a job of its own: actionlint,
  shellcheck, TruffleHog, cfn-lint, Bandit, zizmor and exiftool fail on any
  finding; Checkov and Semgrep report only a count until their existing
  findings are triaged (T46, T47). Each is pinned by version and checksum,
  refuses the ways it offers to silence a finding, and must first catch a
  known-bad sample. CLAUDE.md gains "Keeping state on local disk": plans and
  progress are written to local files before each step, by Claude and by
  every agent. Closes T7; adds T46–T54.
- **Close T35, and track the deploy upload's error check**
  ([#7](https://github.com/austinareafirewise/website/pull/7)). Removes
  T35: Dependabot's #2, which moved `aws-actions/configure-aws-credentials`
  in `deploy.yml` from v6.2.4 to v6.3.0, was reviewed in one independent
  round, merged, and confirmed by a deploy run by hand. Adds T45, found in
  that review. Closes T35.

## 2026-10-31

- **Track the work: TODO.md and CHANGELOG.md**
  ([#6](https://github.com/austinareafirewise/website/pull/6)). TODO.md lists
  every open item that can be published, with where it came from, its
  importance, its difficulty, what it needs and what it depends on, most
  important and easiest first; this file records what was done. CLAUDE.md says
  how both are kept: out-of-scope findings become TODO items, an item that
  blocks a more important one takes on its importance, and there is one rule
  for how an unfixed weakness is recorded. `docs/08` tells volunteers a pull
  request updates both files.
- **How the website is run, and where it stands today**
  ([#5](https://github.com/austinareafirewise/website/pull/5)). CLAUDE.md
  gains the eleven principles the site is run by, with a dated table of
  where the site stands against each, from the live site, `src/` and the
  maintainer's own browser with several blockers on. Reviewers are given
  the principles; testing a check means both its exit code and its output.
  New lessons: a pipeline's exit code, how `gh` records a squash message,
  probing old TLS with OpenSSL 3, and the limits of the browser's list of
  what a page loaded.
- **A CLAUDE.md: how work is done here, and what has been learned**
  ([#4](https://github.com/austinareafirewise/website/pull/4)). The
  standard all work meets, the ground rules (maintainers, pull requests,
  approval and merging, force-pushes, the repository treated as public),
  the review process with its stop conditions, and lessons learned. Also
  corrected what testing showed wrong elsewhere: which git hooks run when
  (`docs/08-making-changes.md` and a hook's comment), the cleanup after a
  squash merge, and when gitleaks skips its own config file (comments in
  the rules, the hook and the scan script).
- **Check every change for secrets and personal data**
  ([#3](https://github.com/austinareafirewise/website/pull/3)). gitleaks rules
  for personal email addresses and passwords alongside the standard ones;
  refusal of files gitleaks can't read; checks in opt-in local hooks, on every
  branch push, and before every deploy, each failing closed. `deploy.yml`
  hardened. The docs describe working through squash-merged pull requests.
