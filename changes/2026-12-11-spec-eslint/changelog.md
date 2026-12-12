## 2026-12-12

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
  appended; three behaviours of ESLint 10 a check must allow for (a
  suppressions file and a nested configuration applied by themselves,
  a file given but not linted exiting 0, and a report carrying each
  file's text, the "File ignored" messages carrying no line);
  eslint-plugin-html working beside `@html-eslint` only without
  `language`, and its findings at one point carrying no `endLine`; a
  list endpoint can leave out what each entry holds; and GitHub's Code
  Quality list isn't a CodeQL suite at a commit.
