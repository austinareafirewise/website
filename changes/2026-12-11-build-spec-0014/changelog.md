## 2026-12-11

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
