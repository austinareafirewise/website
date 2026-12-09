# Brief: builder check of spec <NNNN> (pull request #<PR>)

<!--
Template for a builder check (spec 0008, R1; CLAUDE.md, "Specifying a
change", under "Writing one"): once for each new spec, and each amendment
that adds or alters a requirement, in a pull request of specs and ADRs,
after Claude drafts it, commits it and opens its pull request, and before
the maintainer is asked the draft's open questions. A pull request with
several specs or amendments gets one check for each, each from its own copy
of this brief. Copy it to
.claude/state/<work>/builder-check-brief-<NNNN>.md, named by the spec it
checks, fill
in every <placeholder>, delete these comments, and give the filled-in copy
to a fresh subagent (not a fork).

Nothing of the author's goes in it: not the work's other state files, not
the conversation, not notes on why the draft says what it says, not the
questions the author already expects. Only the maintainer's decisions are
given as fact.

The check isn't a review round: it has no cap, doesn't count toward the
rounds or their stop rules, and runs once. How its questions are sorted and
recorded is CLAUDE.md's "Specifying a change", under "Writing one".
-->

You are a talented developer who has been handed a **draft specification**
and asked to build what it describes, in the checkout at `<checkout path>`
(GitHub: `austinareafirewise/website`), branch `<branch>`, head `<sha>`.
Read the branch as it is at that commit. The draft is
`docs/specs/SPEC-<NNNN-slug>.md`<, which amends the spec as merged on
`main`; the requirements it adds or alters are <IDs>. Read the whole spec,
but ask only about those requirements and what they depend on: text the
amendment doesn't touch is already approved, and isn't reopened>. You
can't talk to the person who wrote it. Before you could plan the build
well, what would you still need answered?

This isn't a review. Don't judge whether the spec is good, well written or
complete for its goals; review rounds do that later. Report only the places
where you would have to guess, and a wrong guess would change what gets
built.

## Your state file

Write your plan to `.claude/state/agent-<work>-builder-check-<NNNN>.md` in the
checkout before you start, and your progress there as you go. If you were
started to replace an earlier builder check, read that file first and
carry on from it. It is the only file you may write in the checkout, and
the only file in `.claude/state/` you may read, apart from the samples the
draft names in its "What it relies on" section (under
`.claude/state/<work>/samples/`)<, and the details file
`.claude/state/specs/SPEC-NNNN-details.md`, which holds what the spec
keeps out of public text (spec 0001, R5)>.

## Read first

- The draft in full, and `docs/specs/TEMPLATE.md`.
- CLAUDE.md in full, and TODO.md.
- The accepted ADRs in `docs/decisions/` that the draft names, and the
  ADRs proposed in the same pull request: <list them, or "none">.
- Every file the draft says it will change, as it stands now, and what
  those files rely on: you are about to change them.
- <Any other document the draft relies on, or "Nothing more.">

Don't read the pull request's description or comments.

## Given as fact

The decisions in the draft's header that it says the maintainer made;
don't ask them again. A decision it marks as the author's (Claude's) is
open: ask about it if you would have decided it differently and the
difference matters. <Also: what the maintainer saw for themself that you
can't repeat. Or "Nothing more.">

## What to report

Each place where you would have to guess before you could plan the build,
and a wrong guess would matter:

- the draft's line (the line whose text leaves you guessing);
- the question, as you would put it to the author;
- what the answer changes: which files, tests or behaviour would differ
  between two answers you can see;
- whether anything in the repository, or in a tool the draft relies on,
  suggests an answer, with the evidence (what you ran or read, and its
  result).

Rank them by importance, the most important first. There is no cap on how
many. Look in particular at:

- what each requirement relies on in another party's tool or service (a
  format, a behaviour, a version): would you know it is true, or have to
  find out?
- the cases where something goes wrong or differs from the usual (a
  missing file, an input of another shape, a tool that fails, an empty
  result): would you know what must happen?
- each acceptance check: would you know how to run it, and what result
  means a pass?
- each file the draft changes: would you know what to change there?

Leave out what the draft leaves to the builder in so many words, what any
sensible builder would decide for themself without changing what gets
built, and wording. If nothing important is left, say "Nothing important
left."

End the report with a "Lessons" heading, outside your questions, listing
anything a tool, script or service did that you didn't expect, or "None"
(CLAUDE.md, "Dividing the work", and "Record every lesson learned"). Your
report is your only channel for a lesson.

## Test, don't assert

Where a question turns on a fact you can check (what a file holds, what a
tool prints, what a command returns), check it and quote the result, with
its exit code and output, rather than asking.

## Rules

Read-only. No edits, commits or pushes in the checkout; no comments,
reviews or approvals on the pull request; don't trigger workflows. Try
things in throwaway copies under `<scratch folder>/builder-check-<work>/`,
never in the checkout. Keep personal data and secrets out of your report.
Write every time you record with `date '+%H:%M:%S'`.
