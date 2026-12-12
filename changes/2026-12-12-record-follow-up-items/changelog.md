## 2026-12-12

- **Record follow-up items T212, T215 and T216**
  ([#PR](https://github.com/austinareafirewise/website/pull/PR)).
  TODO.md gains three items under spec 0014, each to be built through
  an amendment of it: T212, to show every piece of work going on in the
  dashboard, a session's own step and the coordinating session
  included, and to find why the app's file pane shows the dashboard
  late; T215, to stop `scripts/progress.py watch` adding a second line
  with a key already watched, which `unwatch` can't then clear; and
  T216, a documented route for merging a Dependabot pull request, which
  has no worktree or line in `pull-requests.tsv` for `scripts/merge.py`
  to use. Carried over from the merges of #62, #63 and #64.
