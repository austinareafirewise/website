## 2026-12-11

- **Build of spec 0016: lint with ESLint in a workflow of its own, as a
  report** (#TBD). Carried over: spec 0014's Rollout step 3 is done, so
  the setup record's table of local scripts loses its three rows for
  the local merge check, backup and pull-request viewer, which the
  coordinating session deleted on 2026-12-12 once `scripts/merge.py`
  had made two merges (#61, #60), and `docs/this-repository.md` no
  longer describes them as kept; `python3 scripts/check-claude-setup.py`
  then found no differences. T205 (new): the progress tick's line for a
  session's own step. T206 (new): the spec and ADR indexes as a shared
  file for pull requests open at once. Lessons: Claude Code's Bash tool
  refusing a heredoc inside `$(...)`.
