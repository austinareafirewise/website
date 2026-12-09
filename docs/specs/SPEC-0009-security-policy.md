# Spec 0009: Say how to report a weakness, in a security policy

- **Status:** draft
- **Asked for by:** the maintainer, 2026-12-07 (TODO.md, T64, from
  GitHub's community profile for the repository); taken up 2026-12-09.
- **Decisions:**
  - By the maintainer, 2026-12-09, answering the questions the draft
    left open:
    - Volunteers aim to give a first answer to a report within 7 days,
      and promise no date for a fix.
    - Testing in good faith is welcome within limits: no denial of
      service, no automated scanning that loads the site, no social
      engineering, no reading or changing anyone else's data, and
      stopping and reporting as soon as any such data is reached. Anyone
      who keeps to them and reports privately is not pursued.
  - By Claude, 2026-12-09, open to review:
    - The policy is one file, `SECURITY.md`, at the top of the
      repository, where GitHub looks for it first and where a reader of
      the repository's front page sees it beside `README.md`.
    - This spec and spec 0010 (how pull requests from forks are checked)
      are separate specs, since they share no file or rule, though they
      merge in one pull request of specs and ADRs.

## Problem

The repository has no security policy. GitHub's private vulnerability
reporting was turned on by the maintainer on 2026-12-07 (CHANGELOG.md),
but nothing in the repository says to use it, so someone who finds a
weakness in the site, its API or the admin pages has no way to know that
an issue, which is public, is the wrong place, how soon to expect an
answer, or what testing is welcome. GitHub's community profile for the
repository lists the policy as missing. CLAUDE.md keeps the details of a
weakness that isn't fixed out of everything public ("Tracking work", "A
weakness that isn't fixed"); a report in a public issue would undo that
before anyone could act.

## Goals

- **G1.** Someone who finds a weakness knows to report it privately,
  through GitHub, and never in an issue, a pull request or a discussion.
- **G2.** They know what is in scope, what testing is welcome and what
  isn't, how soon they can expect a first answer, and that there is no
  bounty.

## Non-goals

- Issue templates and their link to private reporting (TODO.md, T68,
  which depends on this spec's build).
- Any change to the site, its API, AWS or a GitHub setting: private
  vulnerability reporting is already on.
- A disclosure timeline, CVE handling or a bounty.

## Requirements

- **R1. The policy.** `SECURITY.md` at the top of the repository says, in
  plain language:
  - to report a weakness only through GitHub's private vulnerability
    reporting (the repository's **Security** tab, **Report a
    vulnerability**), with a link to it, and never in an issue, a pull
    request, a discussion or any other public place;
  - what to include: what was found, where, how to see it again, and its
    likely effect;
  - what is in scope: the website at austinareafirewise.org, its API, the
    admin pages, and the code and configuration in this repository; and
    what isn't: services the Alliance doesn't run (AWS's, GitHub's,
    Google's and other third parties' own systems, which have their own
    reporting routes), and findings that need a person's own device or
    account to be compromised first;
  - that there is one version, the live site and the `main` branch, and
    no older version is supported;
  - the testing welcome, as the maintainer decided (Decisions): in good
    faith, without denial of service, automated scanning that loads the
    site, social engineering, or reading or changing anyone else's data;
    stopping and reporting at once on reaching any such data; and that
    someone who keeps to these limits and reports privately won't be
    pursued for it;
  - that volunteers run the site, aim to give a first answer within 7
    days, promise no date for a fix, and keep the reporter told of
    progress through the private report;
  - that there is no bounty or payment.
  - *Check:* read `SECURITY.md`: each point above is there, and nothing
    in it contradicts CLAUDE.md, TODO.md or the other documents; its
    link goes to the repository's private reporting page. Seen in the
    repository as the pull request that builds it leaves it.
- **R2. Nothing in the policy describes a weakness.** `SECURITY.md`
  names no weakness, fixed or not, and holds no personal data: no
  maintainer's name, email address or phone number. The private report
  on GitHub is the only contact.
  - *Check:* read it, and search it for `@` and for each maintainer's
    name as CLAUDE.md lists them: none found. Seen in the repository as
    the pull request that builds it leaves it.
- **R3. The documents point to it.** `README.md`, where it tells a
  reader how changes are made, and `docs/08-making-changes.md` §2, say
  that a weakness is reported as `SECURITY.md` says, not in an issue or
  a pull request; CLAUDE.md's rule on a weakness that isn't fixed
  ("Tracking work") names `SECURITY.md` as how one reaches the
  maintainer from outside. Each points to the policy rather than
  restating it.
  - *Check:* read the three passages: each names `SECURITY.md` and none
    restates its scope, limits or timing. Seen in the repository as the
    pull request that builds it leaves it.

## Failure cases

- **F1.** Private vulnerability reporting is off when someone follows the
  policy, so the **Report a vulnerability** button isn't there and the
  policy sends them nowhere. The setting is checked before the build
  merges, and `docs/08-making-changes.md` §2.4, which lists the GitHub
  settings a maintainer applies, names it, so a new maintainer turns it
  on. Under R1.
  - *Check:* `gh api repos/austinareafirewise/website/private-vulnerability-reporting`
    answers `{"enabled":true}` (it did on 2026-12-09), run again in the
    build and its answer recorded in its description; §2.4 names the
    setting. Seen in the repository as the pull request that builds it
    leaves it, and in that description.
- **F2.** A report arrives in a public issue anyway. The policy can't
  prevent it; the maintainer handles it as CLAUDE.md's rule on a
  weakness that isn't fixed says, and `docs/05-runbook.md` says what to
  do: hide or delete the issue's text where GitHub allows, and carry on
  through a private report or advisory. Under R3.
  - *Check:* read the runbook's passage: it says what to do and points
    to CLAUDE.md's rule rather than restating it. Seen in the repository
    as the pull request that builds it leaves it.

## Threat model

Honest mistakes by well-meaning people: a visitor or volunteer who finds
a weakness and reports it in public, or tests the live site in a way
that harms it or others' data, because nothing told them otherwise. Not
an attacker, whom a policy doesn't stop.

## Principles and rules touched

- "Treat the repository as public" and "A weakness that isn't fixed"
  (CLAUDE.md): R1 sends reports to a private route, R2 keeps the policy
  free of weaknesses and personal data, R3 links the rule to the policy.
- "Keeping the documents right": R3 points to the policy rather than
  restating it.
- None of "How the website is run": nothing on the site changes.

## Design

One Markdown file at the top of the repository, which GitHub shows as
the repository's security policy and links from its **Security** tab
and from the page for a new issue. No ADR: a choice inside one change
that nothing else depends on (CLAUDE.md, "When one is needed").

## What it relies on

- **GitHub's private vulnerability reporting, and where GitHub reads a
  security policy.** R1 relies on reports sent this way reaching only
  the repository's admins and the reporter, and on GitHub finding
  `SECURITY.md` at the top of the repository (it also looks in `.github/`
  and `docs/`). Evidence, 2026-12-09: the setting turned on and recorded
  on 2026-12-07 (CHANGELOG.md); GitHub's documentation of security
  policies and private vulnerability reporting
  (docs.github.com, "Adding a security policy to your repository" and
  "Privately reporting a security vulnerability"), as known to the
  author; the build reads both pages again and records the date (F1's
  check covers the setting).

## Files and documents affected

- New: `SECURITY.md`.
- Changed: `README.md` (R3), `docs/08-making-changes.md` §2 (R3) and
  §2.4 (F1), CLAUDE.md "Tracking work" (R3), `docs/05-runbook.md` (F2),
  TODO.md (T64 removed; T68's text, which names T64, checked),
  CHANGELOG.md, and this spec's status line and `docs/specs/README.md`
  (to *implemented*).
- Searched, changed only if they say how a weakness is reported:
  `docs/README.md`, `.github/pull_request_template.md`,
  `docs/reviewing/`.

## Test plan

- R1, R2: read the file against each point; the searches in R2's check,
  each run first on a line known to match, so "nothing found" is seen to
  mean nothing.
- R3, F2: read each passage named.
- F1: the setting read through GitHub's API, its answer recorded.

## Rollout and rollback

No site publish, no AWS, no setting changed (private reporting is already
on). Undone by reverting the pull request; a report already sent stays
with GitHub either way.

## Open questions

None.

## Follow-ups

- T68: issue templates, linking to private reporting.
