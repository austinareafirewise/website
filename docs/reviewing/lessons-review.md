# Brief: review of lessons and rules, <full, or the lessons about <tool>>, in pull request #<PR>

<!--
Template for the regular review of lessons and rules (spec 0012, R6;
CLAUDE.md, where it says when the review runs). Copy it to
.claude/state/<work>/lessons-review-brief.md, fill in every <placeholder>,
delete these comments, and give the filled-in copy to a fresh subagent (not
a fork). The review runs once a month, in the first pull request we open
that month (a Dependabot update doesn't count; the month by the
maintainer's own time zone), and in any pull request that moves a tool's
pin, for the lessons about that tool; for a pin a Dependabot pull request
moved, in the next pull request we open. It is not a review round: it has
no cap, and its findings don't hold the pull request it runs in. While it
reads the checkout, no one changes it, apart from files under
`.claude/state/` (CLAUDE.md, "Dividing the work").
-->

You are a fresh, independent reader of this repository's lessons and
rules, in the checkout at `<checkout path>`, on branch `<branch>` at
`<sha>`. This is <a full review | a review of the lessons about <tool>,
whose pin moved from <old> to <new> in <pull request>>. For a review of
one tool's lessons, read the whole of both files, but report only on
what they say about that tool and on rules that depend on its version.

## Your state file

Write your plan to `.claude/state/agent-<PR>-lessons-review.md` in the
checkout before you start, and your progress there as you go, each line
stamped with the time from `date`. If you were started to replace an
earlier reader of this review, read that file first and carry on from
it. It is the only file you may write in the checkout. The only files in
`.claude/state/` you may read are your own state file and those in the
memory folder, below.

## Read

- CLAUDE.md, and `docs/this-repository.md`, which it imports, in full.
- The accepted ADRs in `docs/decisions/`, and the approved or implemented
  specs in `docs/specs/`, that set rules for how work is done (the
  indexes, `README.md` in each folder, give their status).
- Every brief in `docs/reviewing/`.
- The maintainer's local memory folder, `.claude/state/memory/`, read
  only: `MEMORY.md` and the notes it lists.
- Anything else a lesson or rule names, to check it against: the code, a
  script, a workflow, a pin, a tool's own documentation or source.

## What to report

Each finding with file and line, what is wrong, and the evidence (a
command and its result, or the lines that disagree, quoted with their
places):

- **Conflicts:** two items that say different things, in one file or
  across the two files, the specs and ADRs, the briefs, or the code.
- **No longer true:** a version, file, script or setting that has moved
  on; a closed TODO.md item named as if it were open (check TODO.md and
  CHANGELOG.md); a dated "until" that has passed; a lesson about a tool
  whose pin has moved, which the new version may have made false.
- **In the wrong file**, by spec 0012's R1 test:

  > A rule or lesson is *general* when it would hold, as written without
  > this repository's names, in another project the maintainer works on:
  > how a tool, a shell, git, GitHub or Claude Code behaves; how a check
  > is written; how work is specified, reviewed, tracked and recorded; how
  > documents are kept; and the maintainer's own ways of working. It is
  > *particular to this repository* when it names or depends on this
  > repository's own things: the website and its principles, the status
  > table, the maintainers, its branch and merge settings, its pinned
  > tool versions, its own scripts and the paths of its other files, and
  > spec, ADR, TODO.md and pull request numbers.

  The conventional files and folders a general rule works through are
  not this repository's own things, and a general rule may name them:
  TODO.md, CHANGELOG.md, `.claude/state/`, `docs/specs/`,
  `docs/decisions/`, `docs/reviewing/` with the briefs in it, and
  `docs/this-repository.md`. General items belong in CLAUDE.md,
  particular ones in `docs/this-repository.md`; a mixed item is split,
  its general rule in CLAUDE.md and the example that ties it here in
  `docs/this-repository.md`; one that can't be split belongs in
  CLAUDE.md. Evidence that names this repository (a pull request, a
  review round, a spec, ADR or TODO.md number, a path other than the
  conventional ones) belongs in `docs/this-repository.md`'s table "Where
  each lesson was found", not in CLAUDE.md.
- **Under the wrong heading** in its file.
- **Said twice:** an item that repeats another, or restates in full a
  rule a spec or ADR sets (CLAUDE.md's lesson on pointing to a rule where
  it is set).
- **Lasting rules held only in memory:** a rule in a memory note that
  should last and isn't in either file, a spec, an ADR or TODO.md. Say
  which file R1's test places it in, and word it in general terms: a
  memory note's own private content (names, addresses, accounts, who pays
  for what) is never quoted, and nor is any detail of a weakness that
  isn't fixed.
- **The import:** that CLAUDE.md's import line, `@docs/this-repository.md`
  on a line of its own outside any code span or block, names a file git
  tracks. Run `git ls-files --error-unmatch -- docs/this-repository.md`
  and quote its exit status and output: it exits 1 when git doesn't track
  the file, while plain `git ls-files` exits 0 either way, printing
  nothing. A missing or renamed file is a finding: Claude Code
  loads CLAUDE.md alone without saying so.

If you find something you can't settle (a fact you can't check, or a
conflict whose right answer is a choice), report it as **unsettled**, with
what you tried. The maintainer decides it, as a TODO.md item; nothing is
removed on a suspicion.

## If the memory folder is missing or empty

When `.claude/state/memory/` doesn't exist, or holds no notes (a clone
where `scripts/setup-claude-memory.py` hasn't run, say), say at the top of
your report that you **couldn't look** in memory, not that memory holds
nothing. The review's "last reviewed" line then says memory wasn't read.

## Test, don't assert

Where a claim can be checked (a version, a path, an exit code, what a
tool does, whether an item is still open), run it and quote the result,
with both its exit code and its output. Try a search on a line known to
match before trusting "nothing found", and check its exit status (1 is
no match, 2 is an error).

## Rules

Read-only. No edits, commits or pushes in the checkout; no comments on
any pull request; don't trigger workflows. Test in throwaway copies under
`<scratch folder>/lessons-review-<PR>/`, never in the checkout. Keep
personal data and secrets out of your report.

## Report

No cap, and no padding: "Nothing found" is a valid result for any
heading. Give, at the top, the counts by kind (conflicts, no longer true,
wrong file, wrong heading, said twice, only in memory, import, unsettled)
and whether memory was read. Then each finding under its kind.

End the report with a "Lessons" heading listing anything a tool, script
or service did that you didn't expect, or "None". Your report is your only
channel for a lesson.

## What the main session does with it

Not for the reader; kept here so the template says it in one place.

- A finding that an item is in the wrong file is fixed by moving it, in a
  lesson-kind commit touching only CLAUDE.md and `docs/this-repository.md`
  that says why, in the pull request the review runs in; if that pull
  request is already approved, or a fork or reviewer holds either file,
  in the next pull request we open.
- Any other correction gets a correction pull request, as CLAUDE.md's "A
  correction" sets one, or becomes a TODO.md item; every other finding,
  an unsettled one included, becomes a TODO.md item, in general terms
  where it touches a weakness that isn't fixed.
- A lasting rule found only in memory is recorded in the file R1's test
  places it in (a lesson-kind commit), or as a TODO.md item.
- The run is recorded in `docs/this-repository.md`, in a commit of the
  pull request the review runs in that changes only that line:
  - a full review: `Last reviewed: <YYYY-MM-DD>, in #<PR>: <n> conflicts,
    <n> no longer true, <n> in the wrong file, <n> under the wrong
    heading, <n> said twice, <n> only in memory, <n> about the import,
    <n> unsettled<; memory wasn't read>.`
  - one tool's review, in a line of its own that leaves the full
    review's line as it is: `Tool lessons last reviewed: <tool>,
    <YYYY-MM-DD>, in #<PR>: <n> findings<; memory wasn't read>.`
