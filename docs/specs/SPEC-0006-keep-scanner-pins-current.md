# Spec 0006: Keep the scanners' pins current

- **Status:** approved
- **Asked for by:** the maintainer, 2026-12-08 ("Start T50"; earlier
  that day, T50 was to be done "soon", after #31). Clears TODO.md's T50,
  T103, T130 and T132.
- **Decisions** (all by the maintainer, 2026-12-08; the first five
  answer the questions the draft left open, the last two were made
  after review round 3 of #32, at about 15:28):
  - T103, moving Semgrep to 1.188.0 or later, is cleared here, as the
    first move made with the new script (R7), rather than on its own.
  - The report reaches the maintainer by failing its scheduled run, so
    that GitHub sends its notice of a failed run; no issue is opened, so
    the workflow needs no write permission (R2).
  - A pull request that Dependabot's security updates open on
    `.github/scan/requirements/` is closed, and the move made with the
    script instead; the repository's setting for security updates stays
    as it is (R6).
  - The accessibility check's container image is left out: it isn't a
    scanner, and it moves by hand with Playwright.
  - The report runs monthly, as Dependabot's updates do (R2).
  - `checkov.txt`, which Dependabot's security update #16 regenerated
    with pip-compile, is regenerated with uv at Checkov's current pin,
    in this spec's build (R8, T132).
  - A pin may be held back on purpose, with its reason and the TODO.md
    item that clears it; the report says "held" rather than "behind"
    for it while that item is in TODO.md, and a hold whose item is gone
    is "couldn't look", so removing the item ends the hold (R1, R2).

## Problem

The scanners the security scan and the secrets check run are pinned by
version and checksum, so that what runs in CI changes only when someone
decides it should (`.github/scan/README.md`). Nothing tells anyone when a
pin falls behind, and nothing but a person following the README moves
one. On 2026-12-08 most pins were still at the versions chosen on
2026-11-01 (TODO.md, T50). The pins are:

- the four release files in `.github/scan/tools.env` (actionlint,
  shellcheck, TruffleHog, exiftool);
- gitleaks, in `.github/actions/install-gitleaks/action.yml`;
- the five Python tools in `.github/scan/requirements/` (Bandit,
  cfn-lint, Checkov, Semgrep, zizmor), each a one-line `<tool>.in` and a
  hash-locked `<tool>.txt` that uv regenerates with every dependency
  past the seven-day wait (`--exclude-newer`; R1 defines the cutoff);
- Semgrep's rules, a commit of `semgrep/semgrep-rules` named in
  `.github/workflows/security-scan.yml`.

Dependabot already moves the workflows' actions and the accessibility
check's npm packages (`.github/dependabot.yml`), and could be pointed at
the requirements folder. On 2026-12-08 its source and GitHub's
documentation showed what it would do there (Design; ADR 0017). Both
its `pip` and its `uv` updates pair each `<tool>.txt` with its
`<tool>.in` and keep the hashes. Its `pip` updates regenerate the file
with pip-compile; its `uv` updates use `uv pip compile`, but without
`--exclude-newer`, and keep `--universal` only if the file itself
records it, which ours, written with `--no-header`, don't. So neither
can hold the dependencies to the seven-day wait (`cooldown` covers only
the tool being updated), nor be relied on to resolve for every
platform. Neither can read `tools.env`, the gitleaks action or the
rules commit at all. This has been seen, not only read: Dependabot's
security update #16 (`b640d54`, merged 2026-12-07) regenerated
`.github/scan/requirements/checkov.txt` with pip-compile, which dropped
`pywin32==312 ; sys_platform == 'win32'`, made `pycparser==3.12`
unconditional, and rewrote `# via -r .github/scan/requirements/checkov.in`
as `# via -r checkov.in` (T132).

## Goals

- **G1.** Someone is told, without having to look, when any scanner pin
  has a newer release past the seven-day wait.
- **G2.** Moving a pin is one command that follows the README's
  procedure exactly, so a move is quick and the same every time.
- **G3.** Every package a move brings in has been out for at least seven
  days, the tool's own dependencies included.

## Non-goals

- Moving pins without a person: every move is a pull request someone
  opens and reviews.
- The actions and the accessibility check's npm packages, which
  Dependabot already moves, and the accessibility check's container
  image, which moves by hand with Playwright (`.github/a11y/README.md`;
  the maintainer's decision above).
- Overriding a tool's own pins of its dependencies (ADR 0018).
- Running the scripts' tests in CI (T93).

## Requirements

- **R1. A report of every pin.** A script reports, for each pin listed
  in the Problem above, the version (or commit) pinned and the newest
  release (or commit) past the wait, each from its source of record, and
  whether the pin is current or behind.
  - *Past the wait*, here and in R3, means released before 00:00 UTC at
    the start of the day seven days back, the same cutoff uv's
    `--exclude-newer` is given; a version's release time is the earliest
    upload of its files (on PyPI), its `published_at` (on GitHub), its
    date on CPAN, or a commit's committer date. On 2026-12-08 the cutoff
    is 2026-12-01T00:00:00Z. For Semgrep's rules, the newest commit past
    the wait is the newest on the default branch's first-parent history
    whose committer date is before the cutoff (on GitHub, a merge or
    squash commit's committer date is when it landed), so a commit made
    on a branch before the cutoff and merged after it isn't taken.
  - Pre-releases are skipped (PEP 440 pre-releases and development
    releases on PyPI; releases marked `prerelease` or `draft` on GitHub),
    and so are yanked releases.
  - *Newest*, here and in R3, means the highest version among the
    releases left, by the source's own ordering (PEP 440 on PyPI; the
    tag's version on GitHub and CPAN), not by upload time.
  - A pin that isn't itself such a release (yanked, a pre-release,
    missing from its source, or not past the wait) is "couldn't look",
    never "current".
  - The pins it expects come from a list of the eleven kept in the
    report script, the record (CLAUDE.md, "Take what a check expects
    from the record, never from what is there"); a new scanner's pin is
    added there. It finds them by reading the files named above, where a
    pin is:
    each `<NAME>_VERSION` and `<NAME>_SHA256` pair in `tools.env`;
    `GITLEAKS_VERSION` and `GITLEAKS_SHA256` in the gitleaks action; the
    tool's own line in each `.github/scan/requirements/*.in`, every
    `*.in` there counting; and the `ref:` of each checkout in
    `security-scan.yml` whose `repository:` is `semgrep/semgrep-rules`.
    The actions' SHA pins, which Dependabot moves, and the dependency
    lines of the `.txt` files, which a move regenerates (R3), aren't
    pins here. It checks both ways: every pin it expects is found, and
    every pin those places hold is expected. A pin it can't read, a source it can't reach, or an
    unexpected pin is "couldn't look", never "current": a `<tool>.in`, a
    `tools.env` pair or a semgrep-rules checkout not in the record is
    unexpected, and a `<tool>.in` the record names that is missing is
    "couldn't look".
  - *Holds:* a pin can be held back on purpose by a line in
    `.github/scan/pin-holds.txt` naming the pin, its reason and the
    TODO.md item that clears it. While that item is a row of TODO.md's
    table, the report says "held", with the reason and the item, for a
    pin that would otherwise be behind. A hold whose item is no longer
    in TODO.md, or that names no pin the report knows, is "couldn't
    look", and the report says to remove the line, which clears it.
  - It exits 0 when every pin is current or held, with a status of its
    own when one is behind, and with another when it couldn't look, and says
    which in its output. Any error it doesn't expect is "couldn't look"
    (CLAUDE.md, "Any failure in a check is 'couldn't look'").
  - It prints tool names, versions, dates and commit SHAs only; for a
    held pin, also the reason and the TODO.md ID as `pin-holds.txt`
    writes them; for "couldn't look", the pin or source concerned and
    only the error's type (CLAUDE.md, "Any failure in a check is
    'couldn't look'" and "Error messages leak too").
  - *Check:* its tests show each outcome, by exit status and by output:
    all current; one behind; a release not past the wait ignored;
    a release on the cutoff's day, after 00:00 UTC, ignored, and one
    just before it counted; a pre-release, a draft and a yanked release
    each ignored; a higher version uploaded before a lower one, the
    higher reported; a rules commit on a merged branch, dated before the
    cutoff but merged after it, not taken; a pin that is yanked, a pre-release, missing from
    its source, or not past the wait, each "couldn't look"; a pin
    missing from a file; a `<tool>.in` the record names missing; an
    extra pin in a file; a source that fails; a held pin reported "held", with exit 0; a hold
    whose TODO.md item is gone, and one naming an unknown pin, each
    "couldn't look", passing once its line is removed. Seen in the repository as the pull request leaves it.
- **R2. Told without looking.** A workflow runs the report once a month
  on a schedule, as `.github/dependabot.yml`'s updates run, and on
  demand. The run fails when the report finds a pin behind or couldn't
  look, so that GitHub's notice of a failed run reaches the maintainer,
  and passes only when every pin is current or held (R1). It opens no issue, and its
  token can only read. It follows CLAUDE.md's rules for GitHub Actions: actions pinned by
  SHA, least `permissions`, no `${{ }}` in `run:`, a timeout, and
  `persist-credentials: false`.
  - *Check:* actionlint, zizmor and shellcheck pass on it in the pull
    request's own run, and its `permissions` grant nothing beyond
    reading. A run on demand, after the merge, shows the report's output,
    and fails if and only if the report found a pin behind or couldn't
    look; the report's own tests (R1) show the exit status the workflow
    acts on for a held pin (pass) and a stale hold (fail); its link is recorded in CHANGELOG.md's entry for the next pull
    request (seen only after the merge: `workflow_dispatch` runs only
    from the default branch). A run on demand notifies the person who
    started it, not as a scheduled run does, so the first scheduled run
    is also checked: its notice reached the maintainer, and its link is
    recorded the same way (seen only after that run).
- **R3. One command moves a pin.** A script moves one named pin to the
  newest release past the wait (as R1 defines both, pre-releases and
  yanked releases skipped), or to a version given, and refuses one not
  past the wait, a pre-release, a yanked release, or a release file
  with no record on GitHub (no `digest`, as shellcheck's assets before
  v0.11.0 have none). It changes only the pin's own files, commits
  nothing, and on any failure changes nothing.
  - *Python tools:* it sets `<tool>==<version>` in `<tool>.in` and
    regenerates `<tool>.txt` with uv as the README does today, with
    `--exclude-newer` set to R1's cutoff.
  - *Release files and gitleaks:* it downloads the file, computes its
    SHA-256, and writes the version and checksum (to `tools.env`, or for
    gitleaks to `.github/actions/install-gitleaks/action.yml`) only when
    the checksum matches both of the tool's records:
    - actionlint, TruffleHog and gitleaks: GitHub's record of the file
      (its `digest`) and the project's own published checksums (for
      gitleaks, `gitleaks_<version>_checksums.txt`);
    - shellcheck, which publishes no checksums: GitHub's record of the
      file and our own download, which leaves one published record;
    - exiftool, not released on GitHub: CPAN's `CHECKSUMS` file and our
      own download.
  - *Semgrep's rules:* it writes the full SHA of the newest commit on
    the rules' default branch past the wait, as R1 defines it for the
    rules (first-parent history).
  - It ends by naming what is left to do by hand (R5).
  - *Check:* its tests show, by exit status and output, each kind of
    move (gitleaks and shellcheck included), a refusal of a release too
    new (one on the cutoff's day, after 00:00 UTC, included), a refusal
    of a pre-release and of a yanked release, a higher version uploaded
    before a lower one, the higher chosen, a rules commit on a merged
    branch, dated before the cutoff but merged after it, not chosen, a refusal of a release file
    with no `digest`, and a checksum mismatch leaving every file unchanged;
    a Python move whose uv run fails (no solution, say), exiting
    non-zero with `<tool>.in` and `<tool>.txt` left byte for byte as
    they were; and a rules move whose source fails, exiting non-zero
    with `security-scan.yml` left byte for byte as it was. Each is
    judged by exit status and output. Seen in the repository as the pull
    request leaves it.
- **R4. The documents name the scripts.** `.github/scan/README.md`'s
  "Moving a pin" names the scripts, says when to run each and what a
  pass means, and keeps no command block (CLAUDE.md, "No code in
  documents"); it says what was done before and why it changed. The
  header of `tools.env`, the comment in the gitleaks action, and
  docs/08 §4.2 (gitleaks, which today says nothing updates it and gives
  a procedure checking one record) and §4.3 agree with it. The README
  and the header of `tools.env` say which two records each tool's
  checksum is checked against, as R3 lists them, shellcheck's being
  one published record and our own download. "Moving a pin" also says
how a pin is held (R1) and that removing the hold's line clears it,
  and names R2's workflow, with what a failed run means for each
  outcome (a pin behind, couldn't look, a stale hold) and what to do.
  docs/08 §4.3's passage on re-enabling scheduled workflows names the
  workflow too.
TODO.md's T55, whose row
  names the README's command block, is updated to match.
  - *Check:* read each, the README's account of the workflow's failed
    runs and docs/08 §4.3's naming of it included; `git grep` for "Dependabot isn't set up to move",
    "nothing updates that" and `uv pip compile`, limited to
    `.github/scan/README.md`, `.github/scan/tools.env`,
    `.github/actions/install-gitleaks/action.yml` and
    `docs/08-making-changes.md`, finds nothing. Seen in
    the repository as the pull request leaves it.
- **R5. A move is checked before it merges.** "Moving a pin" says what a
  move's pull request must show: the scan's own run with the new
  version; for Semgrep or its rules, `.github/scan/semgrep-allowed.txt`
  brought up to date; and each row of "Dependabot alerts on the
  scanners' dependencies" checked again (spec 0007).
  - *Check:* the README says each of these. Seen in the repository as
    the pull request leaves it.
- **R6. Dependabot's own pull requests on these files.** The README says
  that a pull request Dependabot's security updates open on
  `.github/scan/requirements/` is closed, not merged, and the move made
  with R3's script instead, and why: Dependabot regenerates the file
  with pip-compile, outside the seven-day wait (ADR 0017).
  - *Check:* the README says so. Seen in the repository as the pull
    request leaves it.
- **R7. Semgrep moved (T103).** Semgrep is
  moved with R3's script to the newest release past the wait, 1.188.0 or
  later. Every file it can't parse and every finding it reports is fixed
  or listed in `semgrep-allowed.txt` with its reason, no entry there is
  stale, and the `opentelemetry-api` row of the alerts table is updated
  to match.
  - The `mcp` and `wcmatch` rows are judged again against the new
    version's installed source, since 1.188.0 still pins `mcp==1.29.0`
    and `wcmatch~=8.3`.
  - *Check:* the pull request's own **Security scan** run passes
    `semgrep (gate)` with the new version, and its log names it; the
    `opentelemetry-api` row is updated, and the `mcp` and `wcmatch` rows
    say they were judged against the new version. Seen in the
    repository as the pull request leaves it. After the merge, the
    `opentelemetry-api` alerts show as fixed on GitHub, recorded in
    CHANGELOG.md's entry for the next pull request (seen only after the
    merge).
- **R8. `checkov.txt` regenerated with uv (T132).** `.github/scan/requirements/checkov.txt`
  is regenerated with R3's script, given Checkov's current version
  (`checkov==3.3.30`), so that it is again what the README's procedure
  makes, `pywin32`'s and `pycparser`'s markers and the `# via -r
  .github/scan/requirements/checkov.in` lines included.
  - *Check:* the cutoff the regeneration used is recorded in the pull
    request; running uv as R3 does, with that cutoff, on `checkov.in`
    produces a file byte for byte the same as the committed one. Seen in
    the repository as the pull request leaves it.

## Threat model

Honest mistakes by one or two trusted maintainers: a pin left behind for
months, a move that skips a step of the procedure, a checksum copied
wrongly, or a dependency newer than the wait slipping in. And a scanner
release that is hijacked and pulled within days, which the seven-day
wait keeps out. Not a determined insider, and not a release that stays
malicious past the wait, which pinning by checksum and reviewing each
move address only in part.

## Principles and rules touched

None of the site's principles: nothing here reaches the site. CLAUDE.md:

- "A check that reports success must have looked", "Tell a finding apart
  from the tool failing", "Any failure in a check is 'couldn't look'",
  "Compare from both sides" and "Take what a check expects from the
  record" (R1).
- "GitHub and GitHub Actions" (R2).
- "No code in documents" and "When a practice is retired, say so" (R4).
- "No check scans when there is nothing new for it to scan" (ADR 0006):
  the new workflow runs only on its schedule and on demand, not on
  pushes, so it isn't a check the ruleset requires, and has nothing to
  skip (R2).
- "Clear items together" (ADR 0008): T50, T103, T130 and T132 share these files.

## Design

Two scripts in `.github/scripts/`, or one with two commands, with tests
beside the existing ones in `scripts/tests/`, and one workflow. ADR 0017
records why a report and a script, rather than Dependabot's `pip` or
`uv` updates. The sources of record: GitHub's releases API for the release
files and gitleaks, by `published_at`; PyPI's JSON API for the Python
tools, by the upload time of the release's files; MetaCPAN for exiftool;
and the commits API for Semgrep's rules. GitHub sends the notice of a
failed scheduled run to the person who created the workflow, or who
last changed its `schedule` (GitHub's documentation, "Notifications for
workflow runs", read 2026-12-08), so a change to the schedule by anyone
but the maintainer moves the notices to them. If the workflow is
disabled and enabled again, as GitHub does to a public repository's
scheduled workflows after 60 days with no activity, the notices go to
whoever enabled it. Either way, they arrive only if that person has
notifications for Actions switched on. ADR 0018 (no override of a
tool's own pins) still holds: R3 changes only `<tool>.in`'s own line.

What Dependabot would do, read in `dependabot/dependabot-core` at commit
`788a977` and `github/docs` at `732b1d0` on 2026-12-08, through `gh
api`: `python/lib/dependabot/python/pip_compile_file_matcher.rb` pairs a
`.txt` with the `.in` of the same name, needing no header;
`file_updater/pip_compile_file_updater.rb` runs `pip-compile` (pip-tools
7.5.3, as the docs list it) with `--generate-hashes` and `--no-header`
taken from our file, and has no `--universal` or `--exclude-newer`;
`language_version_manager.rb` takes the Python version from a
`.python-version` file, or else the highest it has installed; and the
options reference says `cooldown`, which the `pip` ecosystem supports,
skips a dependency's new release within the period, and doesn't apply
to security updates. Its `uv` ecosystem, at the same commit:
`uv/lib/dependabot/uv/file_fetcher.rb` accepts a `requirements.in`;
`requirements_file_matcher.rb` pairs `X.txt` with `X.in`;
`file_updater/compile_file_updater.rb` runs `uv pip compile`, adding
`--generate-hashes` and `--universal` only when the file's own content
holds them; and nothing under `uv/lib` sets `--exclude-newer`.

## Files and documents affected

New: the scripts in `.github/scripts/`, their tests in `scripts/tests/`,
and a workflow in `.github/workflows/`. Changed:
`.github/scan/README.md`, `.github/scan/tools.env` (header),
`.github/actions/install-gitleaks/action.yml` (comment, and its pin
when gitleaks moves), `docs/08-making-changes.md` (§4.2 and §4.3),
TODO.md (T50, T103, T130 and T132 removed; T55 updated), CHANGELOG.md;
`.github/scan/pin-holds.txt` (new, R1); `.github/scan/requirements/checkov.txt`
(R8). For R7: `.github/scan/requirements/semgrep.in` and
`.txt`, `.github/scan/semgrep-allowed.txt`, the files Semgrep can't
parse or flags if they are fixed, and the alerts table in the README.

## Test plan

R1 and R3 by their tests, each failure path shown to fail for its reason
and with the clean case run. R2 by the pull request's own checks and, after
the merge, a run on demand. R4 to R6 by reading. R7 by the pull
request's own Security scan run.

## Rollout and rollback

Nothing publishes the site, and no AWS access is needed. The workflow
starts on its schedule once merged; GitHub disables a scheduled workflow
in a public repository after 60 days with no activity (docs/08 §4.3).
Rolled back by reverting; a pin moved under R7 is moved back the same
way, with R3's script.

## Open questions

None.

## Follow-ups

- T93: run the scripts' tests in CI.
