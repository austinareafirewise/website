<!--
Template for the regular review of lessons and rules (spec 0012, R6;
CLAUDE.md, where it says when the review runs). The review runs once a
month, in the first pull request we open that month (a Dependabot update
doesn't count; the month by the maintainer's own time zone), and in any
pull request that moves a tool's pin, for the lessons about that tool;
for a pin a Dependabot pull request moved, in the next pull request we
open, which, with pull requests worked in worktrees, is the one whose
brief the coordinating session gives it to (CLAUDE.md, "Nothing waits
outside the repository"; spec 0013, R8). It is not a review round: it has
no cap, and its findings don't hold the pull request it runs in. While it
reads the checkout, no one changes it, apart from files under
`.claude/state/` and the state root (CLAUDE.md, "Dividing the work").

Fill it with `python3 scripts/fill-brief.py docs/reviewing/lessons-review.md
<state folder>/lessons-review-brief<-N>.md`, giving each value below with
`--value <name>=<text>`, and keeping exactly one of the blocks `full` and
`tool` with `--keep <name>` (spec 0014, R8). The script drops this
comment. Give the filled-in copy to a fresh subagent (not a fork). Before
spec 0014 each copy was filled by hand, or by a session's own script
(README.md says why that changed). The angle-bracketed forms in the last
section, "What the main session does with it", show the form of the
record line and are not filled in.

Values:
- `scope`: for the title: "full", or "the lessons about <tool>".
- `pr`: the pull request's number, without `#`.
- `checkout-path`: the checkout the reader reads (the pull request's
  worktree).
- `branch`: the pull request's branch.
- `sha`: the pull request's head, as a commit.
- `tool`: (in the `tool` block) the tool whose lessons are reviewed.
- `old-pin`: (in the `tool` block) the version its pin moved from.
- `new-pin`: (in the `tool` block) the version its pin moved to.
- `pin-pr`: (in the `tool` block) the pull request that moved the pin.
- `state-folder`: the pull request's state folder in the state root
  beside the main checkout, `<state root>/<work>/` (`python3
  scripts/pr-state.py state-root` prints the state root's path; spec
  0013, R4).
- `run-suffix`: `-2`, `-3` for a second or third review in the same pull
  request, or empty (`--value run-suffix=`) for the first.
- `state-root`: the state root, whose `memory/` folder the reader reads.
- `scratch-folder`: the scratch folder the reader may write throwaway
  files in.

Blocks:
- `full`: keep for a full review.
- `tool`: keep for a review of one tool's lessons after its pin moved.
-->
# Brief: review of lessons and rules, {{scope}}, in pull request #{{pr}}

You are a fresh, independent reader of this repository's lessons and
rules, in the checkout at `{{checkout-path}}`, on branch `{{branch}}` at
`{{sha}}`: read it at that commit, never by the branch's name, which can
move while you read. This is {{#full}}a full review.{{/full}}{{#tool}}a
review of the lessons about {{tool}}, whose pin moved from {{old-pin}} to
{{new-pin}} in {{pin-pr}}. Read the whole of both files, but report only
on what they say about that tool and on rules that depend on its
version.{{/tool}}

## Your state file

Write your plan to
`{{state-folder}}/agent-{{pr}}-lessons-review{{run-suffix}}.md`, in the
state root, not in the checkout you read, before you start (`-2`,
`-3` for a second or third review in the same pull request, so no run
writes into an earlier one's file), and your progress there as you go,
each line stamped with the time from `date`. If you were started to
replace an earlier reader of this review, read that file first and carry
on from it. It is the only file you may write. The only files in
the state root or `.claude/state/` you may read are your own state
file and those in the memory folder, below.

When you have finished, the last thing you do is write this line, as
the last line of your state file (spec 0014, R13):

    WORK COMPLETE: agent-{{pr}}-lessons-review{{run-suffix}}.md exit 0

The watcher reads only whether that line is there, never the rest of
your file.

## Read

- CLAUDE.md, and `docs/this-repository.md`, which it imports, in full;
  and `docs/lessons-evidence.md`, which nothing imports, where the
  evidence for CLAUDE.md's general lessons and rules is.
- The accepted ADRs in `docs/decisions/`, and the approved or implemented
  specs in `docs/specs/`, that set rules for how work is done (the
  indexes, `README.md` in each folder, give their status).
- Every brief in `docs/reviewing/`.
- The maintainer's local memory folder, `{{state-root}}/memory/`, read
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
  `docs/decisions/`, `docs/reviewing/` with the briefs in it,
  `docs/this-repository.md`, and the evidence file
  `docs/lessons-evidence.md`. General items belong in CLAUDE.md,
  particular ones in `docs/this-repository.md`; a mixed item is split,
  its general rule in CLAUDE.md and the example that ties it here in
  `docs/this-repository.md`; one that can't be split belongs in
  CLAUDE.md. Evidence that names this repository (a pull request, a
  review round, a spec, ADR or TODO.md number, a path other than the
  conventional ones) belongs in the table "Where each lesson was found"
  in `docs/lessons-evidence.md`, not in CLAUDE.md; a lesson in
  `docs/this-repository.md` keeps its evidence inline, and has no row.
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

- **The evidence file against the lessons, both ways.** A row's key
  takes one of the forms spec 0012's R1 and R8 set: for a lesson, its
  bold title, or its first words where it has none, naming that lesson
  alone (first words matching the start of one lesson only); for a rule,
  its section and its title or first words, a heading (alone or with
  "(its first paragraph)" or "(its introduction)"), titles joined by
  ";", or a section, subsection and title or step. A key is matched
  whole first, and split at ";" or "," only when it matches nothing
  whole. Report:
  - **rows that match nothing:** a row of `docs/lessons-evidence.md`
    whose key matches no lesson or rule in CLAUDE.md, or whose evidence
    no longer fits its lesson. Tell apart a row whose key matches a
    lesson that is now in `docs/this-repository.md` (a **moved
    lesson's row**) from one that matches nothing in either file;
  - **lessons with no row:** a lesson under the `###` subsections of
    CLAUDE.md's "Lessons learned" with no row of its own, whatever its
    evidence names (every one owes a row; a heading's row, or a key of
    titles joined by ";", never counts for a lesson), and a rule outside
    them whose evidence names this repository (a pull request, a review
    round, a path other than the conventional ones, a TODO.md, spec or
    ADR number), whether that evidence is still in CLAUDE.md's text or
    nowhere, with no row;
  - **spec and ADR rules with no row:** a rule in CLAUDE.md that an
    approved or implemented spec or an accepted ADR sets, with no row
    naming that spec or ADR. A row keyed to a heading the rule sits
    under, subsections included, or to its bold title covers it,
    whichever spec or ADR that row names (the maintainer, 2026-12-10),
    so report only a rule with no row that covers it.

  Say how you matched them (a script, say, with its output), and quote
  a key you found matching and one you found not.
- **The evidence file itself:** that it is tracked and nothing imports
  it. Run `git ls-files --error-unmatch -- docs/lessons-evidence.md` and
  quote its exit status and output (exit 1: git doesn't track it, renamed
  or deleted, a finding); and search CLAUDE.md and
  `docs/this-repository.md`, outside code spans and blocks, for a bare
  `@` path naming it, which would load it in every session.

If you find something you can't settle (a fact you can't check, or a
conflict whose right answer is a choice), report it as **unsettled**, with
what you tried. The maintainer decides it, as a TODO.md item; nothing is
removed on a suspicion.

## If the memory folder is missing or empty

When `{{state-root}}/memory/` doesn't exist, or holds no notes (a clone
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
`{{scratch-folder}}/lessons-review-{{pr}}{{run-suffix}}/`, never in the
checkout. Keep personal data and secrets out of your report.

## Report

No cap, and no padding: "Nothing found" is a valid result for any
heading. Give, at the top, the counts by kind (conflicts, no longer true,
wrong file, wrong heading, said twice, only in memory, import, rows that
match nothing, moved lessons' rows, lessons with no row, spec and ADR
rules with no row, the evidence file, unsettled)
and whether memory was read. Then each finding under its kind.

End the report with a "Lessons" heading listing anything a tool, script
or service did that you didn't expect, or "None". Your report is your only
channel for a lesson.

## What the main session does with it

Not for the reader; kept here so the template says it in one place.

- A finding that an item is in the wrong file is fixed by moving it, in a
  lesson-kind commit touching only CLAUDE.md and
  `docs/this-repository.md`, and `docs/lessons-evidence.md` where the move
  adds, changes or removes a row, that says why, in the pull request the
  review runs in; if that pull request is already approved, or a fork or
  reviewer holds one of the files, in the next pull request we open
  (CLAUDE.md, "Nothing waits outside the repository", says how it gets
  there).
- Any other correction gets a correction pull request, as CLAUDE.md's "A
  correction" sets one, or becomes a TODO.md item; every other finding,
  an unsettled one included, becomes a TODO.md item, in general terms
  where it touches a weakness that isn't fixed.
- A moved lesson's row is fixed as a move is: its evidence goes inline
  beside the lesson in `docs/this-repository.md` and the row is removed,
  in one lesson commit touching both files.
- A row that matches nothing anywhere, or is out of step with its
  lesson, and a spec or ADR rule with no row, are fixed by a lesson
  commit touching only `docs/lessons-evidence.md`.
- A lesson with no row of its own is fixed by a lesson commit adding
  its row to `docs/lessons-evidence.md`, touching CLAUDE.md too only
  when the lesson's text names this repository, which then moves to the
  row. A rule in CLAUDE.md whose evidence names this repository in its
  text, with no row, is fixed by one lesson commit that moves that
  evidence into a row, touching CLAUDE.md and `docs/lessons-evidence.md`
  together.
- Each of these goes in the pull request the review runs in, or, when
  that can't be, as a move does; a missing or imported evidence file
  becomes a TODO.md item unless fixed there.
- A lasting rule found only in memory is recorded in the file R1's test
  places it in (a lesson-kind commit), or as a TODO.md item.
- The run is recorded in `docs/this-repository.md`, in a commit of the
  pull request the review runs in that changes only that line:
  - a full review: `Last reviewed: <YYYY-MM-DD>, in #<PR>: <n> conflicts,
    <n> no longer true, <n> in the wrong file, <n> under the wrong
    heading, <n> said twice, <n> only in memory, <n> about the import,
    <n> rows with no lesson (<n> of them moved lessons'), <n> lessons
    with no row, <n> spec and ADR rules with no row, <n> about the
    evidence file, <n> unsettled<; memory wasn't read>.`
  - one tool's review, in a line of its own that leaves the full
    review's line as it is: `Tool lessons last reviewed: <tool>,
    <YYYY-MM-DD>, in #<PR>: <n> findings<; memory wasn't read>.`
