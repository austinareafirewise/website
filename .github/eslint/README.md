# ESLint, pinned

This folder holds ESLint and its plugins for the **Lint** workflow's
`eslint` job (spec 0016; ADR 0025), which lints every tracked JavaScript,
HTML, CSS, JSON and Markdown file. `.github/scripts/install-scanner.sh
eslint` installs Node and these packages; `.github/scripts/security-scan.sh
eslint` runs the scan, with `--config .github/eslint/eslint.config.mjs`,
from the top of the repository. `.github/scan/README.md` says what the scan
reads, how it fails closed and where its exceptions go.

## What is here

- `package.json`: every package at an exact version, and the browsers the
  site supports, as the `browserslist` query `baseline widely available`,
  which `eslint-plugin-compat` reads.
- `package-lock.json`: every package npm resolves, dependencies included,
  pinned by its integrity hash. The scan installs them with `npm ci
  --ignore-scripts`, so no package's install script runs.
- `.npmrc`: `min-release-age=7`, so npm won't choose a release less than
  seven days old here, as `.github/a11y/.npmrc` holds the accessibility
  check's packages (spec 0006, R9); and `engine-strict=true`, so npm refuses
  a Node version some package's `engines` doesn't accept.
- `node.env`: Node's pinned version and the SHA-256 of its Linux x64 release
  file, which `install-scanner.sh` checks.
- `eslint.config.mjs`: the one configuration (spec 0016, R4). Every rule is
  set to `error`, and each rule turned off has its reason beside it.
- `tsconfig.json`: the TypeScript project typescript-eslint reads the
  JavaScript through (`allowJs`, `checkJs`). Its `include` names every
  `.js`, `.mjs` and `.cjs` file anywhere in the repository, with patterns of
  their own for folders whose names start with a dot (`.github/` among
  them), since a `*` or `**` in an `include` pattern doesn't match such a
  folder; `exclude` leaves out every `node_modules/`. A JavaScript file the
  project doesn't include draws a fatal parse error, with no line, and no
  rule runs on it, so a new folder of scripts needs nothing added here.

`node_modules/` (the installed packages) and `known-bad/` (the samples the
scan writes and removes each run) are ignored by git.

## Why each package is here

ESLint itself, and its own presets:

- `eslint` and `@eslint/js`: the linter, and its `all` set of rules.
- `globals`: the browser's and Node's global names, for `no-undef`.

For the JavaScript (`.js`, `.mjs`, `.cjs` and the pages' inline scripts):

- `typescript-eslint` and `typescript`: the strict type-checked set, which
  reads the JavaScript's types as TypeScript works them out (unawaited
  promises, conditions that are always true). typescript-eslint 8.74.0 takes
  TypeScript from 4.8.4 to below 6.1.0, so TypeScript is pinned at 6.0.3, not
  its newest release (7.0.2). Its `no-unsafe-*` and `restrict-*` rules are
  off, the maintainer's decision: values from `JSON.parse` and `fetch` are
  `any`, and those rules can't be met without JSDoc types.
- `eslint-plugin-security` and `eslint-plugin-no-unsanitized`: values used as
  code, file names, commands or regular expressions, and text written into a
  page as HTML.
- `eslint-plugin-sonarjs`: SonarJS's bug and code-smell rules, the nearest to
  CodeQL's quality queries.
- `eslint-plugin-unicorn`: a broad set of rules for modern JavaScript, and
  presets for the HTML, CSS, JSON and Markdown.
- `eslint-plugin-n`: Node's APIs, checked against the Node each group of
  files runs on.
- `eslint-plugin-regexp` and `eslint-plugin-redos`: regular expressions,
  among them those that can backtrack for ever. `eslint-plugin-redos` runs
  `recheck`, whose optional packages are a native binary for each platform
  and a Java archive; each is pinned by hash in the lock file, and `npm ci`
  installs the one for the runner's platform.
- `eslint-plugin-promise`: promises left unhandled or misused.
- `eslint-plugin-import-x`: imports that don't resolve, cycles, and the
  like.
- `@eslint-community/eslint-plugin-eslint-comments`: directive comments.
  The configuration's `noInlineConfig` already makes ESLint ignore and
  report every one; the plugin is part of the broad set R4 names.
- `eslint-plugin-jsdoc`: JSDoc comments.
- `@stylistic/eslint-plugin`: layout and style, in place of a formatter;
  every rule it offers, not only those its `all` preset turns on.
- `eslint-plugin-compat` and `eslint-plugin-baseline-js`: browser APIs
  outside Baseline "widely available", for the browser scripts and pages
  only.
- `eslint-plugin-de-morgan` and `eslint-plugin-array-func`: simpler forms
  of negated conditions and array calls.
- `eslint-plugin-perfectionist`: sorted imports, keys and members.
- `eslint-plugin-depend`: dependencies with a lighter or native
  replacement.
- `eslint-plugin-anti-trojan-source`: invisible bidirectional characters
  that can make code read differently from how it runs.

For the pages, the styles, the data and the documents:

- `@html-eslint/eslint-plugin` and `@html-eslint/parser`: the HTML itself,
  through the plugin's `all`, its accessibility rules among them.
- `eslint-plugin-html`: the pages' inline scripts, linted as JavaScript in
  the same configuration object as `@html-eslint`, with its parser, so each
  page is linted once (spec 0016, F11). It runs every rule of that object
  over the HTML as well as the scripts, and a few comment and indentation
  rules stop ESLint when they read the HTML: those are off for the pages,
  and the configuration says which and why.
- `@eslint/css`, `@eslint/json` and `@eslint/markdown`: ESLint's own
  language plugins, every rule each offers.

No plugin R4 names was left out: each installs with this ESLint and Node,
with no peer-dependency warning.

A few rules are off only for the files they stop ESLint on, each named in
the configuration with the packages involved: those eslint-plugin-html
runs over the pages' HTML (TODO.md, T210), and
`@stylistic/lines-around-comment` on two hashbang scripts (T211). Nothing
turns them back on by itself: the pull request that moves any package
their reason names, or changes one of those files, tries each again, and
turns it back on where it no longer stops ESLint (spec 0016, R4 and F17).

## Moving the pins

The packages move in two ways, both held to the seven-day wait by `.npmrc`:

- **Dependabot's grouped update**, monthly, with a seven-day cooldown
  (`.github/dependabot.yml`). Read its whole diff: a plugin's update can add
  rules (an `all` preset grows with each release), and the scan's count of
  findings then grows in that pull request.
- **By hand**, with `npm install <package>@<version>` in this folder (npm
  11.10 or later, which honours `min-release-age`), then reading what npm
  wrote to `package.json` and `package-lock.json`, since with the setting npm
  can choose an older release than asked for without saying so.

Node moves by hand, in a pull request, until `.github/scripts/scanner-pins.py`
learns it (TODO.md, T204): to the newest release of an LTS line (one whose
`lts` field in nodejs.org's `index.json` names its line, not `false`) whose
date there is at least seven days before the move's UTC date, since
`index.json` gives a date and no time, and which every package's `engines`
accepts. Take its Linux x64 `.tar.xz` file's SHA-256 from that release's
`SHASUMS256.txt` on nodejs.org, check it against your own download, and
write both into `node.env`, with the line's name and date in its comment.

On a maintainer's computer, `.github/scripts/scan-locally.sh eslint` uses
your own Node, of any version every package's `engines` accepts, which
`npm ci` with `engine-strict=true` checks.
