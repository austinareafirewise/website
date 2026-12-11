# Reviewer briefs

The templates for the briefs a fresh reviewer is given, so any maintainer on
any computer starts from the same text (spec 0001, R11). Each round's
filled-in copy stays in the pull request's state folder, outside the
checkout (or in `.claude/state/`, which git ignores), so it is never
pushed to GitHub. How review works is CLAUDE.md's "Reviewing a pull request".

Each brief is filled by `python3 scripts/fill-brief.py <template>
<output> --value <name>=<text> ... --value-file <name>=<path> ...
--keep <block> ...` (spec 0014, R8), which refuses, writing nothing, a
name the template doesn't hold, one it holds that is given no value, a
name given twice, and an output that exists already, so each round gets a
fresh brief. A template's placeholders are named markers in double
braces, a block it may keep or drop is marked by name, and one template
may take in a section of another by a line naming the file and the
heading (`spec-review.md` takes in `adr-review.md`'s "What to check in an
ADR" so); each template's leading comment lists its names and blocks,
with what each is to hold, and the script drops that comment. A pull
request's own text (a yardstick, the facts given) is written fresh in its
state folder for each use and given with `--value-file`. The template for
a pull request's session, in `docs/sessions/`, is filled the same way.
Until spec 0014 was built (2026-12-11), each session copied a template
and filled in its angle-bracketed placeholders by hand, or with a filling
script of its own kept in a work's state folder; about 50 such scripts
had gathered there, unread by any review and covered by no test, and one
carried from one pull request to the next took that work's fill-in text
with it (CLAUDE.md's lesson "Fill each round's brief from its template").

Every brief in this folder asks its agent to write, as the last line of
its state file and the last thing it does, `WORK COMPLETE: <its state
file's name> exit 0`, so the watcher can tell an agent that has finished
from one that has stopped (spec 0014, R13). For a reviewer, the watcher
reads only whether that last line is the marker, never the rest of its
state file.

| Template | For |
| --- | --- |
| [builder-check.md](builder-check.md) | A builder check of a draft spec, before review round 1, where spec 0008's R1 says one runs |
| [spec-review.md](spec-review.md) | A review round of a spec, and of the ADRs in the same pull request |
| [adr-review.md](adr-review.md) | What to check in an ADR, and a review round of an ADR in a pull request of its own |
| [code-review.md](code-review.md) | A review round of a change built against a spec, or of one that needs no spec and has review rounds |
| [fact-check.md](fact-check.md) | A check of factual claims, which has no cap: after the last round, and instead of rounds for a correction and the other kinds CLAUDE.md's "Reviewing a pull request" names |
| [lessons-review.md](lessons-review.md) | The regular review of lessons and rules in CLAUDE.md and `docs/this-repository.md`, monthly and whenever a tool's pin moves (spec 0012, R6); not a review round, and with no cap |

Review rounds report at most five findings, most severe first, and leave out
nits, as SeniorGate's review mode does (ADR 0004); a check of facts reports
every false claim. Every report also ends with a "Lessons" list, outside any
cap, as CLAUDE.md's "Reviewing a pull request", step 4, says. A builder
check isn't a review round: it reports every place a builder would have to
guess, with no cap, and its questions are sorted and recorded as CLAUDE.md's
"Specifying a change", under "Writing one", says; until the pull request
that built spec 0008 (2026-12-09), a draft spec went to review round 1
unread by anyone who would build it, and the rounds of #35 found, a few at a
time, gaps a builder would have asked about at once (spec 0008, Problem).
Each brief names what it reads by commits (a base and a head, or a
range), and puts the agent's state file in the pull request's state
folder in the state root beside the main checkout (spec 0013, R3 and
R4). Until 2026-12-11 that folder was in the main checkout's
`.claude/state/`, which the desktop app refuses a worktree session's
Edit and Write tools, so spec 0013's amendment of that day put the
state outside every checkout, and it moved there that day at 03:27
Central (T184). Until spec 0013 was
built (2026-12-10), a brief named the diff with `gh pr diff <PR>`, which
compares with `main` as it is when read, and kept the state file at the
top of `.claude/state/` in the one checkout; with several pull requests
worked at once, each in a worktree, `main` and branch names can move
while an agent reads, and a worktree's own `.claude/` is removed with
it, so neither stayed safe.
Before this folder existed (until the pull request that built spec 0001),
each brief was written afresh for each round and kept only in
`.claude/state/`, so its text could differ from one round, or one computer,
to the next, and another maintainer had nothing to start from.
