# Security scanners

`.github/workflows/security-scan.yml` runs these, one job each, through
`.github/scripts/security-scan.sh`. Each job runs on every push, but its
scanner scans only when the push brings something new that it reads, or
changes its own files, as `.github/scripts/check-reads.sh` defines; with
nothing new the job's first step logs `skip:` with the commits compared,
and passes. When it can't tell, it scans. Every scanner also runs in full
once a week on `main`. docs/08 §4.3 says when each one scans and how
to read a skip (spec 0003).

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

*Gate* fails on any finding and prints its rule, file and line. *Report*
prints only a count, because Actions logs are as public as the repository;
a tool runs that way while its existing findings are triaged, and moves
to gate in a pull request whose spec or scope names it (TODO.md; CLAUDE.md,
"Tracking work"). Semgrep moved on
2026-11-02. In both modes a check fails if
the tool errors, reads nothing, or misses the known-bad sample it is given
first.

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

Every other way the tools offer to silence a finding (inline comments, their
own config files) is refused.

## Running a scan on your own computer

`.github/scripts/scan-locally.sh <tool>` installs the pinned tool, checked
against its pinned hashes, into `~/.cache/aafa-scan` (or
`$XDG_CACHE_HOME/aafa-scan`, or `$AAFA_SCAN_CACHE`), fetches Semgrep's rules
at the commit the workflow pins, and runs the same scan as the job. Its header
lists what it needs and which tools it covers: the Python ones and exiftool
(the rest are pinned as Linux builds). It is how to get the hash of a Semgrep
finding that isn't listed yet, which the scan on GitHub doesn't print.

## Moving a pin

The scanners are pinned in four places: the release files in `tools.env`
(actionlint, shellcheck, TruffleHog, exiftool); gitleaks, in
`.github/actions/install-gitleaks/action.yml`; the five Python tools in
`requirements/` (Bandit, cfn-lint, Checkov, Semgrep, zizmor), each a
one-line `<tool>.in` and a hash-locked `<tool>.txt`; and Semgrep's rules,
the `ref:` of the semgrep-rules checkout in
`.github/workflows/security-scan.yml`. A release is used only once it is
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

Dependabot moves the workflows' actions and the accessibility check's
npm packages, but not these pins. When its security updates open a pull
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
