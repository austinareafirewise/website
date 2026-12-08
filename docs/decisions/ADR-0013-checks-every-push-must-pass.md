---
status: accepted
date: 2026-12-08
decision-makers: the maintainer
consulted: independent reviewers, in each pull request's review rounds
informed: anyone working on the repository
---

# Check every push in GitHub Actions, failing closed, and require the checks to pass before a merge

## Context and Problem Statement

The repository is public, and what merges into `main` under `src/` is on
the live site about a minute later (ADR 0010). Between 2026-10-31 and
2026-11-02 the maintainer added checks for secrets and personal data (pull
request #3), security scanners (#8, with Semgrep made a gate in #14) and an
accessibility check (#11). #3 also wrote down the ruleset that makes the
checks required before a merge (`docs/08-making-changes.md` §2.4); the
maintainer applied it on 2026-12-07 (TODO.md, T3), so until then no check
was required. This ADR records that decision after
the fact (spec 0001, R19). What must every change pass before it can reach
`main`, and where and how should it be checked?

## Decision Drivers

- The threat model is honest mistakes by one or two trusted maintainers
  and volunteers: a password pasted into a command, a list of people's
  addresses in a file, a roster added to the repository (#3, "Scope and
  threat model").
- A check that reports success must have looked (CLAUDE.md, the first
  lesson under "Safety checks").
- Hooks on a person's computer are opt-in, and which ones git runs depends
  on the command, so "a server-side check is the only one that sees every
  case" (CLAUDE.md, "Git hooks").

## Considered Options

Pull request #3 built both of these, and wrote down the ruleset that
would make only the second required; it took effect when the maintainer
applied it on 2026-12-07 (TODO.md, T3).

- Local git hooks only
- Checks in GitHub Actions on every push, required by the ruleset, with
  local hooks as an optional extra

## Decision Outcome

Chosen option: "Checks in GitHub Actions on every push, required by the
ruleset, with local hooks as an optional extra", because only a check on
GitHub's side sees every change, and the ruleset makes its result a
condition of the merge. The required checks are `gitleaks` (**Check for
secrets**), the gate jobs of **Security scan** (actionlint, shellcheck,
TruffleHog, cfn-lint, Bandit, zizmor, exiftool and Semgrep) and
`accessibility (gate)` (**Accessibility check**)
(`docs/08-making-changes.md` §2.4). Checkov runs too, reporting a count
until its findings are triaged (TODO.md, T46). The deploy repeats the
secrets check on `src/` before it gets AWS credentials
(`.github/workflows/deploy.yml`). Each check fails closed: it names its
configuration, refuses the ways its tool offers to silence a finding,
and refuses what it can't read (#3); the scanners and the accessibility
check must also first catch a known-bad sample (CHANGELOG.md, #8 and #11). A check skips, saying why, only when the
push brings nothing new that it reads (ADR 0006).

### Consequences

- Good, because nothing reaches `main`, or the site, without every
  required check having passed on what `main` will hold.
- Good, because each check is pinned and tested, and its failure says
  whether it found something or couldn't look.
- Bad, because the checks are code we keep: pins to update, false results
  to weigh, and a branch runs its own copy of the checks that judge it
  (CLAUDE.md, "Safety checks").
- Bad, because a push waits for the checks; ADR 0006 cuts that for pushes
  that bring nothing a check reads.

### Confirmation

The ruleset's required checks (`docs/08-making-changes.md` §2.4), and the
workflows in `.github/workflows/`. CLAUDE.md's ground rules have every
required check pass on the head commit before a merge.

## Pros and Cons of the Options

### Local git hooks only

- Good, because a mistake is caught before it leaves the computer.
- Bad, because they are opt-in, don't run for every git command, and
  can be skipped with `--no-verify` (CLAUDE.md, "Git hooks").

### Checks in GitHub Actions on every push, required by the ruleset, with local hooks as an optional extra

- Good, because they see every push, and the ruleset holds the merge
  until they pass.
- Bad, because a mistake is caught only once it is pushed, on a branch
  that is public.

## More Information

Pull requests #3 (2026-10-31), #8 and #11 (2026-11-01) and #14
(2026-11-02); `docs/08-making-changes.md` §4 says what each check does.
ADR 0009 later turned down hosted code-quality and coverage services in
favour of these pinned tools in our own Actions.
Pull requests from forks get none of the checks, which run on pushes to
this repository; how to check them is TODO.md, T3. Look at this again when
a check is added, removed, or moved between report and gate.
