# Specs

What each change must do, agreed and reviewed before its code is written.
How a spec is written, reviewed, approved and built is spec 0001, with
spec 0008 for the builder check, the "What it relies on" and "Failure
cases" sections, the plan before building, and the search of other specs
and ADRs. Every spec ever written stays here, whatever its status (ADR 0003). A new spec
starts from [TEMPLATE.md](TEMPLATE.md), which isn't a spec itself.

| Spec | Title | Status |
| --- | --- | --- |
| [0001](SPEC-0001-spec-driven-development.md) | Specify a change, and record its decisions, before building it | implemented |
| [0002](SPEC-0002-record-and-copy-what-claude-code-uses.md) | Record, and keep copies of, what Claude Code uses in our work | approved |
| [0003](SPEC-0003-scan-only-what-changed.md) | Scan only what changed | implemented |
| [0004](SPEC-0004-record-lessons-and-work-through-forks.md) | Record every surprise as a lesson, and do the work in forked agents | implemented |
| [0005](SPEC-0005-clear-todo-items-together.md) | Clear TODO.md items together, and tidy how specs and ADRs are kept | approved |
| [0006](SPEC-0006-keep-scanner-pins-current.md) | Keep the scanners' pins current | approved |
| [0007](SPEC-0007-scanner-dependency-alerts.md) | Record why the scanners' dependency alerts don't reach our scans | implemented |
| [0008](SPEC-0008-check-specs-as-their-builder.md) | Check a spec as its builder would, name what it relies on, list its failure cases, and plan its build | implemented |
| [0009](SPEC-0009-security-policy.md) | Say how to report a weakness, in a security policy | approved |
| [0010](SPEC-0010-fork-pull-requests-and-required-checks.md) | Check a fork's pull request by bringing it in, and keep the required checks in step | approved |
| [0011](SPEC-0011-records-in-tables.md) | Keep review logs, checks of facts, searches and progress reports in tables | approved |
| [0012](SPEC-0012-general-and-repository-lessons.md) | Keep general lessons and rules apart from this repository's, and review them regularly | implemented |
| [0013](SPEC-0013-parallel-pull-requests-in-worktrees.md) | Work on several pull requests at once, each in a worktree of its own, and watch them all in one place | implemented |
| [0014](SPEC-0014-track-every-script.md) | Track every script the work runs, with tests, and keep only data and one computer's settings local | implemented |
| [0015](SPEC-0015-dates-in-utc.md) | Write every date and time the repository records in UTC, in ISO 8601 | approved |
| [0016](SPEC-0016-lint-with-eslint.md) | Lint the JavaScript, and the pages, styles, data and documents around it, with ESLint, pinned and run in our own Actions | implemented |
