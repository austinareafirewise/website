<!--
Template for a spec review round (spec 0001, R7 and R11; CLAUDE.md,
"Reviewing a pull request"). If the pull request also holds ADRs, it
still gets one reviewer a round: keep the `adrs` block, and the script
takes in adr-review.md's section "What to check in an ADR" under "The
ADRs" (spec 0014, R8).

Fill it with `python3 scripts/fill-brief.py docs/reviewing/spec-review.md
<state folder>/reviewer-brief-r<N>.md`, giving each value below with
`--value <name>=<text>`, or, for this pull request's own text (the bar,
the facts given, the search table), written fresh in the state folder for
this round and given with `--value-file <name>=<path>`; keep a block with
`--keep <name>` (spec 0014, R8). The script drops this comment. Give the
filled-in copy to a fresh subagent (not a fork). Each round gets a fresh
copy: nothing from earlier rounds goes in it — not their findings, not
the review log, not what was fixed. Before spec 0014 each copy was filled
by hand, or by a session's own script, and the ADR section was pasted in
by hand (README.md says why that changed).

Values:
- `round`: the review round's number.
- `pr`: the pull request's number, without `#`.
- `checkout-path`: the checkout the reviewer reads (the pull request's
  worktree).
- `branch`: the pull request's branch.
- `base-sha`: the commit of `origin/main` the pull request is compared
  with, fetched when the brief is filled in.
- `sha`: the pull request's head, as a commit.
- `spec-file`: the spec's file name after `docs/specs/`, as
  `SPEC-NNNN-<slug>.md`.
- `state-folder`: the pull request's state folder in the state root
  beside the main checkout, `<state root>/<work>/` (`python3
  scripts/pr-state.py state-root` prints the state root's path; spec
  0013, R3 and R4).
- `details-file`: (in the `details` block) the details file,
  `<state root>/specs/SPEC-NNNN-details.md`, which holds what the spec
  keeps out of public text (spec 0001, R5).
- `other-docs`: any other document the spec changes or relies on.
- `follow-ups`: the follow-up list, TODO.md IDs, or "none".
- `also-given`: what the maintainer saw for themself that the reviewer
  can't repeat; or "Nothing more."
- `search-table`: the table from the description's "Other specs and
  ADRs" section, a row for each place a search found, with the header
  row `| Search | Pattern | Files covered | Places found | What was done |`
  (CLAUDE.md, "Writing one").
- `bar`: in this spec's terms, what an honest mistake by a maintainer or
  volunteer looks like; and, if its threat model leaves deliberate
  attackers out, that a case only a deliberate attacker would set up
  isn't blocking or should fix, or that abuse is in scope.
- `scratch-folder`: the scratch folder the reviewer may write throwaway
  files in.

Blocks:
- `details`: keep when the spec holds back details of a weakness that
  isn't fixed, so the reviewer may read them.
- `adrs`: keep when the pull request holds ADRs; it brings in "The ADRs"
  with adr-review.md's section "What to check in an ADR".
-->
# Brief: review round {{round}} of pull request #{{pr}} (spec)

You are a fresh, independent reviewer of a **specification**: pull request
#{{pr}} in the checkout at `{{checkout-path}}` (GitHub:
`austinareafirewise/website`), branch `{{branch}}`, base `{{base-sha}}`,
head `{{sha}}`. The spec is `docs/specs/{{spec-file}}`. See
everything it changes with `git diff {{base-sha}}...{{sha}}`: by those
commits, never by `main` or the branch's name, which can move while you
read. If the checkout's `HEAD` is no longer `{{sha}}`, say so in your
report.

## Your state file

Write your plan to `{{state-folder}}/agent-{{pr}}-review-{{round}}.md`,
in the state root, not in the checkout you review, before you start, and
your progress there as you go. If you were started to replace an
earlier reviewer of this round, read that file first and carry on from
it. It is the only file you may write, and the only file in the state
root or `.claude/state/` you may read, apart from the samples the spec
names in its "What it relies on" section (under
`{{state-folder}}/samples/`, spec 0008, R2){{#details}}, and the details file `{{details-file}}`, which holds what the spec keeps out of
public text (spec 0001, R5){{/details}}.

When you have finished, the last thing you do is write this line, as
the last line of your state file (spec 0014, R13):

    WORK COMPLETE: agent-{{pr}}-review-{{round}}.md exit 0

The watcher reads only whether that line is there, never the rest of
your file.

## Read first

- The spec in full, and `docs/specs/TEMPLATE.md`.
- CLAUDE.md in full, with `docs/this-repository.md`, which it imports
  (the two files together are "CLAUDE.md" below): the standard, "How the
  website is run" with its
  table, "Reviewing a pull request", and "Lessons learned".
- `docs/lessons-evidence.md`, which nothing imports, when you check a
  lesson's claim or its evidence: it says where each of CLAUDE.md's
  general lessons and rules was found.
- TODO.md, and the accepted ADRs in `docs/decisions/` that the spec names
  or that bear on what it changes.
- {{other-docs}}

Don't read the pull request's description or comments: what you need from
them is in this brief.

Its follow-up list (work already known and left for later; don't report
it again): {{follow-ups}}.

## Given as fact

The decisions in the spec's header that it says the maintainer made;
don't re-argue them. A decision it marks as the author's (Claude's),
including one settled from the builder check (spec 0008, R1), is open to
review like the rest of the spec. Also given:
{{also-given}}

Until the pull request that built spec 0008 (2026-12-09), every decision
in the header was given as fact, whoever made it. Since then Claude
settles some of the builder check's questions as its own calls (spec
0008, R1), and a call no one has checked shouldn't bind a reviewer, so
only the maintainer's decisions are given as fact.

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
- **contradictory:** with itself, CLAUDE.md, `docs/this-repository.md`,
  TODO.md, an accepted ADR,
  another spec, or the repository as it stands.

Check the spec's layout too: every section the template has is present, in
its order, with "None" where it doesn't apply. A section left out is
*missing*. For a spec whose pull request was opened before the pull request
that built spec 0008 merged, the template's "Failure cases" and "What it
relies on" sections aren't asked for; after it, they are asked for in full
of a new spec, and of an amendment that adds or alters a requirement, for
what it adds or alters (spec 0008, R2), but not of a spec that only gains
a pointer to another under spec 0008's R6, which adds neither section.

Three checks of the spec's content, each with the kind of finding its
failure is:

- **What it relies on** (spec 0008, R2): every behaviour or format of
  something outside this repository that a requirement relies on is
  listed, and each listed one's evidence shows what the spec says. Read
  the samples it names. Report, as a finding, any personal data you see in
  a named sample or in what the spec quotes from one.
- **Failure cases** (spec 0008, R3): judge the list complete against the
  requirements and what they rely on. A case a builder would meet that
  isn't listed, or one listed without a check, is missing.
- **Other specs and ADRs** (spec 0008, R6): the author searched every
  other spec and ADR for each rule this one sets or changes. Their list
  follows; check that the search was done and the list is complete. A
  disagreement it missed is *contradictory*.

{{search-table}}

A missing, ambiguous or contradictory point a builder would act on is
**should fix** or **blocking**. Extraneous text is should fix when it would
make the change bigger; otherwise leave it out. A **question** is something
only the maintainer can settle. Text that misleads no one is left out.

The bar for this spec, from its own threat model and goals: {{bar}}.
A widening of what the spec claims to cover isn't blocking or should
fix either: it becomes a TODO.md follow-up, or a question when only the maintainer can say whether the spec's scope or
threat model is right. A finding outside the spec's stated scope is still
worth reporting, ranked like any other: it becomes a follow-up rather than
holding the merge. Anything below the standard elsewhere in the repository
goes in a separate "Elsewhere in the repository" list.

{{#adrs}}
## The ADRs

{{> adr-review.md What to check in an ADR}}
{{/adrs}}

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
- **Line numbers** are checked against the files on this branch at `{{sha}}`
  (SeniorGate's check against an `after/` file belongs to its benchmark).
- **CLAUDE.md wins**, with `docs/this-repository.md`, wherever
  SeniorGate's skills differ from them, apart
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
throwaway copies under `{{scratch-folder}}/review-{{pr}}-{{round}}/`, never in the
checkout. Keep personal data and secrets out of your report.
