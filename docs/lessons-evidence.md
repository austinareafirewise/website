# Where each lesson was found

This file holds where each of CLAUDE.md's general lessons came from, and
the evidence for its general rules that names this repository (a pull
request, a review round, a path, a TODO.md, spec or ADR number), with
the spec or ADR that sets each general rule. Every lesson under the
`###` subsections of CLAUDE.md's "Lessons learned" has a row of its own
here, whatever its evidence names; the key forms a row may take are set
by spec 0012's R1 and R8. No session loads this file on its own:
CLAUDE.md doesn't import it, and its name isn't one Claude Code loads,
so it costs a session nothing until a task needs it (spec 0012, R8).
Read it to check a lesson's claim, or to trace why a rule was set.

It is kept in step with the lessons and rules as CLAUDE.md's ground
rule "Record every lesson learned" says, under *How it goes in*. Rows
are owed only for CLAUDE.md's general lessons and rules: the lessons in
`docs/this-repository.md` keep their evidence inline beside them.

## Where each lesson was found

| Lesson | Found | Evidence |
| --- | --- | --- |
| The standard | 2026-12-08 | Its second paragraph, that something below the standard goes in TODO.md with a pull request proposed alongside the items that share its files or rules: set by spec 0005, R2, and ADR 0008; added in #29 (3681525) |
| The standard, A new linter or scanner is set up broadly | 2026-12-09 | The maintainer's words, for ESLint (TODO.md, T124): "Let's be expansive in terms of what we import for these kinds of tools that we choose to bring in"; recorded from local memory by spec 0012, R5 |
| Ground rules, Every change goes through a pull request; Merging | — | Set by ADR 0014 (squash merges through pull requests); the merge-message script is TODO.md, T14 |
| Ground rules, Record every lesson learned | 2026-12-08; 2026-12-09 | Set by spec 0004, R1 (every lesson recorded, with its trigger) and spec 0012, R3, with ADR 0022 (which file it goes in); the evidence file, and the rows a lesson commit keeps in step: spec 0012, R3 and R8 (amendment, #45) |
| Ground rules, Review the lessons and rules regularly | 2026-12-09 | Set by spec 0012, R6, F8 and F10, and ADR 0022; the Semgrep pin lesson already asked for a tool's lessons to be checked when its pin moves; comparing the evidence file's rows with the lessons both ways: spec 0012, R6 (amendment, #45) |
| Keeping state on local disk, Agents do the same | 2026-12-08 | Set by spec 0004, R8 (forks keep state too), with spec 0001's R11 naming it; added in #27 (8b5bf2c) |
| Keeping state on local disk, What the work runs on | 2026-12-09 | A build's plan: spec 0008, R4 |
| Tracking work: TODO.md and CHANGELOG.md, Nothing waits outside the repository | 2026-11-02 | The start-of-pull-request setup check: spec 0002, R5 (built 2026-12-07); the evidence file allowed in the carried-over commit: spec 0012, R3 (amendment, #45) |
| Tracking work: TODO.md and CHANGELOG.md, Clear items together | 2026-12-08 | Set by ADR 0008 and spec 0005; ADR 0021 and spec 0005's R1 add that a pull request takes on every related item it can. Before 2026-12-08 the standard, How the website is run, Nothing waits outside the repository, step 2 of One round, spec 0001 and some TODO.md rows each asked for an item "in a pull request of its own", and TODO.md had grown to 103 items, a debt that kept the work from the site itself (spec 0005, Problem); the rules were changed to match on 2026-12-08, at the maintainer's request (spec 0005). The lesson "Clear as many TODO.md items in one pull request as it can carry" is merged into this rule |
| Tracking work: TODO.md and CHANGELOG.md, To choose what to do next | 2026-12-08 | Set by spec 0005, R1, and ADR 0008, which ADR 0021 adds to; added in #29 (3681525) |
| Keeping the documents right, No code in documents | #4, review rounds 3 to 5 (2026-10-31) | The squash-merge check, written in CLAUDE.md as shell to copy, drew findings in rounds 3, 4 and 5; the maintainer replaced it with the requirements it must meet, and the script, with tests, became a follow-up (TODO.md, T14); that lesson, "A check is code", was merged into this rule in #44 |
| Specifying a change (its first paragraph) | 2026-12-07 | Set by spec 0001 and ADR 0002; the practice ended with the pull request that built spec 0001; cases raised mid-review and left for later were in #11 and #14 |
| Specifying a change, When a spec is needed | — | Set by spec 0001, R4; a revert follows docs/08 §2.5 |
| Specifying a change, A correction | 2026-12-08 | Set by spec 0001, R4, built 2026-12-08; the corrections that each waited for a spec were T87, T91 and T92; the check of the changelog entry and TODO.md rows again, after a change is taken out, is spec 0001, R4 and spec 0005 (the example entry was "closes T87"); the evidence file allowed with a correction's lessons: spec 0012, R3 (amendment, #45) |
| Specifying a change, Where specs live | 2026-12-08 | File names: spec 0005, R3; specs never deleted: ADR 0003 |
| Specifying a change, Writing one | 2026-12-09 | Set by spec 0008: R1 (the builder check, when it runs and doesn't), R2 and R3 (an amendment's "What it relies on" and "Failure cases"), R6 (the search of other specs and ADRs); the rule applies to pull requests of specs and ADRs opened after spec 0008 was built (2026-12-09). Before it, in #35 review rounds found a builder's gaps a few at a time, and in #36 rounds 1 and 3 found spec 0001's R3, R11 and R6 and spec 0004's R6 still stating the rules spec 0008 changed; a sweep then found spec 0001's R10 and spec 0004's R3, R5 and R7, and three accepted ADRs it adds to (0004, 0007, 0015) (spec 0008, Problem). The maintainer asked for the search on 2026-12-09; the lesson on it is merged into this rule |
| Specifying a change, Reviewing a spec | 2026-12-09 | The brief's checks of what a spec relies on, its failure cases and the search: spec 0008, R2, R3 and R6 |
| Specifying a change, Approval and changes | 2026-12-08 | Set by spec 0001, R8; several specs and ADRs in one pull request: spec 0005; a pointer added to another spec: spec 0008, R6 |
| Specifying a change, Building against a spec | 2026-12-09 | The plan: spec 0008, R4, built in the pull request that built spec 0008 |
| Recording decisions (its first paragraph) | 2026-12-07 | Set by ADR 0001; the practice ended with the pull request that built spec 0001 |
| Recording decisions, Where ADRs live | 2026-12-08 | File names: spec 0005, R3; ADRs never deleted: ADR 0003 |
| Recording decisions, Reviewing and accepting one; Using them | 2026-12-09 | The search before round 1, and naming an accepted ADR a change adds to: spec 0008, R6 |
| Recording decisions, Third-party text kept in the repository | — | SeniorGate's skills: ADR 0004; reference copies: ADR 0005 and spec 0002, R2 |
| Claude Code sessions (its first paragraph) | 2026-12-07 | Set by spec 0002 and ADR 0005 |
| Claude Code sessions, Dividing the work | 2026-12-08 | Set by spec 0004 and ADR 0007; the builder check kept by a fresh subagent: spec 0008, R1, adding to ADR 0007; the review of lessons: spec 0012, R6, with ADR 0022 adding to ADR 0007; the hold during a reviewer's reading (One agent each): spec 0004, R5, after a lesson committed in the checkout during #27's round 1 changed CLAUDE.md under the reviewer and moved the checkout's head past the commit its brief named (the lesson "Don't change the checkout while a reviewer reads it", merged into the rule) |
| Claude Code sessions, Dividing the work, Watching and reporting | 2026-12-08; 2026-12-09 | What each kind of work shows: spec 0004, R7; the progress table's row at least once a minute: the maintainer, 2026-12-09, set by spec 0011 (records in tables) and stated here by spec 0012, R4, point 4 |
| Reviewing a pull request (its introduction) | 2026-10-31 | Its rules (the rounds by fresh reviewers until one finds nothing material, claims tested, findings reproduced, the review log, when to stop, and the check of facts after the last round) are set by ADR 0015; the kinds that get a check of facts and the briefs from `docs/reviewing/` by spec 0001, R4 and R11; step 2's pull requests whose spec or scope names a finding by spec 0005, R2. First written in #4 (0944c6a) |
| Reviewing a pull request, Before the first round | 2026-12-09 | When a draft spec has a builder check: spec 0008, R1 |
| Reviewing a pull request, One round, step 4 | 2026-12-07 | The cap of five and no nits: SeniorGate's, adopted by ADR 0004, in the pull request that built spec 0001 |
| Lessons learned (its introduction) | 2026-12-09 | Set by spec 0012, R1 and R3, and ADR 0022; the evidence kept in `docs/lessons-evidence.md`, which nothing imports, and a spec's or ADR's rule given its row: spec 0012, R1 and R8 (amendment, #45) |
| Specifying a change, A spec about a weakness that isn't fixed | 2026-12-07 | Set by spec 0001, R5 |
| Specifying a change, Status | 2026-12-07 | Set by spec 0001, R2 |
| Recording decisions, When one is needed | 2026-12-07 | Set by spec 0001, R16, and ADR 0001 |
| Recording decisions, No ADR describes a weakness that isn't fixed | 2026-12-07 | Set by spec 0001, R5 |
| A check that reports success must have looked | #4 (2026-10-31) | Recorded in #4 with CLAUDE.md's first text (0944c6a), from what that pull request and those before it had found |
| Follow what a tool reads as far as the tool does | #24, review rounds 1, 3 and 4 (2026-12-08) | In spec 0003's build, round 1 found the decision didn't count the local actions actionlint loads; round 3, that it followed shellcheck's sources one level deep, and that it called a template-named file that wasn't text no template while the scan refused it; round 4, that it counted local actions in one folder only (#24's review log) |
| Don't decide by parsing a language you can only guess at | #24, review rounds 2 to 4 (2026-12-08) | In #24, spec 0003's build, the decision that found what shell scripts source by matching their lines drew new gaps in rounds 2, 3 and 4; after round 4 the maintainer chose a rule keyed on the kinds of file that can't be shell (spec 0003's R3, amended in #25), built in ac57fb6 in place of the source-following code |
| Every file is either read or refused | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Tell a finding apart from the tool failing | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Name configuration explicitly | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Exceptions in one visible place | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Log the finding, not the data | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Test a new check on the branch as it will be pushed | #33 | The security scans read only the files git tracks (`.github/scripts/security-scan.sh` lists them with `git ls-files`); in #33, Bandit and Semgrep passed locally on 15 and 75 files, and failed in CI on 17 and 78, with seven findings in the new script and its tests |
| Refuse a suppression by the tool's own grammar | #8 (2026-11-01) | Added to CLAUDE.md in #8 (fa774dd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| An exclusion applies to every commit, not only today's tree | #8 (2026-11-01) | Added to CLAUDE.md in #8 (fa774dd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Compare from both sides, and key on what tells things apart | #19 (2026-12-07) | Added to CLAUDE.md in #19 (7f34ed9), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Take what a check expects from the record, never from what is there | #19 (2026-12-07) | In spec 0002's build, a review found that deleting a whole copy folder took its own record out of `scripts/check-claude-setup.py`'s check, so the check passed (#19's description); recorded in #19 (7f34ed9) |
| Every difference a check reports must say what clears it, and doing that must clear it | #19 (2026-12-07) | Added to CLAUDE.md in #19 (7f34ed9), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Error messages leak too | #19 (2026-12-07) | Recorded in spec 0002's build (#19, 7f34ed9), whose tests check that `scripts/check-claude-setup.py` prints no user name (#19's description) |
| Masking a value can merge what it told apart | #19 (2026-12-07) | In spec 0002's build, ids were written `<id>` in `scripts/check-claude-setup.py`'s output (#19's description); recorded in #19 (7f34ed9) |
| Any failure in a check is "couldn't look" | #19 (2026-12-07) | Added to CLAUDE.md in #19 (7f34ed9), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A branch runs its own copy of the checks | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `gitleaks git --log-opts=<range>` exits 0 | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| It skips the config file | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `[extend] useDefault = true` brings | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| It honours `gitleaks:allow` comments, and | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| In `git` mode it reads | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `--redact` hides only the secret | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `gitleaks dir` scans only one | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Go RE2 regexes are case-sensitive | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| shellcheck reads any comment that | #24 (2026-12-08) | Added to CLAUDE.md in #24 (3578046), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| exiftool given a list of | #8 (2026-11-01) | Added to CLAUDE.md in #8 (fa774dd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| TruffleHog's `--exclude-paths` drops those paths | #8 (2026-11-01) | Added to CLAUDE.md in #8 (fa774dd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| TruffleHog's git source scans each | #25 (2026-12-08) | Added to CLAUDE.md in #25 (e074655), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Bandit applies its default excludes | #8 (2026-11-01) | Added to CLAUDE.md in #8 (fa774dd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| axe checks only what is | #11 (2026-11-02) | Added to CLAUDE.md in #11 (05b45ad), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Semgrep's open-source JSON report doesn't | #14 (2026-11-02) | Added to CLAUDE.md in #14 (4c7b47b), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Semgrep's parser changes between minor releases | #41, review round 1 (2026-12-09); the 2026-12-08 trial and the move to 1.188.0 | The three samples were tried on 1.188.0 in #41's round 1; the files it reads better are this repository's, and their entries in `semgrep-allowed.txt` (`docs/this-repository.md`'s lesson "Semgrep's allowed entries go stale when its pin moves") |
| Semgrep lists a file it | #14 (2026-11-02) | Added to CLAUDE.md in #14 (4c7b47b), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A package being imported and | #31 (2026-12-08) | Added to CLAUDE.md in #31 (8fe141e), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Checkov's `--skip-download` is about data | #31 (2026-12-08) | Added to CLAUDE.md in #31 (8fe141e), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| "Seven days old" picks different | #32 (2026-12-08) | Added to CLAUDE.md in #32 (73fbcc3), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A cutoff defined by the | #33 (2026-12-08) | Added to CLAUDE.md in #33 (e78ba1b), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `uv pip compile -o <file>` reads the file it is about to replace as preferences | 2026-12-08 and 2026-12-09; #41's check of facts | The requirements file rebuilt byte for byte, and the one the cutoffs of 2026-12-01 and 2026-12-02 both reproduced, was `checkov.txt`; `soupsieve==3.0.4` was planted in `checkov.txt`; the `# via` line differed from the committed `semgrep.txt` (`# via -r .github/scan/requirements/semgrep.in`), compiled from another folder as `semgrep.in`, found in #41's check of facts; `--upgrade-package` with a wrong name was tried on a copy of `bandit.txt`; the `rich` refresh was in this repository's scanner requirements |
| A claim that updating a tool fixes something holds only for a release you may use now | 2026-12-08 | This repository's wait is the scanners' seven-day wait, set in `.github/scan/README.md` |
| A tool that pins its | #31 (2026-12-08) | Added to CLAUDE.md in #31 (8fe141e), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| CPAN's `CHECKSUMS` for an author | #32 (2026-12-08) | Added to CLAUDE.md in #32 (73fbcc3), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| MetaCPAN's search API refuses a | #33 (2026-12-08) | Added to CLAUDE.md in #33 (e78ba1b), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| zizmor `--offline` silently skips the | #8 (2026-11-01) | Added to CLAUDE.md in #8 (fa774dd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| shellcheck's GitHub releases carry no | #32 (2026-12-08) | Added to CLAUDE.md in #32 (73fbcc3), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| PyPI's upload order isn't its | #32 (2026-12-08) | Added to CLAUDE.md in #32 (73fbcc3), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `git log -p` and `--name-only` | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main`; `git diff-tree` added from the builder check of spec 0013's R6 amendment (2026-12-10), reproduced by the main session |
| `%s` is the whole first paragraph, not the first line | The builder check of spec 0013's R6 amendment (2026-12-10) | Reported by the builder check, and reproduced by the main session in a throwaway repository |
| A revert's subject isn't always `Revert "…"` | Review round 1 of the amendment of spec 0013's R6 (2026-12-10) | Reported by the reviewer, and reproduced by the main session in a throwaway repository |
| `--diff-filter=AM` silently drops renames; add `--no-renames` | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| With the default `core.quotePath`, a | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `color.ui=always` (or `color.diff=always`) in a | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `--numstat` shows `-` and `-` | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Keep a checkout out of folders a sync service manages | #14 (2026-11-02) | This checkout, kept in a folder iCloud Drive synced, was damaged on 2026-11-02 and recovered by a fresh clone into `~/src/`; recorded in #14 (4c7b47b), whose changelog entry adds T84 (saying where to clone, after a checkout in an iCloud-synced folder was damaged) |
| `:(attr:!binary)` and `git grep -I` | #8 (2026-11-01) | Added to CLAUDE.md in #8 (fa774dd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `git grep -E` reads neither `\b` nor `\s` | 2026-12-09; #39, review round 2 | The word searched for with `\b` was a TODO.md ID, `T108` (`git grep -E '\bT108\b'`); the `\s` case was found in #39's round 2 |
| `git ls-files -- <path>` exits 0 for a path git doesn't track | #44, the first lessons review (2026-12-09) | Found running F1's case of spec 0012, with `docs/this-repository.md` renamed in a throwaway clone; the brief's import check names `--error-unmatch` since |
| `git worktree remove` deletes ignored files without a word | T173's spec draft (2026-12-10) | Found by the drafting agent testing worktree removal in a throwaway clone for spec 0013, and reproduced by the main session in another: ignored-only worktree removed with exit 0, untracked file refused with exit 128, unpushed commit removed with exit 0 |
| `git rev-parse --git-common-dir` gives a relative path in the main checkout | T173's builder check (2026-12-10) | Reported by the builder check of spec 0013, and reproduced by the main session: `.git` at the top of the checkout, `../.git` from `docs/`, and an absolute path in a scratch worktree |
| After a squash merge, `git branch -d` depends on a ref it doesn't own | #50, review round 1 (2026-12-10) | Reported by round 1's reviewer, and reproduced by the main session in throwaway repositories: exit 0 with the warning while `refs/remotes/origin/<branch>` survived; exit 1, "not fully merged", after `git push --delete` and after `git fetch --prune`; that the ref must be the branch's upstream was found by #50's first check of facts, and that an upstream past the head also counts by its second, both reproduced (exit 1 without an upstream, 0 with one, 0 with one a commit ahead) |
| `git branch -m` onto a name that exists fails the same way whatever holds it | #50, review round 1 (2026-12-10) | Reported by round 1's reviewer, and reproduced by the main session: exit 128, "a branch named ... already exists", for a name checked out in another worktree and for a plain one |
| `core.hooksPath` replaces `.git/hooks/` entirely | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Which hooks run depends on | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `git commit -v` puts the | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `git commit -m` / `-F` | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Read staged copies (`git show | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Mac GUI git clients often | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| In `cmd \| func`, `func` | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Never edit a script while it is running | #11 (2026-11-01) | A test script, edited during its run on 2026-11-01; recorded in #11 (05b45ad) |
| macOS's `sed` reads `--` before | #14 (2026-11-02) | Added to CLAUDE.md in #14 (4c7b47b), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A trap set after a | #24 (2026-12-08) | Added to CLAUDE.md in #24 (3578046), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| An ERR trap carried into | #24 (2026-12-08) | Added to CLAUDE.md in #24 (3578046), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A trap's output goes wherever | #24 (2026-12-08) | Added to CLAUDE.md in #24 (3578046), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A pattern that looks for | #24 (2026-12-08) | Added to CLAUDE.md in #24 (3578046), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A function called in a | #24 (2026-12-08) | Added to CLAUDE.md in #24 (3578046), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `${1:?message}` with `$1` unset exits 127 under `bash -c` | #41, review round 2 | Found in #41's round 2 |
| A failure inside `<(...)` is | #24 (2026-12-08) | Added to CLAUDE.md in #24 (3578046), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A glob can expand to a name that starts with `-` | #42's builder check | Found in #42's builder check |
| Requiring the GNU tools is always an option | #43 (2026-12-09) | The maintainer asked on 2026-12-09 for it to be kept on the table; recorded in #43 (abd1d99), whose changelog entry lists it among the lessons |
| macOS's `cat` has no `-A` | #43, review round 3 | Found in #43's round 3 |
| `set -e` doesn't catch a | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `set -e` is off inside | #8 (2026-11-01) | Added to CLAUDE.md in #8 (fa774dd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| After `cmd \| tail`, `$?` | #5 (2026-10-31) | Added to CLAUDE.md in #5 (b09ecbd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A command Claude runs and a script it runs can use different greps | #35 (2026-12-09) | Added to CLAUDE.md in #35 (8c0bf17), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| The shell's grep can fail on a pattern with bounded repeats | #37, review round 1; #38, review round 1 | ugrep's complexity limit found in #37's round 1; `/usr/bin/grep`'s limit of 255 found in #38's round 1 |
| The shell's grep refuses a `\+` with nothing to repeat | #50, checks of facts 1 and 2 (2026-12-10) | Reported by #50's first check of facts, whose cause (the leading `\+`, not the alternation) its second found; both reproduced by the main session: exit 2 in Claude Code's shell, exit 0 with the line matched under `bash -c` |
| A bounded repeat on a very long line is slow in `/usr/bin/grep` | #40, review round 1 and check of facts | The slow grep over the binary's strings found in #40's round 1; the slow `perl` lookahead in #40's check of facts |
| On macOS, a temporary folder has two names | #24 (2026-12-08) | Added to CLAUDE.md in #24 (3578046), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `unittest` runs `addCleanup` functions after `tearDown` | #40, review round 3's fixes | Found in #40's round 3 fixes |
| Build a file's new text before opening it for writing | #36 (2026-12-09) | The emptied CLAUDE.md was committed in #36, caught before the push and undone |
| `pathlib` reads "can't look" as "not there" in newer Pythons | #40, review round 3 | Found in #40's round 3; the file case found by review round 1 of #49 and reproduced |
| `os.walk` skips a folder it can't list, and says nothing | #48 (2026-12-10) | Found by the builder check of spec 0002's amendment in #48, and reproduced before it was recorded; `rglob`'s skip found by review round 4 of #48 and reproduced; `glob`'s found by review round 3 of #47 and reproduced |
| Pin actions by commit SHA | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Never put `${{ }}` inside | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `persist-credentials: false` on checkout unless | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Grant `id-token: write` to the | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A `push` and a `pull_request` | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `cancel-in-progress` on a branch scanned | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A squash merge's subject and message are set by the repository's settings | #11, #12 | GitHub's squash merge stored the messages of #11 and #12 with no trailing newline; this repository's settings are those named in the lesson (`docs/this-repository.md`, GitHub and GitHub Actions) |
| A push runs the workflows | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| In a `container:` job, git | #11 (2026-11-02) | Added to CLAUDE.md in #11 (05b45ad), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `gh pr merge --delete-branch` deletes | #4 (2026-10-31); the linked-worktree case, T173's spec draft (2026-12-10) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main`; the linked-worktree case read in gh v2.103.3's `merge.go` by the drafting agent for spec 0013, and read again by the main session |
| A GitHub release's files don't | #33 (2026-12-08) | Added to CLAUDE.md in #33 (e78ba1b), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `gh pr create` starts a | #28 (2026-12-08) | Added to CLAUDE.md in #28 (64d06a7), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `gh api` without a scope | #28 (2026-12-08) | Added to CLAUDE.md in #28 (64d06a7), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| The reverse also happens: `gh` | #31 (2026-12-08) | Added to CLAUDE.md in #31 (8fe141e), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `gh api` refuses a response holding terminal escape codes | #41, review round 2 | Every job of a **Security scan** run, found in #41's round 2 |
| `gh pr checks` exits 1 for two different outcomes | #43, review rounds 2 and 3 | The exit statuses found in #43's round 2; `fail` and `skipping` in round 3 |
| `gh pr diff <n>` takes no path filter | #42, review round 5 | Found in #42's round 5 |
| `gh` finds its repository from | #27 (2026-12-08) | Added to CLAUDE.md in #27 (8b5bf2c), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| A setting the API can't | #39 (2026-12-09) | Added to CLAUDE.md in #39 (214b758), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| GitHub's documentation source names a control through a variable | #39, review round 5 | The page that showed "Security and quality" was this repository's own (2026-12-09), found in #39's round 5 |
| Dependabot's npm cooldown reaches past the packages it names | #41, review round 1 | The security updates' behaviour found in #41's round 1 |
| npm's `min-release-age` counts back from now | #42's builder check | Found in #42's builder check; the comparison with our scanners' cutoff is `docs/this-repository.md`'s lesson "npm's wait and our scanners' wait differ" |
| With `min-release-age`, npm swaps a | #42 (2026-12-09) | Added to CLAUDE.md in #42 (ff058f8), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| `npm ci` ignores `min-release-age`: it | #42 (2026-12-09) | Added to CLAUDE.md in #42 (ff058f8), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Repository visibility, rulesets and merge | #4 (2026-10-31) | Added to CLAUDE.md in #4 (0944c6a), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Dependabot raises an alert on each manifest that names a package | 2026-12-08 | `docs/this-repository.md`'s lesson "Dependabot's alerts for our scanners count twice" |
| A Dependabot security update on a requirements file compiled with uv | #16 (2026-12-07) | `docs/this-repository.md`'s lesson "A Dependabot security update rewrote a uv-compiled file unseen" |
| Dependabot's `uv` ecosystem keeps `uv | #32 (2026-12-08) | Added to CLAUDE.md in #32 (73fbcc3), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| GitHub's commits API with `sha=<branch>&until=<date>` | #32 (2026-12-08) | Added to CLAUDE.md in #32 (73fbcc3), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| OpenSSL 3 (tested with 3.4.1) | #5 (2026-10-31) | Added to CLAUDE.md in #5 (b09ecbd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| The browser's list of what | #5 (2026-10-31) | Added to CLAUDE.md in #5 (b09ecbd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Claude Code's safety checks won't let it run code fetched from a CDN | PR #11 | `docs/this-repository.md`, Checking the live site |
| Check what a tool does before a decision rests on it | #25, review round 1 (2026-12-08) | The amendment of spec 0003 was drafted on the belief that TruffleHog reads only what commits change, letting it skip a push whose commits change no file (T109); round 1 found that it reads each commit's message, author and committer too, and the maintainer chose to keep it scanning every push with a commit |
| Read a tool's licence before running it on your code | 2026-12-08 | This repository has no licence (`docs/this-repository.md`, Writing and reviewing) |
| Comments and docs drift from the code | This repository | Each of the four quoted claims was made, wrongly, in this repository's comments or documents |
| A filter that skips lines by a text prefix can skip a row too | #44, lessons review 3 (2026-12-10) | Found by the third lessons review's own key-matching script, which counted 195 rows of 196 until compared with line numbers |
| A test can pass only because of where it runs | #47 (2026-12-10) | Found by review round 4 of #47, and reproduced in a `git archive` copy before it was recorded |
| Test harnesses lie too | #4 (2026-10-31) | Recorded in #4 with CLAUDE.md's first text (0944c6a), from the tests of this repository's checks written by then |
| A negative sample must look like the real thing | Merging #39 (2026-12-09) | The control was the merge check's (`.claude/tools/merge-check.sh`, the maintainer's local tool) negative control |
| Test a check by both its exit code and its output — never one alone | #5 (2026-10-31) | Added to CLAUDE.md in #5 (b09ecbd), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| When correcting a claim, test every case it covers | #4 (2026-10-31) | #4 corrected which git hooks run (`docs/08-making-changes.md` §4.1 and a comment in `.githooks/commit-msg`) where testing showed the earlier text wrong (#4's description) |
| A test that something didn't happen must also show the run worked | #24, review round 5 | Found in #24's round 5 |
| Say in a spec when an acceptance check can only be seen after the merge | Spec 0003's R5; spec 0001's R3 | Spec 0003's R5 asks for a Markdown-only push that shows each check skipping; the spec template asks this since spec 0001's R3 |
| A negative test passes only if it fails for the reason it tests | #8 (2026-11-01) | Recorded in #8 (fa774dd), which ran the security scanners on every push |
| Fill each round's brief from its template | #17 | Round 3's brief in #17 was copied from round 2's |
| Define an exception by what it covers, not by what it leaves out | #20 | The exception for a correction (spec 0001, R4), in #20's rounds 1 to 5 |
| Point to a rule where it is set; don't restate it | #26 | The spec in #26 restated CLAUDE.md's review rules |
| Test a search against what it must let pass, not only what it must catch | #28 (2026-12-08) | Recorded in #28 (64d06a7), spec 0005's pull request, whose rename check covered spec files taking the name `SPEC-NNNN-<slug>` |
| A pipe inside backticks still splits a Markdown table's cell | #40's check of facts | Found in #40's check of facts |
| A whole-word search finds only the form it names | #39, review round 1 | The four places counted were before this lesson added its own use of the word; found in #39's round 1 |
| A search for a phrase in Markdown misses it wherever a line wraps | #28 (2026-12-08) | #28's round 1 found that its search for "of its own" missed lines that wrap (#28's review log); recorded in #28 (64d06a7); that `git log -S` misses a phrase the same way was found in #46's review round 3, and added in #46 (e948dab) |
| Search for the files a rule touches, and record the searches | #36, review rounds 3 and 6 | The sweep for spec 0008's rules (#36, round 3) brought spec 0001's R10 into line and missed spec 0005's R5, which says what `.github/pull_request_template.md` gives; round 6 found it |
| A mutation must break only what its test is about | #24 (2026-12-08) | In spec 0003's build, the negative tests were checked by mutation (`.claude/state/build-0003/mutate-kinds.sh`, kept locally); a "never skips" mutation that also replaced the decision's reason made the tests that check the reason fail too, and was narrowed to the one behaviour under test |
| Close a Terminal tab once its run is done | #24 (2026-12-08) | A forked agent in spec 0003's build found no Terminal tab free on 2026-12-08; recorded in #24 (3578046) |
| A watcher never ends by itself: stop it when the work it watches ends | #45 (2026-12-09) | The two watcher tabs of spec 0012's build and of a merged pull request, found by the maintainer on 2026-12-09; recorded in #45 (6e192de); a ticker closed at #47's merge while T169's build ran (2026-12-10) |
| A watcher that dies leaves no trace where it is watched | #45 (2026-12-09) | The progress table's ticker, which stopped on 2026-12-09 at 22:25, found when the maintainer asked about the gaps; recorded in #45 (6e192de) |
| Key a watcher's heartbeat on the last one it printed, not on the clock | #27 (2026-12-08) | A watcher during spec 0004's build; recorded in #27 (8b5bf2c), whose changelog entry lists it among the lessons |
| Wait on what a command actually writes | #24 (2026-12-08) | A background wait during spec 0003's build; recorded in #24 (3578046) |
| Don't leave the maintainer waiting blind | #23 (2026-12-08) | The maintainer, waiting on a review round with no word of its progress on 2026-12-08, asked the same day for the same of every long command; recorded in #23 (4251d0c) |
| Report time so far as measured, as a clock reading, every time | #29, #30 | The drift into prose and the "0:30" guess were in #29 and #30 |
| Give each run its own state file | #44 (2026-12-10) | The brief of #44's second lessons review named the state file the first had left; the agent was told by message; recorded in e4f3b5c |
| Time running work from when it started, not from its state file | #42, review round 3 | The rewritten state file was a reviewer's in #42's round 3 |
| Take times from the clock, never from memory | #31 (2026-12-08) | A forked agent's state-file stamps and the main session's note in `session.md`, 2026-12-08; recorded in #31 (8fe141e) |
| Watch running work more often than you report it | #29, #30 | The watcher that printed once a minute was #29's and #30's |
| A fork carries the main session's habits | The pull request after #42 (#43, 2026-12-09) | The fork committed and pushed #43's branch |
| Two writers lose rows unless they take a lock | #42, review round 3 | Found in #42's round 3; the progress table is `.claude/state/progress.md` |
| A session's transcript can be gone when its session is | 2026-12-09 | The checkout was this repository's; `docs/this-repository.md`'s lesson "A deleted session's transcript is outside spec 0002's R5" |
| Find typed commands in a transcript by the entry, not the tag | 2026-12-09 | The transcript was this checkout's |
| One kind of entry doesn't show how another is recorded | #35, review round 2 | The rule was written into spec 0002 in #35's round 2; the transcripts were this checkout's |
| A plugin can bring commands as well as skills | Spec 0002's build of T98 (2026-12-09) | `docs/this-repository.md`'s lesson "`check-claude-setup.py` reads a plugin's commands" |
| Claude Code loads a file it reaches twice only once | #40, review round 5 | Found in #40's round 5 |
| `strings` can fail on a newer Claude Code binary | #45, review round 6 (2026-12-10) | Found in #45's round 6, reading Claude Code's binary for spec 0012's amendment |
| A setting can stop Claude Code loading CLAUDE.md at start-up | #45, review round 7 (2026-12-10) | Found in #45's round 7; spec 0012's R8 relies on it ("What it relies on") |
| No settings file shows everything that stops CLAUDE.md loading | #45, review round 10 (2026-12-10) | Found in #45's round 10, which led spec 0012's R8 to take the `/memory` listing, not the settings, as its evidence |
| The desktop app can move a running session to another Claude Code version | #45, review round 11 (2026-12-10) | The pull request was #45; the record was `docs/claude-code-setup.md`, which `scripts/check-claude-setup.py` checks, and which #45 had brought up to date in its first commit (3849bf9) |
| The desktop app keeps only its newest Claude Code | #46 (2026-12-10) | Added to CLAUDE.md in #46 (e948dab), as `git log -S` on a phrase of its first line shows, first-parent on `main`; found in #46's review round 2, when the 2.1.337 binary several lessons read as text was gone |
| Search minified code by what tells a thing apart | #42, review round 3 | The missed `statusline` and the prompt commands named by a variable were found in #42's round 3 |
| A plugin's skill can share its plain name with one of Claude Code's own commands | #40, review round 4 | Found in #40's round 4 |
| Claude Code names a command by its path below the commands folder | #39's builder check; #40, review round 2 | The naming found in #39's builder check; the per-folder rule in #40's round 2 |
| The desktop app keeps a plugin under a folder named by an id | #36 (2026-12-09) | Added to CLAUDE.md in #36 (8713ce6), as `git log -S` on a phrase of its first line shows, first-parent on `main` |
| Claude Code syncs the account's plugins and skills into folders of its own when it runs, one level deeper than a folder of plugins or skills | #46 (2026-12-10) | Added to CLAUDE.md in #46 (e948dab), as `git log -S` on a phrase of its first line shows, first-parent on `main`; found when a Claude Code started in a terminal for #44's `/memory` check made the folders |
| Claude Code's synced manifests give each entry a date | #48 (2026-12-10) | Found by the builder check of spec 0002's amendment in #48, against the draft's claim that a synced copy has no date; reproduced before it was recorded; the entries' naming by folder found by review round 1 of #48 and reproduced |
| A skill's folder isn't all its use reads | #48 (2026-12-10) | Found by review round 1 of spec 0002's amendment in #48, and reproduced (the script's line read) before it was recorded |
| A skill the account uploaded is synced twice | #48 (2026-12-10) | Found by the builder check of spec 0002's amendment in #48; reproduced (three skills marked `isOwn`) before it was recorded |
| Claude Code warns when its instruction files are too long, and counts imports | #44, R2's session check (2026-12-09) | The maintainer's session showed CLAUDE.md (116.6k) and `docs/this-repository.md` (33.8k) over the 150.0k limit; on `main` (abd1d99) CLAUDE.md was 124,959 characters (125,110 bytes); TODO.md, T162 |
| The desktop app names a session's worktree branch itself | T173's builder check (2026-12-10) | Reported by the builder check of spec 0013, which read the app's session tool's schema; the main session read the same schema, whose `branch_name` and `source_branch` descriptions say so; corrected after #50's review round 2, which found the schema's other cases, where it takes the folder's current commit |
| The desktop app copies a checkout's ignored `.claude/` folder into a session's new worktree | T173's memory check (2026-12-10) | A throwaway session the maintainer approved, started in a worktree for spec 0013's Q7; the main session listed the worktree's ignored files with `git status --porcelain --ignored`, compared its `.claude/state/` with the checkout's (`find`, `cmp`), archived the session and listed the worktrees and branches after |
| The desktop app's Claude Code isn't on the shell's path, and running it installs another | #44, R2's session check (2026-12-09) | The maintainer ran the app's copy in a Terminal tab to check R2; `~/.local/bin/claude` was absent before and linked to 2.1.341 at 23:09 |
