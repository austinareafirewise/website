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
- **Later decisions** (all by the maintainer, 2026-12-08, after #33
  built R1 to R6 and R8; made in a pull request of specs and ADRs, with
  review rounds, as spec 0001's R8 asks of a change that alters
  requirements; the status stays *approved*, since R7 and the
  requirements below are not yet built):
  - T135: `move` can refresh one or more named dependencies of a Python
    tool, even when the tool's own version stays the same, so that the
    fix a closed Dependabot security update would have brought can be
    applied within the seven-day wait (R3, R6). A named dependency that
    isn't in `<tool>.txt`, or has no newer release past the wait that
    the tool's own requirements allow, is refused with nothing changed;
    the tool's own pins are never overridden (ADR 0018).
  - T136: a GitHub release file's wait is judged by the file's own
    times as well as the release's `published_at`, in the report and in
    `move` alike (R1, R3). When the newest release has a file too new,
    both take the next older release whose files are all past the wait;
    a version named on `move`'s command line whose files aren't all past
    it is refused.
  - Answering the questions the draft of these left open: a newest
    release past the wait that lacks the file a move reads, or its
    checksums file where R3 uses one, is "couldn't look", not skipped; a
    pin whose own file, or checksums file, changed after the cutoff is
    "couldn't look"; and a refresh the tool's own requirements block is
    refused with nothing changed (R1, R3).
- **Amendments of 2026-12-09** (after #41 built R7 and the spec was
  *implemented*; made in a pull request of specs and ADRs, with review
  rounds, as spec 0001's R8 asks of a change that adds requirements; the
  status is *approved* again until the pull request that builds them):
  - The maintainer, 2026-12-09 (T142): a move doesn't go to a release
    older than the pin unless that release is named on the command line;
    with none named it refuses, changes nothing, and says why and what to
    do instead (R3). The report agrees: where the only release past the
    wait is older than the pin, it says to wait for a newer one or to
    name the older one, not to move the pin (R1). Asked after the pin
    report of 2026-12-09, when exiftool's pinned 13.55 was off CPAN and
    the only release past the wait, 13.50, was older, so `move exiftool`
    would have moved back to it and exited 0.
  - The maintainer, 2026-12-09 (T133): `.github/a11y/.npmrc` sets npm's
    `min-release-age` to 7, so every package npm resolves for the
    accessibility check is held to the seven-day wait, not only those
    Dependabot's `cooldown` names (R9). Asked to be specified here rather
    than added on a pull request's scope statement.
  - The maintainer, 2026-12-09, answering #42's review round 4: a
    release pin whose release can no longer be found in its source is
    still judged by its parsed version, so `move <pin>` with no version
    named goes ahead to a newer release past the wait and is refused as
    older otherwise; "couldn't" is kept for a pin that can't be judged,
    a Semgrep rules commit the walk back doesn't meet or a pin string
    that won't parse (R1, R3, R4, F2). The report's parsers
    (`pep440`, `tag_version`, `cpan_version` in
    `.github/scripts/scanner-pins.py`) take the pin's own string, so the
    pinned release needn't be found to be ordered.
  - Claude's call, 2026-12-09: a move refused under R3's T142 bullet
    exits with the status of R3's other refusals (1), not "couldn't"
    (2), since nothing went wrong in looking: the move was declined.
  - Claude's call, 2026-12-09: for Semgrep's rules, "older than the pin"
    means a commit that comes before the pinned one on the rules' default
    branch's first-parent history, the order R1 already uses for them,
    not an earlier committer date.
  - Claude's calls, 2026-12-09, from the builder check (open to
    review): the report's line names the older version filled in
    (`move exiftool 13.50`), and its test looks only for a `move <pin>`
    that names no version (R1); a named rules move whose pinned commit
    the walk back doesn't meet goes ahead, saying it couldn't tell
    whether the named commit is older (R3, F2); npm's wait counts back
    from the moment npm runs, not from 00:00 UTC, and the documents say
    so rather than calling it the same wait (G4, R9); a release under
    seven days old that a security update locks is installed as before
    and holds back `npm update` until it is seven days old (F7); and
    R9's check reads the version npm chose from `package.json` and the
    lock file, since npm's output doesn't name it.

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
- **G4** (2026-12-09). A move never goes back to an older release
  without someone choosing to (T142), and the accessibility check's npm
  packages, which Dependabot moves, are held to a seven-day wait too,
  every package npm resolves included (T133): npm's own, counted back
  from the moment it resolves, not from 00:00 UTC as R1's is.

## Non-goals

- Moving pins without a person: every move is a pull request someone
  opens and reviews.
- The actions and the accessibility check's npm packages, which
  Dependabot already moves (R9 only holds the packages npm resolves there
  to the wait; it doesn't change who moves them), and the accessibility
  check's container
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
  - *A release on GitHub* (the release files in `tools.env`, and
    gitleaks) is past the wait only when, as well as its `published_at`,
    each file a move would read for it, the file itself and, where the
    tool publishes one, its checksums file (R3), has a `created_at` and
    an `updated_at` before the cutoff. A release's files carry times of
    their own: shellcheck v0.11.0 was published 2025-08-04 and its
    `.tar.gz` files added on 2026-01-05 (CLAUDE.md, "GitHub and GitHub
    Actions"). A release with such a file too new is skipped, so the
    newest release past the wait can be an older one. The newest release
    past the wait that lacks the file a move would read, or its checksums
    file where R3 uses one, is "couldn't look", not skipped, since a
    missing file can't be told from a release that changed what it
    publishes. A pin whose own file, or checksums file, has a
    `created_at` or `updated_at` after the cutoff isn't past the wait,
    so it is "couldn't look" (below), as a file changed after its
    release would be. Until the pull request that builds T136, the wait
    is judged by `published_at` alone, so a file replaced or added after
    a release was published is taken as if it had been out as long as
    the release (T136).
  - Pre-releases are skipped (PEP 440 pre-releases and development
    releases on PyPI; releases marked `prerelease` or `draft` on GitHub),
    and so are yanked releases.
  - *Newest*, here and in R3, means the highest version among the
    releases left, by the source's own ordering (PEP 440 on PyPI; the
    tag's version on GitHub and CPAN), not by upload time.
  - A pin that isn't itself such a release (yanked, a pre-release,
    missing from its source, or not past the wait) is "couldn't look",
    never "current". Where that pin's newest release past the wait is
    older than it (by the order R3's T142 bullet uses), the report's line
    for it says to wait for a newer release past the wait, or to name the
    older one with `move <pin> <version>`, filled in with the pin and the
    older version (`move exiftool 13.50`), and doesn't tell the reader to
    move the pin without naming a version, which R3 would refuse (T142).
    Where it has no usable release past the wait at all, its line says
    it is waiting for one and names no `move <pin>`, since a move would
    find nothing to move to; where its newest release past the wait is
    newer, its line says `move <pin>` moves it there.
    Where the pinned release is missing from its source, it is still
    judged by its parsed version, as R3 says: when the newest release
    past the wait is newer, its line says `move <pin>` moves it there;
    when that release is older or the same version, its line says what
    it says above for an older one. Only where the pin can't be judged
    (a Semgrep rules commit the walk back doesn't meet, or a pin string
    that won't parse) does its line say to name the version to move to
    with `move <pin> <version>` (filled in with the pin, and the newest
    release past the wait where there is one), since R3 ends a move
    with no version named as "couldn't" there, and then it doesn't tell
    the reader to move the pin without naming a version.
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
    cutoff but merged after it, not taken; a GitHub release published
    before the cutoff whose file, or whose checksums file, has a
    `created_at` or an `updated_at` after it, skipped, and the next older
    release whose files are all past the wait reported instead; the
    newest release past the wait lacking its file, and one lacking its
    checksums file, each "couldn't look"; a pin whose file has a
    `created_at` or an `updated_at` after the cutoff, and one whose
    checksums file has, each "couldn't look" (T136);
    a pin that is yanked, a pre-release, missing from
    its source, or not past the wait, each "couldn't look"; a pin
    missing from a file; a `<tool>.in` the record names missing; an
    extra pin in a file; a source that fails; a held pin reported "held", with exit 0; a hold
    whose TODO.md item is gone, and one naming an unknown pin, each
    "couldn't look", passing once its line is removed; and for T142, a
    pinned release that isn't usable whose newest release past the wait
    is older, "couldn't look", its line naming both versions and saying
    to wait or to name the older one (`move exiftool 13.50`, say), with
    no `move <pin>` that names no version on it or in the summary; a
    pinned release that isn't usable with no usable release past the
    wait at all, "couldn't look", its line saying it waits for one and
    naming no `move <pin>`; one whose newest release past the wait is
    newer, "couldn't look", its line saying `move exiftool` moves it
    there; a
    pinned release missing from its source whose newest release past
    the wait is newer, "couldn't look", its line saying `move exiftool`
    moves it there; one missing from its source whose newest release
    past the wait is older, its line as for an older release above; a
    pin that can't be judged (a string that won't parse), "couldn't
    look", its line saying to name a version (`move exiftool 13.66`,
    say), with no `move <pin>` that names no version on it or in the
    summary; a rules pin the walk back doesn't meet, made on a side
    branch, "couldn't look" (exit 2), its line still saying why ("isn't
    on the default branch's first-parent history") and naming
    `move semgrep-rules <version>` (with the newest commit past the
    wait where the walk found one, as above), with no `move semgrep-rules` that names no version; the
    existing test that expects the report's line to end `: move exiftool`
    (`scripts/tests/test_scanner_pins.py`, lines 436–438 at this spec's
    amendment), whose world holds only exiftool 13.55, marked off CPAN,
    so no usable release past the wait, changes with it to expect the
    line to say it waits for a usable release and to name no
    `move exiftool`, and so does
    `test_rules_pin_not_on_first_parent_history` (lines 450–459), which
    today expects the line to end at "first-parent history" and will
    expect it to go on to name `move semgrep-rules <version>`. Seen in the repository as the pull request leaves it;
    for the files' own times, the pull request that builds T136; for
    T142, the pull request that builds it.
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
  past the wait (for a release on GitHub, one with a file R1 judges too
  new among those it reads), a pre-release, a yanked release, or a
  release file with no record on GitHub (no `digest`, as shellcheck's
  assets before v0.11.0 have none). A release on GitHub, named or
  chosen, that lacks the file it would read, or its checksums file where
  it uses one, isn't refused but ends the move as "couldn't", as R1
  treats it in the report. It changes only the pin's own files,
  commits nothing, and on any failure changes nothing.
  - *Python tools:* it sets `<tool>==<version>` in `<tool>.in` and
    regenerates `<tool>.txt` with uv as the README does today, with
    `--exclude-newer` set to R1's cutoff.
  - *Refreshing named dependencies (T135):* for a Python tool, the move
    can also name one or more of the dependencies pinned in `<tool>.txt`
    (the option repeated, one name each). Each named one is regenerated
    to the newest release past the wait that the tool's own requirements
    allow (uv's `--upgrade-package`, with the same cutoff). uv reads the
    other lines of `<tool>.txt` only as preferences: each keeps its
    version wherever it still fits, but where a refreshed release needs
    it, uv moves another line, to that package's newest release past the
    wait, and drops a line no longer needed (uv 0.13.13, tried
    2026-12-09). Every line stays held to the cutoff, and the move's
    output names every line of `<tool>.txt` that changed: added, removed
    or moved, with its old and new version. This works whether or not the tool's own
    version changes, so the fix a closed Dependabot security update would
    have brought (R6) can be applied. The move is refused, with nothing
    changed, when a named dependency isn't in `<tool>.txt`, or when
    regenerating leaves it at the version it had: no newer release past
    the wait, or a newer one past it that the tool's own requirements
    don't allow (the maintainer, 2026-12-08); `<tool>.in` still holds
    only the tool's own line, so the tool's own pins are never overridden
    (ADR 0018). It isn't offered for the release files, gitleaks or the
    rules, which have no dependencies pinned here.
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
  - *Never older unless named (T142):* when no version is given and the
    release this requirement would choose is older than the pinned one,
    the move is refused, with every file unchanged. Older is judged by
    the order R1 uses for that pin, through the same parsing of versions
    the report uses, never as strings: version order for the releases;
    for Semgrep's rules, a commit before the pinned one on the default
    branch's first-parent history. The refusal's message names the
    pinned version, the older one it would have chosen, and the two ways
    on: wait for a newer release past the wait, or name the older one
    (`move <pin> <version>`). A version named on the command line is
    moved to whether it is older or newer, and when it is older the
    move's output says so on a line of its own ("older than the pinned
    <version>"). When the pinned release can't be found among its
    source's releases (deleted, or off CPAN), it is still compared by
    its parsed version, as above, never as strings: a move with no
    version named goes ahead when the newest release past the wait is
    newer, and is refused as older (1, with the advice above) when that
    release is older or the same version. Only when the pin can't be
    judged (its string won't parse as its source's versions do, or, for
    Semgrep's rules, the walk back doesn't meet it) does a move with no
    version named end as "couldn't" (2), naming the pin, with every file
    unchanged; one with a version named is moved as before. For Semgrep's rules,
    when the walk back ends without meeting the pinned commit, however
    it ends (at the page limit, at the start of the history, or by
    passing the pinned commit's date without meeting it, as for a commit
    made on a side branch and merged later), a named move still
    goes ahead, and its output says on a line of its own that it
    couldn't tell whether the named commit is older than the pinned one;
    a source that can't be read is still "couldn't" (exit 2). A move that chooses the
    pinned version itself regenerates as before (a Python tool's
    `<tool>.txt`, a refresh). This governs only the pin itself: a
    dependency uv moves under a refresh is as the refresh bullet says.
    A named version that is refused because it isn't usable (off CPAN, a
    pre-release, a yanked release) says, as the report's line does
    (R1), to name a usable release (`move <pin> <version>`), never to run
    `move <pin>` with no version, which this bullet may itself refuse.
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
    with `security-scan.yml` left byte for byte as it was. For T136: a
    version named on the command line whose file, or checksums file, has
    a `created_at` or `updated_at` after the cutoff, refused with every
    file unchanged; and a move with no version named, when the newest
    release has such a file, choosing the next older release whose files
    are all past; a version named, or chosen, whose release lacks its
    file or checksums file, exiting "couldn't" with every file
    unchanged. For T135: one named dependency refreshed, with the
    tool's version unchanged and every other line of `<tool>.txt` as it
    was; one whose refreshed release needs a newer version of another
    line, that line moved within the cutoff and the output naming it
    with its old and new version; two named together; a named
    dependency not in `<tool>.txt`, and
    one with no newer release past the wait, and one whose newer
    release past the wait the tool's own requirements don't allow, each
    refused with both files byte for byte as they were; and the option refused for a pin
    that isn't a Python tool. For T142: with no version named, a newest
    release past the wait older than the pinned one, refused with exit
    status 1, every file byte for byte as it was, and the message naming
    both versions and `move <pin> <version>`, one each for a release file
    (exiftool, its pin off CPAN), a Python tool and the rules; the same
    older version named on the command line, moved, exit 0, with the
    "older than the pinned" line; a newer release chosen with none named,
    moved with no such line; a pin written in another form than its
    source's (a `v` prefix), compared by version; a pinned release
    missing from its source, moved when no version is named and the
    newest release past the wait is newer, refused (exit 1) with every
    file unchanged when that release is older, and moved when a version
    is named; a pin string that won't parse, "couldn't" (exit 2) with
    every file unchanged when no version is named; a rules pin the walk
    doesn't meet, one for each way the walk ends (the page limit, the
    start of the history, and a pinned commit made on a side branch),
    "couldn't" (exit 2) with every file unchanged when no version is
    named, and, when one is named, moved, exit 0, with the line saying
    it couldn't tell; and a named version
    refused as not usable (exiftool's `move exiftool 13.44`, off CPAN),
    its message saying to name a usable release, with no `move <pin>`
    that names no version: the existing test that expects it to end
    `: move exiftool` (`scripts/tests/test_scanner_pins.py`, lines
    697–698 at this spec's amendment) changes with it. Each is
    judged by exit status and output. Seen in the repository as the pull
    request leaves it; for T135, T136 and T142, the pull request that
    builds each.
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
  workflow too. Where the README tells the reader, for a pinned release
  that isn't usable, to move the pin, and where "Moving a pin" says what
  `move <pin>` chooses, it says that a move won't go to a release older
  than the pin unless that version is named, and that when the only
  release past the wait is older, the choice is to wait for a newer one
  or to name the older one if the pinned one must go now (T142). Where
  it tells the reader what to do about a pinned release missing from
  its source, it says that `move <pin>` still compares the pin by its
  version, moving to a newer release past the wait and refusing an
  older one, and that the version must be named only where the pin
  can't be judged (a rules commit the walk back doesn't meet, or a pin
  that won't parse), since a move with no version named ends as
  "couldn't" there.
TODO.md's T55, whose row
  names the README's command block, is updated to match.
  - *Check:* read each, the README's account of the workflow's failed
    runs and docs/08 §4.3's naming of it included, and, once T142 is
    built, its account of a move that won't go older and of a pinned
    release missing from its source; `git grep` for "Dependabot isn't set up to move",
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
  with pip-compile, outside the seven-day wait (ADR 0017). It also says
  how the fix that pull request would have brought is applied: by
  refreshing the dependency it names with R3's script (T135), once a
  release with the fix is past the wait and the tool's own requirements
  allow it; until then, the alert is handled as the README's table of
  alerts on the scanners' dependencies says (spec 0007). Until the pull
  request that builds T135, the README said a move couldn't move a
  dependency on its own.
  - *Check:* the README says so. Seen in the repository as the pull
    request leaves it; for the refresh, the pull request that builds
    T135.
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
- **R9. The accessibility check's packages held to the wait (T133).**
  `.github/a11y/.npmrc` sets `min-release-age=7`, with a comment saying
  what it does and why, so that npm itself won't choose a release less
  than seven days old for any package it resolves in that folder: in
  Dependabot's version updates, which pass npm a `--min-release-age` of
  their own from `cooldown` and leave a higher or equal `.npmrc` value in
  place, and in our own `npm install` or `npm update` there, which
  nothing else holds to the wait. `npm ci`, which the check's scripts
  run, installs the locked versions as before. Dependabot's security
  updates pass `--min-release-age=0` on purpose, which overrides
  `.npmrc`: a security fix isn't held to the wait, as a security update
  on the scanners isn't held by `cooldown` either, except when
  Dependabot can't read npm's version, when it passes no flag for a
  security update either and `.npmrc`'s seven days apply to the fix
  (F5). The comment and
  `.github/a11y/README.md`'s "Pins" say so, and say that npm older than
  11.10 ignores the setting, that npm's wait counts back seven days from
  the moment it runs (so it can differ from R1's cutoff, which starts at
  00:00 UTC, by up to a day), and what F7 says.
  - *Check:* in a copy of `.github/a11y`, with npm 11.10 or later, `npm
    ci` exits 0 with the setting in place, and resolving a package with
    a release less than seven days old (`npm install <package>@<tag>`
    whose tag names a release that young) chooses an older release, or
    fails, with the setting and takes the young one without it, both
    judged by exit status and by the version written to `package.json`
    and the lock file (npm's output doesn't name it: with the setting,
    `npm install typescript@next` exited 0, chose an older release than
    the tag names, and printed only "added 2 packages"; CLAUDE.md's
    lessons, commit ebdcf17); `.github/a11y/README.md` and the
    file's comment say what R9 says, read. Seen in the repository as the
    pull request that builds R9 leaves it; whether a Dependabot version
    update on this folder respects it is seen only when one is opened,
    and recorded in CHANGELOG.md's entry for the next pull request after
    it (Dependabot has opened none there as of 2026-12-09).

## Failure cases

For what the amendments of 2026-12-09 add (spec 0008, R3); the
requirements built before then name their failure cases in their own
checks.

- **F1.** The pinned release isn't usable (exiftool's 13.55, off CPAN)
  and the newest release past the wait is older than it: a move with no
  version named is refused, not moved and not "couldn't", and the report
  says to wait or to name the older one. When it has no usable release
  past the wait at all, the report says it waits for one and names no
  `move <pin>`, which would be refused; when the newest release past
  the wait is newer, it says `move <pin>` moves it there. Under R1 and
  R3.
  - *Check:* R1's and R3's checks cover it (the release-file case is
    exiftool's).
- **F2.** The pinned release can't be found among its source's releases
  at all (deleted, off CPAN, or a rules commit not on the first-parent
  history). A release pin is still judged by its parsed version, so a
  move with no version named goes ahead to a newer release past the
  wait and is refused as older (1) otherwise. Only a pin that can't be
  judged (a string that won't parse, or a rules commit the walk back
  doesn't meet) ends a move with no version named as "couldn't", every
  file unchanged, naming the pin; one with a version named is moved,
  since naming it is the maintainer's choice. Under R3.
  For Semgrep's rules, a walk back that ends without meeting the pinned
  commit, however it ends (the page limit, the start of the history, or
  passing the pinned commit's date, as for a commit made on a side
  branch), is this case: a
  named move goes ahead and says it couldn't tell whether the named
  commit is older. The report's line for such a pin, and the README,
  say what R1 and R4 say.
  - *Check:* R3's check covers each; R1's and R4's checks cover the
    report's line and the README.
- **F3.** The chosen release is the pinned one (a Python tool
  regenerated, or a refresh with the tool's version unchanged): not
  older, so moved as before. Under R3.
  - *Check:* the existing tests of a regeneration at the same version and
    of a refresh still pass unchanged, in the pull request that builds
    T142.
- **F4.** The pin is written in a form other than its source's (a `v`
  prefix, say): compared by version, through the parsing the report
  uses, never as strings. Under R3.
  - *Check:* R3's check covers it.
- **F5.** The npm that runs is older than 11.10 and ignores
  `min-release-age`, or Dependabot can't read npm's version and drops
  its own `--min-release-age` (it logs and carries on): with an older
  npm nothing holds the resolved packages to the wait, and with
  Dependabot's lapse `.npmrc` still does, for a security update too,
  which then gets no `--min-release-age=0` and is held to the seven
  days, so a fix less than seven days old fails or isn't taken until it
  is. Neither is detected by the check itself; the README says which
  npm the setting needs, and that a security update is held when
  Dependabot can't read npm's version. Under R9.
  - *Check:* the README's "Pins" names the npm version, and says a
    security update is held to the wait when Dependabot can't read
    npm's version, read; R9's check is run with npm 11.10 or later and
    records the version.
- **F6.** No release of a package resolved is past the wait (a package
  first published less than seven days ago): npm stops with an error
  rather than installing it, so an update that needs it fails, and waits.
  Under R9.
  - *Check:* R9's check covers the young-release case; this failure is
    npm's own, documented (What it relies on), and not tested further.
- **F7.** A Dependabot security update, which passes
  `--min-release-age=0`, leaves a release under seven days old in
  `package.json` and the lock file: `npm ci` and `npm install` install it
  as before, while `npm update` there fails (ETARGET) until it is seven
  days old. Nothing is changed for this; `.github/a11y/README.md`'s
  "Pins" says so. Under R9.
  - *Check:* in a scratch copy with a young version locked and the
    setting in place, `npm ci` exits 0 and `npm update` exits 1 with
    ETARGET (npm 11.20.0, 2026-12-10: both seen, CLAUDE.md's lessons,
    commit ebdcf17); the README says so, read.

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
- "Clear items together" (ADR 0008): T50, T103, T130 and T132 share these files;
  the amendments of 2026-12-09 take on T142 (the same script) and T133
  (the same rule, the seven-day wait).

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

Refreshing a named dependency (R3, T135) uses uv's own
`--upgrade-package`, which lets that one package move while uv still
reads the rest of `<tool>.txt` as preferences, so the rest stays as it
was wherever it still fits (CLAUDE.md, "Other scanners"); where the
refreshed release needs a newer version of another line, uv moves that
line to its newest release past the cutoff, not to the lowest that fits,
and drops lines no longer needed (on a scratch file on 2026-12-09,
refreshing `rich` from 12.6.0 to 15.0.0 moved `pygments` from 2.10.0 to
2.21.0 and dropped `commonmark`), which is why the move names every line
that changed (R3); regenerating
without it keeps an alerted version even when a fixed one is past the
wait. Judging a GitHub release by its files' own times (R1, T136) uses
the `created_at` and `updated_at` of each asset in the releases API's
answer, which the report already reads for `published_at`; no new
source is needed.

The amendments of 2026-12-09 add to ADR 0017, whose script they change,
without contradicting it: it says a move can't take a release or a
dependency that isn't past the wait, and says nothing of one older than
the pin (T142); and it chose a report and a script for the scanners,
leaving the accessibility check's packages to Dependabot, which R9 holds
to the same wait through npm's own setting (T133). ADR 0018 is
unaffected: T142 governs the pin, not its dependencies.

## What it relies on

For what the amendments of 2026-12-09 add (spec 0008, R2):

- **MetaCPAN's `release/versions/Image-ExifTool`.** R1's and R3's
  older-than test needs the pinned exiftool release among the releases
  read even after CPAN drops it; MetaCPAN lists releases no longer on
  CPAN with status `backpan` and their versions. Relied on by R1 and
  R3. Evidence, 2026-12-09: a run, `curl
  https://fastapi.metacpan.org/v1/release/versions/Image-ExifTool`,
  listing 13.66 `latest`, 13.65 `cpan`, 13.55 `backpan` and 13.50
  `cpan`.
- **npm 11.10 or later's `min-release-age`.** Only versions available
  more than the given number of days ago are installed, and with none
  available the command errors (npm's documentation, `config.md`,
  "min-release-age"). Relied on by R9. Evidence, 2026-12-09: a run, in a
  scratch copy of `.github/a11y` with npm 11.20.0: `npm ci` exited 0
  with the setting; `npm install typescript@next` resolved to 7.0.2 with
  it and to 7.2.0-dev.20261209.1 without it. Evidence, 2026-12-10, a
  run with npm 11.20.0 (CLAUDE.md's lessons, commit ebdcf17): the wait
  counts back seven days from the moment npm runs, to the second (at
  01:27:11 UTC `npm update` refused a release "with a date before
  12/2/2026, 7:27:11 PM", local time); npm's output doesn't name the
  older release it chose; and with a release under seven days old
  locked, `npm ci` installed it (exit 0) while `npm update` refused it
  (ETARGET, exit 1). Relied on by G4, R9 and F7.
- **Dependabot's npm updater.** For a version update with a `cooldown`,
  it passes npm `--min-release-age` with the cooldown's days, leaves a
  higher `.npmrc` value in place, passes `--min-release-age=0` for a
  security update, needs npm 11.10.0 or later, and drops its own value
  with only a log line when it can't read npm's version; that check
  comes before the security-update branch, so a security update then
  gets no flag either. Relied on by R9 and F5. Evidence, 2026-12-09: its source read as text at
  `dependabot/dependabot-core` `b36cac44ec`,
  `npm_and_yarn/lib/dependabot/npm_and_yarn/file_updater/npm_lockfile_updater.rb`
  (`effective_min_release_age_arg`: `return nil unless
  npm_supports_min_release_age?` comes before `return
  "--min-release-age=0" if security_updates_only?`), `helpers.rb`
  (`npm_version` returns nil, with a warning, when it can't read the
  version) and `file_updater.rb` (`cooldown_release_age_days`),
  added in `3d343af337` (2026-07-02); not run, and whether GitHub's hosted Dependabot runs this code isn't shown
  by the source (R9's after-merge check).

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
For T135 and T136: `.github/scripts/scanner-pins.py` and its tests;
`.github/scan/README.md` ("Moving a pin" and "Dependabot's pull requests
on these files"); TODO.md (T135 and T136 removed); CHANGELOG.md; and
this spec's status line and `docs/specs/README.md`, once R7 and these
are all built (to *implemented*). Searched, changed only if they
describe how a move chooses a release or what it can't do:
`.github/scan/tools.env` (header), `docs/08-making-changes.md` §4.2 and
§4.3, and the gitleaks action's comment. For T142:
`.github/scripts/scanner-pins.py` (its move, its report's line for an
unusable pin, its usage text) and its tests; `.github/scan/README.md`
("Moving a pin" and the account of failed runs); TODO.md (T142 removed);
CHANGELOG.md. For T133: `.github/a11y/.npmrc` (new);
`.github/a11y/README.md` ("Pins"); TODO.md (T133 removed); CHANGELOG.md.
Searched, changed only if they describe how the accessibility check's
packages are held to the wait: `.github/dependabot.yml`'s comments and
docs/08. This spec's status line and `docs/specs/README.md` go to
*implemented* once both are built.

## Test plan

R1 and R3 by their tests, each failure path shown to fail for its reason
and with the clean case run. R2 by the pull request's own checks and, after
the merge, a run on demand. R4 to R6 by reading. R7 by the pull
request's own Security scan run. T135's and T136's parts of R1, R3 and
R6 as those requirements' checks say, in the pull requests that build
them. T142's parts of R1, R3 and R4, and R9, likewise.

## Rollout and rollback

Nothing publishes the site, and no AWS access is needed. The workflow
starts on its schedule once merged; GitHub disables a scheduled workflow
in a public repository after 60 days with no activity (docs/08 §4.3).
Rolled back by reverting; a pin moved under R7 is moved back the same
way, with R3's script, naming the version to go back to, since a move
won't go older unless it is named (T142). R9 is rolled back by deleting
`.github/a11y/.npmrc`.

## Open questions

None.

## Follow-ups

- T93: run the scripts' tests in CI.
