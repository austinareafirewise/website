<!--
Template for reviewing ADRs (spec 0001, R11 and R17). Two uses:

- An ADR that comes in a spec's pull request is reviewed by that pull
  request's one reviewer a round: spec-review.md takes in this file's
  section "What to check in an ADR", under "The ADRs", by its line
  `{{> adr-review.md What to check in an ADR}}`, in a block kept for a
  pull request that holds ADRs (spec 0014, R8). That section holds no
  placeholder, so the spec review's values are all it needs.
- An ADR in a pull request of its own uses this whole file, the section
  "Other specs and ADRs" included. Fill it with `python3
  scripts/fill-brief.py docs/reviewing/adr-review.md <state
  folder>/reviewer-brief-r<N>.md`, giving each value below with `--value
  <name>=<text>`, or, for this pull request's own text (the bar, the
  facts given, the search table), written fresh in the state folder for
  this round and given with `--value-file <name>=<path>` (spec 0014, R8).
  The script drops this comment. Give the filled-in copy to a fresh
  subagent (not a fork). Each round gets a fresh copy: nothing from
  earlier rounds goes in it — not their findings, not the review log,
  not what was fixed. Before spec 0014 each copy was filled by hand, or
  by a session's own script, and spec-review.md had this section pasted
  in by hand (README.md says why that changed).

Values:
- `round`: the review round's number.
- `pr`: the pull request's number, without `#`.
- `checkout-path`: the checkout the reviewer reads (the pull request's
  worktree).
- `branch`: the pull request's branch.
- `base-sha`: the commit of `origin/main` the pull request is compared
  with, fetched when the brief is filled in.
- `sha`: the pull request's head, as a commit.
- `adr-file`: the ADR's file name after `docs/decisions/`, as
  `ADR-NNNN-<title>.md`.
- `state-folder`: the pull request's state folder in the state root
  beside the main checkout, `<state root>/<work>/` (`python3
  scripts/pr-state.py state-root` prints the state root's path; spec
  0013, R3 and R4).
- `adr-sources`: the sources the ADR cites, or "Nothing more."
- `follow-ups`: the follow-up list, TODO.md IDs, or "none".
- `given-as-fact`: the maintainer's decisions, and what they saw for
  themself, that the ADR records, not to be re-argued; or "Nothing."
- `bar`: in the ADR's terms, what would lead a reader to decide
  differently or follow the decision wrongly; and, if the decision's
  threat model leaves deliberate attackers out, that a case only a
  deliberate attacker would set up isn't blocking or should fix.
- `search-table`: the table from the description's "Other specs and
  ADRs" section, a row for each place a search found, with the header
  row `| Search | Pattern | Files covered | Places found | What was done |`
  (CLAUDE.md, "Writing one").
- `scratch-folder`: the scratch folder the reviewer may write throwaway
  files in.

Blocks: none.
-->
# Brief: review round {{round}} of pull request #{{pr}} (ADR)

You are a fresh, independent reviewer of an **architectural decision
record**: pull request #{{pr}} in the checkout at
`{{checkout-path}}` (GitHub: `austinareafirewise/website`), branch
`{{branch}}`, base `{{base-sha}}`, head `{{sha}}`. The ADR is `docs/decisions/{{adr-file}}`. See
everything it changes with `git diff {{base-sha}}...{{sha}}`: by those
commits, never by `main` or the branch's name, which can move while you
read. If the checkout's `HEAD` is no longer `{{sha}}`, say so in your
report.

## Your state file

Write your plan to `{{state-folder}}/agent-{{pr}}-review-{{round}}.md`,
in the state root, not in the checkout you review, before you start, and
your progress there as you go. If you were started to replace an
earlier reviewer of this round, read that file first and carry on from
it. It is the only file you may write, and the only file in the
state root or `.claude/state/` you may read.

When you have finished, the last thing you do is write this line, as
the last line of your state file (spec 0014, R13):

    WORK COMPLETE: agent-{{pr}}-review-{{round}}.md exit 0

The watcher reads only whether that line is there, never the rest of
your file.

## Read first

- The ADR in full, and `docs/decisions/TEMPLATE.md`.
- CLAUDE.md in full, with `docs/this-repository.md`, which it imports
  (the two files together are "CLAUDE.md" below): the standard, "How the
  website is run" with its
  table, "Recording decisions", "Reviewing a pull request", and "Lessons
  learned".
- `docs/lessons-evidence.md`, which nothing imports, when you check a
  lesson's claim or its evidence: it says where each of CLAUDE.md's
  general lessons and rules was found.
- TODO.md, the other accepted ADRs in `docs/decisions/`, and the specs in
  `docs/specs/` that the ADR names or that bear on it.
- {{adr-sources}}

Don't read the pull request's description or comments: what you need from
them is in this brief.

Its follow-up list (work already known and left for later; don't report
it again): {{follow-ups}}.

## Given as fact

{{given-as-fact}}

Only the maintainer's decisions are given as fact. A choice the ADR or its
spec marks as the author's (Claude's) is open to review like the rest of it
(spec 0008, R1).

## What you are judging

Whether the ADR records a real decision truthfully, and agrees with the
specs, the accepted ADRs, CLAUDE.md and `docs/this-repository.md`. A
finding is **should fix** or
**blocking** when a reader would decide differently, or follow the decision
wrongly, because of it; a **question** is something only the maintainer can
settle. Text that misleads no one is left out.

The bar for this ADR: {{bar}}. A widening of what the
decision covers isn't blocking or should fix either: it becomes a TODO.md
follow-up, or a question when only the maintainer can say whether the
decision's scope is right. A finding outside the ADR's scope is still worth
reporting, ranked like any other: it becomes a follow-up rather than
holding the merge. Anything below the standard elsewhere in the repository
goes in a separate "Elsewhere in the repository" list.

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
- **It needs an ADR at all** (CLAUDE.md, "Recording decisions"), and says
  nothing about a weakness that isn't fixed.
- **It agrees** with the spec that led to it, if any, the other accepted
  ADRs, CLAUDE.md and `docs/this-repository.md`; or it says which one it
  supersedes. An accepted ADR is
  never rewritten: a pull request may change only its status line.

## Other specs and ADRs

The author searched every spec and every other ADR for each rule this ADR
sets or changes (spec 0008, R6). Their list follows; check that the search
was done and the list is complete. A disagreement it missed is a
*contradictory* finding (spec 0008, R6).

{{search-table}}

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
  "last or not at all": an ADR is a document, and every point in it is
  ranked by what a reader would do with it.
- **Line numbers** are checked against the files on this branch at `{{sha}}`
  (SeniorGate's check against an `after/` file belongs to its benchmark).
- **CLAUDE.md wins**, with `docs/this-repository.md`, wherever
  SeniorGate's skills differ from them, apart
  from the cap and the leaving out of nits above (ADR 0004).
  `seniorgate-core`'s optional gate step doesn't apply: its script isn't
  copied.

Each finding: the ADR's line (the line to change), what is wrong, as "when
X, then Y instead of Z", why it matters (for someone new to the
repository), the evidence, a fix, and *verified* or *suspected*.
"Nothing material found" is a valid result. Don't pad.

## Test, don't assert

Check every factual claim the ADR makes about the repository, the site or
a third party: run what can be run and quote the result, with both its exit
code and its output.

## Rules

Read-only. No edits, commits or pushes in the checkout; no comments,
reviews or approvals on the pull request; don't trigger workflows. Test in
throwaway copies under `{{scratch-folder}}/review-{{pr}}-{{round}}/`, never in the
checkout. Keep personal data and secrets out of your report.
