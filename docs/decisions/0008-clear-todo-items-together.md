---
status: proposed
date: 2026-12-08
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Clear TODO.md items together, as many to a pull request as share its files or rules

## Context and Problem Statement

CLAUDE.md asked for each problem found and each gap in a principle to be
fixed in "a pull request of its own". Every pull request here carries a
fixed cost: a spec or scope, review rounds by fresh reviewers, CI runs,
the maintainer's approval, the merge procedure and a backup. With most
pull requests taking on one TODO.md item, and many adding items from
what their review found, TODO.md held 103 items on 2026-12-08, and the
maintainer judged that debt to be keeping the work from the site itself.
How many TODO.md items should one pull request take on?

## Decision Drivers

- Shrinking TODO.md: the fixed cost of a pull request spread over more
  items.
- Review must still see each change against what it is meant to do; a
  change hidden in an unrelated pull request misses the review it needs
  (CLAUDE.md, the standard).
- Review rounds must converge (CLAUDE.md, "When to stop"): a larger
  diff gives each round more to find, and a round reports at most five
  findings (ADR 0004).
- Some work is kept apart for its own reason: a spec merges before its
  code (spec 0001), and a third-party copy is read in full (spec 0002).

## Considered Options

- One item a pull request
- Items that share files or rules, together
- Everything that can be cleared, in one pull request
- A standing clean-up pull request on a schedule

## Decision Outcome

Chosen option: "Items that share files or rules, together", because it
spreads a pull request's fixed cost over every item that touches what it
already changes, while its spec or scope still names each item so review
checks each one, and a reviewer reads one area of the repository rather
than many.

### Consequences

- Good, because TODO.md shrinks by several items a pull request where
  items cluster, as the spec and ADR items did on 2026-12-08.
- Good, because a reviewer reads related changes together, and a fix
  that touches a rule is checked beside the other changes to it.
- Bad, because a larger pull request draws more findings a round, and
  may take more rounds; when its rounds stop converging, a person
  decides, as today, and may split it.
- Bad, because one item's problem holds the others in its pull request
  until it is fixed or taken out.

### Confirmation

Each pull request's spec or scope names, by ID, every TODO.md item it
clears, and its CHANGELOG.md entry names the same; a reviewer reports a
change no item or requirement covers. CLAUDE.md's "Tracking work" states
the rule (spec 0005, R1).

## Pros and Cons of the Options

### One item a pull request

- Good, because each review is small and converges quickly.
- Bad, because every item pays the whole fixed cost, and the list grew
  faster than it was cleared.

### Items that share files or rules, together

- Good, because the fixed cost is shared where the changes are related.
- Good, because each item is still named, so none escapes review.
- Bad, because grouping is a judgment, and a poor group makes a review
  read unrelated areas.

### Everything that can be cleared, in one pull request

- Good, because it clears the most at once.
- Bad, because unrelated changes in one review dilute it, its rounds are
  unlikely to converge under a cap of five findings, and one blocked
  item holds all the others.

### A standing clean-up pull request on a schedule

- Good, because debt is paid down at a steady pace.
- Bad, because it groups by date rather than by what changes, with the
  same drawbacks as clearing everything at once, and leaves items found
  in between waiting.

## More Information

Spec 0005 builds this. It doesn't change how review rounds run, that a
spec merges before its code (spec 0001, R8), or that a third-party copy
or pin is read in full in a pull request without other work (spec 0002,
R2). Look at it again if pull requests that clear several items stop
converging more often than those that cleared one.
