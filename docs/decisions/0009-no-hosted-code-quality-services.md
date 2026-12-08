---
status: proposed
date: 2026-12-08
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Use pinned tools in our own Actions, not hosted code-quality or coverage services

## Context and Problem Statement

Hosted services offer code-quality review and coverage reports for a
repository on GitHub: Code Climate, Codacy, Scrutinizer, Hound, Codecov,
Coveralls and the like. Each is installed as a GitHub App or fed by an
upload from CI, and reports on pull requests. This repository already
runs its checks in its own GitHub Actions, with every tool pinned by
version and SHA-256 (CLAUDE.md, "GitHub and GitHub Actions"), and has an
item to run the scripts' tests, and then coverage, there too (TODO.md,
T93). The question comes up again whenever a check is missing: should we
use a hosted service for code quality or coverage?

## Decision Drivers

- Our code, and the repository's access, stay with us and GitHub: each
  such service has the code, or reports built from it, uploaded to or
  read by its own servers, through broad access to the repository, and
  some keep copies (More Information).
- A check must be pinned, and shown to have looked (CLAUDE.md, "A check
  that reports success must have looked").
- No duplicate checks: the security scan already runs linters and
  static analysis (`.github/workflows/security-scan.yml`).
- Exceptions live in one visible place, in the repository (CLAUDE.md,
  "Exceptions in one visible place").
- Little to maintain, for a volunteer site.

## Considered Options

- Hosted code-quality and coverage services
- Pinned tools run in our own GitHub Actions

## Decision Outcome

Chosen option: "Pinned tools run in our own GitHub Actions", because it
keeps the code and the repository's access with us and GitHub, lets each
tool be pinned and its run be checked for having looked, keeps every
exception in the repository, and avoids a service that repeats much of
what the security scan runs; coverage, when there are tests to measure,
comes the same way (T93).

### Consequences

- Good, because no other service holds our code or access to the
  repository.
- Good, because each tool's version, rules and exceptions are in the
  repository, reviewed like any other change.
- Bad, because we build and keep up what a service would give: running
  coverage, reporting it, and any trend over time.
- Bad, because a service's dashboards and pull request comments aren't
  available.
- Bad, because we have no complexity or duplication metrics, and no
  linting of JavaScript, unless we add pinned tools for them.

### Confirmation

No workflow uploads to, and no GitHub App installed on the repository is,
a hosted code-quality or coverage service (an organization owner checks
the installed apps, which only an owner can list); a pull request that adds one
needs an ADR superseding this one. Reviewers treat one added without
that as a should-fix finding (CLAUDE.md, "Recording decisions").

## Pros and Cons of the Options

### Hosted code-quality and coverage services

- Good, because they are quick to start and come with dashboards,
  trends and pull request comments.
- Bad, because the code, or reports built from it, is uploaded to or
  read by another company's servers, through broad access to the
  repository, and some keep copies.
- Bad, because the analysis runs on the service's own versions and
  rules, which can't be pinned or shown to have looked at a given
  change.
- Bad, because their linters and analysis repeat much of what the
  security scan runs, and their exceptions live outside the repository.

### Pinned tools run in our own GitHub Actions

- Good, because the tools are pinned by version and SHA-256, their
  configuration and exceptions are in the repository, and each run is
  checked for having looked.
- Good, because the code goes nowhere it doesn't already go.
- Bad, because the work of adding and keeping up each tool is ours.

## More Information

From TODO.md, T102, at the maintainer's request on 2026-12-08. Codecov,
for one, says it doesn't store source code, except that archived raw
coverage uploads may contain some (archiving can be turned off), and
that code shown in its interface is fetched from the provider when
needed (about.codecov.io/security, read 2026-12-08). Code
scanning that GitHub itself runs, where the code already is, is outside
this decision. Look at it again if a service can be run from a pinned
release inside our own Actions, keeping the code and access with us.
