# Spec 0007: Record why the scanners' dependency alerts don't reach our scans

- **Status:** implemented
- **Asked for by:** the maintainer, 2026-12-08, who asked to fix the
  Dependabot alerts before other work. Built in #31 as an urgent fix,
  without a spec, at the maintainer's say-so (CLAUDE.md, "When a spec is
  needed"). This spec records what was built, as that rule asks, and
  clears TODO.md's T128.
- **Decisions** (all by the maintainer, 2026-12-08):
  - The alerts are dealt with as an urgent fix, so the spec follows the
    fix rather than coming before it.
  - "Record and dismiss": for each affected package, the repository
    records why our scans don't reach its affected code, and the alert is
    dismissed on GitHub with that reason. This was chosen over forcing
    newer versions past the scanners' own pins, which trials that day
    showed scanned identically (ADR 0018).
  - Dismissing an alert on GitHub is the maintainer's own action, outside
    a pull request (TODO.md, T104).

## Problem

Dependabot raised 22 alerts on Python packages that two of our scanners,
Semgrep and Checkov, bring with them, as listed in the hash-locked files
in `.github/scan/requirements/`. Updating couldn't clear them. On
2026-12-08 the newest releases past the seven-day wait
(`.github/scan/README.md`, "Moving a pin"), Semgrep 1.187.0 and Checkov
3.4.12, still pinned the affected packages themselves in their own
requirements (for example `mcp==1.29.0`, `asteval==1.0.6`), and `ecdsa`
had no fixed release at all. Nothing in the repository said whether the
affected code was ever reached by our scans, so the alerts could be
neither fixed nor safely dismissed.

## Goals

- **G1.** Each alert can be judged from the repository: what the package
  is for, whether our scans reach its affected code, and what would clear
  it for real.
- **G2.** The scanners run only on dependency versions their makers
  declare.
- **G3.** A later change that could make a recorded reason false is
  caught before it is relied on.

## Non-goals

- Dismissing the alerts on GitHub, which is the maintainer's action
  (T104).
- Moving Semgrep to a release that clears some alerts (T103), and keeping
  the scanners' pins current in general (T50, spec 0006).

## Requirements

- **R1. A record for each package.** `.github/scan/README.md` has a
  section, "Dependabot alerts on the scanners' dependencies", with one row
  for each affected package (`mcp`, `opentelemetry-api`, `wcmatch`,
  `asteval`, `ecdsa`), giving the tool it comes with, what the tool uses
  it for, why our scans don't reach the affected code, the reason to
  dismiss with, and what would clear it for real.
  - *Check:* the section and its five rows are there, with those columns;
    each reason holds for the pinned tool, read in its installed source,
    and for the command line in `.github/scripts/security-scan.sh`. Seen
    in the repository as #31 left it.
- **R2. No override of a tool's own pins.** The section says that uv can
  force a newer version past a tool's own pin, and that we don't, and
  why. Each `.github/scan/requirements/<tool>.in` holds only the tool's
  own pin, with no constraint on its dependencies.
  - *Check:* the README says so; each `.in` file is one line,
    `<tool>==<version>`. Seen in the repository as #31 left it.
- **R3. Judged advisory by advisory.** The section names the date each
  row was judged and how many advisories were open on each package then
  (`mcp` 5, `opentelemetry-api` 2, `wcmatch` 1, `asteval` 2, `ecdsa` 1),
  says a row's reason covers only those, and says a new alert on a listed
  package is judged on its own before it is dismissed.
  - *Check:* the README says each of these. Seen in the repository as #31
    left it.
- **R4. Checked again when it could change.** The section says that every
  row is checked again whenever a pin moves or the scan's command line
  changes, and that a row no longer true means its alert is reopened and
  fixed. "Moving a pin" ends by pointing to the section, and the Semgrep
  and Checkov commands in `.github/scripts/security-scan.sh` each have a
  comment pointing to it.
  - *Check:* the README says so; the two comments sit directly above the
    `checkov --framework cloudformation` and `semgrep scan` commands.
    Seen in the repository as #31 left it.
- **R5. What moving a Python pin needs.** "Moving a pin" names uv as
  needed to regenerate a requirements file, and that nothing else in the
  repository uses it.
  - *Check:* the README says so. Seen in the repository as #31 left it.
- **R6. The work left is tracked.** TODO.md holds T103 (moving Semgrep to
  1.188.0 or later once past the wait, with the rework found in a trial)
  and T104 (dismissing the alerts, by auto-triage rules only if they are
  keyed on the advisories judged).
  - *Check:* both rows are in TODO.md. Seen in the repository as #31 left
    it.

## Threat model

Honest mistakes by one or two trusted maintainers: dismissing an alert
whose affected code our scans do reach, or a reason that later stops
being true without anyone noticing. Not a compromised package or
scanner release, which the hashes and the seven-day wait address
(`.github/scan/README.md`), and not a determined insider.

## Principles and rules touched

- CLAUDE.md, "Treat the repository as public": the record describes
  advisories already public, and how our scans avoid them, not a weakness
  of ours.
- CLAUDE.md, "When a spec is needed": the urgent-fix exception, and this
  spec as the record it owes.
- CLAUDE.md, "Exceptions in one visible place": the reasons live in the
  scan's README, beside its other exceptions (R1, R3).

## Design

The record is a table in `.github/scan/README.md`, the file that already
holds the scanners' pins and exceptions. ADR 0018 records the choice not
to override a tool's own pins, and to dismiss the alerts our scans don't
reach with the reasons recorded.

## Files and documents affected

As built in #31: `.github/scan/README.md`; `.github/scripts/security-scan.sh`
(two comments); TODO.md (T103, T104, and others the same pull request
added); CHANGELOG.md; CLAUDE.md (lessons). This spec, ADR 0018 and the
two indexes come in the pull request that clears T128.

## Test plan

Each check above is read in the repository. #31's review rounds checked
each row's reason against the pinned tools' installed source and against
`security-scan.sh`; its third round found nothing material.

## Rollout and rollback

Documents only: nothing publishes the site, and no AWS access or setting
is needed. Dismissing the alerts on GitHub is T104. Undone by reverting;
an alert dismissed on GitHub is reopened there.

## Open questions

None.

## Follow-ups

- T103: move Semgrep to 1.188.0 or later once past the wait.
- T104: dismiss the alerts on GitHub with the recorded reasons.
- T50: keep the scanners' pins current (spec 0006).
