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
  couldn't look (when ESLint stops on a file, naming the error, the file
  and the rule), and prints only the count of findings, each counted
  once by rule, file, line and column, alike in CI and locally. Its
  exceptions go in `.github/scan/eslint-allowed.txt`;
  `.github/scan/README.md` records what covers each query of CodeQL's
  JavaScript security-and-quality suite here; docs/08 names the check.
  Script tests installs ESLint, so the scan's tests run in CI. Spec
  0016's status is now *implemented*. `.github/a11y/.npmrc` holds the
  accessibility check's packages to the same wait. Semgrep's exceptions
  list the new tests' subprocess calls. Closes T124 and T133; T201 and
  T204 no longer wait on T124, and T43 counts Lint among a push's 13
  jobs. Carried over: spec 0014's Rollout step 3 is done, so the setup
  record's table of local scripts loses its three rows for the local
  merge check, backup and pull-request viewer, which the coordinating
  session deleted on 2026-12-12 once `scripts/merge.py` had made two
  merges (#61, #60), and `docs/this-repository.md` no longer describes
  them as kept; the setup record also follows the desktop app's
  superpowers plugin, updated to 7.1.0, and the sync round of the
  terminal Claude Code, which updated itself to 2.1.346 (four synced
  plugins' new hashes, and three synced skills the account now offers as
  plugins removed); the setup check then found no differences. T205
  (new): the progress tick's line for a session's own step. T206 (new):
  the spec and ADR indexes as a shared file for pull requests open at
  once. T207 (new): the progress table rolled by size. T208 (new): the
  setup check and synced generation folders. T210 and T211 (new): try
  again the rules turned off because they stop ESLint. T214 (new): the
  other tools' findings counted alike in CI and locally. T162 records
  CLAUDE.md's length as Claude Code 2.1.346 measured it. Lessons: Claude
  Code's Bash tool refusing a heredoc inside `$(...)`; ESLint's report
  giving `fatal` only to messages with no rule, and `line` 0 or none;
  Claude Code's sync adding a `~g<N>` suffix to a plugin's folder that
  its manifest leaves out; eslint-plugin-html running every rule over
  the pages' HTML, and its directive comments outside `noInlineConfig`;
  ESLint's crash output naming its cause at the top; a rule stopping
  ESLint from its command line only; a rule that needs options stopping
  the whole run; a preset turning off another plugin's rules once its
  `files` are replaced; and npm's abbreviated package document having no
  publish dates.
