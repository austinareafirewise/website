---
status: accepted
date: 2026-12-12
decision-makers: the maintainer
consulted: Claude Code, independent reviewers in the review rounds of the pull request that adds this ADR
informed: anyone working on the repository
---

# Lint the JavaScript with ESLint and well-maintained plugins, pinned and run in our own Actions, and leave GitHub's CodeQL and Code Quality off for now

## Context and Problem Statement

The site's browser scripts (`src/js/`, `src/admin/`), its training
scripts (`src/admin/training/`), its Lambdas (`lambda/`) and the
accessibility check's script (`.github/a11y/check.mjs`) are about 8,600
lines of JavaScript, and nothing reads them for mistakes in how they are
written: Semgrep reads them for patterns its pinned rules name, mostly
security ones, and nothing else does. ADR 0009 chose pinned tools in our
own Actions over hosted code-quality services, and named the gap it left:
"no linting of JavaScript, unless we add pinned tools for them". GitHub
offers its own analysis where the code already is: code scanning with
CodeQL, its newer Code Quality, and two ruleset rules that hold a merge
until their results are in. Which tool should read the JavaScript, and
how?

## Decision Drivers

- Coverage: what CodeQL reports for JavaScript, both its security queries
  and its quality ones (reliability and maintainability), as far as a
  tool we can run ourselves can reach it (TODO.md, T124).
- A new linter is set up broadly: every rule set and well-maintained
  plugin that is useful, its stricter rule sets switched on, narrowed only
  for a stated reason (CLAUDE.md, "The standard").
- A check must be pinned, name its configuration, refuse the ways its
  tool offers to silence a finding, and be shown to have looked (CLAUDE.md,
  "Safety checks"; ADR 0013).
- Our code and the repository's access stay with us and GitHub, and every
  exception is in the repository (ADR 0009).
- No duplicate checks without a reason (ADR 0009), and little to keep up,
  for a volunteer site.
- No build step for the site (ADR 0010): whatever reads the scripts must
  read them as they are served.
- CodeQL's licence allows analysis only of code under an OSI-approved
  licence, or with a paid licence, and this repository has none
  (`docs/this-repository.md`, "Writing and reviewing").

## Considered Options

- ESLint with well-maintained plugins, pinned and run in our own Actions
- GitHub's CodeQL code scanning and Code Quality, with the ruleset's two
  rules that require their results
- Semgrep's JavaScript rules alone, as today
- oxlint or Biome, linters written in Rust that reimplement many of
  ESLint's rules
- SonarQube Cloud, or another hosted analysis service

## Decision Outcome

Chosen option: "ESLint with well-maintained plugins, pinned and run in our
own Actions", because it reaches the most of CodeQL's JavaScript queries
that a tool we run ourselves can reach (spec 0016 maps each one), adds
the quality rules nothing here has, can be pinned with every package it
resolves, keeps its configuration and exceptions in the repository, and
lets its inline ways of silencing a finding be switched off. Spec 0016
says how it is installed, configured, run and documented.

GitHub's CodeQL code scanning and Code Quality, and the ruleset's two
rules that require their results ("Require code scanning results" and
"Require code quality results"), were weighed and are left off for now: whether
CodeQL may be used on this repository at all is unsettled while it has no
licence, and the question is tied to the Alliance's 501(c)(3) status
(T126), the paid organization plan (T43) and the repository going private
(T5). TODO.md's T125 revisits them once those are settled, and then
trials CodeQL as a report before any gate. Where CodeQL's data-flow
analysis reaches what ESLint can't (spec 0016 says which queries), that
gap stays open until then.

### Consequences

- Good, because the JavaScript gets its first quality check, and a
  second, differently built security check beside Semgrep's.
- Good, because every rule, plugin, version and exception is in the
  repository, reviewed like any other change, and every package npm
  resolves is held to the seven-day wait (spec 0006, R9).
- Good, because nothing new reads the code outside our own Actions.
- Bad, because ESLint reads one file at a time, by its syntax and scopes,
  without CodeQL's data-flow analysis across files and functions: a
  cross-site scripting path from a fetched value to a page, say, is found
  only where its sink is written in a form a rule names.
- Bad, because ESLint's and Semgrep's security rules overlap: a finding
  both make, and judge harmless, is listed in both exception files.
- Bad, because a broad rule set reports many findings in code that works,
  each to be fixed or listed, and fixing those under `src/` publishes the
  site; the check reports only, until they are dealt with (spec 0016).
- Bad, because the plugins are more pins to keep current, which
  Dependabot's monthly, grouped updates move.

### Confirmation

`.github/eslint/` holds the pinned packages, the lock file and ESLint's one
configuration file; a workflow of its own, **Lint**, has an `eslint`
job (not **Security scan**, whose jobs `scripts/merge.py` lists); and
`.github/scan/README.md` holds spec 0016's map of CodeQL's queries. No
workflow uploads code scanning results, and the ruleset's code scanning
and code quality rules are off (for each ruleset `gh api
repos/austinareafirewise/website/rulesets` lists, `gh api
repos/austinareafirewise/website/rulesets/<id>` shows its rules'
`type`s, and neither code scanning's, `code_scanning`, nor code
quality's is among them; the list alone shows no rules), until a change made under
T125 adds an ADR superseding this one's second paragraph.

## Pros and Cons of the Options

### ESLint with well-maintained plugins, pinned and run in our own Actions

- Good, because its own rules and its plugins (security ones from Mozilla
  and the ESLint community, quality ones from SonarSource and others,
  regular-expression and Node ones) cover most of CodeQL's JavaScript
  quality queries and the security ones a per-file analysis can reach.
- Good, because ESLint also lints HTML pages' inline scripts, JSON, CSS
  and Markdown through official or well-maintained plugins.
- Good, because its configuration is one file in the repository, it can
  be told to ignore every inline directive, and its JSON report names the
  rule, file and line of each finding.
- Bad, because it needs Node and npm in the scan, and each plugin is one
  more pin.
- Bad, because it has no data-flow analysis across functions or files.

### GitHub's CodeQL code scanning and Code Quality, with the ruleset's two rules that require their results

- Good, because CodeQL's data-flow analysis finds paths ESLint can't,
  and GitHub runs it where the code already is.
- Good, because the ruleset's rules would make its results a condition of
  the merge.
- Bad, because whether its licence allows analysis of a repository with
  no licence is unsettled (T125).
- Bad, because its query packs and the hosted Code Quality's checks run
  at GitHub's versions, not pins of ours, and their exceptions (alert
  dismissals) live on GitHub, not in the repository.

### Semgrep's JavaScript rules alone, as today

- Good, because it already runs, pinned, with its exceptions listed.
- Bad, because its pinned JavaScript rules are almost all security
  patterns: nothing reads the code for quality (unused code, unreachable
  code, mistakes in comparisons), the gap ADR 0009 names.

### oxlint or Biome, linters written in Rust that reimplement many of ESLint's rules

- Good, because each is one fast binary, pinned by version and checksum
  like our other scanners.
- Bad, because each reimplements only part of ESLint's rules and of its
  plugins', and neither has the security plugins this needs
  (`no-unsanitized`, `eslint-plugin-security`) or SonarSource's quality
  rules.

### SonarQube Cloud, or another hosted analysis service

- Good, because it covers security and quality, with dashboards.
- Bad, because it is a hosted service that reads the code on its own
  servers, which ADR 0009 turned down; its JavaScript rules are available
  without the service as `eslint-plugin-sonarjs`, which the chosen option
  uses.

## More Information

Spec 0016 (TODO.md, T124, at the maintainer's request on 2026-12-08,
widened on 2026-12-09) carries this out. It adds to ADR 0009, closing the
gap that ADR names for JavaScript, and to ADR 0013, adding a check that
starts as a report. Look at the second paragraph of the outcome again
under T125; look at the choice of ESLint again if a tool we can run
ourselves gains data-flow analysis of JavaScript under terms that cover
this repository.
