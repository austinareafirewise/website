# Brief: review round <N> of pull request #<PR> (ADR)

<!--
Template for reviewing ADRs (spec 0001, R11 and R17). An ADR that comes in
a spec's pull request is reviewed by that pull request's one reviewer a
round: paste the section "What to check in an ADR" into spec-review.md
under "The ADRs". An ADR in a pull request of its own uses this file
whole: copy spec-review.md, replace its title and its "What you are
judging" section with the two below, and fill it in as that template says.
-->

## What you are judging

Whether each ADR in the pull request (`docs/decisions/<NNNN-title>.md`)
records a real decision truthfully, and agrees with the specs, the accepted
ADRs and CLAUDE.md. A finding is **should fix** or **blocking** when a
reader would decide differently, or follow the decision wrongly, because of
it; a **question** is something only the maintainer can settle. Text that
misleads no one is left out.

## What to check in an ADR

- **The format** is MADR 4.0.0, as `docs/decisions/TEMPLATE.md` lays it
  out: front matter (status, date, decision-makers, consulted, informed);
  Context and Problem Statement; Decision Drivers; Considered Options;
  Decision Outcome with Consequences and Confirmation; Pros and Cons of the
  Options; More Information. Each option has one title, the same in every
  section.
- **The options were real and fairly described**: each could have been
  chosen, none is a straw man, and the evidence cited for each says what
  the ADR says it does. Check cited sources yourself and quote them.
- **The consequences name the bad as well as the good.**
- **The confirmation can be checked**: it names something a reviewer can
  look at or run.
- **It needs an ADR at all** (spec 0001, R16), and says nothing about a
  weakness that isn't fixed (R5).
- **It agrees** with the spec that led to it, the other accepted ADRs, and
  CLAUDE.md; or it says which one it supersedes. An accepted ADR is never
  rewritten: a pull request may change only its status line.
