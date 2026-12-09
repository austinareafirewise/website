---
status: proposed
date: 2026-12-09
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository, and anyone who offers a change from a fork
---

# A maintainer brings a fork's pull request into the repository, where every check runs

## Context and Problem Statement

Every check (**Check for secrets**, **Security scan**, **Accessibility
check**) runs on a push to this repository, and on no other event a
pull request raises. A pull request from a fork pushes nothing here, so
it gets no checks, and the ruleset on `main`, which requires ten of
them (`docs/08-making-changes.md` §2.4), blocks its merge. The
repository is public and can be forked, so anyone may open one
(TODO.md, T3). And a branch runs its own copy of the checks that judge
it (CLAUDE.md, lesson "A branch runs its own copy of the checks"): a
change to a check can make it pass without looking. How should a pull
request from a fork be checked, so it meets the same bar as every other
change without our checks running code nobody has read?

## Decision Drivers

- One bar for every change: the same checks, review rounds and merge
  steps (CLAUDE.md, "Ground rules" and "Reviewing a pull request").
- No workflow runs code from outside before a maintainer has read it,
  since a changed check can pass without looking and a changed workflow
  can use whatever the workflow's token allows.
- No secret or write token within reach of code nobody has read.
- Little to build or keep up for one or two volunteer maintainers, and
  nothing that weakens spec 0003's rule that each check decides from
  what it reads (ADR 0006).
- Someone who offers a change keeps the credit for it.

## Considered Options

- A maintainer brings it in
- Run the checks on pull requests from forks
- Run the checks with `pull_request_target`
- Don't take pull requests from forks

## Decision Outcome

Chosen option: "A maintainer brings it in", because it is the only one
that puts a fork's change on exactly the path every other change takes,
with a maintainer reading it before any check runs it, and needs no
change to any workflow or to spec 0003's decision of what each check
reads.

A maintainer reads every commit of the fork's pull request (its changes
and its messages) as a reviewer would, a change to a workflow, a check
or its scripts line by line; pushes those commits, unchanged, to a
branch of this repository named as any other (CLAUDE.md, "Ground
rules"); and opens a pull request from that branch, which names the
fork's pull request and its author by their GitHub username. That pull
request gets every check, its spec or scope, review rounds and the
merge steps like any other, and its CHANGELOG.md entry credits the
author by username; no text we write (the description, the CHANGELOG.md
entry, the squash message) names an address of theirs. The commits
themselves, pushed unchanged, carry the name and address git recorded
for them, which are already in this repository under the fork's pull
request ref and stay under the new pull request's ref. Once it
merges, the fork's pull request is closed with a link to the new one.
Spec 0010 builds this.

### Consequences

- Good, because a fork's change meets the same bar as any other, and no
  check runs it before a maintainer has read it.
- Good, because no workflow, trigger or token changes, and spec 0003's
  skip decision is untouched.
- Good, because the author's commits keep their authorship on the branch,
  and the merged change's CHANGELOG.md entry credits them by username.
- Bad, because each fork pull request waits for a maintainer to bring it
  in, and its discussion moves to a second pull request.
- Bad, because the maintainer who brings it in can miss something in
  reading it, as any reviewer can; the review rounds that follow are the
  second look.
- Bad, because once the fork's commits are pushed here, the workflows
  they hold run as this repository's own, with the permissions their
  files declare, which a fork's `pull_request` run wouldn't be given; the
  maintainer's reading of every change to `.github/` before the push is
  all that stands against that.

### Confirmation

`docs/08-making-changes.md` says how a fork's pull request is handled, and
`README.md` tells anyone offering a change; no workflow has a
`pull_request` or `pull_request_target` trigger (`git grep -n -E
'^[^#]*pull_request' -- .github/workflows` exits 1: no line outside a
comment names the event, in any form YAML allows; tried on 2026-12-09
on workflows that name it as a key, as a list item (`- pull_request`)
and quoted (`"pull_request":`), where it exits 0 and finds each); each pull request brought in names the
fork's pull request it came from.

## Pros and Cons of the Options

### A maintainer brings it in

- Good, because it is the path every change already takes.
- Good, because a maintainer reads the change before any check runs it.
- Good, because nothing in the workflows changes.
- Bad, because it costs a maintainer's time for each one, and splits the
  conversation over two pull requests.
- Bad, because, once pushed, the fork's workflow files run with the
  permissions they declare, so the maintainer's reading is the only
  guard on them.

### Run the checks on pull requests from forks

A `pull_request` trigger, limited to pull requests from forks (so a
branch here isn't checked twice, CLAUDE.md's lesson on `push` and
`pull_request` together), runs with a read-only token and no secrets;
GitHub can be set to wait for a maintainer's approval before running a
fork's workflows.

- Good, because a contributor sees the checks' results without waiting
  for a maintainer to bring the change in.
- Good, because a fork's run gets a read-only token and none of the
  repository's secrets, whatever its workflow files ask for.
- Bad, because the run uses the fork's own copy of each workflow and
  check, so a fork can change a required check to pass (as it can once
  brought in, too); here the result is shown as the check's own, so a
  maintainer would still have to read every change before trusting it or
  approving its run, which is the same work as bringing it in, with a
  second route to keep right.
- Bad, because every workflow, and spec 0003's decision of what each
  check reads (built for `push`), would need a second event to handle,
  and the weekly and push runs would no longer be the only ones.

### Run the checks with `pull_request_target`

- Good, because it runs the base repository's own workflows, so a fork
  can't change the checks.
- Bad, because those runs have a write token and the repository's
  secrets, and checking a fork's code out in them runs code nobody has
  read with both: GitHub's own security guidance warns against exactly
  this. Ruled out.

### Don't take pull requests from forks

- Good, because there is nothing to build or do: a fork's pull request
  is closed, and its author pointed to an issue.
- Bad, because it turns away a correction from anyone without write
  access, on a public repository whose content volunteers and visitors
  may want to fix.

## More Information

Spec 0010 builds this, with the rule that a check made required is
added to the ruleset when it is added. This ADR adds to ADR 0013, which
made every check a condition of the merge and left how a fork's pull
request is checked to TODO.md's T3; it doesn't change it. A fork's
change is squash-merged like any other (ADR 0014), which this ADR
leaves as it is. TODO.md's T15 (an automated
review in GitHub Actions) depends on this decision; it adds to it, and
doesn't change it, if an automated reviewer later reads pull requests a
maintainer has brought in. Look at this again if pull requests from
forks become frequent enough that bringing each in costs more than
building one of the other options safely.
