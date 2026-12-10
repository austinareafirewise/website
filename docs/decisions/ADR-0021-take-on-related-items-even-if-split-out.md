---
status: accepted
date: 2026-12-09
decision-makers: the maintainer
consulted: Claude Code
informed: anyone working on the repository
---

# Take on every related TODO.md item a pull request can, even one that may have to be split back out

## Context and Problem Statement

ADR 0008 has a pull request take on as many TODO.md items as share its
files or rules, and CLAUDE.md's "Tracking work", as spec 0005's R1 built
it, adds that "an item that needs a spec waits until a spec names it". So
a related item that might not be cleared in the pull request, because it
turns out to need a spec, a decision or a pull request of another kind,
is left out from the start, and nothing is learned about it until its
own turn comes. In #41 (2026-12-09) the maintainer had the pull request
that moved Semgrep's pin take on three related items as well: T142, the
exiftool pin and T133. None of them could be cleared there. T133 needed a
spec, and its file was taken back out; T142 needed an amendment to spec
0006; and exiftool's next release wasn't yet past the seven-day wait
(T154). But the work done on them in #41 found what each needs: T133's
row now records how Dependabot hands its cooldown to npm and what that
leaves uncovered, and T142's amendment was drafted, so both arrive in the
next pull request of specs and ADRs already shaped. Should a pull request
take on a related item that it may not be able to clear?

## Decision Drivers

- The maintainer's rule, given on 2026-12-09: "if we can clear multiple
  related TODO items with a single PR, then we should try to do so. Even
  if that means taking on something that ends up having to be split back
  out, our work on that item during this PR may [help] us better shape
  that problem for future work."
- Review must still see each change against what it is meant to do: an
  item is never folded into a pull request whose spec or scope doesn't
  name it (CLAUDE.md, the standard; ADR 0008).
- Some work stays apart for its own reason: a spec or ADR merges before
  its code, in a pull request of specs and ADRs (spec 0001, R8), and a
  new copy or pin is read in full in a pull request with no other work
  (ADR 0008, More Information).
- Review rounds must converge (CLAUDE.md, "When to stop"; ADR 0004's cap
  of five findings a round): what an item adds to a pull request must not
  grow it round after round.
- TODO.md should record what is learned about an item as soon as it is
  known ("Tracking work": update an item when what is known about it
  changes).

## Considered Options

- Items that share files or rules, only those the pull request can clear
- Every related item the pull request can take on, even one that may be
  split back out
- Every related item, kept in the pull request until it is cleared

## Decision Outcome

Chosen option: "Every related item the pull request can take on, even
one that may be split back out", because it puts the maintainer's rule
into practice within the limits the other drivers set. A related item is
named from the start, in the pull request's spec or scope statement
or, beyond an approved spec (which isn't edited), in its description
and in each review round's brief, since a reviewer doesn't read the
description, so review sees it; whatever part of it the pull request can't carry (code
whose spec isn't approved, a decision not yet made, a pin that waits)
comes back out, so nothing skips the route it needs (a new reference
copy or pin of third-party text still comes in a pull request with no
other work); and what was learned
stays, in its TODO.md row, so the next pull request starts where this one
stopped.

An item taken on may end in one of two ways. It is cleared, as ADR 0008
already provides. Or it is split back out: its part in the pull request
was finding out, recording what was found in its TODO.md row, drafting
in the work's local state the spec, amendment or question it needs, or
putting a decision to the maintainer, and it stays in TODO.md, not
named as cleared. The spec that builds this (named in More Information)
sets how a pull request's spec or scope and its CHANGELOG.md entry name
such an item.

### Consequences

- Good, because an item's first pass happens while the files and rules
  it shares are already open, rather than from a cold start later; in
  #41 that shaped T133 and T142 for the next pull request.
- Good, because what is learned lands in TODO.md in the same pull
  request, as a TODO.md-only commit, under the rules for any such
  commit.
- Bad, because a pull request carries work that may not merge, which
  costs time in it; when that work grows round after round, the stop
  rules of "When to stop" apply as for any finding, and a person may
  split the item out sooner.
- Bad, because "related" is still a judgment, as in ADR 0008, and an
  item taken on that turns out unrelated reads as noise in its review.

### Confirmation

Each pull request names, by ID, every item it takes on, in its spec or
scope statement or, beyond an approved spec, in its description's
"TODO.md items taken on" and in each review round's brief, and says
of each whether it is cleared or split back out; its
CHANGELOG.md entry names the items it closes and no others. A reviewer
reports an item whose change merges without a spec or scope that covers
it, and a check of facts compares each item's mark with TODO.md and the
CHANGELOG.md entry. CLAUDE.md's "Tracking work", under "Clear items together", states the
rule.

## Pros and Cons of the Options

### Items that share files or rules, only those the pull request can clear

The rule as ADR 0008 and spec 0005 built it.

- Good, because a pull request carries nothing it won't merge.
- Bad, because an item that needs a spec or a decision waits untouched
  until its own turn, and the work of shaping it starts from nothing
  then, though its files and rules were open earlier.

### Every related item the pull request can take on, even one that may be split back out

- Good, because each related item gets a first pass where its context
  already is, and what it needs is known sooner.
- Good, because nothing that needs its own route (a spec, a pin) skips
  it: only the finding out and the record stay.
- Bad, because some of the work done in the pull request doesn't merge
  with it, beyond the record.

### Every related item, kept in the pull request until it is cleared

- Good, because it clears the most items in the fewest pull requests.
- Bad, because an item that needs a spec would hold its code in a pull
  request that can't merge it (spec 0001, R8), or the pull request would
  wait for that spec's own pull request; and one blocked item holds the
  others, a drawback ADR 0008 already names.

## More Information

This adds to ADR 0008, which isn't edited: it keeps its option, and
widens which items a pull request takes on. Spec 0005's R1, which set
"an item that needs a spec waits until a spec names it", is amended in
the same pull request of specs and ADRs to match, and the pull request
that builds that amendment changes CLAUDE.md. Look at this again if
items split back out begin to outnumber those cleared, or if pull
requests that take them on stop converging more often than those that
don't.
