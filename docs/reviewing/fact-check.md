<!--
Template for a check of factual claims (spec 0001, R11; CLAUDE.md, "When to
stop"). Used after the "Done" round, for the lessons, TODO.md updates and
other commits pushed after it; for a pull request that needs only a check
of facts (a correction, CLAUDE.md "Specifying a change"; one that changes
only TODO.md and its changelog entry; a change to a spec that only corrects
wording or facts, or adds the details it held back; the spec an urgent fix
owes, recording what was built; a spec merged as withdrawn; an ADR merged
as rejected); and to re-check what an earlier check found wrong. Unlike a
review round, a check of facts has no cap. The counts the checker reports
go in the review log's table of checks of facts (CLAUDE.md, "One round",
step 7).

Fill it with `python3 scripts/fill-brief.py docs/reviewing/fact-check.md
<state folder>/factcheck-brief<-N>.md`, giving each value below with
`--value <name>=<text>`, or, for this pull request's own text (where to
check, the facts given), written fresh in the state folder for this check
and given with `--value-file <name>=<path>`; keep a block with `--keep
<name>` (spec 0014, R8). The script drops this comment. Give the filled-in
copy to a fresh subagent (not a fork). Before spec 0014 each copy was
filled by hand, or by a session's own script (README.md says why that
changed).

Values:
- `pr`: the pull request's number, without `#`.
- `checkout-path`: the checkout the checker reads (the pull request's
  worktree).
- `branch`: the pull request's branch.
- `from-sha`: the commit before the first commit checked; a commit, never
  `main` or a branch's name, which can move while the checker reads.
- `to-sha`: the last commit checked, as a commit.
- `commits-described`: how many commits, and what each is.
- `claims-sources`: where to check particular claims: the sources they
  cite, the settings or pull requests they describe.
- `correction-sources`: (in the `correction` block) each change of the
  correction with the source the pull request names for it.
- `given-as-fact`: the maintainer's decisions, and what they saw for
  themself, that the commits record, not to be re-derived; or "Nothing."
- `state-folder`: the pull request's state folder in the state root beside
  the main checkout, `<state root>/<work>/` (`python3 scripts/pr-state.py
  state-root` prints the state root's path; spec 0013, R3 and R4).
- `run-suffix`: `-2`, `-3` for a second or third check in the same pull
  request, or empty (`--value run-suffix=`) for the first.
- `details-file`: (in the `details` block) the details file,
  `<state root>/specs/SPEC-NNNN-details.md`, that holds what a spec keeps
  out of public text.
- `scratch-folder`: the scratch folder the checker may write throwaway
  files in.

Blocks:
- `correction`: keep when the pull request is a correction (CLAUDE.md,
  "Specifying a change"); dropped otherwise.
- `details`: keep when a spec about a weakness that isn't fixed holds its
  details back, so the checker may read them.
-->
# Brief: check of factual claims, pull request #{{pr}}

You are a fresh, independent checker. Your job is narrow: verify the
**factual claims** in the commits listed below, in pull request #{{pr}} in
the checkout at `{{checkout-path}}` (GitHub: `austinareafirewise/website`),
branch `{{branch}}`, and report each one that is false, or that you can't
settle. Don't review design, wording or completeness.

## What to check

- The commits: `git log {{from-sha}}..{{to-sha}}` ({{commits-described}}).
  Read their diffs with `git diff {{from-sha}} {{to-sha}}`.
- A factual claim is anything a reader could check: what a file in the
  repository says; what a third party's source says; what earlier pull
  requests did; references between requirements, ADRs and TODO.md items;
  whether CHANGELOG.md's entry matches what the branch changes; and that
  TODO.md stays sorted as its scales say.
- {{claims-sources}}
{{#correction}}
- The changes of this correction, each with the source the pull request
  names for it: {{correction-sources}}

## This pull request is a correction

It is checked only by you, so for it you do two more things, besides the
factual claims, and here the line above about design doesn't apply. The
rule is CLAUDE.md's "Specifying a change", under "A correction".

- **Each change against its source.** The source the pull request names
  for each change is listed under "What to check". Confirm that it is a
  source as CLAUDE.md defines one, and that it says what the corrected
  text now says.
- **Report every change that does more than correct:** one that changes
  a rule, requirement or principle where it is set; adds guidance the
  source doesn't give; follows a source that looks wrong; rests on sources
  that disagree with each other; changes a record of an earlier date (a
  CHANGELOG.md entry, or a note already written as history); replaces
  prose about a practice that has since changed without saying so; notes
  a retired practice without a recorded reason; or is outside the prose a
  correction may change (a file that isn't `.md`, or one in a folder
  CLAUDE.md leaves out). The pull request's own changelog entry, the
  TODO.md rows it closes or changes, and its lesson and TODO.md commits
  aren't corrections: check them as facts.
- **After a change is taken out.** If an earlier check reported a change
  as doing more than correct and it has since come out of the pull
  request, check the pull request's changelog entry and TODO.md rows
  again, as facts: neither may still name what was taken out (an entry
  "closes T87" whose change is gone, say).
{{/correction}}

## Given as fact

{{given-as-fact}}

## Your state file

Write your plan to `{{state-folder}}/agent-{{pr}}-factcheck{{run-suffix}}.md`,
in the state root, not in the checkout you check, before you start, and
your progress there as you go. If you were started to replace an earlier
checker, read that file first. It is the only file you may write, and
the only file in the state root or `.claude/state/` you may read,
apart from the
samples a spec names in its "What it relies on" section (under
`{{state-folder}}/samples/`, spec 0008, R2){{#details}}, and
the details file `{{details-file}}`, which holds
what a spec keeps out of public text{{/details}}. Read CLAUDE.md, with
`docs/this-repository.md`, which it imports, for the repository's rules;
the lessons in both apply to how you check.
Where a claim is a lesson's evidence (where it was found), check it
against `docs/lessons-evidence.md`, which nothing imports, and check that
file's rows the commits change as you would any other claim.

When you have finished, the last thing you do is write this line, as
the last line of your state file (spec 0014, R13):

    WORK COMPLETE: agent-{{pr}}-factcheck{{run-suffix}}.md exit 0

The watcher reads only whether that line is there, never the rest of
your file.

## How

- Read-only. No edits, commits or pushes in the checkout; no comments or
  approvals on the pull request; don't trigger workflows. Don't read the
  pull request's description or comments.
- Scratch work goes under `{{scratch-folder}}/factcheck-{{pr}}{{run-suffix}}/`.
  Read a third party's code only as text; run none of it.
- Test, don't assert: quote the command and its result for each claim you
  check, with both its exit code and its output.
- **Count every claim you check.** Give, at the top of your report, how
  many claims you checked, how many you found true, how many false and
  how many you couldn't settle; the last three add up to the first.
- **No cap:** report every false claim and every one you couldn't
  settle, each with file and line, what it says, what is true, the
  evidence, and a suggested correction, marked *verified* or
  *suspected*. "No false claims found" is a valid result. Don't pad.
- **Lessons:** end the report with a "Lessons" heading listing anything a
  tool, script or service did that you didn't expect, or "None"; a lesson
  is never a false claim (CLAUDE.md, "Reviewing a pull request", step 4).
- Keep personal data and secrets out of your report.
