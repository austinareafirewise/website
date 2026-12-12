<!--
Template for a builder check (CLAUDE.md, "Specifying a change", under
"Writing one"). Spec 0008, R1, says when one runs and when it doesn't,
and what it reads; where a pull request has several specs or amendments
that need one, each gets its own copy of this brief, named by the spec it
checks.

Nothing of the author's goes in it: not the work's other state files, not
the conversation, not notes on why the draft says what it says, not the
questions the author already expects. Only the maintainer's decisions are
given as fact.

The check isn't a review round: it has no cap, doesn't count toward the
rounds or their stop rules, and runs once. How its questions are sorted and
recorded is CLAUDE.md's "Specifying a change", under "Writing one".

Fill it with `python3 scripts/fill-brief.py docs/reviewing/builder-check.md
<state folder>/builder-check-brief-<NNNN>.md`, giving each value below
with `--value <name>=<text>`, or, for this pull request's own text (the
facts given), written fresh in the state folder for this check and given
with `--value-file <name>=<path>`; keep a block with `--keep <name>`
(spec 0014, R8). The script drops this comment. Give the filled-in copy
to a fresh subagent (not a fork). Before spec 0014 each copy was filled by
hand, or by a session's own script (README.md says why that changed).

Values:
- `spec-number`: the spec's number, NNNN.
- `pr`: the pull request's number, without `#`.
- `checkout-path`: the checkout the builder reads (the pull request's
  worktree).
- `branch`: the pull request's branch.
- `sha`: the pull request's head, as a commit.
- `spec-file`: the draft's file name after `docs/specs/`, as
  `SPEC-NNNN-<slug>.md`.
- `base-sha`: (in the `amendment` block) the commit of `origin/main` the
  pull request is compared with, fetched when the brief is filled in.
- `requirement-ids`: (in the `amendment` block) the IDs of the
  requirements the amendment adds or alters.
- `state-folder`: the pull request's state folder in the state root
  beside the main checkout, `<state root>/<work>/` (`python3
  scripts/pr-state.py state-root` prints the state root's path; spec
  0013, R3 and R4).
- `work`: the work's name, the last part of the state folder.
- `run-suffix`: `-2`, `-3` for a second or third builder check of the
  same spec in the same pull request, or empty (`--value run-suffix=`)
  for the first, so each run has a state file of its own (CLAUDE.md's
  lesson "Give each run its own state file").
- `details-file`: (in the `details` block) the details file,
  `<state root>/specs/SPEC-NNNN-details.md`, which holds what the spec
  keeps out of public text (spec 0001, R5).
- `adrs-proposed`: the ADRs proposed in the same pull request, or "none".
- `other-docs`: any other document the draft relies on, or "Nothing
  more."
- `also-given`: what the maintainer saw for themself that the builder
  can't repeat; or "Nothing more."
- `scratch-folder`: the scratch folder the builder may write throwaway
  files in.

Blocks:
- `amendment`: keep when the draft amends an approved spec, so only the
  requirements it adds or alters are asked about.
- `details`: keep when the spec holds back details of a weakness that
  isn't fixed, so the builder may read them.
-->
# Brief: builder check of spec {{spec-number}} (pull request #{{pr}})

You are a talented developer who has been handed a **draft specification**
and asked to build what it describes, in the checkout at `{{checkout-path}}`
(GitHub: `austinareafirewise/website`), branch `{{branch}}`, head `{{sha}}`.
Read the branch as it is at that commit, never by the branch's name,
which can move while you read. The draft is
`docs/specs/{{spec-file}}`{{#amendment}}, which amends the spec as it is at
`{{base-sha}}` (`git show {{base-sha}}:docs/specs/{{spec-file}}`);
the requirements it adds or alters are {{requirement-ids}}. Read the whole
spec, but ask only about those requirements and what they depend on: text
the amendment doesn't touch is already approved, and isn't
reopened{{/amendment}}. You
can't talk to the person who wrote it. Before you could plan the build
well, what would you still need answered?

This isn't a review. Don't judge whether the spec is good, well written or
complete for its goals; review rounds do that later. Report only the places
where you would have to guess, and a wrong guess would change what gets
built.

## Your state file

Write your plan to
`{{state-folder}}/agent-{{work}}-builder-check-{{spec-number}}{{run-suffix}}.md`, in the
state root, not in the checkout you read, before you start,
and your progress there as you go. If you were started to replace an
earlier builder check, read that file first and carry on from it. It is
the only file you may write, and the only file in the state root or
`.claude/state/` you may read, apart from the samples the draft names in
its "What it relies on" section (under
`{{state-folder}}/samples/`){{#details}}, and the details file
`{{details-file}}`, which holds what the spec keeps out of public text (spec 0001, R5){{/details}}.

When you have finished, the last thing you do is write this line, as
the last line of your state file (spec 0014, R13):

    WORK COMPLETE: agent-{{work}}-builder-check-{{spec-number}}{{run-suffix}}.md exit 0

The watcher reads only whether that line is there, never the rest of
your file.

## Read first

- The draft in full, and `docs/specs/TEMPLATE.md`.
- CLAUDE.md in full, with `docs/this-repository.md`, which it imports,
  and TODO.md.
- The accepted ADRs in `docs/decisions/` that the draft names, and the
  ADRs proposed in the same pull request: {{adrs-proposed}}.
- Every file the draft says it will change, as it stands now, and what
  those files rely on: you are about to change them.
- {{other-docs}}

Don't read the pull request's description or comments.

## Given as fact

The decisions in the draft's header that it says the maintainer made;
don't ask them again. A decision it marks as the author's (Claude's)
isn't given as fact: ask about it only where its text still leaves a
builder guessing. Whether the call was right is for the review rounds,
not for you. Also given:
{{also-given}}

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
things in throwaway copies under `{{scratch-folder}}/builder-check-{{work}}{{run-suffix}}/`,
never in the checkout. Keep personal data and secrets out of your report.
Write every time you record with `date '+%H:%M:%S'`.
