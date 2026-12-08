---
status: proposed
date: 2026-12-08
decision-makers: the maintainer
consulted: none recorded
informed: anyone working on the repository
---

# Every change reaches `main` through a pull request, merged by squashing, once the maintainer approves

## Context and Problem Statement

Until pull request #3 (2026-10-31), the docs said to commit and push
straight to `main`, and a push under `src/` published the site
(`docs/05-runbook.md`, "Everyday editing", which notes the old practice);
the site's first changes were made that way, though Dependabot's first
update came as a pull request (#1).
From #3 on, the maintainer had every change go through a pull request,
squash-merged, and CLAUDE.md's ground rules (#4) set who approves and how
the merge is done. This ADR records that decision after the fact (spec
0001, R19). How should a change reach `main`?

## Decision Drivers

- Every change should pass the checks before it reaches the live site, and
  the record of why it was made should be kept with it
  (`docs/05-runbook.md`; ADR 0013).
- A lone maintainer must still be able to merge (`docs/08-making-changes.md`
  §2.4).
- The smallest unit of work worth tracking on its own is the pull
  request. A branch's small commits are useful while the work is in
  progress, but on `main` they would take up history with no benefit (the
  maintainer, 2026-12-08).
- A merge that is safe, keeps `main`'s history clean, and needs no
  force-push (the maintainer, 2026-12-08).
- What lands on `main` is public and can't be checked once it is there, so
  the commit message must be written and checked before the merge
  (`docs/08-making-changes.md` §2.3 and §2.4; CLAUDE.md, "Merging").

## Considered Options

The record shows the change from the old practice. GitHub offers three
ways to merge a pull request (GitHub's "Pull request merges", under More
Information), and the maintainer chose squashing among them as industry
practice (2026-12-08).

- Commit and push straight to `main` (the practice until #3)
- Every change through a pull request, merged with a merge commit
- Every change through a pull request, rebased and merged
- Every change through a pull request, squash-merged

## Decision Outcome

Chosen option: "Every change through a pull request, squash-merged". Every
change goes through a pull request, even a one-word fix, and nothing is
pushed to `main` directly (CLAUDE.md, "Ground rules"). The ruleset on
`main` requires a pull request with zero approvals, so a lone maintainer
can merge; allows only squash merges, "so each change is one commit on
`main`, whose message is written and checked before the merge"; blocks
force pushes and deletions; and applies to owners too
(`docs/08-making-changes.md` §2.4). A merge is the maintainer's decision:
a Claude Code session merges only once the maintainer has said in the
conversation that the pull request, by number, is approved after its last
push, writes the subject and message itself, checks them for secrets and
personal data, and pins the merge to the commit that was checked
(CLAUDE.md, "Merging").

### Consequences

- Good, because `main` reads as one commit per change, each with a
  message that was checked before it landed.
- Good, because every change passes the required checks (ADR 0013) and
  its review (ADR 0015) before it can publish anything.
- Bad, because a branch's own commits aren't kept on `main`, so
  `git branch -d` can't tell a squashed branch was merged
  (`docs/08-making-changes.md` §2.3), and how GitHub fills in a squash's
  subject depends on the number of commits (CLAUDE.md, "GitHub and GitHub
  Actions").
- Bad, because even a one-word fix takes a branch, a pull request and the
  checks.

### Confirmation

The ruleset on `main` (`docs/08-making-changes.md` §2.4), and `git log` on
`main`: since #3, one squash commit per pull request, each subject ending
in its number.

## Pros and Cons of the Options

### Commit and push straight to `main` (the practice until #3)

- Good, because a change is live at once.
- Bad, because nothing checks it before it publishes, and nothing records
  why it was made.

### Every change through a pull request, merged with a merge commit

- Good, because every commit of the branch is kept, with the point where
  it joined `main`.
- Bad, because every small commit of the branch lands on `main` too, which
  is the history the maintainer doesn't want kept.

### Every change through a pull request, rebased and merged

- Good, because `main`'s history is a straight line.
- Bad, because each of the branch's commits still lands on `main`, as a
  new commit (GitHub's "Pull request merges"); and tidying a branch's
  commits by rebasing it first means rewriting it, which needs a
  force-push.

### Every change through a pull request, squash-merged

- Good, because the checks, the review and the record all happen before
  the merge.
- Good, because each pull request is one commit on `main`, while the
  branch keeps its own commits for as long as it is worked on, and
  nothing needs a force-push.
- Bad, because it is slower, and the branch's history is folded into one
  commit; GitHub suggests a merge commit, or rebasing first, for a
  long-running branch, whose later pull requests can conflict with what
  was squashed in.

## More Information

The maintainer gave the reasons for squashing on 2026-12-08, pointing to
GitHub's "Pull request merges"
(<https://docs.github.com/en/pull-requests/reference/pull-request-merges>)
and Mahir Faysal's "Git Merge vs Rebase vs Squash: Differences, History
and When to Use Each (Tested Examples)"
(<https://dev.to/mfaysaldev/git-merge-vs-rebase-vs-squash-differences-history-and-when-to-use-each-tested-examples-2gg2>),
both read on 2026-12-08.
Pull request #3 moved the docs to working through squash-merged pull
requests (CHANGELOG.md); #4 added CLAUDE.md's ground rules on approval and
merging. A script that checks the squash message, in place of the check by
hand, is TODO.md, T14. Look at this again if the Alliance has more than one
maintainer, when required approvals could rise above zero.
