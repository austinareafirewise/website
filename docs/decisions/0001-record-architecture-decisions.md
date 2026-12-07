---
status: proposed
date: 2026-12-07
decision-makers: the maintainer
consulted: Claude (drafting and research), independent reviewers of #15
informed: anyone who works on this repository
---

# Record architectural decisions as ADRs, in MADR's format

## Context and Problem Statement

The reasons behind this repository's larger choices (where the site is
hosted, which checks guard it, how work is done) are spread over CLAUDE.md,
pull request descriptions and the changelog, or not written down at all.
Someone new, or a fresh Claude Code session, can see what was chosen but
not what else was weighed or why. How should those decisions be recorded?

## Decision Drivers

- A decision should be findable on its own, with the options weighed and
  the reasons, not reconstructed from history.
- It should live in the repository, reviewed like any other change, so it
  can't drift unseen.
- Claude Code reads Markdown in the repository; nothing should need a tool
  to install or a service to log in to.

## Considered Options

- Architectural Decision Records in MADR's format, in `docs/decisions/`
- Michael Nygard's original, shorter ADR format
- Keep recording decisions in CLAUDE.md, pull request descriptions and the
  changelog

## Decision Outcome

Chosen option: "Architectural Decision Records in MADR's format", because it
keeps the options and their pros and cons beside the outcome, and its
*Confirmation* part asks how we will know a decision is followed, which
suits this repository's rule to test, not assert. Spec 0001 (R14 to R18)
says where ADRs live, what they hold, when one is needed, and how one is
reviewed and kept.

### Consequences

- Good, because each decision states its options and reasons in one
  place, in the repository, where Claude reads it before changing that
  area.
- Good, because a change of mind is a new ADR that supersedes the old one,
  so the history of a decision is kept.
- Bad, because each ADR is more to write and to review.
- Bad, because the decisions made before this one have no ADR until they
  are written (spec 0001, R19).

### Confirmation

Spec 0001's review and its building pull request check that
`docs/decisions/` holds the template and an index, and that CLAUDE.md says
when an ADR is needed. Afterwards, a review that finds a decision of the
kind R16 names made without an ADR raises it.

## Pros and Cons of the Options

### MADR

- Good, because it records the options and their pros and cons, not only
  the outcome.
- Good, because it is a published, maintained template (version 4.0.0).
- Bad, because it is longer than Nygard's format.

### Nygard's format

- Good, because it is short: context, decision, status, consequences.
- Bad, because it doesn't ask for the options that were turned down, which
  is what a later reader most needs.

### Keep things as they are

- Good, because there is nothing new to learn.
- Bad, because the reasons stay scattered, and some stay unwritten.

## More Information

Spec 0001 (`docs/specs/0001-spec-driven-development.md`). MADR:
<https://adr.github.io/madr/>.
