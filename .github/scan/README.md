# Security scanners

`.github/workflows/security-scan.yml` runs these, one job each, through
`.github/scripts/security-scan.sh`. Each job runs on every push, but its
scanner scans only when the push brings something new that it reads, or
changes its own files, as `.github/scripts/check-reads.sh` defines; with
nothing new the job's first step logs `skip:` with the commits compared,
and passes. When it can't tell, it scans. Every scanner also runs in full
once a week on `main`. docs/08 §4.3 says when each one scans and how
to read a skip (spec 0003). ESLint runs through the same scripts, but in
a workflow of its own, **Lint** (`.github/workflows/lint.yml`), so that
`scripts/merge.py`, which checks only the workflows it lists, doesn't
refuse a merge for a job its list doesn't name (spec 0016, R1; TODO.md,
T203); **Lint** joins that list when T201 makes its job a gate and a
required check.

| Tool | Reads | Mode |
| --- | --- | --- |
| actionlint (with shellcheck) | workflows, including their `run:` blocks, and the local actions they use | gate |
| shellcheck | shell scripts (`.sh`, or a shell `#!` line) and whatever they source; a push is new for it unless every file it changes is of a kind that can't be shell ([docs/08 §4.1](../../docs/08-making-changes.md)) | gate |
| TruffleHog | every commit in the history, and the files as they are in HEAD | gate |
| cfn-lint | CloudFormation templates | gate |
| Bandit | Python | gate |
| zizmor | workflows, actions, Dependabot's config (online, read-only token) | gate |
| exiftool | names and locations in pictures, sound, video and documents, every version in the history | gate |
| Checkov | CloudFormation templates | report |
| Semgrep | JavaScript, Python, shell, HTML, YAML | gate |
| ESLint (in **Lint**) | every tracked JavaScript (`.js`, `.mjs`, `.cjs`), HTML page (`.html`, `.htm`, the HTML and its inline scripts), stylesheet (`.css`), JSON and Markdown file; it refuses, on any path, a configuration or suppressions file ESLint would load by itself (`eslint.config.*`, `.eslintrc*`, `.eslintignore`, `eslint-suppressions.json`) and an `eslintConfig` key in a tracked `package.json` | report |

*Gate* fails on any finding and prints its rule, file and line (for
ESLint, its column too). *Report*
prints only a count, because Actions logs are as public as the repository;
a tool runs that way while its existing findings are triaged, and moves
to gate in a pull request whose spec or scope names it (TODO.md; CLAUDE.md,
"Tracking work"). Semgrep moved on
2026-11-02. ESLint starts as `eslint (report)`, with tens of thousands of
findings, most of them layout, which T201 deals with before it moves to
`eslint (gate)` and becomes a required check (spec 0016, R8). In both
modes a check fails if the tool errors, reads nothing, or misses the
known-bad sample it is given first. ESLint's check also fails as
"couldn't look" when its report leaves out a file it was given or names
one it wasn't, holds a message with no rule (a file ESLint ignored, or a
directive comment, which the configuration's `noInlineConfig` makes it
report and ignore), a fatal message (a file it couldn't parse) or a
suppressed one. It also refuses a page that names one of
eslint-plugin-html's own directive comments (`eslint-disable`,
`eslint-enable`, `eslint-disable-next-script`), which drop a page's
inline scripts before ESLint sees them, outside `noInlineConfig`; it writes its known-bad samples, one of each kind it
lints, into `.github/eslint/known-bad/`, which git ignores, and removes
them however it ends (spec 0016, R6).

## Exceptions

All in one place, each with its reason:

- `security-scan.sh`: cfn-lint's W3002 (the templates are meant for
  `aws cloudformation package`); Bandit reports Medium and High only;
  TruffleHog drops a Sentry result in the hash-locked requirements only where
  that line, in that commit, is a hash line holding what was matched (its
  Sentry detector misreads hashes listed under a package named
  `policy-sentry`).
- `zizmor.yml`: the `self-repository` audit, until actionlint accepts the
  syntax it asks for.
- `exiftool-allowed.txt`: metadata allowed by file, tag and the SHA-256 of
  its value; the file's header says how to compute the hash.
- `semgrep-allowed.txt`: Semgrep findings allowed by rule, file and the
  SHA-256 of the lines they cover, and files Semgrep can't parse, by file
  and error type. The scan fails on any time-out, on any finding or
  unparsed file not listed, and on an entry that no longer matches
  anything, so the list can't go stale. Run on your own computer, it prints
  the hash of each finding that isn't listed; the file's header says how an
  entry is written.
- `eslint-allowed.txt`: ESLint findings allowed by rule, file and the
  SHA-256 of the lines they cover (its line alone when ESLint gives no
  end line), in the form `semgrep-allowed.txt` uses, kind `finding` only.
  The file must exist and may hold no entries. An entry that matches no
  finding is stale: while ESLint is a report the scan prints a warning
  for it and passes, and once it is a gate it fails. A finding Semgrep
  and ESLint both make, judged harmless, is listed in both files. Run on
  your own computer, the scan prints each finding's rule, file, line,
  column and hash, never its message; the file's header says how an
  entry is written (spec 0016, R7). It counts each finding once by rule,
  file, line and column, the same way in GitHub Actions and on a
  computer, so the two counts agree (R8).

Every other way the tools offer to silence a finding (inline comments, their
own config files) is refused.

## Running a scan on your own computer

`.github/scripts/scan-locally.sh <tool>` installs the pinned tool, checked
against its pinned hashes, into `~/.cache/aafa-scan` (or
`$XDG_CACHE_HOME/aafa-scan`, or `$AAFA_SCAN_CACHE`), fetches Semgrep's rules
at the commit the workflow pins, and runs the same scan as the job. Its header
lists what it needs and which tools it covers: the Python ones and exiftool
(the rest are pinned as Linux builds), and ESLint, which runs on your own
Node, of any version every package's `engines` accepts: `npm ci` refuses
any other (`engine-strict`), and the scan stops, naming what the packages
ask for. It is how to get the hash of a Semgrep or ESLint finding that
isn't listed yet, which the scan on GitHub doesn't print.

## Moving a pin

The scanners are pinned in four places: the release files in `tools.env`
(actionlint, shellcheck, TruffleHog, exiftool); gitleaks, in
`.github/actions/install-gitleaks/action.yml`; the five Python tools in
`requirements/` (Bandit, cfn-lint, Checkov, Semgrep, zizmor), each a
one-line `<tool>.in` and a hash-locked `<tool>.txt`; and Semgrep's rules,
the `ref:` of the semgrep-rules checkout in
`.github/workflows/security-scan.yml`. ESLint and its plugins, npm
packages, are pinned apart from these, in `.github/eslint/`, and moved
as the accessibility check's are: by Dependabot's grouped monthly update,
or by hand with `npm install` in that folder, which its `.npmrc` holds to
the seven-day wait; Node, which the ESLint scan runs on, is pinned in
`.github/eslint/node.env` and moved by hand, as `.github/eslint/README.md`
says, until `scanner-pins.py` is taught it (TODO.md, T204). Neither is
among the pins this section's script reports or moves (spec 0016, R3).
A release is used only once it is
past the seven-day wait: released before 00:00 UTC at the start of the day
seven days back, the same cutoff uv's `--exclude-newer` is given, so that
a release hijacked and pulled within days never reaches us. For a release
on GitHub, the files a move reads for it (the file itself, and the
project's checksums file where it publishes one) must each have been
added and last changed before that cutoff too: a file can be added or
replaced long after its release is published, as shellcheck v0.11.0's
`.tar.gz` files were, five months later. A release with such a file too
new is passed over for the next older one. Pre-releases, drafts and
yanked releases are never used, and "newest" means the highest version,
not the latest upload (spec 0006, R1).

Until 2026-12-08 nothing said when a pin fell behind, and each move was
made by hand from the steps written here, uv's command line among them,
copied out of this file; most pins stayed at the versions chosen on
2026-11-01 (T50). A script with two commands, and a workflow, now do it,
so that someone is told without looking and every move follows the same
steps (spec 0006; ADR 0017 says why these, rather than Dependabot). Until
2026-12-09 the script judged a release on GitHub by its `published_at`
alone, so a file added or replaced after the release was published was
taken as if it had been out as long as the release (T136).

### Finding out which pins are behind

`.github/scripts/scanner-pins.py report` lists every pin, with the
version (or commit) pinned and the newest release past the wait, each
from its own source (GitHub's releases, PyPI, CPAN, or the rules'
commits), and says for each whether it is current, behind, held or
couldn't be looked at. It needs only Python 3 and network access. A pass
(exit 0) means every pin is current or held; it exits 1 when one is
behind, and 2 when it couldn't look: a source it couldn't reach, a pin it
couldn't read, a pin it didn't expect or one it expected and didn't find,
a pinned release that isn't usable, the newest release past the wait
lacking a file a move would read, or a stale hold. The pins it expects
are listed in the script itself; a new scanner's pin is added there.

The **Scanner pins** workflow (`.github/workflows/scanner-pins.yml`) runs
the report once a month, as Dependabot's updates run, and can be run on
demand from the **Actions** tab. It only reads, and opens nothing. It
fails when the report does, and GitHub's notice of the failed run is how
we're told. What a failed run means, from its log:

- **A pin behind:** move it, as below, in a pull request.
- **Couldn't look:** the log names the pin or source and the error's
  type. A source that was down: run the workflow again later. A pin the
  report didn't expect, or couldn't find: the pins and the script's list
  disagree; bring them back into line. A pinned release that isn't
  usable (yanked, a pre-release, no longer on CPAN, or not past the
  wait, a file of its own added or changed after the cutoff included):
  move the pin, as below. The pinned release, or the newest release past
  the wait, lacking the file a move reads, or its checksums file (the
  log says it "lacks" the file): look at the release on GitHub; if the
  project has renamed its files, or stopped publishing one, bring the
  file names in the script's list of pins into line with what it now
  publishes. A file GitHub gives no dates for (`<file> has no dates on GitHub`): the script
  can't judge it against the wait; run the workflow again later, and if
  it still says so, look at the release on GitHub.
- **A stale hold:** the hold's TODO.md item is gone, or the hold names
  no pin the report knows. Remove its line from `pin-holds.txt`, and
  move the pin if it is behind.

GitHub sends the notice of a failed scheduled run to whoever created the
workflow, or last changed its `schedule`, and, if it was disabled and
enabled again, to whoever enabled it; only if they have notifications
for Actions switched on. GitHub disables a public repository's scheduled
workflows after 60 days with no activity (docs/08 §4.3).

### Holding a pin back

A pin can be held back on purpose (a release that breaks the scan, say)
by a line in `pin-holds.txt` naming the pin, the TODO.md item that clears
the hold, and the reason; the file's header shows how a line is written.
While that item is in TODO.md, the report says "held", with the reason and
the item, instead of "behind", and passes. Removing the line clears the
hold; so does removing the item from TODO.md, after which the report says
the hold is stale until its line is removed too.

### Moving one

`.github/scripts/scanner-pins.py move <pin>` moves one pin to the newest
release past the wait; `move <pin> <version>` (or a commit, for the rules)
moves it to that one, which must itself be past the wait. It changes only
that pin's own files, commits nothing, and, on any failure or refusal,
leaves every file exactly as it was. A pass (exit 0) means the pin was
moved, and the script ends by naming what is left to do by hand. It exits
1 when it refuses (a pin it doesn't know, a release not past the wait or
with a file it reads added or changed inside the wait, a pre-release, a
yanked release, a rules commit not on the default branch's own history,
a release file with no record on GitHub, a checksum that doesn't match
both records, or a refresh it can't make, below), and 2 when it couldn't
do the move (a source, a download or uv failed, or the release lacks a
file it reads) or its command line was wrong.

- **Release files and gitleaks:** it downloads the file, computes its
  SHA-256, and writes the version and checksum (to `tools.env`, or to the
  gitleaks action) only when the checksum matches both of the tool's
  records:
  - actionlint, TruffleHog and gitleaks: GitHub's record of the file (its
    `digest`) and the project's own published checksums;
  - shellcheck, which publishes no checksums file: GitHub's record of the
    file and our own download, so only one record is published. GitHub
    has a record only for releases from v0.11.0, so earlier ones are
    refused;
  - exiftool, which isn't released on GitHub: CPAN's `CHECKSUMS` file
    and our own download. `CHECKSUMS` lists only the releases still on
    CPAN, so an older release can be downloadable and still refused.
- **Python tools:** it sets `<tool>==<version>` in `<tool>.in` and
  regenerates `<tool>.txt`, with every package's hashes, for every
  platform, and with every dependency held to the same seven-day cutoff.
  uv reads the `<tool>.txt` it replaces as preferences, so a dependency
  already pinned there keeps its version wherever it still fits; only
  what the new version needs changes. This needs [uv](https://github.com/astral-sh/uv) (on a Mac,
  `brew install uv`), which nothing else here uses. Only the tool's own
  line changes: its own pins of its dependencies are never overridden
  (ADR 0018). The script lists every line of `<tool>.txt` that changed:
  added, removed, or moved, with its old and new version; changed in
  its platform markers alone, with its old and new lines; or changed in
  its hashes alone, with how many were added and removed.
- **Refreshing a Python tool's dependency:** `move <tool> <version>
  --refresh <dependency>` (the option repeated for each one, and the
  tool's current version given to keep it) also moves each dependency
  named, one already pinned in `<tool>.txt`, to its newest release past
  the wait that the tool's own requirements allow. Where that release
  needs a newer version of another line, uv moves that line too, to its
  newest release past the wait, and drops a line no longer needed; the
  list of changed lines shows each. Without a version, the tool itself
  also moves to its newest release past the wait. It refuses, with
  nothing changed, a name not pinned in `<tool>.txt`, the tool's own
  name, `--refresh` for a pin that isn't a Python tool, and a refresh
  that leaves the dependency at the version it had: no newer release past
  the wait, or none the tool's own requirements allow.
- **Semgrep's rules:** it writes the full SHA of the newest commit on
  the rules' default branch past the wait, following that branch's own
  history, so a commit made on another branch before the cutoff and
  merged after it isn't taken.

After a gitleaks move, update your own copy too (`brew upgrade gitleaks`),
so the hooks and the checks agree (docs/08 §4.2).

### What a move's pull request shows

Before it merges, a pull request that moves a pin shows:

- the scan's own run with the new version (for gitleaks, **Check for
  secrets**; for every other pin, **Security scan**): read that run's
  results, not only its pass;
- for Semgrep or its rules, `semgrep-allowed.txt` brought up to date: a
  move can make entries stale, or bring findings or unparsed files the
  list doesn't hold. `.github/scripts/scan-locally.sh semgrep` shows each
  with its hash;
- each row of [Dependabot alerts on the scanners'
  dependencies](#dependabot-alerts-on-the-scanners-dependencies) checked
  again (spec 0007);
- the move, and the cutoff the script printed, recorded in its
  CHANGELOG.md entry, so the move can be reproduced.

### Dependabot's pull requests on these files

Dependabot moves the workflows' actions, the accessibility check's npm
packages and ESLint's (`.github/eslint/`), but not these pins. When its security updates open a pull
request on `requirements/`, close it without merging, and make the move
with `scanner-pins.py move` instead: Dependabot regenerates the file with
pip-compile, which neither holds the tool's dependencies to the seven-day
wait nor keeps the file's platform markers (its pull request #16, on 2026-12-07, did
both to `checkov.txt`). ADR 0017 records why.

A plain move doesn't carry the security update's fix, though. uv keeps
every dependency already pinned in `<tool>.txt` where it still fits
(above), so the package the alert names keeps its version unless the
tool's new release needs a newer one. To apply the fix, refresh that
package with `move <tool> <version> --refresh <package>` (above). A
refresh moves the package to its newest release past the wait that the
tool's own requirements allow, which may not yet be one with the fix:
check the version it lists against the fixed versions the alert's
advisory names. Until a fixed release is past the wait and allowed, the
alert is handled as [Dependabot alerts on the scanners'
dependencies](#dependabot-alerts-on-the-scanners-dependencies) says.
Until 2026-12-09 `move` couldn't move a dependency on its own (T135), so
such a fix waited for a release of the tool that needed it.

## Dependabot alerts on the scanners' dependencies

Some of the Python packages the scanners bring with them carry Dependabot
alerts that updating can't clear. On 2026-12-08 the newest releases past the
seven-day wait, Semgrep 1.187.0 and Checkov 3.4.12, still pinned the affected
packages themselves (in their own requirements, such as `mcp==1.29.0`), and
one package (`ecdsa`) has no fixed release at all, so no version we may use
moves them. uv can force a newer version past a tool's own
pin, and trials that day scanned identically with it; we don't do that,
because it runs a tool on versions its makers don't declare (decided
2026-12-08, TODO.md, T128). Instead, each alert whose affected code our scans
don't reach is dismissed on GitHub with the reason below, and cleared for
real when the tool moves the package itself.

| Package | Comes with | What the tool uses it for | Why our scans don't reach the affected code | Dismissal reason | Cleared for real by |
| --- | --- | --- | --- | --- | --- |
| `mcp` | Semgrep | Its MCP server and client (`semgrep mcp`) | `semgrep scan` imports it at start-up but starts no MCP server or client, and we run only `semgrep scan` (`.github/scripts/security-scan.sh`); judged again against Semgrep 1.188.0's installed source on 2026-12-09, which still pins `mcp==1.29.0` and uses it only for the `semgrep mcp` command (`semgrep/commands/mcp.py`, which `semgrep/cli.py` imports at start-up, hence the import) and its own `semgrep/mcp/` package | `not_used` | A Semgrep release that moves `mcp` to 1.30.0 or later |
| `wcmatch` | Semgrep | Matching file paths against include and exclude patterns | It is used, but only on our own repository's paths, against patterns from our command line and the pinned rules folders, none with more than two `*` in one part of a path; judged again against Semgrep 1.188.0's installed source on 2026-12-09, which still allows only `wcmatch~=8.3` (8.5.2 pinned) and uses it only in `target_manager.py`'s path matching | `tolerable_risk` | A Semgrep release that moves `wcmatch` to 11.2 or later |
| `asteval` | Checkov | Working out Terraform variables | We run `--framework cloudformation` only | `not_used` | A Checkov release that moves `asteval` to 1.0.9 or later |
| `ecdsa` | Checkov | Verifying the signatures of external checks (`--external-checks-public-key`) | We pass no external checks and no public key | `not_used` | A fixed `ecdsa` release, which doesn't exist yet |

Each row was judged on 2026-12-08 against the advisories then open on its
package (`mcp` 5, `opentelemetry-api` 2, `wcmatch` 1, `asteval` 2, `ecdsa`
1), and its reason covers only those. On 2026-12-09 Semgrep moved to
1.188.0 with every dependency refreshed (T103): that brought
`opentelemetry-api` to 1.45.3, past both its advisories' fixed versions
(1.45.1 and 1.45.2), so its row was removed and its alerts are cleared for
real; the `mcp` and `wcmatch` rows were judged again against 1.188.0, and
the `asteval` and `ecdsa` rows still hold, as Checkov's pin and the scan's
command line didn't change. A new alert on a package listed here
is judged on its own before it is dismissed, and its row updated to match.

Each row also holds only while the scan is run as it is now. Whenever a pin
moves, or the scan's command line changes (a flag removed, a framework or
rules folder added), check every row again: one that's no longer true means
its alert is reopened on GitHub and fixed.

## What covers CodeQL's JavaScript queries

GitHub's CodeQL and its Code Quality are left off for now (ADR 0025;
TODO.md, T125), and ESLint, with its plugins, covers what it can of
them here (spec 0016, R5). The tables below map each query in CodeQL's
JavaScript `security-and-quality` suite, at `github/codeql`
`19929869b7b6709bc9090b0d5f9b6ce77e8631af` (203 queries: 101 security,
98 quality, two diagnostics and two summaries), and one more,
`js/unhandled-error-in-stream-pipeline`, which GitHub's Code Quality lists
and the suite doesn't select, to what covers it here. *Covered* is one
of: **ESLint**, a rule that finds the same fault within one file;
**partly**, a rule that finds some of it, with what is missing (most
often CodeQL's tracking of a value from where it comes from to where it
is used, across functions and files, which ESLint doesn't do); **another
check**, Semgrep's pinned rules, gitleaks, TruffleHog or the
accessibility check, with no ESLint rule; **nothing**; or **doesn't apply
here**, naming the framework or kind of query. Each ESLint rule named is
on in `.github/eslint/eslint.config.mjs`, as `--print-config` showed for
a browser script, a Lambda and a page; the `@typescript-eslint/` rules
read only the `.js`, `.mjs` and `.cjs` files, not the pages' inline
scripts. A rule the configuration turns off is never named here.

Bring the tables up to date when T125 trials CodeQL, and whenever a
plugin is added or removed, or a rule named here is turned off.

#### Security queries (101)

| Queries | Covered | ESLint rules | Other checks | What is missing, or why |
| --- | --- | --- | --- | --- |
| `js/xss`, `js/reflected-xss`, `js/stored-xss`, `js/xss-through-dom`, `js/xss-through-exception`, `js/html-constructed-from-input`, `js/unsafe-html-expansion` | partly | `no-unsanitized/property`, `no-unsanitized/method` | Semgrep: `insecure-innerhtml`, `insecure-document-method`, `raw-html-concat`, `dom-based-xss`; in the Lambdas `tainted-html-response`, `tainted-html-string` | any value written into a page as HTML is flagged, safe or not: no tracking of where it came from |
| `js/code-injection`, `js/unsafe-code-construction`, `js/hardcoded-data-interpreted-as-code`, `js/bad-code-sanitization` | partly | `no-eval`, `@typescript-eslint/no-implied-eval`, `no-new-func`, `no-script-url`, `security/detect-eval-with-expression`, `sonarjs/code-eval` | Semgrep: `eval-detected`, `detect-eval-with-expression`, `code-string-concat`, `tainted-eval` | the sinks, whatever feeds them |
| `js/redos`, `js/polynomial-redos` | ESLint | `regexp/no-super-linear-backtracking`, `regexp/no-super-linear-move`, `redos/no-vulnerable`, `sonarjs/slow-regex`, `security/detect-unsafe-regex` | Semgrep: `detect-redos` | for literal expressions; CodeQL also asks whether the input is someone else's, ESLint flags either way |
| `js/regex-injection` | partly | `security/detect-non-literal-regexp` | Semgrep: `detect-non-literal-regexp` | every expression built at run time |
| `js/prototype-pollution`, `js/prototype-polluting-assignment`, `js/prototype-pollution-utility`, `js/remote-property-injection` | partly | `security/detect-object-injection`, `no-proto`, `no-extend-native` | Semgrep: `prototype-pollution-assignment`, `prototype-pollution-loop`, `insecure-object-assign` | every property access by a computed key |
| `js/unsafe-dynamic-method-access`, `js/unvalidated-dynamic-method-call` | partly | `security/detect-object-injection` | Semgrep: `unsafe-dynamic-method` | every property access by a computed key |
| `js/path-injection`, `js/zipslip` | partly | `security/detect-non-literal-fs-filename` | Semgrep: `detect-non-literal-fs-filename`, `path-join-resolve-traversal` | every file name built at run time |
| `js/command-line-injection`, `js/shell-command-constructed-from-input`, `js/shell-command-injection-from-environment`, `js/second-order-command-line-injection`, `js/indirect-command-line-injection`, `js/unnecessary-use-of-cat` | partly | `security/detect-child-process`, `sonarjs/no-os-command-from-path`, `n/no-process-env` | Semgrep: `detect-child-process`, `dangerous-spawn-shell`, `spawn-shell-true` | every command run, whatever builds it |
| `js/request-forgery`, `js/client-side-request-forgery` | nothing | — | — | needs CodeQL's tracking of a value from its source to the URL |
| `js/client-side-unvalidated-url-redirection`, `js/server-side-unvalidated-url-redirection` | another check | — | Semgrep: `open-redirect`, `open-redirect-from-function` (part) | no ESLint rule; Semgrep matches patterns within a file |
| `js/insecure-randomness`, `js/biased-cryptographic-random` | partly | `sonarjs/pseudo-random`, `security/detect-pseudoRandomBytes` | Semgrep: `detect-pseudoRandomBytes` | every use of `Math.random` |
| `js/incomplete-sanitization`, `js/incomplete-multi-character-sanitization`, `js/incomplete-html-attribute-sanitization`, `js/double-escaping`, `js/bad-tag-filter`, `js/identity-replacement` | partly | `regexp/no-missing-g-flag`, `unicorn/prefer-string-replace-all` | Semgrep: `incomplete-sanitization` | the expressions' form, not what the string is for |
| `js/incomplete-hostname-regexp`, `js/incomplete-url-substring-sanitization`, `js/incomplete-url-scheme-check`, `js/incorrect-suffix-check`, `js/regex/missing-regexp-anchor` | nothing | — | — | the regexp rules check an expression's structure, not what it is meant to match |
| `js/overly-large-range`, `js/useless-regexp-character-escape` | ESLint | `regexp/no-obscure-range`, `regexp/no-dupe-characters-character-class`, `regexp/no-useless-escape`, `no-useless-escape` | — | — |
| `js/clear-text-logging`, `js/clear-text-storage-of-sensitive-data`, `js/sensitive-get-query`, `js/build-artifact-leak`, `js/exposure-of-private-files` | nothing | — | gitleaks and TruffleHog find secrets written into the files themselves | needs knowing which values are sensitive; `no-console` flags every log line, not the sensitive ones |
| `js/missing-origin-check`, `js/cross-window-information-leak` | partly | `sonarjs/post-message` | Semgrep: `insufficient-postmessage-origin-validation`, `wildcard-postmessage-configuration` | — |
| `js/stack-trace-exposure`, `js/server-crash`, `js/resource-exhaustion`, `js/resource-exhaustion-from-deep-object-traversal`, `js/loop-bound-injection`, `js/type-confusion-through-parameter-tampering`, `js/user-controlled-bypass`, `js/missing-rate-limiting`, `js/missing-token-validation` | nothing | — | — | each needs CodeQL's tracking of a value from its source to where it is used |
| `js/tainted-format-string`, `js/log-injection` | another check | — | Semgrep: `unsafe-formatstring` (part) | no ESLint rule |
| `js/insecure-download`, `js/functionality-from-untrusted-source`, `js/functionality-from-untrusted-domain`, `js/insecure-dependency`, `js/file-access-to-http`, `js/http-to-file-access` | partly | `sonarjs/no-clear-text-protocols`, `sonarjs/disabled-resource-integrity` | Semgrep: `missing-integrity`, `plaintext-http-link`, `detect-insecure-websocket` | `http:` addresses written in the code, and scripts loaded without a hash |
| `js/weak-cryptographic-algorithm`, `js/insufficient-key-size`, `js/insufficient-password-hash` | partly | `sonarjs/hashing`, `sonarjs/no-weak-cipher`, `sonarjs/no-weak-keys`, `sonarjs/encryption-secure-mode` | Semgrep: `md5-used-as-password` | — |
| `js/disabling-certificate-validation` | partly | `sonarjs/unverified-certificate`, `sonarjs/unverified-hostname` | — | — |
| `js/clear-text-cookie`, `js/client-exposed-cookie`, `js/samesite-none-cookie`, `js/session-fixation` | partly | `sonarjs/insecure-cookie`, `sonarjs/cookie-no-httponly`, `sonarjs/session-regeneration`, `unicorn/no-document-cookie` | — | — |
| `js/cors-misconfiguration-for-credentials`, `js/cors-permissive-configuration`, `js/insecure-helmet-configuration`, `js/case-sensitive-middleware-path`, `js/host-header-forgery-in-email-generation` | doesn't apply here | — | — | Express and its middleware, not used here |
| `js/sql-injection`, `js/xpath-injection`, `js/template-object-injection`, `js/unsafe-deserialization`, `js/xxe`, `js/xml-bomb`, `js/jwt-missing-verification` | doesn't apply here | — | — | SQL, XPath, template engines, deserialisers, XML parsers and JWT libraries, none used here |
| `js/unsafe-jquery-plugin` | doesn't apply here | — | — | jQuery, not used here |
| `js/angular/disabling-sce`, `js/angular/double-compilation`, `js/angular/insecure-url-whitelist` | doesn't apply here | — | — | AngularJS, not used here |
| `js/disabling-electron-websecurity`, `js/enabling-electron-insecure-content` | doesn't apply here | — | — | Electron, not used here |
| `js/insecure-temporary-file`, `js/file-system-race` | doesn't apply here | — | — | no code here writes temporary files or races on files: the Lambdas keep no files |
| `js/empty-password-in-configuration-file` | another check | — | gitleaks and TruffleHog (part) | configuration files are YAML and JSON, read by the secrets checks |
| `js/system-prompt-injection` | doesn't apply here | — | — | calls to language models, none made here |

#### Quality, diagnostic and summary queries (102), and one more

| Queries | Covered | ESLint rules | Other checks | What is missing, or why |
| --- | --- | --- | --- | --- |
| `js/unused-local-variable`, `js/unused-index-variable`, `js/unused-loop-variable` | ESLint | `@typescript-eslint/no-unused-vars`, `sonarjs/no-unused-vars` | — | — |
| `js/useless-assignment-to-local`, `js/redundant-assignment`, `js/useless-assignment-in-return` | ESLint | `no-useless-assignment`, `sonarjs/no-dead-store`, `no-self-assign`, `sonarjs/no-redundant-assignments` | — | — |
| `js/useless-assignment-to-property`, `js/overwritten-property` | ESLint | `sonarjs/no-element-overwrite`, `no-dupe-keys` | — | — |
| `js/duplicate-property` | ESLint | `no-dupe-keys`, `no-dupe-class-members` | — | — |
| `js/duplicate-parameter-name` | ESLint | `no-dupe-args` | — | — |
| `js/duplicate-switch-case` | ESLint | `no-duplicate-case` | — | — |
| `js/duplicate-condition` | ESLint | `no-dupe-else-if`, `sonarjs/no-identical-conditions` | — | — |
| `js/duplicate-variable-declaration`, `js/function-declaration-conflict`, `js/variable-initialization-conflict` | ESLint | `no-redeclare`, `no-func-assign` | — | — |
| `js/unreachable-statement` | ESLint | `no-unreachable`, `no-unreachable-loop` | — | — |
| `js/trivial-conditional`, `js/useless-comparison-test`, `js/unneeded-defensive-code` | partly | `no-constant-condition`, `no-constant-binary-expression`, `sonarjs/no-gratuitous-expressions`, `@typescript-eslint/no-unnecessary-condition` | — | CodeQL works out what values can reach the test |
| `js/comparison-between-incompatible-types`, `js/useless-type-test` | partly | `sonarjs/different-types-comparison`, `valid-typeof`, `@typescript-eslint/no-unnecessary-condition` | — | the types TypeScript can infer from plain JavaScript |
| `js/comparison-with-nan` | ESLint | `use-isnan` | — | — |
| `js/missing-await` | partly | `@typescript-eslint/no-floating-promises`, `@typescript-eslint/no-misused-promises` | — | the types TypeScript can infer |
| `js/call-to-non-callable`, `js/property-access-on-non-object`, `js/property-assignment-on-primitive`, `js/illegal-invocation` | partly | `sonarjs/null-dereference` | — | CodeQL works out what values can reach the call |
| `js/use-of-returnless-function` | ESLint | `sonarjs/no-use-of-empty-return-value`, `@typescript-eslint/no-confusing-void-expression` | — | — |
| `js/superfluous-trailing-arguments` | ESLint | `sonarjs/no-extra-arguments` | — | — |
| `js/inconsistent-use-of-new` | ESLint | `sonarjs/inconsistent-function-call`, `new-cap` | — | — |
| `js/assignment-to-constant` | ESLint | `no-const-assign` | — | — |
| `js/variable-use-in-temporal-dead-zone`, `js/use-before-declaration`, `js/nested-function-reference-in-default-parameter` | ESLint | `no-use-before-define`, `sonarjs/no-variable-usage-before-declaration` | — | — |
| `js/missing-variable-declaration` | ESLint | `no-undef`, `no-implicit-globals` | — | — |
| `js/misspelled-variable-name` | partly | `no-undef` | — | only when the misspelt name is declared nowhere |
| `js/automatic-semicolon-insertion` | ESLint | `@stylistic/semi`, `no-unexpected-multiline` | — | — |
| `js/misleading-indentation-after-control-statement`, `js/misleading-indentation-of-dangling-else` | ESLint | `curly`, `@stylistic/indent`, `sonarjs/no-same-line-conditional`, `sonarjs/no-unenclosed-multiline-block` | — | — |
| `js/whitespace-contradicts-precedence`, `js/unclear-operator-precedence` | ESLint | `@stylistic/no-mixed-operators` | — | asks for parentheses wherever operators of different precedence mix, whatever the spacing |
| `js/missing-space-in-concatenation` | nothing | — | — | `prefer-template` moves the text into templates, where the space is as easy to miss |
| `js/implicit-operand-conversion` | partly | `no-implicit-coercion`, `sonarjs/non-number-in-arithmetic-expression` | — | — |
| `js/shift-out-of-range`, `js/redundant-operation` | partly | `no-self-compare`, `sonarjs/no-identical-expressions` | — | — |
| `js/useless-expression` | ESLint | `@typescript-eslint/no-unused-expressions` | — | — |
| `js/label-in-switch` | ESLint | `no-labels`, `no-unused-labels` | — | — |
| `js/with-statement` | ESLint | `no-with` | — | — |
| `js/eval-like-call` | ESLint | `@typescript-eslint/no-implied-eval`, `no-eval` | — | — |
| `js/setter-return` | ESLint | `no-setter-return` | — | — |
| `js/yield-outside-generator`, `js/for-in-comprehension`, `js/non-standard-language-feature`, `js/non-linear-pattern`, `js/syntax-error` | ESLint | — | — | a parse error: ESLint's fatal message, on which the scan fails as "couldn't look" (spec 0016, R6) |
| `js/conditional-comment`, `js/unknown-directive`, `js/strict-mode-call-stack-introspection` | partly | `strict`, `no-caller`, `sonarjs/arguments-usage` | — | — |
| `js/arguments-redefinition` | ESLint | `prefer-rest-params`, `sonarjs/arguments-usage`, `no-shadow-restricted-names` | — | — |
| `js/ignore-array-result` | ESLint | `sonarjs/no-ignored-return` | — | — |
| `js/inconsistent-loop-direction` | ESLint | `for-direction`, `sonarjs/for-loop-increment-sign` | — | — |
| `js/loop-iteration-skipped-due-to-shifting` | partly | `sonarjs/updated-loop-counter` | — | — |
| `js/index-out-of-bounds`, `js/missing-dot-length-in-comparison` | partly | `sonarjs/no-collection-size-mischeck` | — | — |
| `js/string-instead-of-regex` | partly | `unicorn/prefer-string-replace-all`, `regexp/prefer-regexp-exec` | — | — |
| `js/template-syntax-in-string-literal` | ESLint | `no-template-curly-in-string` | — | — |
| `js/incomplete-object-initialization`, `js/missing-this-qualifier`, `js/mixed-static-instance-this-access`, `js/suspicious-method-name-declaration` | partly | `class-methods-use-this`, `no-this-before-super`, `constructor-super` | — | — |
| `js/ineffective-parameter-type`, `js/unreachable-method-overloads` | doesn't apply here | — | — | TypeScript syntax, which the repository doesn't use |
| `js/unbound-event-handler-receiver` | partly | `@typescript-eslint/unbound-method` | — | the types TypeScript can infer |
| `js/invalid-prototype-value` | partly | `no-proto`, `no-extend-native` | — | — |
| `js/deletion-of-non-property` | ESLint | `no-delete-var`, `sonarjs/no-array-delete`, `@typescript-eslint/no-dynamic-delete` | — | — |
| `js/regex/always-matches`, `js/regex/back-reference-before-group`, `js/regex/back-reference-to-negative-lookahead`, `js/regex/duplicate-in-character-class`, `js/regex/empty-character-class`, `js/regex/unbound-back-reference`, `js/regex/unmatchable-caret`, `js/regex/unmatchable-dollar` | ESLint | `regexp/no-useless-backreference`, `regexp/no-potentially-useless-backreference`, `regexp/no-dupe-characters-character-class`, `regexp/no-empty-character-class`, `regexp/no-useless-assertions`, `regexp/no-contradiction-with-assertion` | — | — |
| `js/malformed-html-id`, `js/duplicate-html-attribute` | partly | `@html-eslint/no-duplicate-attrs`, `@html-eslint/no-duplicate-id` | — | in the pages' HTML, not in HTML built as strings in scripts |
| `js/node/assignment-to-exports-variable`, `js/node/missing-exports-qualifier` | doesn't apply here | — | — | CommonJS modules: the Node code here is ES modules |
| `js/angular/dependency-injection-mismatch`, `js/angular/duplicate-dependency`, `js/angular/expression-in-url-attribute`, `js/angular/incompatible-service`, `js/angular/missing-explicit-injection`, `js/angular/repeated-dependency-injection` | doesn't apply here | — | — | AngularJS, not used here |
| `js/react/direct-state-mutation`, `js/react/inconsistent-state-update`, `js/react/unsupported-state-update-in-lifecycle-method`, `js/react/unused-or-undefined-state-property` | doesn't apply here | — | — | React, not used here |
| `js/vue/arrow-method-on-vue-instance` | doesn't apply here | — | — | Vue, not used here |
| `js/diagnostics/extraction-errors`, `js/diagnostics/successfully-extracted-files` | doesn't apply here | — | — | diagnostics: the scan's own check that ESLint read every file it was given, and its fatal messages, do this work (spec 0016, R6) |
| `js/summary/lines-of-code`, `js/summary/lines-of-user-code` | doesn't apply here | — | — | summaries, which report no defect |
| `js/unhandled-error-in-stream-pipeline` | nothing | — | — | listed by GitHub's Code Quality, not selected by the suite; no rule checks that a stream pipeline's errors are handled |
