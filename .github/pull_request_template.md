<!--
This text is public the moment the pull request is opened: no personal
data, no secrets, and nothing that describes a weakness that isn't fixed
yet (CLAUDE.md, "Ground rules" and "Tracking work").

Keep the one of the next three sections that fits this pull request, and
remove the other two. What each must say is set in CLAUDE.md, "Specifying
a change" and "Reviewing a pull request".
-->

## Spec and requirements

<!--
For a pull request that builds a spec: the spec, the requirement IDs it
builds, and, before approval is asked for, the evidence each is met (a
test, a check's output, a commit), and the same for each failure case it
builds, by its ID where it has one (spec 0008, R4). CLAUDE.md, "Specifying
a change", under "Building against a spec". Remove this section if it
doesn't apply.
-->

## Scope and threat model

<!--
For a pull request that needs no spec (CLAUDE.md, "Specifying a change",
lists which): what it is for, what it guards against, and what it
deliberately doesn't. This is its reviewers' yardstick. Remove this
section if it doesn't apply.
-->

## Sources of each correction

<!--
For a correction (CLAUDE.md, "Specifying a change", under "A
correction"): each change, with its source. Remove this section if it
doesn't apply.
-->

## Other specs and ADRs

<!--
For a pull request of specs and ADRs (CLAUDE.md, "Specifying a change",
under "Approval and changes"): the search of every other spec and ADR for
each rule it sets or changes, made before review round 1 (spec 0008, R6),
as a table with a row for each place a search found, the search's ID and
pattern repeated on each of its rows (CLAUDE.md, "Writing one"):

| Search | Pattern | Files covered | Places found | What was done |
| --- | --- | --- | --- | --- |

What was done is "brought into line", "added to, not edited" or "judged
to agree", with the reason in a few words. A search that found nothing
has one row, saying so under "Places found", with the line it was first
shown to match. Write a `|` inside a cell as `\|`. The same table is
copied into each review round's brief. Every other pull request removes
this section.
-->

## TODO.md items cleared

<!--
Each TODO.md item this pull request clears, by ID, as its spec or scope
names them (CLAUDE.md, "Tracking work", under "Clear items together"). Or
"None".
-->

## Follow-ups

<!--
The TODO.md items, by ID, for work this pull request leaves and for what
its review found outside its scope (CLAUDE.md, "Reviewing a pull
request"). Or "None".
-->

## Review log

<!--
Tables, each with a row per round or check, as CLAUDE.md's "Reviewing a
pull request", step 7, sets them; anything more goes in a paragraph
below the table. Write a `|` inside a cell as `\|`.

First, where a builder check ran (spec 0008, R1, says when it runs and
when it doesn't), a row for each spec or amendment it checked, above the
rounds (CLAUDE.md, "Writing one"); where none ran, one line saying so,
with the reason:

| Builder check | Questions | Answered already | Claude's calls | The maintainer's | The maintainer's answered |
| --- | --- | --- | --- | --- | --- |

Then the review rounds, a count in each count column and a short reason
(a stop rule hit and the maintainer's choice, a finding declined and
why) in the last cell, after its counts:

| Round | Blocking | Should fix | Question | Verified / not reproduced | Fixed / declined |
| --- | --- | --- | --- | --- | --- |

Then the checks of facts, below the rounds, or alone for a pull request
that gets only checks of facts, with what each read in a line below the
table (CLAUDE.md, "When to stop"):

| Check of facts | Claims checked | True | False | Unsettled | Fixed or taken out |
| --- | --- | --- | --- | --- | --- |
-->

<!--
Before approval: this pull request's CHANGELOG.md entry and its TODO.md
rows (the rows it clears, adds or changes) are written as fragments in
`changes/<branch description>/` and assembled into CHANGELOG.md and
TODO.md by `scripts/fragments.py`, so the check of facts and the
approval read them as they will merge; `changes/` itself never reaches
`main` (CLAUDE.md, "Tracking work"; spec 0013, R6). A change after the
assembly goes in as a new fragment (a row taken back as
`withdraw: T<n>`), and a refusal caused by a hand change to the
script's commits is cleared with `python3 scripts/fragments.py drop
<commit>`, as CLAUDE.md says. Until spec 0013 was
built (2026-12-10), the entry and rows were edited into the two files
directly, which, with several pull requests open at once, made each
later one conflict with the first to merge.
-->
