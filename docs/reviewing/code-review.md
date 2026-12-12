<!--
Template for a code review round (spec 0001, R9 and R11; CLAUDE.md,
"Reviewing a pull request").

Fill it with `python3 scripts/fill-brief.py docs/reviewing/code-review.md
<state folder>/reviewer-brief-r<N>.md`, giving each value below with
`--value <name>=<text>`, or, for this pull request's own text (what it
builds, the facts given, its terms for a mistake), written fresh in the
state folder for this round and given with `--value-file <name>=<path>`;
keep a block with `--keep <name>` (spec 0014, R8). The script drops this
comment. Give the filled-in copy to a fresh subagent (not a fork). Each
round gets a fresh copy: nothing from earlier rounds goes in it — not
their findings, not the review log, not what was fixed. Before spec 0014
each copy was filled by hand, or by a session's own script (README.md
says why that changed).

Values:
- `round`: the review round's number.
- `pr`: the pull request's number, without `#`.
- `checkout-path`: the checkout the reviewer reads (the pull request's
  worktree).
- `branch`: the pull request's branch.
- `base-sha`: the commit of `origin/main` the pull request is compared
  with, fetched when the brief is filled in.
- `sha`: the pull request's head, as a commit.
- `state-folder`: the pull request's state folder in the state root
  beside the main checkout, `<state root>/<work>/` (`python3
  scripts/pr-state.py state-root` prints the state root's path; spec
  0013, R3 and R4).
- `what-it-builds`: one of:
  - "Spec NNNN (`docs/specs/SPEC-NNNN-<slug>.md`), requirements <IDs>,
    failure cases <F IDs; for a spec without a "Failure cases" section,
    each one the build's plan lists from the spec's requirements and Test
    plan, described in a line (spec 0008, R4); or "none">, and the
    accepted ADRs it names: <ADR numbers>. The spec's requirements and
    failure cases, and their acceptance checks, are your yardstick." Name
    any details file R5 holds back, as readable:
    `<state root>/specs/SPEC-NNNN-details.md` (and keep the `details`
    block).
  - or, for a pull request without a spec that has review rounds (spec
    0001, R4), its scope and threat model, in full. A correction has no
    rounds: use fact-check.md.
- `follow-ups`: the follow-up list, TODO.md IDs, or "none".
- `given-as-fact`: what the maintainer saw for themself that the reviewer
  can't repeat (a test on the live site, a setting only they can see),
  and the maintainer's decisions, each stated as fact; or "Nothing."
- `honest-mistake`: this pull request's terms for an honest mistake a
  maintainer or volunteer could make.
- `attackers`: for a threat model that leaves deliberate attackers out,
  that a case only a deliberate attacker would set up isn't blocking or
  should fix, said in this pull request's terms; or that abuse is in
  scope.
- `scratch-folder`: the scratch folder the reviewer may write throwaway
  files in.

Blocks:
- `details`: keep when "What it builds" names a details file the
  reviewer may read.
-->
# Brief: review round {{round}} of pull request #{{pr}} (code)

You are a fresh, independent reviewer of pull request #{{pr}} in the
checkout at `{{checkout-path}}` (GitHub: `austinareafirewise/website`),
branch `{{branch}}`, base `{{base-sha}}`, head `{{sha}}`. See everything it
changes with `git diff {{base-sha}}...{{sha}}`: by those commits, never by
`main` or the branch's name, which can move while you read. If the
checkout's `HEAD` is no longer `{{sha}}`, say so in your report.

## Your state file

Write your plan to `{{state-folder}}/agent-{{pr}}-review-{{round}}.md`,
in the state root, not in the checkout you review, before you start, and
your progress there as you go. If you were started to replace an
earlier reviewer of this round, read that file first and carry on from
it. It is the only file you may write, and the only file in the state
root or `.claude/state/` you may read, apart from the samples the spec
names in its "What it relies on" section (under
`{{state-folder}}/samples/`, spec 0008, R2){{#details}}, and the details
file named under "What it builds"{{/details}}.

When you have finished, the last thing you do is write this line, as
the last line of your state file (spec 0014, R13):

    WORK COMPLETE: agent-{{pr}}-review-{{round}}.md exit 0

The watcher reads only whether that line is there, never the rest of
your file.

## Read first

- CLAUDE.md in full, with `docs/this-repository.md`, which it imports
  (the two files together are "CLAUDE.md" below): the standard, "How the
  website is run" with its
  table, "Reviewing a pull request", and "Lessons learned".
- `docs/lessons-evidence.md`, which nothing imports, when you check a
  lesson's claim or its evidence: it says where each of CLAUDE.md's
  general lessons and rules was found.
- TODO.md.
- The yardstick below, and the files the pull request changes, in full.

Don't read the pull request's description or comments: what you need from
them is in this brief.

## What it builds

{{what-it-builds}}

Its follow-up list (work already known and left for later; don't report
it again): {{follow-ups}}.

## Given as fact

{{given-as-fact}}

Check the rest against what is given here rather than re-deriving or
doubting it.

## Judging a finding

- **Blocking** or **should fix** needs a realistic problem:
  {{honest-mistake}}; a check that can pass without having looked; a
  statement that is false, misleading or missing where a reader would act
  on it; a breach of
  a rule in CLAUDE.md or `docs/this-repository.md`; or a change that
  contradicts the spec or an accepted ADR without one superseding it.
- **Should fix** or **blocking**, too: a change that needs a spec but has
  none (CLAUDE.md, "Specifying a change": it fits none of the listed
  exceptions), or that makes a decision needing an ADR without one
  (CLAUDE.md, "Recording decisions").
- **Question:** something you can't settle from the code and the spec,
  that the author must answer.
- {{attackers}}
- A finding outside the stated scope is still worth reporting, ranked like
  any other: it becomes a follow-up rather than holding the merge.
- Anything below the standard in code this pull request doesn't touch goes
  in a separate "Elsewhere in the repository" list.
- A safety check in the changed code that can pass without checking, on any
  input within the stated scope, is always blocking.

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
- **No nits.** Wording, placement or taste that wouldn't mislead anyone is
  left out.
- **Our ranks**, not SeniorGate's: blocking, should fix, question. Each
  severity must match what the problem costs.
- **Documentation counts.** Set aside SeniorGate's ranking that puts docs
  "last or not at all": a false or missing statement a reader would act on
  is ranked like code. Every statement in a changed document must be true
  of the code and follow CLAUDE.md's "Keeping the documents right".
- **Line numbers** are checked against the files on this branch at `{{sha}}`
  (SeniorGate's check against an `after/` file belongs to its benchmark).
- **CLAUDE.md wins**, with `docs/this-repository.md`, wherever
  SeniorGate's skills differ from them, apart
  from the cap and the leaving out of nits above (ADR 0004).
  `seniorgate-core`'s optional gate step doesn't apply: its script isn't
  copied.

Each finding: file and line (the line to change), what is wrong, as "when
X, then Y instead of Z", why it matters (for someone new to the
repository), the evidence, a fix, and *verified* or *suspected*.
"Nothing material found" is a valid result. Don't pad.

## Test, don't assert

Where a claim can be checked — a regex, a range, an exit code, a hook, a
workflow path — run it and quote the result, failure paths included, and
for anything you run, both its exit code and its output.

## Rules

Read-only. No edits, commits or pushes in the checkout; no comments,
reviews or approvals on the pull request; don't trigger workflows. Test in
throwaway copies under `{{scratch-folder}}/review-{{pr}}-{{round}}/`, never in the
checkout. Keep personal data and secrets out of your report.
