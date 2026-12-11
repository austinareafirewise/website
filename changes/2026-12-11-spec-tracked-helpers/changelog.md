## 2026-12-11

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
