# Spec 0010: Check a fork's pull request by bringing it in, and keep the required checks in step

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-07 (TODO.md, T3, from #3);
  taken up 2026-12-09.
- **Decisions:**
  - By the maintainer, 2026-12-09: a maintainer brings a fork's pull
    request in, rather than the checks running on it, or with
    `pull_request_target`, or forks' pull requests being turned away
    (ADR 0020).
  - By Claude, 2026-12-09, open to review:
    - The author of a fork's change is credited by keeping their commits
      unchanged on the branch, by their GitHub username in the new pull
      request's description and in its CHANGELOG.md entry, and by a
      `Co-authored-by:` line in the squash message using only the
      address GitHub gives them for this (`<id>+<username>@users.noreply.github.com`),
      never another email address (CLAUDE.md, "Treat the repository as
      public").
    - The ruleset's required checks are kept in step with
      `docs/08-making-changes.md` §2.4 by a read-only script, run at the
      start of every pull request beside `scripts/check-claude-setup.py`,
      rather than by a step someone has to remember (CLAUDE.md, "A check
      is code").
    - This spec and spec 0009 (the security policy) are separate specs,
      since they share no file or rule, though they merge in one pull
      request of specs and ADRs.

## Problem

A pull request from a fork gets no checks, since every check runs on a
push to this repository, and the ruleset on `main` blocks its merge
until its ten required checks pass (TODO.md, T3). Nothing tells a
contributor or a maintainer what happens to one. Separately, a check
made required must be added to the ruleset by hand, as a setting, when
it is added; nothing makes sure it is, or that the ruleset and the list
in `docs/08-making-changes.md` §2.4 agree. On 2026-12-09 they did: the
ruleset requires `gitleaks`, the eight gate jobs of **Security scan**
and `accessibility (gate)` (`gh api
repos/austinareafirewise/website/rulesets/28977416`), the ten §2.4
names.

## Goals

- **G1.** A fork's pull request reaches `main` only by the path every
  other change takes, with every check, after a maintainer has read it.
- **G2.** A contributor knows what will happen to a pull request from a
  fork, and keeps the credit for it.
- **G3.** The ruleset's required checks and §2.4's list can't drift
  apart unnoticed.

## Non-goals

- Running any check on a fork's pull request itself, or any change to a
  workflow's triggers (ADR 0020).
- An automated reviewer (TODO.md, T15).
- Hardening the secrets check against changes made on a branch
  (TODO.md, T31), which follows T3 but is a change of its own.
- Changing the ruleset's settings other than its list of required checks.

## Requirements

- **R1. How a fork's pull request is brought in.**
  `docs/08-making-changes.md` §2 says what a maintainer does with a
  pull request from a fork, as ADR 0020 decides: read every commit
  (changes and messages; a change to a workflow, a check or its scripts
  line by line) before anything else; push the commits, unchanged, to a
  branch named as CLAUDE.md's "Ground rules" say, from GitHub's
  `refs/pull/<n>/head` for the fork's pull request; open a pull request
  from that branch, naming the fork's pull request and its author by
  GitHub username; carry it through its spec or scope, review rounds and
  merge like any other; and close the fork's pull request with a link to
  the new one. The steps that take more than one command are a script
  the section names (CLAUDE.md, "No code in documents"), which refuses
  to push unless the pull request is from a fork and the branch name is
  new.
  - *Check:* read §2's new passage: each step is there, and it points to
    ADR 0020 for why; run the script's tests: it refuses a pull request
    that isn't from a fork, a branch name already on GitHub, and a
    missing or malformed pull request number, each with exit 2 and its
    own message, and with a made-up fork pull request pushes its commits
    unchanged (the same commit IDs) to the new branch. Seen in the
    repository as the pull request that builds it leaves it.
- **R2. The author keeps the credit.** The new pull request's
  description and its CHANGELOG.md entry name the fork's author by
  GitHub username, and its squash message ends with a `Co-authored-by:`
  line for each author of the fork's commits, using only the address
  GitHub gives for this (`<id>+<username>@users.noreply.github.com`),
  never an address from the commits themselves, which may be a personal
  one. The squash message is checked against both rule files before the
  merge, as every squash message is (CLAUDE.md, "Ground rules").
  - *Check:* §2's passage says so; gitleaks, run with both rule files on
    a message ending in a `Co-authored-by:` line of that form, reports
    nothing, and on the same message with a consumer mailbox's address
    reports it (both run in the build, exit codes and output recorded in
    its description). Seen in the repository as the pull request that
    builds it leaves it, and in that description.
- **R3. Contributors are told.** `README.md`, where it says how changes
  are made, tells anyone offering a change from a fork that a maintainer
  brings it in, and that its checks run then; it points to §2 rather than
  restating it.
  - *Check:* read the passage. Seen in the repository as the pull request
    that builds it leaves it.
- **R4. A check made required is added to the ruleset when it is
  added.** CLAUDE.md and `docs/08-making-changes.md` §2.4 say: a pull
  request that adds a check job meant to be required names it in its
  spec or scope and adds it to §2.4's list; once it merges, a maintainer
  adds it to the ruleset's required checks (a setting, recorded in
  CHANGELOG.md as settings are). A check job renamed or removed is
  handled the same way, so the ruleset never waits on a job that no
  longer runs.
  - *Check:* read both passages. Seen in the repository as the pull
    request that builds it leaves it.
- **R5. A script compares the ruleset with §2.4.** A read-only script
  reads the required status checks of every active ruleset on `main`
  through GitHub's API and the list in §2.4, and compares them both
  ways: a check required but not listed, or listed but not required, is
  a difference. It exits 0 only when it has read both and found none, 1
  with each difference named when it finds one, and 2, with its own
  message, when it can't look (no ruleset on `main`, an API error, or
  §2.4's list not found or empty). Every pull request runs it at its
  start, beside `scripts/check-claude-setup.py` (CLAUDE.md, "Nothing
  waits outside the repository"), and a difference is cleared by the
  step R4 names.
  - *Check:* run its tests (Python's standard library, a stand-in for
    `gh`, no network): matching lists (0); a check required and not
    listed, and one listed and not required (1 each, naming it); a
    check listed twice (1); no ruleset, an API failure, and §2.4's list
    missing (2 each, its own message); then the script on the
    maintainer's computer: 0, recorded in the build's description. Seen
    in the repository as the pull request that builds it leaves it,
    and in that description.

## Failure cases

- **F1.** The fork's pull request changes a workflow, a check or its
  scripts. Pushed here, that change judges itself (CLAUDE.md, lesson "A
  branch runs its own copy of the checks"). The maintainer reads such a
  change line by line before pushing, and says in the new pull request's
  description that it changes a check, so its review reads it too.
  Under R1.
  - *Check:* §2's passage names this case and what is done.
- **F2.** The fork's commits hold a secret or personal data. They are
  already public in the fork and in the pull request's ref here, but
  pushing them to a branch puts them in this repository's branches too.
  The maintainer doesn't push them: the fork's pull request is closed
  with a request to remove the data and open a new one, and its
  maintainers are asked, as GitHub allows, to remove the pull request's
  ref. Under R1.
  - *Check:* §2's passage names this case and what is done.
- **F3.** The fork's pull request is from a branch of this repository,
  not a fork. It gets its checks already; the script refuses it (R1's
  check).
- **F4.** A commit's author has no GitHub account, or keeps it private,
  so there is no address GitHub gives for co-authors. The author is
  named in the description and CHANGELOG.md entry only, with no
  `Co-authored-by:` line. Under R2.
  - *Check:* §2's passage names this case.
- **F5.** Two active rulesets target `main`, or the ruleset uses
  conditions R5's script doesn't read. The script reads the required
  checks of every active ruleset that targets the default branch, and
  says it can't look (2) when a ruleset's target can't be told. Under
  R5.
  - *Check:* a test with two rulesets, their checks joined (0 when they
    match §2.4), and one whose target the script can't read (2).
- **F6.** GitHub's API answers without the scope or the access the
  script needs, which `gh` may report as "Not Found (HTTP 404)" (CLAUDE.md,
  lesson on `gh api` and scopes). Any answer other than a ruleset list is
  "can't look" (2), never "no ruleset, nothing to compare". Under R5.
  - *Check:* a test where the stand-in for `gh` answers 404 with a scope
    hint: 2.

## Threat model

Honest mistakes by one or two trusted maintainers: a fork's change
merged without its checks, a check left out of the ruleset, or a
contributor's personal data put in a commit message. And a fork's pull
request that changes a check, whether by mistake or on purpose: since
anyone may open one, a change from outside is read before any check
runs it. Not a maintainer who sets out to bypass the checks: the
ruleset's settings are theirs to change.

## Principles and rules touched

- CLAUDE.md "Ground rules": every change through a pull request, with
  the checks passing on the head commit (R1); "Treat the repository as
  public" (R2's address form, F2).
- "A check that reports success must have looked" and "Compare from both
  sides" (CLAUDE.md, lessons): R5's exit codes, F5, F6.
- "No code in documents": R1's script.
- "Nothing waits outside the repository": R5 runs at the start of every
  pull request.
- None of "How the website is run": nothing on the site changes.

## Design

ADR 0020 records the choice of bringing a fork's pull request in; it
adds to ADR 0013 (every check required before a merge) and ADR 0014
(squash merges, with the message checked first), and changes neither.
R4 adds to ADR 0013's Confirmation, which names the ruleset's required
checks as §2.4 lists them, the step that keeps the two in step. GitHub
keeps a ref, `refs/pull/<n>/head`, in the base repository for each pull
request, a fork's included, so a maintainer can fetch a fork's commits
without adding the fork as a remote; pushing them to a new branch here
keeps their commit IDs, and so their authorship. R5's script reads the
rulesets through `gh api`, as the rest of the repository's scripts do
for GitHub.

## What it relies on

- **GitHub's `refs/pull/<n>/head` for a fork's pull request.** R1
  relies on the base repository holding each pull request's head commits
  under that ref, fetchable by anyone who can read the repository.
  Evidence, 2026-12-09: GitHub's documentation ("Checking out pull
  requests locally"), as known to the author; the build fetches the ref
  of an existing pull request of this repository and records the result,
  and its tests use a made-up one.
- **Who may change a ruleset.** R4 relies on a repository admin being
  able to edit the repository's rulesets. Evidence, 2026-12-09: the
  maintainer's access to the repository is admin (`gh api
  repos/austinareafirewise/website --jq .permissions` gave `"admin":true`),
  the ruleset `main` (id 28977416) is the repository's own, and GitHub's
  documentation gives admins of a repository the managing of its
  rulesets ("About rulesets"), as known to the author; the build confirms
  the maintainer can edit it, and if only an organization owner can,
  TODO.md's T3 row keeps its "Org owner" need.
- **GitHub's address for co-authors.** R2 relies on GitHub crediting a
  `Co-authored-by:` line that uses `<id>+<username>@users.noreply.github.com`
  to that account. Evidence, 2026-12-09: GitHub's documentation
  ("Creating a commit with multiple authors"), as known to the author;
  the build reads it again and records the date.
- **The rulesets API.** R5 relies on `GET
  repos/<owner>/<repo>/rulesets` listing the repository's rulesets and
  `GET repos/<owner>/<repo>/rulesets/<id>` giving each one's target,
  enforcement and `required_status_checks` rule with each check's
  `context`. Evidence, 2026-12-09: both run with `gh` on this
  repository, answering ruleset 28977416 (`main`, `active`) with ten
  contexts, the §2.4 names.

## Files and documents affected

- New: the script R1 names, and the script R5 names, each with tests
  (under `scripts/`, with their tests in `scripts/tests/`).
- Changed: `docs/08-making-changes.md` §2 (R1, R2, F1, F2, F4) and §2.4
  (R4); `README.md` (R3); CLAUDE.md "Ground rules" or "Tracking work",
  where the start of every pull request is described (R4, R5); TODO.md (T3 removed; T15's and T31's text, which name T3,
  checked); CHANGELOG.md; this spec's status line and
  `docs/specs/README.md`; ADR 0020's status is set by this spec's own
  pull request.
- Searched, changed only if they say how a pull request is checked or
  what starts every pull request: `docs/README.md`,
  `.github/pull_request_template.md`, `docs/claude-code-setup.md`
  ("Keeping this record right"), `.github/scan/README.md`, spec 0003.

## Test plan

- R1, R5: each script's tests, each failing case seen to fail for its
  own reason, by exit code and output; R5's script on the maintainer's
  computer.
- R2: gitleaks on the two messages R2's check names.
- R1, R3, R4, F1, F2, F4: read each passage named.

## Rollout and rollback

No site publish, no AWS. No setting changes with the build: the ruleset
already lists the ten checks §2.4 names. Undone by reverting the pull
request; a fork's pull request already brought in stays a pull request
of this repository either way.

## Open questions

None.

## Follow-ups

- T15: an automated review, which depends on this decision.
- T31: hardening the secrets check against changes made on a branch.
