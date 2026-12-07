---
status: proposed
date: 2026-12-07
decision-makers: the maintainer
consulted: Claude (drafting and research), independent reviewers of #15
informed: anyone who works on this repository
---

# Specify every change but a trivial one before building it, with our own process

## Context and Problem Statement

A pull request has stated its scope in its description, written alongside
the code, so what a change must do was first reviewed at the same time as
the code, and cases raised mid-review were settled then. The maintainer
wants what a change must do agreed and reviewed before its code is written.
How should a change be specified, and with what?

## Decision Drivers

- What a change must do is agreed before any code, and reviewed in rounds
  as code is.
- The process fits CLAUDE.md, its review rounds and its stop rules, rather
  than sitting beside them.
- Nothing new to install, pin and review, unless it earns its place.

## Considered Options

- Our own process in the repository: one spec file per change in
  `docs/specs/`, reviewed in rounds, merged before its code
- GitHub Spec Kit, installed
- Kiro's layout: three files per change (requirements, design, tasks)
- Keep the scope statement in the pull request description

## Decision Outcome

Chosen option: "Our own process in the repository", because it uses the
review rounds and stop rules CLAUDE.md already has, and takes Spec Kit's
best steps as practice (clarify before review, a check of the requirements
themselves, a cross-check before building, showing each requirement met)
without its tool and conventions. Spec 0001 (R1 to R11) sets it out. A
trivial change (R4) needs no spec, and an urgent fix may skip it with the
maintainer's say-so, its spec written afterwards.

### Consequences

- Good, because a change's requirements are settled before its code, so
  code review judges the code against a fixed yardstick.
- Good, because every spec is kept (ADR 0003), so the record of what was
  agreed outlives the change.
- Bad, because a small change now takes two pull requests, a spec and its
  code.
- Bad, because writing and reviewing a spec takes time before any code.

### Confirmation

A pull request that builds code names its spec and lists each requirement
with its evidence (spec 0001, R9 and R10); a review of a change that needs
a spec and has none raises it.

## Pros and Cons of the Options

### Our own process

- Good, because it fits the rules already in CLAUDE.md.
- Good, because nothing is installed.
- Bad, because we maintain it ourselves.

### GitHub Spec Kit

- Good, because it is a ready, maintained set of steps and templates.
- Bad, because it installs a command-line tool and writes scripts and a
  folder of its own, and its "constitution" would sit beside CLAUDE.md.

### Kiro's three files

- Good, because requirements, design and tasks are kept apart.
- Bad, because our changes are small enough that one file reads better,
  and tasks belong in pull requests.

### Keep the scope statement

- Good, because nothing changes.
- Bad, because what a change must do is still settled during code review.

## More Information

Spec 0001 (`docs/specs/0001-spec-driven-development.md`). GitHub Spec Kit:
<https://github.com/github/spec-kit>. Kiro specs: <https://kiro.dev/docs/specs/>.
