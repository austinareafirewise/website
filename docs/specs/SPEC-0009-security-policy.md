# Spec 0009: Say how to report a weakness, in a security policy

- **Status:** approved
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
      repository, which GitHub reads when `.github/` holds none (it
      looks in `.github/`, then the top, then `docs/`), and where a
      reader of the repository's front page sees it beside `README.md`.
    - This spec and spec 0010 (how pull requests from forks are checked)
      are separate specs, since they set no rule in common, though they
      merge in one pull request of specs and ADRs.
  - By Claude, 2026-12-09, open to review, answering the builder check
    of this draft (spec 0008, R1):
    - This spec and spec 0010 are built together, in one pull request,
      since both change `README.md`, `docs/08-making-changes.md` §2 and
      §2.4, and CLAUDE.md (CLAUDE.md, "Clear items together"). The line
      F1 adds to §2.4 sits outside the list of required checks that spec
      0010's script reads.
    - The Alliance's own configuration of the AWS services the site uses
      (its API, its sign-in and its upload storage) is in scope; AWS's
      platform itself is not. The policy names them in general terms,
      not by address.
    - The link to private reporting is the absolute address of the
      repository's **Security and quality** tab (so named on GitHub.com
      since GitHub renamed its **Security** tab),
      `https://github.com/austinareafirewise/website/security`, where
      GitHub's documentation puts the **Report a vulnerability** button.
      Until round 1 of #39 it was the address of the report form itself
      (`…/security/advisories/new`), which GitHub's documentation doesn't
      give and which, run without signing in, sends to the sign-in page;
      the tab's address is documented and opens for anyone.
    - F2's steps are named in the spec, and what GitHub does with a
      deleted or edited issue is a relies-on entry, confirmed from
      GitHub's documentation at the build.
    - §2.4 names the setting and the one command that reads it; its menu
      path is confirmed at the build.
  - 2026-12-09, in the pull request of spec 0012 (ADR 0022): R2 points
    to spec 0012, whose first sort may move the CLAUDE.md text it names
    to the repository's file CLAUDE.md imports. No requirement here is
    added, removed or altered, so the status stays *approved*.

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
    reporting (the repository's **Security and quality** tab, found
    under the "…" menu when the window is narrow, then **Report a
    vulnerability**), with a link to
    `https://github.com/austinareafirewise/website/security`,
    and never in an issue, a pull request, a discussion or any other
    public place;
  - what to include: what was found, where, how to see it again, and its
    likely effect;
  - what is in scope: the website at austinareafirewise.org, its API, the
    admin pages and their sign-in, the Alliance's own configuration of
    the AWS services the site uses (named in general terms, never by
    address), and the code and configuration in this repository; and
    what isn't: the platforms of services the Alliance doesn't run
    (AWS's, GitHub's, Google's and other third parties' own systems,
    which have their own reporting routes), and findings that need a
    person's own device or account to be compromised first;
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
    link is the address above, and opening it shows the **Security and
    quality** tab
    with GitHub's **Report a vulnerability** button. Seen in the
    repository as the pull request that builds it leaves it.
- **R2. Nothing in the policy describes a weakness.** `SECURITY.md`
  names no weakness, fixed or not, and holds no personal data: no
  maintainer's name, email address or phone number. The private report
  on GitHub is the only contact.
  Once spec 0012 is built, the CLAUDE.md text this names may be in
  `docs/this-repository.md`, which CLAUDE.md imports; "CLAUDE.md" here
  means either file (spec 0012, R4).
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
  on: the setting's name, where it is in the repository's settings (the
  menu path confirmed at the build), and the one command that reads it,
  `gh api repos/austinareafirewise/website/private-vulnerability-reporting`,
  which answers `{"enabled":true}` when it is on. That line sits outside
  §2.4's list of required checks (spec 0010, R5). Under R1.
  - *Check:* the command answers `{"enabled":true}` (it did on
    2026-12-09), run again in the build and its answer recorded in its
    description; §2.4 names the setting, its menu path and the command,
    outside the list of required checks. Seen in the repository as the
    pull request that builds it leaves it, and in that description.
- **F2.** A report arrives in a public issue anyway. The policy can't
  prevent it; the maintainer handles it as CLAUDE.md's rule on a
  weakness that isn't fixed says, and `docs/05-runbook.md` gives the
  steps: delete the issue, as a repository admin can where the
  organization allows it; where it isn't deleted, edit its text out and delete the edit history's earlier
  revisions, and, since editing can't clean a title (the old one stays
  in the issue's timeline), ask the organization owner to allow
  deleting issues, or GitHub Support, when the title holds the report;
  lock it; and carry on privately, through a draft security
  advisory or by asking the reporter to report it privately. It also
  says that notifications GitHub has already sent, by email among
  others, can't be recalled. Under R3.
  - *Check:* read the runbook's passage: it gives each step above, the
    title's case included, and the note on notifications, and points to CLAUDE.md's rule rather
    than restating it. Seen in the repository as the pull request that
    builds it leaves it.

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
the repository's security policy and links from its **Security and
quality** tab
and from the page for a new issue. No ADR: a choice inside one change
that nothing else depends on (CLAUDE.md, "When one is needed").

## What it relies on

- **GitHub's private vulnerability reporting, and where GitHub reads a
  security policy.** R1 relies on reports sent this way reaching only
  the repository's admins and security managers, and the reporter, and on GitHub finding
  `SECURITY.md` at the top of the repository while `.github/` holds
  none (it also looks in `docs/`). Evidence, 2026-12-09: the setting turned on and recorded
  on 2026-12-07 (CHANGELOG.md); GitHub's documentation of security
  policies and private vulnerability reporting, read in GitHub's documentation source (`github/docs` at commit 0e09ac7d98, read 2026-12-09):
  `creating-a-default-community-health-file.md` lists where GitHub looks
  for such a file, in order of precedence (the `.github` folder, the
  root, the `docs` folder);
  `report-privately.md` says anyone can report privately where the
  feature is enabled; and the notifications text it includes says
  GitHub notifies "repository administrators and security managers"
  of a report (F1's check covers the setting).
- **The private reporting page's address.** R1 relies on
  `https://github.com/<owner>/<repo>/security`, the **Security and
  quality** tab,
  offering **Report a vulnerability** where the feature is on. Evidence:
  GitHub's documentation source (`github/docs` at commit 0e09ac7d98, read 2026-12-09), the steps for reporting that `report-privately.md` includes
  (open the repository, its tab named by the variable
  `prodname_security_and_quality_tab`, then "Click **Report a
  vulnerability**"). That variable (`data/variables/product.yml`) reads
  "Security and quality" where the feature `security-and-quality-tab`
  is on, and `data/features/security-and-quality-tab.yml` turns it on
  for GitHub.com (`fpt: '*'`), "renaming the Security tab"; the page as
  docs.github.com renders it (`/api/article/body`, fetched 2026-12-09)
  reads "click the … **Security and quality** tab" and, where it can't
  be seen, to select the "…" menu. Run without signing in on
  2026-12-09, `curl` gave HTTP 200 for this repository's tab, its page
  labelled "Security and quality".
- **Where the setting is, and how it is read.** F1 relies on the
  repository's settings holding a switch for private vulnerability
  reporting and on the API answering whether it is on. Evidence,
  2026-12-09: the command in F1 answered `{"enabled":true}`; the menu
  path is from GitHub's documentation source (`github/docs` at commit 0e09ac7d98, read 2026-12-09), `configure-for-a-repository.md`: the
  repository's **Settings**, the **Advanced Security** item of its
  sidebar, then **Enable** beside "Private vulnerability reporting"; it
  says owners and admins may set it.
- **What GitHub keeps of an issue.** F2 relies on a repository admin
  being able to delete an issue, on an issue's edit history keeping
  earlier text until each revision is deleted, on an issue being
  lockable, on an issue's old title staying in its timeline, and on
  notifications already sent staying sent. Evidence:
  GitHub's documentation source (`github/docs` at commit 0e09ac7d98, read 2026-12-09): `deleting-an-issue.md` says only admins or owners can
  delete an issue in an organization's repository, and only once an
  organization owner has enabled deleting issues for its repositories
  (the organization's setting reads `null` to the maintainer's token,
  so whether it is on isn't shown); `tracking-changes-in-a-comment.md`
  says anyone with read access can view a comment's edit history, and
  that anyone with write access can delete a revision from it;
  `locking-conversations.md` describes **Lock conversation**; and none
  of these pages describes recalling a notification already sent.
  GitHub's REST description (`github/rest-api-description` at commit
  9fa2dcfc65, read 2026-12-09) defines `renamed-issue-event`, which
  requires `rename` with `from` and `to`, and its issue-event and
  timeline paths answer GET only: nothing deletes an event, so a
  renamed issue's old title stays readable. The runbook therefore gives deleting the issue as the first step only
  where the organization allows it, and editing the text and deleting
  each revision otherwise.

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
