# Spec 0016: Lint the JavaScript, and the pages, styles, data and documents around it, with ESLint, pinned and run in our own Actions

- **Status:** implemented
- **Asked for by:** the maintainer, 2026-12-08, after looking into the
  ruleset's code scanning and code quality rules (TODO.md, T124), and
  widened by the maintainer on 2026-12-09: "Let's be expansive in terms
  of what we import for these kinds of tools that we choose to bring in"
- **Decisions** (each with who made it and when):
  - The tool is ESLint, with well-maintained plugins, pinned and run in
    our own GitHub Actions; GitHub's CodeQL code scanning, its Code
    Quality, and the ruleset's two rules that require their results are
    weighed and left off for now (TODO.md, T125). ADR 0025 records the
    choice (the maintainer, 2026-12-08, in T124's row).
  - This pull request takes on T124 (this spec and ADR 0025; the build
    follows). The build also takes on T133 (spec 0006's R9, which holds
    the accessibility check's npm packages to the seven-day wait), since
    R3 holds ESLint's packages to the same wait by the same setting, in
    a second folder: the two share the rule (CLAUDE.md, "Clear items
    together"; Claude's call, 2026-12-12, open to review). T80 (an
    unused `innerHTML` option in `src/admin/admin-data.js`) is left to
    the work that deals with ESLint's findings (Follow-ups), since it
    changes `src/` and so publishes the site, which comes after
    housekeeping (`docs/this-repository.md`, "Housekeeping before the
    site"); T125 stays open, as ADR 0025 says (Claude's call,
    2026-12-12, open to review).
  - The maintainer's answers to the draft's open questions, all as
    Claude recommended (the maintainer, 2026-12-12T01:43Z):
    - Style-only rules (`id-length`, `sort-keys`, `no-ternary` and the
      like) may be turned off for a fifth reason, "the maintainer
      decided against it", with the date beside it, decided case by
      case in T201's work; until then every rule stays on (R4).
    - typescript-eslint's strict type-checked set is added for the
      JavaScript, with its `no-unsafe-*` and `restrict-*` rules off,
      since they can't be met without JSDoc types: values from
      `JSON.parse` and `fetch` are `any` (R3, R4).
    - HTML, CSS, JSON and Markdown are linted now, beside the
      JavaScript (R2, R4).
    - The check starts as `eslint (report)`, until T201 deals with the
      findings (R8).
    - Where ESLint's and Semgrep's security rules overlap, both stay
      on (Design).
  - ESLint runs in a workflow of its own, **Lint**, not as a job of
    **Security scan**, as **Script tests** was added: `scripts/merge.py`
    refuses a job of a workflow it lists that its list doesn't name, and
    a merge runs `main`'s copy of the script, so a new job in **Security
    scan** would make the build's own merge refuse (R1; review round 1;
    the maintainer, 2026-12-12). That `merge.py` can't take a new job in
    a workflow it lists is TODO.md's T203.
  - Until T201 makes `eslint (gate)` a required check, a failed
    `eslint (report)` on a pull request's head isn't seen at its merge,
    since **Lint** isn't in `scripts/merge.py`'s list; the gap is
    accepted, as it is for **Script tests**, and the weekly run catches
    a failure meanwhile (Rollout; review round 3; the maintainer,
    2026-12-12).
  - From the builder check (Claude's calls, 2026-12-12, open to
    review): the known-bad samples are written inside the checkout,
    since ESLint ignores a file outside its base path (R6); directive
    comments are caught by ESLint's own report rather than a search
    (R6); the globals the browser scripts share are exempt from
    `no-unused-vars` in the file that defines them through the same
    list (R4); refused configuration files are tracked files, and count
    as read (R2, R6); Node is pinned as a release file with its
    checksum, as the other scanners are (R3); a stale exception warns
    in the report and fails the gate (R7); each Node file group's
    version, and the accessibility check's imports, are named (R4, F4);
    the tests run the pinned ESLint, which **Script tests** installs
    (R10); R5's table has a "doesn't apply here" category (R5); the
    decision's unit tests carry R2's cases (R2); and the browser
    scripts' support is named once as a Baseline target (R4).
  - R4 gains a sixth reason for turning a rule off: the rule can't run
    on a file as R4 sets it up (it stops ESLint there, or it needs
    options, or a file, this spec doesn't give it), since the build found rules that
    fit none of the first five (F15 to F18; the maintainer, 2026-12-12,
    "Amend R4", in an amendment after this spec was approved).
  - In the same amendment (the maintainer, 2026-12-12):
    `@stylistic/eslint-plugin` has every rule it offers on, not only
    the 61 of its 96 that its `all` preset turns on, each rule left off
    with one of R4's reasons, since a new linter is set up broadly and
    narrowed only for a stated reason (CLAUDE.md, "The standard"); and
    a rule its own documentation marks experimental stays off, as a
    deprecated one does, unless a reason written beside it turns it on
    (R4).
  - From the amendment's builder check (Claude's calls, 2026-12-12,
    open to review): a rule whose only finding without options is that
    its options are missing (eslint-plugin-jsdoc's five) counts as one
    that needs options; R4's check runs ESLint itself, as the scan runs
    it, in a copy of the checkout, and changes nothing in the scan; a
    TODO.md item is made for each cause of a crash, not for each rule;
    and a crashed rule is tried again whenever any package its reason
    names moves (R4, F15 to F18).
  - From the second builder check, of what the amendment added
    (Claude's calls, 2026-12-12, open to review): of the six
    `@stylistic` rules its `all` leaves out that R4 turns on,
    `no-mixed-operators`, which asks for parentheses around mixed
    operators, is kept, and `@stylistic/no-extra-parens` is narrowed
    by its `nestedBinaryExpressions: false` option, which stops it
    reporting those parentheses, the two asking for opposite things;
    `line-comment-position` is off, as reporting the same trailing
    line comments as ESLint's `no-inline-comments`, which is kept and
    reports trailing block comments too; and `no-mixed-spaces-and-tabs`
    is off, as reporting nothing `no-tabs`, which is kept, doesn't. R4's
    check of a crash runs each rule once over the files of its kind it
    is still on, together, and quotes only the exit status and the
    crash's own lines, and every run R4's check quotes has its paths
    masked (R4; the masking widened after review round 2).

## Problem

About 8,600 lines of JavaScript are tracked: the site's browser scripts
(`src/js/`, `src/admin/*.js`), the board's training scripts
(`src/admin/training/*.mjs`), the Lambdas (`lambda/**/*.mjs`) and the
accessibility check's script (`.github/a11y/check.mjs`), with a short
inline script in each of twelve pages under `src/`. Nothing reads them
for mistakes in how they are written. **Security scan** runs Semgrep
over them with the pinned `javascript` and `html` rules of
`semgrep/semgrep-rules`, which are almost all security patterns; no
check looks for unused or unreachable code, a comparison that is always
true, a promise left unawaited, a regular expression that can backtrack
for ever, or a browser API some visitors' browsers lack. ADR 0009 chose
pinned tools in our own Actions over hosted code-quality services, and
named this gap: "no linting of JavaScript, unless we add pinned tools for
them".

GitHub would analyse the code where it already is, with CodeQL and its
Code Quality, and the ruleset could require their results. CodeQL's
licence allows analysis only of code under an OSI-approved licence, or
with a paid licence, and this repository has no licence
(`docs/this-repository.md`, "Writing and reviewing"); whether GitHub's
hosted use is covered isn't said. That question waits on the Alliance's
501(c)(3) status, a paid plan and a private repository (T125, T126, T43,
T5). So the maintainer asked for CodeQL's coverage of JavaScript, both
its security queries and its quality ones, from ESLint and its plugins,
pinned and run here, configured broadly, as CLAUDE.md's rule for a new
linter asks.

The same tool can read more than JavaScript: the pages' HTML, the
styles (`src/css/site.css`, `src/admin/admin.css`,
`infra/cognito-hosted-ui.css`), the JSON files and the Markdown
documents, through ESLint's own language plugins and others. Nothing
lints those either.

## Goals

- **G1.** Every tracked file of a kind ESLint can read is linted on
  every push that changes it, by pinned tools, with the broadest useful
  set of rules.
- **G2.** For each query in CodeQL's JavaScript `security-and-quality`
  suite, the repository records what covers it here: an ESLint rule, a
  rule of another check, part of one, or nothing.
- **G3.** The check fails closed, as every check here does (ADR 0013):
  its configuration named, its inline ways of silencing a finding
  refused, every file it is given read, and a known-bad sample caught.
- **G4.** Its exceptions are in one visible place in the repository,
  each with its reason, and none goes stale unnoticed.
- **G5.** Adding the check publishes nothing: the existing findings are
  reported, not fixed, by its build, and dealt with in later pull
  requests, before it becomes a gate and a required check.

## Non-goals

- Fixing ESLint's findings in the code, or listing them as exceptions:
  later work (Follow-ups), since a change under `src/` publishes the site
  and one under `lambda/` needs AWS access to deploy (T4).
- Making the check a gate or a required check: once its findings are
  dealt with (Follow-ups; spec 0010, R4).
- CodeQL, GitHub's Code Quality and the ruleset's code scanning and code
  quality rules: T125.
- Data-flow analysis across functions and files, which ESLint doesn't do
  (ADR 0025, Consequences).
- Running ESLint in an editor, or in the local git hooks: nothing stops a
  maintainer doing so with the same pinned packages, but no rule asks it.
- Formatting by a separate formatter (Prettier and the like): the style
  rules ESLint's stylistic plugin brings cover layout, and a formatter
  would be a second tool deciding the same thing.
- The Python, shell and YAML in the repository, which Bandit,
  shellcheck, actionlint, zizmor and Semgrep already read.

## Requirements

- **R1. One check, in a workflow of its own.** A new workflow,
  **Lint** (`.github/workflows/lint.yml`), has one job, `eslint`, run
  as **Security scan**'s scanners are: by
  `.github/scripts/security-scan.sh eslint`, after the decision whether
  there is anything new to scan (R2), with a `push` trigger on every
  branch and no `pull_request` trigger, a weekly full run on `main` and
  a start by hand, as **Security scan** has, a timeout, `permissions:
  contents: read` and `persist-credentials: false`. It isn't a job of
  **Security scan**, and isn't in `scripts/merge.py`'s list of checks
  that must pass, which names only the workflows it lists, so the
  building pull request merges as any other does (Decisions). It starts as
  `eslint (report)` (R8). `.github/scripts/scan-locally.sh eslint` runs
  the same scan on a maintainer's computer, as it does the other
  scanners.
  - *Check:* the workflow passes actionlint and zizmor; the building
    pull request's own **Lint** run shows `eslint (report)`
    scanning and passing. Seen in the repository and its CI run as the
    building pull request leaves it.
- **R2. What it reads, in one place.** `.github/scripts/check-reads.sh`
  defines what `eslint` reads, as spec 0003's R1 asks of a check added
  later, before it is required: every tracked file of the kinds R4
  lints, by extension (`.js`, `.mjs` and `.cjs`; `.html` and `.htm`;
  `.css`; `.json`; `.md`), and its own
  files (R3's folder, `.github/workflows/lint.yml`,
  `.github/scripts/security-scan.sh` and `install-scanner.sh`, all of
  `.github/scan/`, its exceptions file among them, and the decision's own scripts), and, as spec 0003's R3
  asks, every file R6 refuses, matched by name on any path, not as a
  list of fixed paths like `actionlint_refused`: a path whose last part
  is `eslint.config.` followed by anything, starts `.eslintrc`, or is
  `.eslintignore` or `eslint-suppressions.json`. `is_known_check` names it. The scan lints
  exactly the tracked files of those kinds; the decision's list is
  that and the rest.
  - *Check:* the decision's tests in `scripts/tests/` show `eslint`
    scanning for a change to a file of each kind, to each of its own
    files and to each refused name, at the top and in a folder below
    it (`lambda/eslint.config.ts`, `src/.eslintrc.yml`), and skipping for a change to a
    file of none of them (a `.py`); `scan-needed.sh`'s self-test keeps
    one sample for it (a `.js`), as for every check; the scan's log
    names how many files it linted, which equals the count of tracked
    files of those kinds.
    Seen in the repository as the building pull request leaves it.
- **R3. Pinned, with every package held to the wait.** ESLint and its
  plugins are installed from a folder of their own, `.github/eslint/`:
  `package.json` naming each package at an exact version, the newest
  release past the seven-day wait when the build pins it;
  `package-lock.json` pinning every package npm resolves by its
  integrity hash; and `.npmrc` setting `min-release-age=7`, as spec
  0006's R9 sets it for `.github/a11y/`, with `engine-strict=true`, so
  npm refuses a Node version a package doesn't support. The scan
  installs them with `npm ci --ignore-scripts`, so no package's install
  script runs. Node is installed at one exact version, which every
  package's `engines` accepts, as a release file pinned by version and
  SHA-256 in a file of its own in R3's folder, `.github/eslint/node.env`
  (`NODE_VERSION`, `NODE_SHA256`,
  the Linux x64 build, checked against nodejs.org's `SHASUMS256.txt`
  and our own download), downloaded by `install-scanner.sh` like the
  other pinned scanners. It is moved by hand, in a pull request, to
  the newest release of an LTS line (one whose `lts` field in
  nodejs.org's `index.json` names its line, not `false`) whose date there is at least
  seven days before the move's UTC date, since `index.json` gives a
  date and no time, and which every package's `engines` accepts;
  `.github/eslint/README.md` says how. `scanner-pins.py` (spec 0006)
  doesn't gain it, and the pin stays out of `.github/scan/tools.env`,
  every pin of which `scanner-pins.py` reports, refusing as "couldn't
  look" one its record doesn't name: its sources and its definition of
  a release's time don't cover nodejs.org, and teaching it Node is a spec 0006
  amendment, which adds to ADR 0017, whose report covers the eleven
  pins it names (TODO.md, T204; Follow-ups). `scan-locally.sh` uses the maintainer's own Node, of any
  version every package's `engines` accepts, which `npm ci` with
  `engine-strict=true` checks, refusing any other (F13). `.github/dependabot.yml` gains an `npm`
  entry for `.github/eslint`, monthly, grouped and with a seven-day
  `cooldown`, as the accessibility check's has. The same build adds
  `.github/a11y/.npmrc`, building spec 0006's R9 (T133).
  - *Check:* every version in `package.json` is exact and was published
    at least seven days before the build pinned it (the registry's
    `time` for each, quoted in the pull request); `npm ci
    --ignore-scripts` in a copy of the folder exits 0, and fails when
    the lock file is changed to a hash that doesn't match; every
    package in `package-lock.json`'s `packages`, not only those
    `package.json` names, was published at least seven days before the
    build pinned it (the registry's `time` for each, compared and the
    result quoted in the pull request, with the npm version, 11.10 or
    later, that wrote the lock file after `.npmrc` was in place); spec
    0006's R9 check passes for both folders. Seen in the repository as the
    building pull request leaves it; whether a Dependabot version update
    on the folder respects the wait is seen only when one is opened, and
    recorded in the CHANGELOG.md entry of the next pull request after
    it.
- **R4. Configured broadly.** One configuration file,
  `.github/eslint/eslint.config.mjs`, turns on, for each kind of file:
  - JavaScript: ESLint's own `all` set; and every rule of each of these
    plugins, through its strictest preset (`all` where it has one) or,
    where it has none, by turning on every rule it offers:
    `eslint-plugin-security`, `eslint-plugin-no-unsanitized`,
    `eslint-plugin-sonarjs`, `eslint-plugin-unicorn`,
    `eslint-plugin-n` (for the Lambdas and Node scripts),
    `eslint-plugin-regexp`, `eslint-plugin-redos`,
    `eslint-plugin-promise`, `eslint-plugin-import-x`,
    `@eslint-community/eslint-plugin-eslint-comments`,
    `eslint-plugin-jsdoc`, `@stylistic/eslint-plugin` (every rule it
    offers, since its `all` preset leaves 35 of them out),
    `eslint-plugin-compat` and `eslint-plugin-baseline-js` (for the
    browser scripts), `eslint-plugin-de-morgan`,
    `eslint-plugin-array-func`, `eslint-plugin-perfectionist`,
    `eslint-plugin-depend` and
    `eslint-plugin-anti-trojan-source`; and typescript-eslint's
    `strictTypeChecked` set, run on the `.js`, `.mjs` and `.cjs` files
    R2 picks, and not on the pages' inline scripts, which its parser
    can't read (each page would fail to parse, so R6's "couldn't
    look" in place of findings), through a
    `tsconfig.json` in `.github/eslint/` that sets `allowJs` and
    `checkJs` and names every JavaScript file R2 picks (its `include`
    written so that folders starting with a dot, `.github/` among them,
    are matched), with every `@typescript-eslint/` rule whose name
    starts `no-unsafe-` or `restrict-` off, for the reason the
    maintainer gave (Decisions), and no other plugin's rule of those
    names (ESLint's own `no-unsafe-finally`, unicorn's
    `no-unsafe-dom-html` and the rest stay on);
  - the pages: their inline scripts as JavaScript, through
    `eslint-plugin-html`, and the HTML itself through
    `@html-eslint/eslint-plugin`'s `all`;
  - CSS, JSON and Markdown: `@eslint/css`, `@eslint/json` and
    `@eslint/markdown`, every rule each offers, and
    `eslint-plugin-unicorn`'s presets for those kinds where it has
    them.

  Each kind of file is told its environment: the browser scripts are
  classic scripts sharing globals across files, which the configuration
  lists, file by file, in one place; the Lambdas, the training scripts
  and the accessibility check's script are Node ES modules, checked by
  `eslint-plugin-n` against the Node version the Lambdas'
  CloudFormation templates name (`nodejs22.x` today) and, for the
  scripts run in Actions, the one the workflows install: for the
  Lambdas, the templates' version; for the training scripts, run on a
  maintainer's computer, and for `.github/eslint/eslint.config.mjs`,
  R3's pinned Node; for `.github/a11y/check.mjs`, the Node inside the
  Playwright image `accessibility.yml` pins. The globals the browser
  scripts share are listed once, each with the file that defines it:
  `no-undef` reads the list in the files that use them, and
  `no-unused-vars` is narrowed by the same list in the file that
  defines them (a narrowing whose reason is the list itself). The
  browser scripts' support is named once, as a Baseline target
  (Baseline "widely available"), given to `eslint-plugin-baseline-js`
  as its option and to `eslint-plugin-compat` as the matching
  `browserslist` query in `package.json`.
  Every rule is set to `error`, so a finding is never a warning that
  passes. A rule is turned off, or one of its options narrowed, only
  for a reason written beside it in the configuration, of one of these
  kinds: two rules ask for opposite things (the one turned off is
  named with the one kept); two rules report the same thing (the
  duplicate is turned off, the one kept named); the rule is for a
  language feature, file kind or environment the file doesn't use
  (JSX, TypeScript syntax, CommonJS in an ES module); the rule's own
  documentation marks it deprecated, or experimental (an experimental
  rule may be turned on, with a reason written beside it that says why,
  as the maintainer's decision); the maintainer decided against
  it, with the date, which T201's work decides rule by rule, not this
  spec's build; or the rule can't run on the file as R4 sets it up,
  for one of two causes, named beside it:
  - *it stops ESLint there*: run over that file, the rule throws, and
    ESLint exits 2 (F15), which R6 fails as "couldn't look", so while
    it is on, the scan can't read the file at all. The rule is off only
    for the files it was seen to stop ESLint on, each named, and only
    the rules seen to fail are off, each named (a list built from a
    plugin's rules may name them only when every rule on it was seen to
    fail). A rule already off for every file for another of R4's
    reasons (deprecated, for TypeScript, or needing options or a file)
    isn't listed under this one, even where it also stops ESLint, so
    that trying a crashed rule again never turns that one on; the
    reason names the packages involved, with their versions
    (ESLint, the rule's own plugin, and any plugin or parser that hands
    it the file, such as eslint-plugin-html and `@html-eslint/parser`
    for a page), and a TODO.md item, named beside it, asks for the rule
    to be tried again on those files whenever any of those packages
    moves or one of those files changes, and turned back on once it no
    longer stops ESLint (F17); one
    item covers every rule that fails for the same cause (the pages'
    HTML, say), not one item for each rule. The
    cause may be a bug in the rule, in the plugin that hands it the
    file, or not yet explained; the reason says which, as far as it is
    known. This is the reason for a rule eslint-plugin-html runs over a
    page's HTML as well as its inline scripts (F11, F15), not "a file
    kind the file doesn't use": a page's inline scripts are JavaScript,
    which the rule reads, and turning it off for the page takes it off
    them too;
  - *it needs something this spec doesn't give it*: options, or a file
    it reads from the folder ESLint runs in. Without options the rule
    reports only that its options are missing, on any file that holds
    what it reads (eslint-plugin-jsdoc's `match-name`, `no-missing-syntax`,
    `no-restricted-syntax`, `require-tags` and `text-escaping`, each told
    what to look for, report their missing option on a file that holds
    a JSDoc block, and `no-missing-syntax` on every file), or ESLint
    refuses it at `error` with no options (its schema requires them, as
    eslint-plugin-perfectionist's `sort-arrays` and
    `sort-constructor-parameters` require `useConfigurationIf`) (F16);
    without the file it reads, the rule can spoil the report
    (eslint-plugin-jsdoc's `imports-as-dependencies` reads `package.json`
    from that folder, the top of the checkout, which has none, and on a
    file with a JSDoc block prints the error to standard output, ahead
    of the JSON report R6 reads) (F18). It is off for every file, since
    it can't run on any as R4 sets it up; giving it what it needs, and
    so turning it on, is T201's work, decided rule by rule as the
    maintainer's reason is.

  No file of a kind R2 picks is
  left out: the third-party copies kept exactly as published
  (`.claude/skills/` and `vendor/claude/`, `docs/this-repository.md`)
  are linted like any other file, and a finding in one is never settled
  by editing it, but put to the maintainer, who decides it, and
  excepted in R7's file, as spec 0002's R2 says for every check of
  **Security scan**, which this check follows.
  - *Check:* read the configuration: every plugin R4 names is loaded,
    with its strictest preset or every rule; every turned-off rule or
    narrowed option has a reason of one of R4's kinds beside it; each
    rule off because it stops ESLint is off only for the files named
    beside it, with the packages' versions and a TODO.md item that
    TODO.md holds, and a run of the pinned ESLint from its command line,
    as the scan runs it, in a copy of the checkout in a scratch folder
    (`git archive` of the head, with `.github/eslint/node_modules`
    installed), with that one rule turned back on (`--rule`), stops
    ESLint on each of those files, run one at a time: first the same
    `--rule` given to `--print-config` on that file exits 0, showing
    the rule was read (a mistyped rule exits 2 there, and in a run it
    gives a `TypeError` too, "Could not find"); then the run exits 2
    with the crash itself in its output (a `TypeError` or a `Rule:`
    line naming the rule, since ESLint exits 2 under the same banner
    for a path it can't find); and one run over every other file the rule's
    configuration object covers (the other pages, or the other
    JavaScript files), together, exits 0 or 1. The pull request quotes
    each run's exit status and its crash's `TypeError` and `Rule:`
    lines; each rule
    off because it needs something is shown, by such a run on a file
    that holds what it reads (for eslint-plugin-jsdoc's rules, a sample
    file with a JSDoc block, written in the copy beside a JavaScript
    file under `src/js/`, where a JavaScript configuration object and
    `.github/eslint/tsconfig.json` both cover it), the run's JSON report
    holding no fatal message and no message without a rule, as R6 reads
    them, so that the sample was read (a file outside the tsconfig's
    `include` draws a fatal parse error and no rule runs on it), to
    report that its options are missing, and nothing else of its own
    (a rule that reports nothing there isn't shown to need options: it
    may have found nothing to report), or
    to be refused (exit 2, with the rule's own error about its options,
    such as "Value [] should NOT have fewer than 1 items", never "Could
    not find", which is a mistyped name), or to put text ahead of the JSON report on standard
    output, of which the pull request quotes the exit status and the
    first line. Every line quoted from any of these runs has each path
    made relative to the copy, never an absolute path, a stack trace's
    or an error's; each `@stylistic` rule
    off has one of R4's reasons beside it (of the 35 its `all` leaves
    out at 6.0.1, 20 are for JSX, 8 deprecated and one experimental),
    and every other `@stylistic` rule, the other 6 of the 35 among them,
    shows on in `--print-config` for a file it applies to, or off, or
    with an option narrowed, with one of R4's reasons beside it naming
    the rule kept; no
    rule is set to `warn`; the rules off for the maintainer's
    typescript-eslint reason are all `@typescript-eslint/` rules. A run of `eslint --print-config` on one file
    of each kind shows the rules on. Seen in the repository as the
    building pull request leaves it.
- **R5. CodeQL's coverage, recorded.** `.github/scan/README.md` gains a
  section mapping each query in CodeQL's JavaScript
  `security-and-quality` suite, at a commit of `github/codeql` it
  names, to what covers it here: the ESLint rule or rules; a rule of
  another check (Semgrep's pinned rules, gitleaks, TruffleHog, the
  accessibility check); "partly", with what is missing (most often,
  CodeQL's data-flow analysis across functions); "nothing"; or
  "doesn't apply here", naming the framework or kind of query (React,
  Express, a diagnostic or a summary), with `js/syntax-error` answered
  by R6's fatal messages; and one row more, for
  `js/unhandled-error-in-stream-pipeline`, which GitHub's Code Quality
  lists and the suite doesn't select (Design). The
  section says when to bring it up to date (when T125 trials CodeQL,
  and whenever a plugin is added or removed).
  - *Check:* every query the suite selects at the named commit has a
    row, and each ESLint rule a row names is on in R4's configuration
    (both compared by a list taken from the suite and from
    `--print-config`, the comparison quoted in the pull request). Seen
    in the repository as the building pull request leaves it.
- **R6. It fails closed.** The scan:
  - names its configuration with `--config`, and refuses any other
    ESLint configuration file in the repository
    (`eslint.config.*` and `.eslintrc*` anywhere, an `eslintConfig`
    key in any tracked `package.json`, and `.eslintignore`), and any
    bulk-suppressions file (`eslint-suppressions.json`, which ESLint
    10 applies by itself when it finds one), as `refuse_file` does for
    the other tools, among the files git tracks (an install's
    `node_modules`, which git ignores, holds such files of its own);
  - sets `linterOptions.noInlineConfig` in the configuration, and
    doesn't pass `--no-inline-config`: with the setting, ESLint
    ignores every directive comment (`eslint-disable`, `global` and
    the rest) and reports each as a message with no rule ("has no
    effect because you have 'noInlineConfig'"), which the next point
    fails as "couldn't look", while `--no-inline-config` ignores them
    without a word;
  - passes none of ESLint's options for writing or reading suppressions
    (`--suppress-all`, `--suppress-rule`, `--suppressions-location`);
  - reads ESLint's JSON report, and fails as "couldn't look" when the
    report names a file it wasn't given or leaves out one it was, when
    any message has no rule (a file ESLint ignored, or one no part of
    the configuration covers: ESLint 10 exits 0 for such a file named
    on its command line, with only a warning), when a message is fatal
    (a file ESLint couldn't parse), or when any file's
    `suppressedMessages` isn't empty, naming the file and the kind of
    problem;
  - first runs ESLint over a known-bad sample of each kind of file R4
    lints, and fails unless each is caught with the rule expected; the
    samples are written in `.github/eslint/known-bad/`, inside the
    checkout and outside every `node_modules` (which ESLint ignores by
    default), a folder `.gitignore` names, which the configuration's
    patterns give each sample's environment, and removed on every way
    the scan exits, a failure or a trap included, since ESLint ignores a file
    outside the folder it runs from ("File ignored because outside of
    base path", exit 0);
  - never prints or keeps ESLint's JSON report itself, which holds each
    file's whole text (`source`) and each rule's message, only the
    rule, file and line it reads from it;
  - distinguishes a finding from ESLint failing: ESLint exits 1 for
    findings and 2 for a failure of its own, and the scan treats any
    exit status but 0 and 1 as "couldn't look".
  - *Check:* the scan's tests (R10) show each refusal and each
    "couldn't look", each failing for its own reason, and the clean
    case passing. Seen in the repository as the building pull request
    leaves it.
- **R7. Exceptions in one visible place.** A finding judged harmless is
  listed in `.github/scan/eslint-allowed.txt`, in the form
  `semgrep-allowed.txt` uses: kind `finding`, the rule's id, the file,
  the SHA-256 of the lines the finding covers (from its `line` to its
  `endLine`, read from the file, or its `line` alone when the message
  has no `endLine`, as a finding at one point has: F14), and the reason, separated by single
  tabs. An entry that matches no finding is stale: the report prints a
  warning for it and passes, as Semgrep's did while it was a report,
  and the gate fails on it. A finding Semgrep and ESLint both make, judged
  harmless, is listed in each tool's file. The file may be empty, but
  must exist.
  - *Check:* the scan's tests show a listed finding passing, a changed
    line under it failing, and a stale entry failing. Seen in the
    repository as the building pull request leaves it.
- **R8. A report until the findings are dealt with.** The job runs as
  `eslint (report)`, as Checkov does today: it fails only when the scan
  couldn't look (R6), and otherwise passes, printing only how many findings
  there are, in all, and no rule, file, line or message (a rule's
  name can say what is wrong, and its message can quote the text it
  matched), as every report job of **Security scan** prints only its
  count (`security-scan.sh`, "report"),
  since Actions logs are as public as the repository and a finding
  may describe a weakness that isn't fixed (CLAUDE.md, "Treat the
  repository as public"). `scan-locally.sh eslint` prints each
  finding's rule, file and line on the maintainer's computer, and the
  hash `eslint-allowed.txt` needs, and never a rule's message either.
  Moving it to `eslint (gate)`, which fails on any finding not listed
  and names its rule, file and line, never its message, is
  later work (Follow-ups), and so is making the gate a required check
  (spec 0010, R4).
  - *Check:* in the building pull request's run, the scan step's
    output (`security-scan.sh eslint`, after the decision, whose own
    line names the changed file that made it scan) shows the count and
    no rule, file name, line or message (searched for each linted
    file's path and each rule's name). Seen in the CI run as the building pull request
    leaves it.
- **R9. Documents.** docs/08 §4.1 (the table of checks) and §4.3 (the
  scanners, the table of what each reads), `.github/scan/README.md`
  (what each tool reads, its exceptions file, R5's section, how to move
  the pins: by Dependabot's grouped update, and by hand with `npm
  install` in the folder, which `.npmrc` holds to the wait),
  `.github/eslint/README.md` (new: what the folder holds and why each
  plugin is there), and `.github/dependabot.yml`'s comments say what R1
  to R8 say. Every other place that names the scanners or counts them
  ("nine scanners", ADR 0013's list being an accepted ADR, which isn't
  edited) is found by a search the building pull request records, and
  brought into line.
  - *Check:* read each; the recorded search (`git grep -n -i -E
    'nine scanners|nine scanner jobs|scanners? \(|semgrep \(gate\)'`
    and a search for each scanner's list, lines joined) finds no place
    left out of line. Seen in the repository as the building pull
    request leaves it.
- **R10. Tests.** The scan's ESLint part, and the change to the
  decision, are tested where the other scanners' are
  (`scripts/tests/`), run as spec 0014's R9 runner runs them. The
  tests of the scan run the pinned ESLint, and **Script tests** (spec
  0014, R10) installs it as the scan does (R3), so in CI they run
  rather than skip.
  - *Check:* the runner passes, its output naming the new tests; each
    negative test is seen to fail for its reason (R6, R7). Seen in the
    repository and its CI run as the building pull request leaves it.

## Failure cases

- **F1.** The newest release of a package is less than seven days old
  when the build pins it (ESLint 10.17.0 was published on 2026-12-11,
  while this spec was drafted): the build pins the newest release past
  the wait, and npm, with `.npmrc`, refuses a younger one. Under R3.
  - *Check:* R3's check covers it.
- **F2.** A plugin's peer dependency doesn't accept the ESLint version
  pinned, or its `engines` the Node version: npm refuses the install
  (`npm ci` with `engine-strict`, and a peer conflict), and the build
  either pins a release of the plugin that accepts them or leaves the
  plugin out, saying so in `.github/eslint/README.md` and in TODO.md,
  for when it catches up. Under R3 and R4.
  - *Check:* `npm ci --ignore-scripts` exits 0 with no peer-dependency
    warning; the README names any plugin left out, and why.
- **F3.** A browser script uses a global another script defines (the
  pages load `js/config.js` before the others): `no-undef` reports it
  unless the configuration declares it. The configuration lists each
  such global for the files that read it, with the file that defines
  it; it is never silenced with `/* global */`, which R6 refuses. The
  same holds for code that runs in another environment than its file:
  the functions `.github/a11y/check.mjs` hands to Playwright's
  `page.evaluate` run in the browser, so the configuration gives them
  browser globals (the trial's 16 `no-undef` findings there were
  `document`). Under R4 and R6.
  - *Check:* `no-undef` is on, and reports nothing for a global the
    configuration declares and something for one it doesn't (a test of
    R10).
- **F4.** A Lambda imports a package the Lambda runtime provides (the
  AWS SDK), which isn't installed beside it: `n/no-missing-import` and
  `import-x/no-unresolved` report it. The configuration names those
  packages as provided, with the reason, rather than turning the rules
  off. `.github/a11y/check.mjs` imports packages installed only in
  `.github/a11y/` (`playwright`, `@axe-core/playwright`): the scan runs
  `npm ci --ignore-scripts` there too, from its own pinned lock file,
  so those imports resolve. Under R4.
  - *Check:* read the configuration; a test shows an import of a package
    not named still reported.
- **F5.** A file can't be parsed (a syntax error, or a kind a plugin
  doesn't read): ESLint reports a fatal message for it, and the scan
  fails as "couldn't look", naming the file. Under R6.
  - *Check:* R6's check covers it.
- **F6.** A file R2 picks matches none of R4's file patterns, or one the
  configuration ignores: ESLint warns that it is ignored, or lints it
  with no rules; the scan fails as "couldn't look" in the first case,
  and the configuration's patterns cover every kind R2 names in the
  second. Under R2 and R6.
  - *Check:* a test gives the scan a file of a kind R2 picks that the
    configuration doesn't cover, and sees it fail.
- **F7.** ESLint is given no files (a push that changes only its own
  files, say, in a repository with none of the kinds it reads): it
  never is, since R2 scans every file of those kinds whenever it scans,
  and the scan fails "nothing to scan" when the list is empty, as
  `need` does for the other tools. Under R2 and R6.
  - *Check:* a test with an empty list sees it fail.
- **F8.** A plugin's update adds rules (an `all` preset grows with each
  release): Dependabot's grouped update brings them, and the report's
  count (R8) shows that they report more, and `scan-locally.sh eslint`
  what, or, once it is a gate, the findings show it, in that pull
  request. Under R3 and R4.
  - *Check:* seen when Dependabot opens such an update; recorded in the
    CHANGELOG.md entry of the pull request that handles it.
- **F9.** A finding's lines change: its entry's hash no longer matches,
  the finding counts again, and the entry is stale. Under R7.
  - *Check:* R7's check covers it.
- **F10.** A preset sets some of its rules to `warn`
  (`eslint-plugin-security`'s and `eslint-plugin-promise`'s did in the
  trial), or isn't in flat form (`eslint-plugin-anti-trojan-source`'s
  `recommended`, and `eslint-plugin-redos`'s, one level down), or brings
  its own `files` (`eslint-plugin-baseline-js`'s `recommended()`, which
  then applied to the Node files too): the configuration sets each
  plugin's rules to `error` itself, takes the rules out of a preset that
  isn't flat rather than spreading it, and gives every preset the files
  it is meant for after spreading it. The scan also counts a message
  with a rule and severity 1 as a finding, so a `warn` left by mistake
  still counts. Under R4 and R6.
  - *Check:* R4's `--print-config` check shows no rule at `warn` and the
    browser-only plugins off for a Lambda; a test shows a severity-1
    message with a rule counted.
- **F11.** `eslint-plugin-html` (the pages' inline scripts) works with
  `@html-eslint/eslint-plugin` (the HTML itself) only when the pages'
  configuration doesn't set ESLint's `language` option: the configuration
  lints the pages in one object holding both plugins, with
  `@html-eslint/parser` as its `languageOptions.parser`, as
  `eslint-plugin-html`'s documentation gives first, so each page is
  linted once, in the one run, and R6's comparison of files given and
  files reported holds. Its documentation's other way, a second
  configuration file and a second run, isn't taken: R4 and R6 allow one
  configuration file. Under R4 and R6.
  - *Check:* a known-bad sample page with a fault in its inline script
    and one in its HTML is caught for both (R6's samples).
- **F12.** A plugin brings a platform-specific binary through an
  optional dependency (`eslint-plugin-redos` runs `recheck`, whose
  optional packages are a native binary for each platform and a Java
  archive): it is pinned in the lock file by hash like every package,
  and `npm ci --ignore-scripts` installs the one for the runner's
  platform without running any script. If no binary fits, `recheck`
  falls back to a slower checker; the scan's time is recorded in the
  building pull request. Under R3.
  - *Check:* the lock file holds each optional package with its
    integrity hash; the building pull request's run shows the scan's
    time.
- **F13.** The maintainer's own Node, used by `scan-locally.sh`, is a
  version some package's `engines` doesn't accept: `npm ci` refuses
  under `engine-strict=true`, and the scan stops as "couldn't look",
  naming the versions the packages accept. A Node they accept but
  that differs from the pin runs the same rules, since the rules are
  the packages'. Under R3.
  - *Check:* the scan's tests show `scan-locally.sh eslint` stopping,
    with its message, when npm refuses the Node version.
- **F14.** A finding is reported at one point, with a `line` and no
  `endLine` (`unicode-bom`, `@stylistic/eol-last`), or with no `line`
  at all (the "File ignored" messages, which R6 fails first, by their
  null `ruleId`): R7 hashes the one line, and a message's missing
  `fatal` is read as false. Under R6 and R7.
  - *Check:* the scan's tests show a listed `eol-last` finding passing,
    and failing once its line changes.
- **F15.** A rule, run as R4 sets it up, throws on a file and ESLint
  exits 2: eslint-plugin-html, given a page in F11's one configuration
  object, runs every rule of that object over the page's HTML as
  `@html-eslint/parser` reads it as well as over its inline scripts,
  and rules that read comments or indentation throw on the HTML
  (`capitalized-comments` and `@stylistic/spaced-comment` on 14 of the
  15 pages, every one but `docs/field-guide.html`, which has no HTML
  comment; `@stylistic/indent`, and 44 of eslint-plugin-jsdoc's rules
  that are on, on `docs/field-guide.html` only: of its 78 rules, each
  run alone, 51 stop ESLint there, and 7 of those are already off for
  every file for another of R4's reasons, `check-examples` as
  deprecated, `no-unnecessary-type-assertion`,
  `ts-method-signature-style`, `ts-no-unnecessary-template-expression`
  and `ts-prefer-function-type` as for TypeScript, `text-escaping` as
  needing options and `imports-as-dependencies` as needing a file
  (F16, F18), so they aren't listed under the crash); and
  `@stylistic/lines-around-comment` throws, when ESLint runs from its
  command line as the scan runs it, on `src/admin/training/check.mjs`
  and `src/admin/training/generate-audio.mjs`, whose hashbang is
  followed by a block comment, and not on `.github/a11y/check.mjs`,
  whose hashbang is followed by a line comment. The crash's output
  doesn't always name the rule (for `@stylistic/indent` and the jsdoc
  rules it gives a `TypeError` and no `Rule:` line), so each rule is
  found by turning it on alone, file by file. R6 fails each such file
  as "couldn't look"; the rule is turned off for the files it stops
  ESLint on, by R4's sixth reason, with the TODO.md item for its cause
  (the pages' HTML, and the hashbang scripts, being two). A change that brings a
  new file the rule stops ESLint on (a new page with a comment, say)
  fails the scan as "couldn't look" until that file is added beside the
  rule, in the same pull request. Under R4 and R6.
  - *Check:* R4's check covers it.
- **F16.** A rule needs options this spec doesn't give: it reports
  only that they are missing
  (eslint-plugin-jsdoc's five, which its `flat/all-error` preset leaves
  out: `no-missing-syntax` reports "missing a `contexts` option" once a
  file, and `match-name`, `no-restricted-syntax`, `require-tags` and
  `text-escaping` once for each JSDoc block (`text-escaping` placing
  every report at line 1), so on the repository's files, which hold no JSDoc block today, only
  `no-missing-syntax` reports; `text-escaping` also stops ESLint on
  `docs/field-guide.html`, and needing options is its reason, since it
  is off for every file), or ESLint refuses the
  configuration when it is set to `error` with none (perfectionist's
  `sort-arrays` and `sort-constructor-parameters`, whose schema
  requires `useConfigurationIf`, and which would change what code does
  if they sorted every array). It is off for every file by R4's sixth
  reason, and T201 decides whether to give it options. Under R4.
  - *Check:* R4's check covers it.
- **F17.** A plugin's update fixes the fault that made a rule stop
  ESLint, or a change to a file named beside the rule removes what made
  it fail there (a page's last HTML comment, or a hashbang script whose
  block comment becomes a line comment): nothing turns the rule back on
  by itself, since the scan never runs a rule that is off. The TODO.md
  item for its cause (R4) asks for it to be tried again on its files
  whenever any package its reason names moves, in the pull request that
  moves it (F8's grouped Dependabot update, or a move by hand), or one
  of those files changes, in the pull request that changes it, and
  turned back on there, for the files it no longer stops ESLint on.
  Under
  R4.
  - *Check:* R4's check shows each such rule with its TODO.md item.
- **F18.** A rule reads a file from the folder ESLint runs in, and that
  folder doesn't have it: eslint-plugin-jsdoc's
  `imports-as-dependencies` reads `package.json` from the top of the
  checkout, where the scan runs, which has none, and on a file with a
  JSDoc block prints the `ENOENT` error to standard output, ahead of
  the JSON report, exit 1, so R6 can't read the report and the scan
  fails as "couldn't look". No tracked file holds a JSDoc block today,
  but `jsdoc/require-jsdoc`, which is on, asks for them, so the first
  fix T201 makes would set it off. The rule is off for every file by R4's
  sixth reason, as one that needs what this spec doesn't give it.
  Under R4 and R6.
  - *Check:* R4's check covers it.

## Threat model

Honest mistakes by one or two trusted maintainers and volunteers: code
that is wrong in a way a rule can name (an unused variable, a promise
not awaited, a value written into a page as HTML, a regular expression
that can hang), and a check that passes without having looked, or is
silenced in a file it reads. Not a determined insider, who can change
the check on their own branch (CLAUDE.md, "A branch runs its own copy
of the checks"), and not a malicious package: every package is pinned
by hash and held seven days, and no install script runs, but the
packages' own code runs in the scan, as every scanner's does.

## Principles and rules touched

- The website's principles: none directly, since the check publishes
  nothing (G5); its rules for the browser scripts serve principle 1
  (accessible: `@html-eslint`'s accessibility rules), 2 (JavaScript
  where it earns its place) and 11 (`eslint-plugin-compat` names the
  browser APIs some visitors lack). R4.
- CLAUDE.md, "The standard" (a new linter set up broadly): R4.
- CLAUDE.md, "Safety checks" (a check must have looked, name its
  configuration, every file read or refused, exceptions in one place,
  tell a finding from a failure, log the finding, not the data): R6,
  R7, R8.
- CLAUDE.md, "Treat the repository as public": R8.
- CLAUDE.md, "Recording decisions" (third-party text kept as
  published), as spec 0002's R2 applies it to the scans: R4, R7.
- `docs/this-repository.md`, "No check scans when there is nothing new
  for it to scan" (spec 0003): R2.
- `docs/this-repository.md`, "Housekeeping before the site": G5, R8.
- ADR 0009 (pinned tools, not hosted services), ADR 0013 (every push
  checked, failing closed), ADR 0006 (scan only what changed), ADR 0010
  (no build step: ESLint reads the files as served and builds nothing),
  ADR 0017 (scanner pins by report and script; ESLint's are npm
  packages, moved by Dependabot as the accessibility check's are, so
  its report and script don't cover them): Design.

## Design

ADR 0025 records the choice of ESLint and why CodeQL and Code Quality are
left off for now; it adds to ADR 0009 and ADR 0013.

ESLint runs in **Lint**, a workflow of its own, rather than as one
more matrix job of **Security scan**, since `scripts/merge.py` would
refuse a merge while a job of a workflow it lists is missing from its
list (Decisions). It still uses **Security scan**'s scripts, so it
shares the decision, the known-bad samples and the exceptions' form
with the other scanners, and runs weekly as they do. **Lint** joins
`merge.py`'s list, and `docs/this-repository.md`'s list of checks that
must pass at a merge, when T201's work makes `eslint (gate)` a
required check, in that work's pull request, as **Script tests** joins
it (spec 0014, Rollout).
`install-scanner.sh` gains an `eslint` case that installs Node (R3) and
runs `npm ci --ignore-scripts` in `.github/eslint/`; `security-scan.sh`
gains `eslint_scan` and `eslint_allowed`, modelled on Semgrep's. ESLint
is run from `.github/eslint/`'s `node_modules`, with `--config
.github/eslint/eslint.config.mjs`, `--format json` (and not
`--no-inline-config`: R6) and the file list R2 picks; the configuration's file patterns are
written relative to the repository's root, which the scan runs from.

How it overlaps with the other checks:

- **Semgrep** reads the same JavaScript and HTML with its pinned
  security patterns. ESLint's security plugins overlap it in part
  (writing HTML into a page: Semgrep's `insecure-innerhtml` and
  `insecure-document-method`, ESLint's `no-unsanitized`; `eval` and its
  kin; regular expressions built from input). Both stay on: Semgrep
  matches patterns across a file's text, ESLint reads scopes and names,
  so each catches forms the other misses, and the cost, a harmless
  finding listed in both exception files (R7), is small. Neither check's
  rules are turned off for the other's.
- **gitleaks and TruffleHog** find secrets in every commit; no
  ESLint secrets plugin is added, since they already read every file.
- **The accessibility check** runs axe over the pages as a browser draws
  them; `@html-eslint`'s accessibility rules read the HTML as written,
  including parts axe doesn't see (content hidden until a script shows
  it). Both stay on.
- **No other check** reads the JavaScript for quality, or the CSS, JSON
  or Markdown at all.

What covers CodeQL's JavaScript queries, the table R5 records, was
drafted on 2026-12-11 from the suite at `github/codeql`
`19929869b7b6709bc9090b0d5f9b6ce77e8631af`. The suite file applies the
security-extended selectors (queries tagged `security`, of high or very
high precision, or medium with severity error or warning) and adds 102
quality, diagnostic and summary queries by id: 203 queries, 101 of
them security, 98 quality (`js/syntax-error` among them), two
diagnostics and two summaries. GitHub's Code Quality
lists 98 quality queries for JavaScript too, but not the same ones: 97
are shared, the suite's `js/syntax-error` isn't on Code Quality's list,
and Code Quality's `js/unhandled-error-in-stream-pipeline` isn't in the
suite (`github-code-quality-javascript-queries.md`, compared by id), so
R5's table gives that query a row too. Every ESLint rule the
draft names was checked against the 1,598 rules the trial's plugins
offer. In short:

- **Quality:** nearly every query has an ESLint rule that finds the same
  defect within a file: unused variables (`no-unused-vars`), useless
  assignments (`no-useless-assignment`, `sonarjs/no-dead-store`),
  duplicate keys, cases and conditions (`no-dupe-keys`,
  `no-duplicate-case`, `no-dupe-else-if`), unreachable code
  (`no-unreachable`), comparisons with `NaN` (`use-isnan`), extra
  arguments (`sonarjs/no-extra-arguments`) and the regular-expression
  queries (`regexp/*`). Covered only in part, where CodeQL works out
  values or types: always-true conditions, comparisons of incompatible
  types, a missing `await`, calls to something not callable. A missing
  space in a concatenated string has no rule. The React, Angular and Vue
  queries don't apply here.
- **Security:** mostly in part. ESLint flags a dangerous sink whatever
  feeds it: `no-unsanitized` for writing HTML into a page (CodeQL's
  cross-site scripting queries), `no-eval` and `no-new-func` for code
  injection, `eslint-plugin-security`'s rules for regular expressions,
  file names and commands built from values, and for property access by
  a computed key (prototype pollution). Regular expressions that can
  backtrack for ever are covered in full for literal expressions
  (`regexp/no-super-linear-backtracking`, `redos/no-vulnerable`,
  `sonarjs/slow-regex`). Nothing in ESLint covers request forgery,
  unvalidated redirects, sensitive data logged or stored in clear text,
  log injection, incomplete checks of URLs and host names, or resource
  exhaustion: each needs CodeQL's tracking of a value from its source
  to its sink. Semgrep's pinned rules cover some of these
  (`open-redirect`, `unsafe-formatstring`, and taint within one file in
  its `aws-lambda` rules). The queries for Express, SQL, XML, JWT,
  Electron, Angular and jQuery don't apply here.

A trial on 2026-12-11, with every plugin R4 names at its newest release
and each strictest preset on, over a copy of the repository's 24
JavaScript files, reported about 20,400 findings, nearly all of them
style and layout (`@stylistic` 8,222, ESLint's own rules 7,577,
`unicorn` 2,172), and 135 from `eslint-plugin-security`, 111 from
`sonarjs` and 1 from `no-unsanitized`. Most style findings are fixed by
`eslint --fix`, which later work can run file by file; the count is why
the check starts as a report (R8).

## What it relies on

- **ESLint 10.** Exits 0 with no findings, 1 with findings and 2 when it
  fails itself; `--no-inline-config` and `linterOptions.noInlineConfig`
  make it ignore every directive comment (the second warning of each);
  `--format json` gives each file's path, its `suppressedMessages`, and
  each message's `ruleId`, `severity` and, for most, `line`; `endLine`
  only where the finding covers a range, and `fatal`, `true` on a fatal
  message and `false` on the "File ignored" ones, absent on the rest
  (`samples/eslint-research/eslint-10.17.0-runs.txt` and
  CLAUDE.md's lesson on `endLine`); a
  file named on the command line that is ignored, or that no part of the
  configuration covers, exits 0 with a message whose `ruleId` is null;
  an `eslint-suppressions.json` in the folder it runs in is applied by
  itself, moving findings to `suppressedMessages` with exit 0, even with
  `noInlineConfig`; a nested `eslint.config.*` replaces the root one for
  the files below it unless `--config` is given; `.eslintignore` only
  draws a warning. Relied on by R6, R8, F5 and F6. Evidence: runs of 10.17.0 under Node 26.13.0 in a
  scratch folder (2026-12-11, and again 2026-12-12, each case's
  command, output and exit status kept in this work's
  `samples/eslint-research/eslint-10.17.0-runs.txt`), and its `--help`
  (`eslint-10.17.0-help.txt` there); the build
  checks them again on the release it pins (10.16.0 or later).
- **The plugins R4 names.** Each loads with ESLint 10 in flat
  configuration, and offers the presets R4 names. Relied on by R3 and
  R4. Evidence, 2026-12-11: the npm registry's metadata for each
  (version, date, peer dependencies, engines), and a trial install of
  them all with ESLint 10.17.0 (380 packages), kept in this work's
  `samples/eslint-research/`.
- **`eslint-plugin-html` beside `@html-eslint`.** `eslint-plugin-html`
  patches ESLint's `Linter` rather than being a processor, and isn't
  compatible with the `language` option; one configuration object with
  both plugins and `@html-eslint/parser` as the parser reports both an
  inline script's faults and the HTML's. Relied on by R4 and F11.
  Evidence, 2026-12-12: its README (8.2.1, "Manual configuration" and
  "Use two configuration files") and its `src/verifyPatch.js`, read in
  the trial install; and a run of ESLint 10.17.0 over a page with a
  missing `alt` and an unused variable in its script, each reported,
  exit 1, kept in this work's
  `samples/eslint-research/eslint-html-one-object-runs.txt`.
- **ESLint 10.16.0, eslint-plugin-html 8.2.1, @html-eslint 0.69.0,
  @stylistic/eslint-plugin 6.0.1, eslint-plugin-jsdoc 65.7.1 and
  eslint-plugin-perfectionist 5.14.0, the releases the build pins.**
  A rule that throws stops ESLint, exit 2, rather than being reported
  as a message, and its output doesn't always name the rule;
  eslint-plugin-html runs every rule of the pages' configuration
  object over the page's HTML before its inline scripts (its
  `src/verifyWithFlatConfigPatch.js`), where the rules F15 names throw;
  `@stylistic/lines-around-comment` throws on the two files F15 names,
  each a hashbang followed by a block comment, when ESLint runs from
  its command line with the build's configuration, and not on one
  whose hashbang is followed by a line comment; eslint-plugin-jsdoc's
  `flat/all-error` leaves out the five rules F16 names, which report
  only that their option is missing, `no-missing-syntax` on every file
  and the other four on a file with a JSDoc block, and its
  `imports-as-dependencies` reads `package.json` from the folder ESLint
  runs in, printing the error to standard output where there is none
  (F18);
  perfectionist's `sort-arrays` and `sort-constructor-parameters` have
  schemas that require `useConfigurationIf`, so ESLint refuses them at
  `error` with no options; and `@stylistic`'s `all` preset turns on 61
  of its 96 rules, leaving out the 35 R4's check counts. Relied on by
  R4, F15, F16 and F18. Evidence, 2026-12-12: the build of this spec's runs
  of those releases, each rule turned on alone over each file, kept in
  this amendment's `samples/build-0016-crash-rules.md`, with its
  earlier notes and counts (`build-0016-agent-fork-a.md`,
  `build-0016-fork-a-counts.txt`) and the build's configuration's
  passages on these rules as they then stood
  (`build-0016-config-excerpt.txt`); the amendment's builder check's
  runs in a copy of the build's branch, repeated by its main session
  (`no-missing-syntax`, the two hashbang files and `.github/a11y/check.mjs`,
  `@stylistic/indent`'s crash with no `Rule:` line); and `@stylistic`'s
  rules and its `all` preset read from the installed package
  (`stylistic-6.0.1-all-left-out.txt`); and the amendment's first
  review round's runs on a sample with a JSDoc block, repeated by its
  main session (the four rules' missing options, and
  `imports-as-dependencies`' `ENOENT` on standard output). R4's check runs each again as
  the build leaves it.
- **typescript-eslint 8 and TypeScript 6.0.** Its type-checked rules run
  on plain JavaScript with `allowJs` and `checkJs`, and its peer range
  takes TypeScript from 4.8.4 to below 6.1.0, so npm resolves 6.0.x, not
  the newest TypeScript (7.0.2), without saying so; a `tsconfig.json`
  `include` glob doesn't match folders whose names start with a dot, so
  a file there isn't in the project and draws a fatal parse error
  (which R6 fails on). Relied on by R4. Evidence, 2026-12-11: a trial
  with typescript-eslint 8.75.0 over a copy of the repository's
  JavaScript, kept in this work's `samples/eslint-research/`
  (`trial-ts-counts.txt`): 5,490 findings, 4,423 of them `no-unsafe-*`,
  6 `no-floating-promises`, and one fatal error for
  `.github/a11y/check.mjs`; the build checks them again on the release
  it pins.
- **nodejs.org's `index.json`.** Each release has a `version`, a
  `date` with no time, and an `lts` field holding its line's name for
  an LTS release and `false` otherwise; the newest comes first, and an
  alpha or Current release can head the list. Relied on by R3's moves
  of Node. Evidence, 2026-12-12: the file read, its first entry and
  first LTS entries kept in this work's
  `samples/nodejs-index-2026-12-12.txt`.
- **npm's `min-release-age` and Dependabot's npm updater.** As spec
  0006's "What it relies on" records (npm 11.20.0, dependabot-core
  `b36cac44ec`). Relied on by R3.
- **CodeQL's `javascript-security-and-quality` suite.** Its queries, at
  the commit R5 names. Relied on by R5. Evidence, 2026-12-11: the suite
  file and the selectors it applies, read through GitHub's API at
  `github/codeql` `19929869b7`, with each `.ql` file's metadata, kept as
  `samples/eslint-research/codeql-suite-19929869.txt`; GitHub's Code
  Quality page for JavaScript, read the same day.
- **`recheck` 4.6.2** (`eslint-plugin-redos`'s checker). Chooses a
  backend by `RECHECK_BACKEND`, `auto` by default, among a native
  binary, a Java archive, a worker and a pure JavaScript one. Relied on
  by F12. Evidence, 2026-12-11: its installed `lib` read as text in the
  trial.

## Files and documents affected

New: `.github/eslint/package.json`, `package-lock.json`, `.npmrc`,
`tsconfig.json`,
`eslint.config.mjs`, `node.env` (Node's pin, R3) and `README.md`;
`.github/scan/eslint-allowed.txt`;
`.github/a11y/.npmrc` (T133); the known-bad samples the scan uses (where
the other scanners' are made, in `security-scan.sh`); tests in
`scripts/tests/`; `.github/workflows/lint.yml` (R1, with Node). Changed:
`.github/scripts/security-scan.sh`, `install-scanner.sh`,
`check-reads.sh`, `scan-needed.sh` (its self-test's sample),
and `scan-locally.sh`, with their tests;
`.github/workflows/script-tests.yml` (Node and ESLint installed, R10);
`.github/dependabot.yml`;
`.github/scan/README.md`;
`.github/a11y/README.md` ("Pins", T133); `docs/08-making-changes.md`
§4.1 and §4.3; `.gitignore` (`.github/eslint/node_modules/` and
`.github/eslint/known-bad/`), and, gaining the same two folders, the
allowed ignored paths of a worktree's removal check
(`docs/this-repository.md`, "Removing a worktree", and
`scripts/pr-state.py`'s `ignored_allowed`, with its tests; spec 0013's
decision and R10 point here) and the backup's exclusions
(`scripts/backup.py`'s `CHECKOUT_EXCLUDES` and its header, with its
tests), each of which names `.github/a11y/node_modules/` today; TODO.md (T124 and T133 removed, the
follow-ups added) and CHANGELOG.md; this spec's status and
`docs/specs/README.md`. Spec 0014's build (#59) changes
`.github/scripts/`, `scripts/` and docs/08 too, so this spec's build
starts after it merges.

## Test plan

R6, R7 and F3 to F7 by the scan's tests, each refusal and "couldn't
look" seen to fail for its reason and the clean case run; R2 by the
decision's self-test; R1, R3 and R8 by the building pull request's own
**Lint** run and a copy of `.github/eslint/`; R4, R5 and R9 by
reading, with R5's comparison quoted, and R4's sixth reason, with F15,
F16 and F18, by the runs R4's check quotes.

## Rollout and rollback

Nothing publishes the site, and no AWS access or setting is needed: the
check reports only, in a workflow `scripts/merge.py` doesn't list, so
the building pull request merges through it as any other. Once it
merges, **Lint**'s weekly run starts. Until T201 makes the gate required, **Lint** isn't in
`merge.py`'s list, so a pull request whose `eslint (report)` failed (the
scan couldn't look) can merge without the merge seeing it; the weekly
run catches it meanwhile, as for **Script tests** (Decisions). Rolled back by reverting the building pull request.
Making it a gate, and then required in the ruleset, follows the
follow-ups, through spec 0010's R4.

## Open questions

None.

## Follow-ups

- T125: CodeQL, Code Quality and the ruleset's two rules, once T126, T43
  and T5 are settled.
- T201: deal with ESLint's findings (fix each, or list it with a
  reason), move it to `eslint (gate)`, and then make it a required
  check, which needs the maintainer's change to the ruleset (spec 0010,
  R4); T80 goes with the findings in `src/admin/admin-data.js`.
- T204: teach `.github/scripts/scanner-pins.py` to report and move Node's pin,
  in a spec 0006 amendment that adds to ADR 0017 (R3).
