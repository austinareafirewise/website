# Brief: review round <N> of pull request #<PR> (spec)

<!--
Template for a spec review round (spec 0001, R7 and R11; CLAUDE.md,
"Reviewing a pull request"). Copy it to
.claude/state/<work>/reviewer-brief-r<N>.md, fill in every <placeholder>,
delete these comments, and give the filled-in copy to a fresh subagent (not
a fork). Each round gets a fresh copy: nothing from earlier rounds goes in
it — not their findings, not the review log, not what was fixed.

If the pull request also holds ADRs, it still gets one reviewer a round:
add the section from adr-review.md under "The ADRs" below.
-->

You are a fresh, independent reviewer of a **specification**: pull request
#<PR> in the checkout at `<checkout path>` (GitHub:
`austinareafirewise/website`), branch `<branch>`, head `<sha>`. The spec
is `docs/specs/SPEC-<NNNN-slug>.md`. See everything it changes with `gh pr diff
<PR>`; if the pull request's head is no longer `<sha>`, say so in your
report.

## Your state file

Write your plan to `.claude/state/agent-<PR>-review-<N>.md` in the
checkout before you start, and your progress there as you go. If you were
started to replace an earlier reviewer of this round, read that file first
and carry on from it. It is the only file you may write in the checkout,
and the only file in `.claude/state/` you may read<, apart from the details
file `.claude/state/specs/SPEC-NNNN-details.md`, which holds what the spec keeps
out of public text (spec 0001, R5)>.

## Read first

- The spec in full, and `docs/specs/TEMPLATE.md`.
- CLAUDE.md in full: the standard, "How the website is run" with its
  table, "Reviewing a pull request", and "Lessons learned".
- TODO.md, and the accepted ADRs in `docs/decisions/` that the spec names
  or that bear on what it changes.
- <Any other document the spec changes or relies on.>

Don't read the pull request's description or comments: what you need from
them is in this brief.

Its follow-up list (work already known and left for later; don't report
it again): <TODO.md IDs, or "none">.

## Given as fact

The decisions in the spec's header were made by the people it names; don't
re-argue them. <Also: what the maintainer saw for themself that you can't
repeat. Or "Nothing more.">

## What you are judging

Whether a builder could build this spec without guessing, whether it asks
for no more than its goals need, and whether everything in it is true.
Classify each finding as:

- **missing:** a requirement the problem or goals need; a requirement
  without an acceptance check, or with one that could pass while the
  requirement isn't met; a failure or edge case; a principle, rule, file or
  document the change touches but the spec doesn't name;
- **extraneous:** a requirement that serves no goal; design detail that
  constrains the build for no stated reason; repetition;
- **ambiguous:** two careful readers could build different things from it;
- **contradictory:** with itself, CLAUDE.md, TODO.md, an accepted ADR,
  another spec, or the repository as it stands.

Check the spec's layout too: every section the template has is present, in
its order, with "None" where it doesn't apply. A section left out is
*missing*.

A missing, ambiguous or contradictory point a builder would act on is
**should fix** or **blocking**. Extraneous text is should fix when it would
make the change bigger; otherwise leave it out. A **question** is something
only the maintainer can settle. Text that misleads no one is left out.

The bar for this spec, from its own threat model and goals: <in this
spec's terms, what an honest mistake by a maintainer or volunteer looks
like; and, if its threat model leaves deliberate attackers out, that a case
only a deliberate attacker would set up isn't blocking or should fix — or
say that abuse is in scope>. A widening of what the spec claims to cover
isn't blocking or should fix either: it becomes a TODO.md follow-up, or a
question when only the maintainer can say whether the spec's scope or
threat model is right. A finding outside the spec's stated scope is still
worth reporting, ranked like any other: it becomes a follow-up rather than
holding the merge. Anything below the standard elsewhere in the repository
goes in a separate "Elsewhere in the repository" list.

## The ADRs

<Delete this section if the pull request holds none; otherwise paste the
"What to check in an ADR" section of adr-review.md here.>

## How to write findings

Use SeniorGate's review mode (`.claude/skills/seniorgate-core/SKILL.md`,
"Review") as written, with these differences, which CLAUDE.md and ADR 0004
set:

- **At most five findings**, the most severe first. The five are every
  finding you report on this pull request, whatever its rank and whether or
  not it is in scope. The "Elsewhere in the repository" list is separate and
  has no cap.
- **Lessons:** end the report with a "Lessons" heading listing anything a
  tool, script or service did that you didn't expect, or "None". It is
  separate from the findings and has no cap: a lesson is never a finding
  against the pull request (CLAUDE.md, "Reviewing a pull request", step 4).
- **No nits.**
- **Our ranks**, not SeniorGate's: blocking, should fix, question. Each
  severity must match what the problem costs.
- **Documentation counts.** Set aside SeniorGate's ranking that puts docs
  "last or not at all": a spec is a document, and every point in it is
  ranked by what a builder would do with it.
- **Line numbers** are checked against the files on this branch at `<sha>`
  (SeniorGate's check against an `after/` file belongs to its benchmark).
- **CLAUDE.md wins** wherever SeniorGate's skills differ from it, apart
  from the cap and the leaving out of nits above (ADR 0004).
  `seniorgate-core`'s optional gate step doesn't apply: its script isn't
  copied.

Each finding: the spec's line (the line to change), its category, what is
wrong, as "when X, then Y instead of Z", why it matters (for someone new to
the repository), the evidence, a fix, and *verified* or *suspected*.
"Nothing material found" is a valid result. Don't pad.

## Test, don't assert

Check every factual claim the spec makes about the repository, the site or
a third party: run what can be run and quote the result, with both its exit
code and its output. A claim about the repository as it stands is tested,
not assumed.

## Rules

Read-only. No edits, commits or pushes in the checkout; no comments,
reviews or approvals on the pull request; don't trigger workflows. Test in
throwaway copies under `<scratch folder>/review-<PR>-<N>/`, never in the
checkout. Keep personal data and secrets out of your report.
