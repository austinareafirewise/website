---
status: proposed
date: 2026-12-07
decision-makers: the maintainer
consulted: Claude
informed: anyone who works on this repository
---

# Keep every spec and ADR, whatever becomes of it

## Context and Problem Statement

Specs and ADRs record what was agreed and why. Some will be built, some
withdrawn before they are, and some superseded later. Which of them should
stay in the repository?

## Decision Drivers

- The record of what was considered, including what was turned down, is
  as useful later as what was built.
- Nothing needed should live only in a closed pull request or on one
  computer.

## Considered Options

- Keep every spec and ADR for good, built, withdrawn, rejected or
  superseded, each with its status
- Keep only the specs that were built and the ADRs that were accepted

## Decision Outcome

Chosen option: "Keep every spec and ADR for good", because a withdrawn spec
or a rejected ADR records an option that was weighed, which otherwise
would have to be weighed again. A spec that won't be built still merges,
marked *withdrawn* with the reason, and an ADR that won't be accepted
merges as *rejected*; an accepted ADR is never rewritten, only superseded
(spec 0001, R1, R2, R14, R17).

### Consequences

- Good, because nothing written is lost, and the repository (with its
  copies on GitHub and in the maintainer's backup) holds all of it.
- Bad, because a withdrawn spec still needs a pull request and the
  maintainer's approval to merge.
- Bad, because the folders grow, and their indexes have to be kept in step.

### Confirmation

Each folder's index (`docs/specs/README.md`, `docs/decisions/README.md`)
lists every file in it with its status; a review that finds a spec or ADR
deleted, or missing from its index, raises it.

## Pros and Cons of the Options

### Keep everything

- Good, because the reasons for what wasn't done are kept too.
- Bad, because there is more to merge and to index.

### Keep only what was built or accepted

- Good, because the folders hold only what is in force.
- Bad, because withdrawn and rejected options leave no trace but a closed
  pull request.

## More Information

Spec 0001 (`docs/specs/0001-spec-driven-development.md`).
