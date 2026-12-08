---
status: proposed
date: 2026-12-08
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Keep the scanners' pins current with a scheduled report and a script that moves them, not Dependabot

## Context and Problem Statement

The scanners are pinned by version and checksum: four release files in
`.github/scan/tools.env`, gitleaks in its install action, five Python
tools in hash-locked requirements regenerated with uv so that every
package is past the seven-day wait (spec 0006, R1), and Semgrep's rules
by commit
(spec 0006). Nothing says when a pin falls behind, and moving one is a
procedure a person follows from `.github/scan/README.md`. Dependabot
already moves our actions and npm packages, and the question of pointing
it at these pins keeps coming up. How do we keep the scanners' pins
current?

## Decision Drivers

- The seven-day wait holds for every package a move brings in, a tool's
  own dependencies included (`.github/scan/README.md`).
- The requirements resolve for every platform they are installed on (the
  CI runners and a maintainer's Mac, `--universal`).
- Every kind of pin is covered, not only the Python ones.
- A check must show it looked (CLAUDE.md, "Safety checks").
- Little to maintain, and few pull requests nobody has time to read
  (`.github/dependabot.yml`'s own reason for grouping and a monthly
  schedule).

## Considered Options

- Dependabot's `pip` ecosystem on the requirements folder
- Dependabot's `uv` ecosystem on the existing requirements files
- A scheduled report of every pin, and a script that moves one
- A reminder in a calendar
- Leave it as it is

## Decision Outcome

Chosen option: "A scheduled report of every pin, and a script that moves
one", because it is the only option that covers every kind of pin, keeps
the seven-day wait for every package through uv's `--exclude-newer`, and
keeps the universal resolution, while still telling the maintainer
without anyone having to look; the script makes each move the same as the
README's procedure, every time. The report runs monthly, and its run
fails when a pin is behind, so GitHub's notice of a failed run tells the
maintainer, with no write permission (spec 0006, R2). GitHub sends that
notice to whoever created the workflow, last changed its schedule, or
enabled it again after it was disabled, and only if they have
notifications for Actions switched on (spec 0006, Design).

### Consequences

- Good, because one report covers all eleven pins, from each one's
  source of record.
- Good, because a move can't skip a step, or take a release or a
  dependency that isn't past the wait.
- Bad, because a person still opens each move's pull request, where
  Dependabot would open it for the Python tools.
- Bad, because we write, test and keep up two scripts and a workflow.
- Bad, because Dependabot's security updates, switched on for the
  repository, can still open a pull request on the requirements,
  regenerated with pip-compile; such a pull request is closed and the
  move made with the script (spec 0006, R6).

### Confirmation

`.github/dependabot.yml` has no entry for `.github/scan/`; adding one
needs an ADR superseding this one, and no pull request from Dependabot
on `.github/scan/requirements/` is merged. The report's workflow runs on its
schedule, and `.github/scan/README.md`'s "Moving a pin" names the
script.

## Pros and Cons of the Options

### Dependabot's `pip` ecosystem on the requirements folder

Read in Dependabot's source (`dependabot/dependabot-core`, `python/`, at
commit `788a977`) and GitHub's documentation (`github/docs` at
`732b1d0`), 2026-12-08, and seen in Dependabot's security update #16
(`b640d54`, merged 2026-12-07), which regenerated
`.github/scan/requirements/checkov.txt` with pip-compile:

- Good, because it pairs each `<tool>.txt` with its `<tool>.in` by name,
  keeps `--generate-hashes` and `--no-header`, and opens the pull
  request itself.
- Good, because by default its version updates move only what the `.in`
  names, the tool, so it can't override the tool's own pins (ADR 0018).
- Bad, because it regenerates with pip-compile, which has no
  `--exclude-newer`: `cooldown` holds back only the tool's own new
  release, so the tool's dependencies can be released the same day.
- Bad, because pip-compile has no `--universal`: it resolves for one
  Python version and platform, so lines for other platforms change
  under every update. #16 did this: it dropped
  `pywin32==312 ; sys_platform == 'win32'`, made `pycparser==3.12`
  unconditional, and rewrote the `# via` lines that name `checkov.in`.
- Bad, because it can't read `tools.env`, the gitleaks action or the
  rules commit, so it covers five pins of eleven.

### Dependabot's `uv` ecosystem on the existing requirements files

Read in the same source (`uv/lib/dependabot/uv/`, at commit `788a977`),
2026-12-08:

- Good, because it works on our `.in` and `.txt` pairs as they are:
  `file_fetcher.rb` accepts a `requirements.in`,
  `requirements_file_matcher.rb` pairs `X.txt` with `X.in`, and
  `file_updater/compile_file_updater.rb` regenerates the file with `uv
  pip compile`, the tool the README uses, opening the pull request
  itself.
- Good, because it keeps `--generate-hashes` when the file holds hashes,
  as ours do.
- Bad, because it adds `--universal` (and a Python version) only when
  the file's own content records them, and ours, written with
  `--no-header`, record neither, so universal resolution would be lost
  without a word.
- Bad, because nothing under `uv/lib` sets `--exclude-newer`, and
  `cooldown` holds back only the tool being updated, so the tool's
  dependencies can be released the same day.
- Bad, because it can't read `tools.env`, the gitleaks action or the
  rules commit, so it covers five pins of eleven.
- A variant, moving each tool to a project with a `uv.lock`, would
  change every install (`.github/scripts/install-scanner.sh` and the
  local scan) and still cover only the Python pins.

### A scheduled report of every pin, and a script that moves one

- Good, because it covers every kind of pin.
- Good, because uv keeps the wait and the universal resolution.
- Bad, because a person opens each move.

### A reminder in a calendar

- Good, because it takes almost no work.
- Bad, because it says nothing about which pins are behind, lives
  outside the repository, and leaves the move to a person's care.

### Leave it as it is

- Good, because it takes no work.
- Bad, because the pins fall further behind, as they have since
  2026-11-01.

## More Information

Spec 0006 (TODO.md, T50). Look at this again if Dependabot gains an
equivalent of `--exclude-newer` for every package it resolves, or reads
release files pinned by checksum.
