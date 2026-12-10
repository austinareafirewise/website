# Spec 0010: Check a fork's pull request by bringing it in, and keep the required checks in step

- **Status:** approved
- **Asked for by:** the maintainer, 2026-12-07 (TODO.md, T3, from #3);
  taken up 2026-12-09.
- **Decisions:**
  - By the maintainer, 2026-12-09: a maintainer brings a fork's pull
    request in, rather than the checks running on it, or with
    `pull_request_target`, or forks' pull requests being turned away
    (ADR 0020).
  - By Claude, 2026-12-09, open to review:
    - The ruleset's required checks are kept in step with
      `docs/08-making-changes.md` §2.4 by a read-only script, run at the
      start of every pull request beside `scripts/check-claude-setup.py`,
      rather than by a step someone has to remember (CLAUDE.md, "A check
      is code").
    - This spec and spec 0009 (the security policy) are separate specs,
      since they set no rule in common, though they merge in one pull
      request of specs and ADRs.
  - By the maintainer, 2026-12-09, after the builder check of this draft
    (spec 0008, R1):
    - The author of a fork's change is credited by their GitHub username
      only, in the new pull request's description and its CHANGELOG.md
      entry. The squash message carries no `Co-authored-by:` line, so no
      text we write names an address of theirs, GitHub's or their own,
      and `.gitleaks.toml` is unchanged. Their commits are pushed
      unchanged, so they keep their authorship: the name and address git
      recorded for each commit are already in this repository under the
      fork's pull request ref, and stay under the new pull request's ref
      after its branch is deleted at the merge. Until this answer the draft credited them with a
      `Co-authored-by:` line using GitHub's address for them; the
      builder check found that three such lines in one message trip the
      `email-address-list` rule in `.gitleaks.toml` (exit 3; one line
      doesn't).
    - R5's script, comparing the ruleset with §2.4, is kept.
    - Whether a squash merge adds an author's address (F8) is settled
      by a test before the rest of the build: a squash merge, with our
      own subject and message, of a pull request whose commits are by a
      second account, in a throwaway repository. If GitHub adds an
      address to the message or takes the squash commit's author from
      those commits, the build stops, and a step before the merge is
      settled in an amendment of this spec, through a pull request of
      specs and ADRs.
  - By Claude, 2026-12-09, open to review, answering the same builder
    check:
    - R1's script takes the fork's pull request number, the head commit
      the maintainer read, and the new branch's name; it refuses when the
      pull request's head has moved since, or the name breaks CLAUDE.md's
      naming rule. It fetches, pushes and prints each commit's author's
      GitHub username, and nothing more: the new pull request is opened
      with `gh pr create`, and the fork's is closed after the merge.
    - §2.4's required checks become a list of one name per line, which
      R5's script finds by its heading.
    - R5's script reads the rules GitHub applies to `main`, from every
      ruleset at once, and classic branch protection as well; it
      compares names as sets, so order doesn't matter, and reports a
      name listed twice in §2.4, or a check required from an app other
      than GitHub Actions, as a difference.
    - R5's exit 2 stops the session, which tells the maintainer, as
      `scripts/check-claude-setup.py`'s does; its exit 1 is cleared by
      the ruleset or §2.4 being put right before the pull request's own
      work.
  - By Claude, 2026-12-09, open to review, answering review round 5:
    - R5's script is run at a pull request's start by a maintainer who
      is a repository admin, since reading classic protection needs the
      Administration permission; a refusal of that read says it needs a
      repository admin's token (2), and a maintainer who isn't an admin
      asks one to run it (F10).
    - R1's script gives any failure of `gh` or `git` its own exit, 3,
      apart from its refusals (2); a failed author lookup after the push
      is reported as that failure, never as "has none", and names the
      branch pushed (F11).
  - By the maintainer, 2026-12-09, answering review round 6: a fork's
    change that needs a spec waits, its pull request open and nothing
    of it pushed here, until a spec pull request, written by a
    maintainer, merges (CLAUDE.md, "Specifying a change").
  - By Claude, 2026-12-09, open to review, answering review round 6:
    in a brought-in pull request, which starts with the fork's commits,
    anything waiting under CLAUDE.md's "Nothing waits outside the
    repository" goes in as the first commit of ours, after the fork's.
  - 2026-12-09, in the pull request of spec 0012 (ADR 0022): R1, R4 and
    F9 point to spec 0012, whose first sort may move the CLAUDE.md text
    they name to the repository's file CLAUDE.md imports. No requirement
    here is added, removed or altered, so the status stays *approved*.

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
  line by line) before anything else, noting the head commit read; if
  the change needs a spec, wait, nothing pushed, until a spec pull
  request written by a maintainer merges; run
  the script below; open a pull request from the new branch with `gh pr
  create`, naming the fork's pull request and its author by GitHub
  username; carry it through its spec or scope, review rounds and merge
  like any other, its first commit of ours bringing in anything
  waiting (CLAUDE.md, "Nothing waits outside the repository"); and, once it merges, close the fork's pull request
  with a link to the new one. The script (CLAUDE.md, "No code in
  documents") takes the fork's pull request number, the head commit the
  maintainer read, and the new branch's name. It refuses, with exit 2
  and its own message, before pushing anything: a pull request that
  isn't from a fork; one whose head on GitHub isn't the commit given
  (pushed to since it was read); a branch name that breaks CLAUDE.md's
  naming rule (`<github-username>/<type>/<YYYY-MM-DD>-<description>`,
  `<type>` one of those listed there) or is already on GitHub; and a
  missing or malformed argument. Otherwise it fetches
  `refs/pull/<n>/head`, refuses (2, pushing nothing) if the commit
  fetched isn't the one given, since the pull request was pushed to
  between its check and the fetch (F7), and pushes the commit given, by
  its ID (`<sha>:refs/heads/<branch>`), so only the commits read reach
  the new branch, unchanged; then it prints each commit's author's GitHub username (the commits
  API's `author.login`), or says that a commit has none (F4). Any
  failure of `gh` or `git` exits 3 with its own message, never 0 or 2
  (F11).
  Once spec 0012 is built, the CLAUDE.md text this names may be in
  `docs/this-repository.md`, which CLAUDE.md imports; "CLAUDE.md" here
  means either file (spec 0012, R4).
  - *Check:* read §2's new passage: each step is there, in that order,
    the wait for a spec and the first commit of ours included, and it
    points to ADR 0020 for why; run the script's tests (Python's standard library,
    stand-ins for `git` and `gh`, no network): it refuses each case
    above with exit 2 and its own message, pushing nothing, and a head
    that moves between its check on GitHub and the fetch the same way;
    and with a
    made-up fork pull request it pushes its commits unchanged (the same
    commit IDs) to the new branch, exits 0, and prints each author's
    username, or that a commit has none; an API error before the push
    exits 3, pushing nothing, and a failed author lookup after the push
    exits 3, naming the branch pushed and saying no commit "has none"
    (F11). Seen in the repository as the
    pull request that builds it leaves it.
- **R2. The author keeps the credit.** The new pull request's
  description and its CHANGELOG.md entry name the fork's author, or
  authors, by GitHub username. The squash message, written and checked
  as every squash message is (CLAUDE.md, "Ground rules"), has no
  `Co-authored-by:` line, and none of these texts we write (the
  description, the CHANGELOG.md entry and the squash message) names an
  author's email address. The commits themselves, pushed unchanged
  (R1), carry the name and address git recorded for them; those are
  already in this repository under the fork's pull request ref
  (`refs/pull/<n>/head`), and stay under the new pull request's ref
  after its branch is deleted (on 2026-12-09, `git ls-remote origin
  'refs/pull/38/*'` still listed `refs/pull/38/head`, though #38's
  branch was deleted at its merge).
  - *Check:* §2's passage says so, both what we write and what the
    commits carry. Seen in the repository as the pull
    request that builds it leaves it.
- **R3. Contributors are told.** `README.md`, where it says how changes
  are made, tells anyone offering a change from a fork that a maintainer
  brings it in, that its checks run then, and that a change needing a
  spec waits until a maintainer's spec for it merges; it points to §2
  rather than restating it.
  - *Check:* read the passage: both points are there. Seen in the repository as the pull request
    that builds it leaves it.
- **R4. The ruleset follows §2.4's list of required checks.** CLAUDE.md
  and `docs/08-making-changes.md` §2.4 say: a pull request that adds,
  renames or removes a check job meant to be required names it in its
  spec or scope and changes §2.4's list to match. A maintainer changes
  the ruleset's required checks to match too (a setting, recorded in
  CHANGELOG.md as settings are): for a check added, once its pull
  request merges; for a check renamed or removed, just before its pull
  request merges, once every other check has passed on its head commit,
  since the ruleset would otherwise hold that merge waiting for a check
  that no longer runs (F9). Other open branches then merge `main` in, so
  their own checks and §2.4 match the ruleset.
  Once spec 0012 is built, the CLAUDE.md text this names may be in
  `docs/this-repository.md`, which CLAUDE.md imports; "CLAUDE.md" here
  means either file (spec 0012, R4).
  - *Check:* read both passages. Seen in the repository as the pull
    request that builds it leaves it.
- **R5. A script compares the ruleset with §2.4.** §2.4 lists the
  required checks one name per line, under a heading of its own. A
  read-only script reads the required status checks GitHub applies to
  `main`, from every ruleset at once (`GET
  repos/<owner>/<repo>/rules/branches/main`, every page of it), and the branch's classic
  protection, and the list in §2.4, and compares the names as sets, both
  ways. A difference is: a check required but not listed, or listed but
  not required; a name listed twice in §2.4; a required check whose app
  isn't GitHub Actions (`integration_id` other than 15368, or none,
  which lets any source meet the check); and any
  check classic protection requires, which §2.4 doesn't record. It exits
  0 only when it has read all three and found none; 1 with each
  difference named when it finds one; and 2, with its own message, when
  it can't look: an API error, an answer that isn't the list it asked
  for, classic protection (`GET
  repos/<owner>/<repo>/branches/main/protection`) answering anything but
  a 404 saying "Branch not protected" (no checks) or a protection
  object (one without `required_status_checks` requires no checks; one
  with it names its checks in `checks[].context` and `contexts`), or
  §2.4's list not found or empty. No ruleset requiring checks on `main` is a difference (1):
  everything §2.4 lists is then listed but not required. Every pull
  request's maintainer, a repository admin (F10), runs it at its start, beside `scripts/check-claude-setup.py`
  (CLAUDE.md, "Nothing waits outside the repository", and
  `docs/08-making-changes.md` §2.3, which both describe that start). Exit 2 stops the
  session, which tells the maintainer, before the pull request's own
  work; exit 1 is cleared before that work by the step R4 names, or by
  §2.4 being corrected when it is the list that is wrong, or, on a
  branch that hasn't yet merged in a change R4 made to the ruleset, by
  merging `main` into it (F9).
  - *Check:* run its tests (Python's standard library, a stand-in for
    `gh`, no network): matching lists, in a different order (0); a check
    required and not listed, and one listed and not required (1 each,
    naming it); a name listed twice (1); a check required from another
    app (1); a required check with no `integration_id` (1); the
    status-check rule on the second page of the rules (read: 0 when it
    matches); a check classic protection requires (1); no required checks
    on `main` (1); classic protection's 404 "Branch not protected", and
    classic protection without `required_status_checks` (0 each, with
    the lists matching); an API failure, an unexpected answer, and
    §2.4's list missing or empty (2 each, its own message); classic
    protection refused for lack of access (2, saying it needs a
    repository admin's token, F10); then the
    script on the maintainer's computer: 0, recorded in the build's
    description; and read CLAUDE.md's "Nothing waits outside the
    repository" and `docs/08-making-changes.md` §2.3: each names the
    script beside `scripts/check-claude-setup.py`. Seen in the repository as the pull request that builds
    it leaves it, and in that description.

## Failure cases

- **F1.** The fork's pull request changes a workflow, a check or its
  scripts. Pushed here, that change judges itself (CLAUDE.md, lesson "A
  branch runs its own copy of the checks"). The maintainer reads such a
  change line by line before pushing, and says in the new pull request's
  description that it changes a check, so its review reads it too.
  Under R1.
  - *Check:* §2's passage names this case and what is done.
- **F2.** The fork's commits hold a secret or personal data in what
  they change or in their messages (the name and address git records
  as a commit's author are R2's, not this case's). They are
  already public in the fork and in the pull request's ref here, but
  pushing them to a branch puts them in this repository's branches too.
  The maintainer doesn't push them: the fork's pull request is closed
  with a request to remove the data and open a new one. A secret is
  revoked or rotated first, by whoever holds it; for data that can't be
  revoked or rotated, such as personal data, this repository's
  maintainer asks GitHub Support to remove the pull request's ref, which
  neither the fork's maintainers nor ours can do themselves. Under R1.
  - *Check:* §2's passage names this case and what is done.
- **F3.** The fork's pull request is from a branch of this repository,
  not a fork. It gets its checks already; the script refuses it (R1's
  check).
- **F4.** A commit's author has no GitHub account linked to the commit
  (the commits API's `author.login` is null), so there is no username to
  credit. The script says so for that commit (R1), and the description
  and CHANGELOG.md entry say a contributor without a linked GitHub
  account made it, naming no one: the name and address git records for
  the commit may be personal, and aren't copied into any text we write;
  the commit itself carries them, as R2 says. Under R1 and R2.
  - *Check:* R1's tests (a commit with no `author.login`); §2's passage
    names this case.
- **F5.** Two rulesets require checks on `main`, or one targets it by a
  condition other than the default branch. GitHub's answer of the rules
  that apply to `main` joins them, whatever their conditions, so the
  script reads their checks together, as one set. Under R5.
  - *Check:* a test with two `required_status_checks` rules, their
    checks joined (0 when they match §2.4).
- **F6.** GitHub's API answers without the scope or the access the
  script needs, which `gh` may report as "Not Found (HTTP 404)" (CLAUDE.md,
  lesson on `gh api` and scopes). Any answer other than a ruleset list is
  "can't look" (2), never "no ruleset, nothing to compare". Under R5.
  - *Check:* a test where the stand-in for `gh` answers 404 with a scope
    hint: 2.
- **F7.** The fork's pull request is pushed to after the maintainer read
  it, so the commits fetched aren't those read. The script compares the
  head on GitHub with the commit given before fetching, and the commit
  fetched with it after, refusing (2) either way, and pushes only the
  commit given, by its ID; the maintainer reads the new commits before
  running it again. Under R1.
  - *Check:* R1's tests (a head that isn't the commit given, and one
    that moves between the check and the fetch: 2 each, nothing
    pushed).
- **F8.** GitHub adds `Co-authored-by:` lines of its own to a squash
  message, or records an author's address as the squash commit's author,
  when the pull request's commits are by another account, which would
  put that address on `main` though R2 adds none. Its documentation
  doesn't settle either (What it relies on), so the build's first step
  is the maintainer's test (see the decisions): if GitHub adds an
  address, the build stops until an amendment sets a step before the
  merge. Whatever the test shows, after the merge
  the recorded message and author are compared with the ones checked,
  as after every merge (CLAUDE.md, "Ground rules"); a difference is one
  the maintainer is told of at once, and `main`'s history is rewritten,
  if at all, by a person. Under R2.
  - *Check:* the test's result, with the repository's recorded squash
    commit (message, author and committer, any email shown masked), is
    in the build's state file before any other commit of the build, and
    the build's description quotes it; §2's passage names this case and
    points to the comparison rather than restating it.
- **F9.** A pull request renames or removes a required check job. Its
  head commit never reports the old name, so with the ruleset unchanged
  GitHub holds its merge "waiting for status to be reported"; and once
  the ruleset is changed, other open branches whose own workflows still
  run the old job don't report the new name, and R5 run on them finds
  §2.4 and the ruleset apart. R4 changes the ruleset just before such a
  merge, and those branches merge `main` in, which clears R5's
  difference. Under R4 and R5.
  Once spec 0012 is built, the CLAUDE.md text this names may be in
  `docs/this-repository.md`, which CLAUDE.md imports; "CLAUDE.md" here
  means either file (spec 0012, R4).
  - *Check:* §2.4's passage and CLAUDE.md's name this case and the
    order of its steps.
- **F10.** R5's script is run with a token that isn't a repository
  admin's. Reading classic protection needs the Administration
  permission, so GitHub refuses that read, and the script can't look.
  It exits 2 with a message saying the read needs a repository admin's
  token, apart from its other "can't look" messages; a maintainer who
  isn't an admin asks one to run it, as CLAUDE.md's and §2.3's passages
  on a pull request's start say. Under R5.
  - *Check:* a test where the stand-in for `gh` refuses the protection
    read (403, and 404 without "Branch not protected"): 2, with that
    message; read both passages.
- **F11.** A `gh` or `git` command in R1's script fails: the check that
  the pull request is from a fork, the check of its head or of the
  branch name, the fetch, the push, or the author lookup. Before the
  push nothing is pushed; after it, the branch is on GitHub. The script
  exits 3 with the command's own message (masked as CLAUDE.md's lessons
  say), never treating a failed lookup as a commit with no linked
  account, which would lose its author's credit (F4); after the push it
  names the branch, which the maintainer deletes or keeps while running
  the lookup again. Under R1 and R2.
  - *Check:* R1's tests (an API error before the push: 3, nothing
    pushed; a failed lookup after the push: 3, the branch named, no
    "has none").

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
  public" (R2's username only, F2, F4, F8).
- "A check that reports success must have looked" and "Compare from both
  sides" (CLAUDE.md, lessons): R5's exit codes, F5, F6.
- "No code in documents": R1's script.
- "Nothing waits outside the repository": R5 runs at the start of every
  pull request.
- None of "How the website is run": nothing on the site changes.

## Design

ADR 0020 records the choice of bringing a fork's pull request in; it
adds to ADR 0013 (every check required before a merge), and doesn't
change it.
R4 adds to ADR 0013's Confirmation, which names the ruleset's required
checks as §2.4 lists them, the step that keeps the two in step. GitHub
keeps a ref, `refs/pull/<n>/head`, in the base repository for each pull
request, a fork's included, so a maintainer can fetch a fork's commits
without adding the fork as a remote; pushing them to a new branch here
keeps their commit IDs, and so their authorship. Both scripts read
GitHub through `gh api`.

## What it relies on

- **GitHub's `refs/pull/<n>/head` for a fork's pull request.** R1
  relies on the base repository holding each pull request's head commits
  under that ref, fetchable by anyone who can read the repository.
  Evidence, 2026-12-09: GitHub's documentation source (`github/docs` at commit 0e09ac7d98, read 2026-12-09),
  `checking-out-pull-requests-locally.md`, says commits in a pull
  request are available in the repository even before it is merged, and
  that one can still be merged through a new pull request if its author
  has deleted their fork; it fetches them with `git fetch origin
  pull/ID/head:BRANCH_NAME`. Run on this repository, `git ls-remote
  origin 'refs/pull/1/*'` exited 0 and listed `refs/pull/1/head`. No
  pull request here has come from a fork yet, so the ref of a fork's
  pull request is shown only by the documentation; the script's tests
  use a made-up one.
- **Who may change a ruleset.** R4 relies on a repository admin being
  able to edit the repository's rulesets. Evidence, 2026-12-09: the
  maintainer's access to the repository is admin (`gh api
  repos/austinareafirewise/website --jq .permissions` gave `"admin":true`),
  the ruleset `main` (id 28977416) is the repository's own (its
  `source_type` is `Repository`), and GitHub's documentation source (`github/docs` at commit 0e09ac7d98, read 2026-12-09), in the permissions
  text that `about-rulesets.md` includes, says people with admin access
  to a repository "can create, edit, and delete rulesets" for it.
- **The commits API names a commit's GitHub author.** R1 and F4 rely
  on `GET repos/<owner>/<repo>/commits/<sha>` giving `author.login` for
  a commit GitHub links to an account, and null for one it doesn't.
  Evidence, 2026-12-09: run with `gh` on this branch's commit 02febf6,
  it gave the maintainer's username; GitHub's REST description
  (`github/rest-api-description` at commit 9fa2dcfc65) declares a
  commit's `author` nullable; and run on the 50 newest commits of a
  large public repository (`torvalds/linux`), it gave `author: null`
  for 6 of them, commits whose address GitHub links to no account.
- **What GitHub's squash merge records.** R2 relies on the squash
  commit's message being exactly the subject and message the merge gives
  (`gh pr merge --squash --subject … --body-file …`), with no
  `Co-authored-by:` line GitHub adds for the authors of the pull
  request's commits, and on whose authorship the squash commit takes
  when those commits are by another account. Evidence, 2026-12-09: on
  pull requests whose commits all had one author, the message was
  recorded byte for byte (CLAUDE.md, lesson on `gh pr merge --subject …
  --body-file …`), and the squash commit of #38 has the maintainer as
  author and GitHub as committer; but GitHub's documentation source (`github/docs` at commit 0e09ac7d98, read 2026-12-09) doesn't say, in
  `pull-request-merges.md` ("Merge message for a squash merge") or the
  pages it links, whether lines are added when the message is given, or
  whose authorship a squash takes, and GitHub's REST description
  (`github/rest-api-description` at commit 9fa2dcfc65) calls the merge's
  `commit_message` "Extra detail to append to automatic commit
  message". Neither is settled for a pull request whose commits are by
  another account: the build's first step settles it by a test (F8,
  and the decisions).
- **The rules GitHub applies to a branch.** R5 relies on `GET
  repos/<owner>/<repo>/rules/branches/main` giving every active rule
  that applies to `main`, from every ruleset, across its pages, each
  `required_status_checks` rule listing its checks by `context`, with
  an `integration_id` only when the check is tied to one app. Evidence,
  2026-12-09: GitHub's REST description (`github/rest-api-description`
  at commit 9fa2dcfc65) gives the operation `per-page` (default 30) and
  `page` parameters, and its status-check schema requires only
  `context`, calling `integration_id` "optional"; run with `gh` on this
  repository, it gave one such rule, from ruleset 28977416, with the ten
  §2.4 names, each with `integration_id` 15368, GitHub Actions'.
- **Classic branch protection.** R5 relies on `GET
  repos/<owner>/<repo>/branches/main/protection` answering 404 with the
  message "Branch not protected" when there is none. Evidence,
  2026-12-09: run with `gh` on this repository, it exited 1 with that
  message in the API's own answer, which tells it apart from a 404 for a
  missing scope (CLAUDE.md, lessons on `gh api`). The read needs a
  repository admin's token: GitHub's "Permissions required for
  fine-grained personal access tokens" (docs.github.com, rendered as
  Markdown at `/api/article/body`, fetched 2026-12-09) lists it under
  the "Administration" permission, while `GET
  /repos/{owner}/{repo}/rules/branches/{branch}` is under "Metadata",
  which every reader has (F10). When the branch is
  protected, R5 relies on the answer being an object whose
  `required_status_checks`, if present, lists its checks in `contexts`
  and in `checks`, each with a `context`. Evidence: GitHub's REST
  description (`github/rest-api-description` at commit 9fa2dcfc65,
  read 2026-12-09) gives the 200 answer as the schema
  `branch-protection`, an object in which `required_status_checks` is
  optional, and that schema's `protected-branch-required-status-check`
  requires `contexts` and `checks`, each check with `context`.
- **A required check that no longer runs holds the merge.** R4 and F9
  rely on GitHub holding a pull request's merge while a check the
  ruleset requires hasn't reported on its head commit. Evidence:
  GitHub's documentation source (`github/docs` at commit 0e09ac7d98, read 2026-12-09),
  `troubleshooting-required-status-checks.md`, says a pull request whose
  required check didn't run "is blocked with 'Waiting for status to be
  reported.'", and that checks of a skipped workflow stay pending and
  block merging.
- **Removing a pull request's ref.** F2 relies on only GitHub Support
  being able to remove a pull request's ref, and on its helping only
  where rotating a secret can't remove the risk. Evidence: GitHub's
  documentation source (`github/docs` at commit 0e09ac7d98, read 2026-12-09),
  `removing-sensitive-data-from-a-repository.md`, says to revoke or
  rotate a secret first; that pull requests referencing a commit must be
  deleted or dereferenced, through Support, before it can go; and that
  Support helps only where the risk can't be mitigated by rotating
  credentials.

## Files and documents affected

- New: the script R1 names, and the script R5 names, each with tests
  (under `scripts/`, with their tests in `scripts/tests/`).
- Changed: `docs/08-making-changes.md` §2 (R1, R2, F1, F2, F4), §2.3
  (R5), where the start of every pull request is described beside
  `scripts/check-claude-setup.py`, and §2.4 (R4, R5), including its
  opening, which says an organization owner sets the ruleset (a
  repository admin can, What it relies on); `README.md` (R3); CLAUDE.md "Ground rules" or "Tracking work",
  where the start of every pull request is described (R4, R5), and
  "Nothing waits outside the repository", whose "first commit of the
  next pull request we open" becomes the first commit of ours (R1);
  `docs/08-making-changes.md` §2.3's "Its first commit brings in
  anything noted as waiting" and `docs/claude-code-setup.md`'s first
  commit "as a carry-over", each the first commit of ours (R1); TODO.md (T3 removed; T15's and T31's text, which name T3,
  checked, and T31's "Org owner (ruleset)" need, which a repository
  admin meets); CHANGELOG.md; this spec's status line and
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
- R1, R2, R3, R4, F1, F2, F4, F8, F9, F10: read each passage named.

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
