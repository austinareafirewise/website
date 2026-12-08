---
status: proposed
date: 2026-12-08
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Keep each scanner's own dependency pins, and dismiss with a recorded reason the alerts our scans don't reach

## Context and Problem Statement

Our Python scanners are installed from hash-locked requirements
(`.github/scan/requirements/`), each regenerated from the tool's own pin.
On 2026-12-08 Dependabot raised alerts on packages that Semgrep and
Checkov bring with them, which neither tool's newest release past the
seven-day wait moved: each pinned the affected package exactly in its own
requirements, and one package had no fixed release. uv can force newer
versions past a tool's pins. What do we do about an alert on a scanner's
dependency that no release we may use clears?

## Decision Drivers

- A scanner is a check: it must behave as its makers built and tested
  it, or a pass says less than it seems to (CLAUDE.md, "A check that
  reports success must have looked").
- An alert must be judged, not just silenced: dismissing one whose
  affected code our scans reach would hide a real risk.
- The record of why lives in the repository, in one visible place
  (CLAUDE.md, "Exceptions in one visible place").
- Little to maintain, for a volunteer site.

## Considered Options

- Force newer versions past the tool's own pins
- Leave the alerts open
- Record and dismiss, judged advisory by advisory
- Replace or drop the scanner

## Decision Outcome

Chosen option: "Record and dismiss, judged advisory by advisory",
because it keeps each scanner on the versions its makers declare,
records in the repository why each alert doesn't reach our scans, and
clears the alert for real only when the tool itself moves the package.
The record is in `.github/scan/README.md`, "Dependabot alerts on the
scanners' dependencies" (spec 0007).

### Consequences

- Good, because the scanners run only as their makers declare them.
- Good, because each dismissal has a reason anyone can check against the
  tool's source and our command line.
- Bad, because the reasons hold only while the scan runs as it does now:
  every pin move or change to the scan's command line means checking them
  again.
- Bad, because the alerts stay dismissed, not fixed, until each tool
  moves the package, and a new advisory on a listed package must still be
  judged by hand.

### Confirmation

Each `.github/scan/requirements/<tool>.in` holds only `<tool>==<version>`,
with no constraint or override on the tool's dependencies; a change that
adds one needs an ADR superseding this one. Each dismissed alert's
package has a row in the README's section, and the Semgrep and Checkov
commands in `.github/scripts/security-scan.sh` point to it.

## Pros and Cons of the Options

### Force newer versions past the tool's own pins

- Good, because the alerts close.
- Good, because trials on 2026-12-08 scanned identically with it.
- Bad, because the tool then runs on versions its makers don't declare,
  which their tests haven't covered, and an identical trial doesn't show
  the forced versions work in every case our scans meet.
- Bad, because a constraint such as `mcp>=1.30.0` against Semgrep's
  `mcp==1.29.0` has no solution (uv exited 1, "No solution found",
  2026-12-08), so it takes uv's overrides, which set the tool's own
  requirements aside.

### Leave the alerts open

- Good, because it takes no work.
- Bad, because open alerts nobody acts on teach people to ignore alerts,
  and a real one is lost among them.

### Record and dismiss, judged advisory by advisory

- Good, because each dismissal's reason is in the repository, checked in
  review.
- Bad, because the reasons must be checked again whenever the scan
  changes.

### Replace or drop the scanner

- Good, because the alerts go with the tool.
- Bad, because we lose the checks the tool makes, with no replacement
  weighed, for advisories whose affected code our scans don't reach.

## More Information

Decided by the maintainer on 2026-12-08 ("Record and dismiss"), built in
#31 as an urgent fix; spec 0007 records what was built. Look at this
again if a tool's pins block a fix for an advisory whose affected code
our scans do reach: then neither dismissing nor waiting is right.
