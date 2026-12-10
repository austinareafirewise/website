# This repository

This file holds what is particular to this repository: what it is, the
principles its website is run by, its maintainers, settings, pinned tools
and scripts, its own rules and lessons, and where the lessons in CLAUDE.md
were found. CLAUDE.md imports it, so Claude Code loads it in every session
here, and the two are read as one; where they disagree, CLAUDE.md's text
wins until the regular review of lessons settles it. Its sections follow
CLAUDE.md's: this repository's rules under the section of CLAUDE.md they
belong to, and its lessons by topic. It imports nothing itself. Which file
a new lesson or rule goes in, and how one is moved, is in CLAUDE.md's
"Lessons learned" and its ground rule "Record every lesson learned".

Last reviewed: 2026-12-09, in #44: 3 conflicts, 1 no longer true, 2 in the wrong file, 3 under the wrong heading, 6 said twice, 2 only in memory, 0 about the import, 1 unsettled.

## What this repository is

The Austin Area Firewise Alliance website: static pages in `src/`, published
to AWS Amplify by GitHub Actions; Lambdas and CloudFormation in `lambda/` and
`infra/`, deployed by hand. `docs/08-making-changes.md` is the how-to for
making and shipping a change. CLAUDE.md's standard applies here in full:
not "good enough for a volunteer site", but the way you'd want it copied.

The third-party text kept exactly as published (CLAUDE.md, "The
standard") is the copies in `.claude/skills/` and `vendor/claude/`
([Recording decisions](#recording-decisions)).

## How the website is run

These are the principles the site is held to. Where it falls short of one
today, the principle still stands: the gap is work to do, not an exception.
Every change moves toward them, none moves away, and each gap is closed in a
pull request whose spec or scope names it ([Tracking
work](../CLAUDE.md#tracking-work-todomd-and-changelogmd)).

1. **Accessible.** WCAG best practice, as far as it can be followed.
2. **JavaScript only where it earns its place** — where a page can't work
   without it, or where it makes a large difference to how well the page
   works. Pages that need it say so to visitors who have it switched off.
3. **No ads.** None of our own, and nothing loaded from ad sources, so an
   ad blocker (AdGuard and the like) finds nothing to block.
4. **No trackers** of our own.
5. **Nothing loaded from anyone else's servers.** Fonts and everything else
   the pages need come from our own site. Privacy Badger should find nothing
   to block.
6. **No tracking headers**, so Privacy Possum finds nothing to block.
7. **No tracking requests**, so the DuckDuckGo extension finds nothing to
   block.
8. **Nothing from `googleapis.com` or `gstatic.com`.** uBlock Origin should
   have nothing to unblock.
9. **TLS 1.3 only, with AES-GCM ciphers.**
10. **Nothing that Firefox's Enhanced Tracking Protection would act on.**
11. **Friendly to visitors who block a lot.** Someone running several
    blockers at once — and NoScript — should find the site works, looks
    right, and asks nothing of them: everything first-party, nothing sent
    across sites that a blocker would strip, and pages that still work, or
    say clearly what doesn't, when scripts or requests are blocked.

### Where the site stands

Checked against the live site and `src/` on 2026-10-31, and with the
maintainer's own browser (Firefox) running several blockers at once — so a
blocker that "found nothing" may only mean another got there first. Update
this table when a gap closes, and re-check it when a change could affect it.
*Meets*: checked and true. *Believed met*: true as far as checked, but not
yet confirmed the way the principle names. *Not yet checked*: no evidence
either way. *Falls short*: a gap, described in its row.

| # | Status | As found |
| --- | --- | --- |
| 1 | Falls short | Checked since 2026-11-01 (`.github/a11y/`, docs/08 §4.4) on every push that changes something under `src/` or the check itself, and in full once a week on `main`: axe's WCAG 2.2 A and AA rules pass on all 14 pages in normal and dark mode, on a 320-pixel phone, and without JavaScript, and Tab reaches every control at desktop and phone widths without a trap, with focus visible; content the pages fetch is checked only in its empty state so far. Short of the principle: four pages (about, evacuation, Firewise communities, prepare your home) scroll sideways on a phone (WCAG 1.4.10); on most pages the footer's headings skip levels; the emergency banner sits outside every landmark; the training page has no main landmark; and the three text-size buttons are each named only "A". Not yet checked: a real screen reader, and the admin pages behind sign-in. |
| 2 | Falls short | The information pages work without JavaScript, and the pages that need it say so (though the home page's note leaves out the burn ban). News, the board, resources, and the home page's news headlines, notices, fire danger and burn ban need it, though they could be published as HTML; the sign-up and manage forms need it too. |
| 3 | Believed met | No ad code and no ad hosts in `src/`. AdBlock found nothing to block, with a system-wide ad blocker also running; not yet checked with AdGuard on its own. |
| 4 | Meets | No analytics or tracking code, and no cookies on the public pages. Local storage holds only the text-size choice, once a visitor makes one, and it never leaves the browser. The admin pages keep their own state in session storage. |
| 5 | Falls short | Fonts come from Google Fonts (`fonts.googleapis.com`, `fonts.gstatic.com`) on every page; Privacy Badger flags `fonts.gstatic.com` and strips its cookies (yellow): it lets the requests through, but treats the domain as one that can track. The API is on its own domain (see 11). On the admin pages, the page calls the sign-in domain directly, the sign-in page loads its styles, a script and an image from AWS's servers, and uploads go straight to the content bucket's AWS address. |
| 6 | Falls short | Privacy Possum reported blocking Referer headers from 12 sources (it gives no detail). Most likely these are the pages' requests to `fonts.googleapis.com` and to our API on its own domain, which carry the site's address in a Referer header. No Referrer-Policy is set, so the browser's default decides what is sent. The public pages set no cookies; the ETags are each file's MD5 hash, the same for every visitor. |
| 7 | Believed met | The DuckDuckGo extension blocked nothing, with other blockers running first. On the public pages, the only requests to other domains are Google Fonts (5) and our own API (11). |
| 8 | Falls short | uBlock Origin sees both Google Fonts domains (the maintainer's copy was told long ago to let them through). |
| 9 | Falls short | TLS 1.0 and 1.1 are refused by the site, the API and the sign-in domain. TLS 1.2 is still accepted by all three, with ciphers besides AES-GCM, and TLS 1.3 also accepts ChaCha20-Poly1305. The content bucket's upload address, used by the admin pages, is not yet checked. Whether each AWS service can be set to require TLS 1.3 is not yet established. |
| 10 | Believed met | Firefox's Enhanced Tracking Protection blocked nothing, with other blockers running first. On the public pages, the only requests to other domains are Google Fonts (5) and our own API (11). |
| 11 | Falls short | The API is at `execute-api.us-east-2.amazonaws.com`, which NoScript showed as blocked until allowed; browsing, the maintainer saw no major difference either way, and whether NoScript's settings actually stopped the page's requests to it isn't known. The code shows what a blocked API does: the board page keeps its "on its way" text, and the sign-up and manage forms show the browser's own error message (Firefox: "NetworkError when attempting to fetch resource.") rather than saying what went wrong. Google Fonts and the API's own domain are what blockers act on (5, 6, 8). |

## Ground rules

- **Maintainers:** today there is one, Brad Knowles (GitHub `bknowles`).
  When there are more, they are added to this line through a pull
  request.
- **Security work held for the maintainer** (the maintainer,
  2026-10-30): some security work is tracked privately with the
  maintainer, as TODO.md says, and none of it is started until the
  maintainer gives the go-ahead.
- **Branch names:** `<github-username>/<type>/<YYYY-MM-DD>-<description>`,
  with `<type>` one of `feat`, `fix`, `docs`, `ci`, `chore`.
- **Merging** here (CLAUDE.md's ground rule "Merging" sets the rule):
  - Squash merges only. Claude does them, and only once the maintainer
    has approved.
  - The checks that must have passed on the head commit are the
    `gitleaks` check (the job in **Check for secrets**), every job of
    **Security scan** and **Accessibility check**:
    `gh pr view <n> --json headRefOid,statusCheckRollup`. A `(report)`
    job is one that only reports: its success says nothing about
    findings.
  - The subject is written without the pull request number (the merge
    command adds it), and what will be recorded — the final subject line
    with its number, a blank line, the message — is checked against both
    gitleaks rule files as they are in that commit, using none of
    gitleaks' ways of silencing a finding. A script that does this, with
    tests, is a follow-up (TODO.md, T14); until it exists, the check is
    done with the maintainer's local script (`.claude/tools/merge-check.sh`,
    which git ignores) or by hand, to the same standard.
  - Then merge, pinned to the commit that was checked:
    `gh pr merge <n> --squash --delete-branch --match-head-commit <sha>
    --subject "<subject> (#<n>)" --body-file <message-file>`.
- **No check scans when there is nothing new for it to scan**, as spec
  0003 and ADR 0006 set it, with the detail of what "new" means for each
  check:
  - every CI check still runs on every push, but scans only when the push
    brings something new for it to read
    (`.github/scripts/check-reads.sh` decides);
  - a check that can't tell scans in full;
  - a check added later defines what it reads before it is made
    required;
  - a weekly full run on `main` of every check that can skip is the
    safety net;
  - the secrets checks never skip a push that brings a commit, and
    `gitleaks` (**Check for secrets**) has no weekly run (TruffleHog's
    weekly run is one of **Security scan**'s jobs).

  Until 2026-12-08 every check scanned in full on every push, so a change
  to one document waited minutes for scanners that had nothing of it to
  read.
- **Deploys** (the maintainer, 2026-10-31): for now the maintainer, not
  Claude, starts the **Deploy to Amplify** workflow by hand; Claude
  doesn't trigger it (no `gh workflow run deploy.yml`), but gives the
  steps and what a healthy run looks like, and offers to read the run's
  log afterwards. A merge, which deploys a change under `src/` on its
  own (docs/08 §3.1) and needs the maintainer's approval anyway, is
  unaffected. This changes only when the maintainer says so.
- **Housekeeping before the site** (the maintainer, 2026-11-02): work
  that publishes nothing — checks, scripts, documents, TODO.md and
  CHANGELOG.md, repository settings — comes before changes under `src/`,
  which go out through Deploy to Amplify, so that the tooling, checks,
  documents and process are settled before the live site changes. Lambda
  and infrastructure changes, deployed by hand, count with the site's
  here unless the maintainer says otherwise. When proposing an order of
  work, say so.
- **The local backup** (the maintainer; since 2026-11-02, as the memory
  note records it): each time the checkout reaches a clean state (after
  a commit is pushed, after a merge), the maintainer's local backup tool
  (`.claude/tools/backup-to-icloud.sh`, which git ignores) is run; it
  refuses when anything is uncommitted or unpushed. The backup copy is
  never read from or worked in.
- **At the start of every pull request** (CLAUDE.md, "Nothing waits
  outside the repository"), on the maintainer's computer, run `python3
  scripts/check-claude-setup.py`: `docs/claude-code-setup.md`, the
  setup record, says how each kind of difference is handled, and that
  when the check can't look, the session stops and tells the maintainer
  before the pull request's own work. Since spec 0002 was built
  (2026-12-07); before, what Claude Code loaded from outside the
  repository wasn't recorded at all.

## Keeping state on local disk

Git ignores everything in `.claude/` except `.claude/skills/`
(`.gitignore`): the local preview settings, the state files and
`.claude/tools/`, which holds the maintainer's local tools (the merge
check, the backup, the progress table), are never pushed to GitHub.

## Keeping the documents right

The documents CLAUDE.md's three rules cover include the ones at the top,
the guides in `docs/`, the READMEs, the board's training pages in
`src/admin/training/`, and other pages written for people, such as
`docs/field-guide.html`. Data a script reads from a document, such as the
`- target:` lines in the board's training lessons, may stay. Documents
written before the rule "No code in documents" still hold command
blocks; moving them into scripts is TODO.md, T55.

The folders whose `.md` files a correction can't change, since they have
routes of their own (CLAUDE.md, "Specifying a change"), are `src/` (a
change there publishes the site), `.github/`, `.githooks/`,
`.claude/skills/` and `vendor/claude/`, besides `docs/specs/` and
`docs/decisions/`. A revert of a merged change is done as docs/08 §2.5
says.

## Specifying a change

The third-party skills whose new pin needs no spec are SeniorGate's
([Recording decisions](#recording-decisions)).

## Recording decisions

The third-party copies CLAUDE.md's rule ("Third-party text kept in the
repository", under [Recording
decisions](../CLAUDE.md#recording-decisions)) covers are:

- **SeniorGate's skills**, copied into `.claude/skills/`, which Claude
  Code loads in every session here (ADR 0004;
  `.claude/skills/SENIORGATE.md` records the current pin, and a new pin
  updates it with the copies). Wherever the skills differ from CLAUDE.md
  and this file, those win, except where an accepted ADR adopts
  SeniorGate's rule: ADR 0004 adopts a review round's cap of five
  findings and its leaving out of nits. `seniorgate-core`'s optional gate
  step doesn't apply: its script isn't copied.
- **Reference copies** of other skills we use, in `vendor/claude/`, where
  Claude Code doesn't load them (ADR 0005; spec 0002, R2;
  `vendor/claude/<SOURCE>.md` records each pin). A new copy, or a new
  pin, builds against spec 0002's R2.

## Claude Code sessions

The setup record is `docs/claude-code-setup.md` (spec 0002, ADR 0005).
The auto-memory folder, `.claude/state/memory/`, is set up by
`scripts/setup-claude-memory.py`.

## Reviewing a pull request

For every kind of file a pull request touches, the standard a reviewer
applies (CLAUDE.md, "One round", step 2) covers here: git and GitHub
(commits, branches, hooks, rulesets, Dependabot); GitHub Actions (pinning,
`permissions`, script injection, triggers, OIDC, timeouts, concurrency);
shell (quoting, `set -euo pipefail` pitfalls, macOS vs Linux tools, odd
filenames); JavaScript and Node for the Lambdas and the site;
CloudFormation and IAM; Python; HTML, CSS and accessibility for `src/`,
measured against the website's principles ([How the website is
run](#how-the-website-is-run)); gitleaks rules and Go regex semantics;
and Markdown. Each finding is written SeniorGate's way (one cause each),
and the cap and the leaving out of nits are SeniorGate's ([Recording
decisions](#recording-decisions)).

## Lessons learned

Lessons whose subject is this repository's own pins, settings, files or
scripts; the general lessons are in CLAUDE.md, and where each of those
was found is in [Where each lesson was found](#where-each-lesson-was-found).

### Other scanners

- **Semgrep's allowed entries go stale when its pin moves.** The
  entries in `semgrep-allowed.txt` name how each file fails, so the parser
  changes CLAUDE.md records between 1.182.1 and 1.188.0 left three of them
  matching nothing, two for files it now reads in part and one for a file
  it now reads in full, and the scan failed. Run
  `.github/scripts/scan-locally.sh semgrep` before planning a move of its
  pin, not after.

### GitHub and GitHub Actions

- **This repository's squash settings** are `COMMIT_OR_PR_TITLE` and
  `COMMIT_MESSAGES`, so a squash merge's subject and message follow the
  general lesson in CLAUDE.md, and the merge is done as this
  file's merging rules say.
- **Dependabot's alerts for our scanners count twice.** Each scanner's
  requirements are compiled from `<tool>.in` into `<tool>.txt`, and
  Dependabot raises an alert on each: the 22 alerts dismissed on
  2026-12-08 were 11 advisories, each counted twice.
- **A Dependabot security update rewrote a uv-compiled file unseen.**
  #16 (2026-12-07), a `pip` ecosystem pull request regenerated with
  pip-compile, dropped `checkov.txt`'s platform markers and rewrote its
  `# via` paths, and it was merged without anyone seeing that. Its alerts
  were then marked fixed on both the `.in` and the `.txt`.
- **npm's wait and our scanners' wait differ.** Our scanners' seven-day
  cutoff starts at 00:00 UTC, while npm's `min-release-age` counts back
  from now to the second, so the two waits can differ by up to a day.

### Checking the live site

- The accessibility audit runs from pinned, locked packages against
  `src/` in GitHub Actions (`.github/a11y/`, since PR #11), where it
  was set up and reviewed like any other tool, since Claude Code won't
  run code fetched from a CDN in the browser on the live site.

### Writing and reviewing

- **This repository has no licence**, so CodeQL's CLI, whose licence
  allows analysis only of code under an OSI-approved licence or with a
  paid licence, can't be run on it for free; that was found only after
  the CodeQL bundle had been downloaded for a local trial (2026-12-08),
  and it then analysed nothing.

### Claude Code

- **`check-claude-setup.py` reads a plugin's commands.** Until spec
  0002's build of T98 (2026-12-09), `scripts/check-claude-setup.py`
  found skills only by `skills/*/SKILL.md`, so it never saw the desktop
  app's `claude-md-management:revise-claude-md`, which is a command
  (`commands/revise-claude-md.md`); it now reads a plugin's
  `commands/*.md` too.
- **A deleted session's transcript is outside spec 0002's R5.** The rule
  that the app keeps its sessions' transcripts at any age (spec 0002,
  R5) doesn't cover a session deleted in the desktop app, which leaves
  no transcript, so what `check-claude-setup.py` counts from the
  transcripts is only what the sessions still there show.

## Where each lesson was found

The evidence for CLAUDE.md's general lessons and rules that names this
repository (a pull request, a review round, a path, a TODO.md, spec or
ADR number), and the spec or ADR that sets a general rule, keyed by the
lesson's or rule's bold title or first words.

| Lesson | Found | Evidence |
| --- | --- | --- |
| The standard, a new linter or scanner set up broadly | 2026-12-09 | The maintainer's words, for ESLint (TODO.md, T124): "Let's be expansive in terms of what we import for these kinds of tools that we choose to bring in"; recorded from local memory by spec 0012, R5 |
| Ground rules, Every change goes through a pull request; Merging | — | Set by ADR 0014 (squash merges through pull requests); the merge-message script is TODO.md, T14 |
| Ground rules, Record every lesson learned | 2026-12-08; 2026-12-09 | Set by spec 0004, R1 (every lesson recorded, with its trigger) and spec 0012, R3, with ADR 0022 (which file it goes in) |
| Ground rules, Review the lessons and rules regularly | 2026-12-09 | Set by spec 0012, R6, F8 and F10, and ADR 0022; the Semgrep pin lesson already asked for a tool's lessons to be checked when its pin moves |
| Keeping state on local disk, What the work runs on | 2026-12-09 | A build's plan: spec 0008, R4 |
| Tracking work: TODO.md and CHANGELOG.md, Nothing waits outside the repository | 2026-11-02 | The start-of-pull-request setup check: spec 0002, R5 (built 2026-12-07) |
| Tracking work: TODO.md and CHANGELOG.md, Clear items together | 2026-12-08 | Set by ADR 0008 and spec 0005; ADR 0021 and spec 0005's R1 add that a pull request takes on every related item it can. Before 2026-12-08 the standard, How the website is run, Nothing waits outside the repository, step 2 of One round, spec 0001 and some TODO.md rows each asked for an item "in a pull request of its own", and TODO.md had grown to 103 items (spec 0005, Problem) |
| Specifying a change (its first paragraph) | 2026-12-07 | Set by spec 0001 and ADR 0002; the practice ended with the pull request that built spec 0001; cases raised mid-review and left for later were in #11 and #14 |
| Specifying a change, When a spec is needed | — | Set by spec 0001, R4; a revert follows docs/08 §2.5 |
| Specifying a change, A correction | 2026-12-08 | Set by spec 0001, R4, built 2026-12-08; the corrections that each waited for a spec were T87, T91 and T92; the check of the changelog entry and TODO.md rows again, after a change is taken out, is spec 0001, R4 and spec 0005 (the example entry was "closes T87") |
| Specifying a change, Where specs live | 2026-12-08 | File names: spec 0005, R3; specs never deleted: ADR 0003 |
| Specifying a change, Writing one | 2026-12-09 | Set by spec 0008: R1 (the builder check, when it runs and doesn't), R2 and R3 (an amendment's "What it relies on" and "Failure cases"), R6 (the search of other specs and ADRs); the rule applies to pull requests of specs and ADRs opened after spec 0008 was built (2026-12-09). Before it, in #35 review rounds found a builder's gaps a few at a time, and in #36 they found other specs still stating rules the new one changed (spec 0008, Problem) |
| Specifying a change, Reviewing a spec | 2026-12-09 | The brief's checks of what a spec relies on, its failure cases and the search: spec 0008, R2, R3 and R6 |
| Specifying a change, Approval and changes | 2026-12-08 | Set by spec 0001, R8; several specs and ADRs in one pull request: spec 0005; a pointer added to another spec: spec 0008, R6 |
| Specifying a change, Building against a spec | 2026-12-09 | The plan: spec 0008, R4, built in the pull request that built spec 0008 |
| Recording decisions (its first paragraph) | 2026-12-07 | Set by ADR 0001; the practice ended with the pull request that built spec 0001 |
| Recording decisions, Where ADRs live | 2026-12-08 | File names: spec 0005, R3; ADRs never deleted: ADR 0003 |
| Recording decisions, Reviewing and accepting one; Using them | 2026-12-09 | The search before round 1, and naming an accepted ADR a change adds to: spec 0008, R6 |
| Recording decisions, Third-party text kept in the repository | — | SeniorGate's skills: ADR 0004; reference copies: ADR 0005 and spec 0002, R2 |
| Claude Code sessions (its first paragraph) | 2026-12-07 | Set by spec 0002 and ADR 0005 |
| Claude Code sessions, Dividing the work | 2026-12-08 | Set by spec 0004 and ADR 0007; the builder check kept by a fresh subagent: spec 0008, R1, adding to ADR 0007; the review of lessons: spec 0012, R6, with ADR 0022 adding to ADR 0007; the hold during a reviewer's reading: spec 0004, R5, after a lesson committed during round 1 of #27 changed CLAUDE.md under the reviewer |
| Claude Code sessions, Dividing the work, Watching and reporting | 2026-12-08; 2026-12-09 | What each kind of work shows: spec 0004, R7; the progress table's row at least once a minute: the maintainer, 2026-12-09, set by spec 0011 (records in tables) and stated here by spec 0012, R4, point 4 |
| Reviewing a pull request, Before the first round | 2026-12-09 | When a draft spec has a builder check: spec 0008, R1 |
| Reviewing a pull request, One round, step 4 | 2026-12-07 | The cap of five and no nits: SeniorGate's, adopted by ADR 0004, in the pull request that built spec 0001 |
| Lessons learned (its introduction) | 2026-12-09 | Set by spec 0012, R1 and R3, and ADR 0022 |
| Test a new check on the branch as it will be pushed | #33 | The security scans read only the files git tracks (`.github/scripts/security-scan.sh` lists them with `git ls-files`); in #33, Bandit and Semgrep passed locally on 15 and 75 files, and failed in CI on 17 and 78, with seven findings in the new script and its tests |
| Semgrep's parser changes between minor releases | #41, review round 1 (2026-12-09); the 2026-12-08 trial and the move to 1.188.0 | The three samples were tried on 1.188.0 in #41's round 1; the files it reads better are this repository's, and their entries in `semgrep-allowed.txt` (this file's lesson "Semgrep's allowed entries go stale when its pin moves") |
| `uv pip compile -o <file>` reads the file it is about to replace as preferences | 2026-12-08 and 2026-12-09; #41's check of facts | The requirements file rebuilt byte for byte, and the one the cutoffs of 2026-12-01 and 2026-12-02 both reproduced, was `checkov.txt`; `soupsieve==3.0.4` was planted in `checkov.txt`; the `# via` line differed from the committed `semgrep.txt` (`# via -r .github/scan/requirements/semgrep.in`), compiled from another folder as `semgrep.in`, found in #41's check of facts; `--upgrade-package` with a wrong name was tried on a copy of `bandit.txt`; the `rich` refresh was in this repository's scanner requirements |
| `git grep -E` reads neither `\b` nor `\s` | 2026-12-09; #39, review round 2 | The word searched for with `\b` was a TODO.md ID, `T108` (`git grep -E '\bT108\b'`); the `\s` case was found in #39's round 2 |
| `${1:?message}` with `$1` unset exits 127 under `bash -c` | #41, review round 2 | Found in #41's round 2 |
| A glob can expand to a name that starts with `-` | #42's builder check | Found in #42's builder check |
| macOS's `cat` has no `-A` | #43, review round 3 | Found in #43's round 3 |
| The shell's grep can fail on a pattern with bounded repeats | #37, review round 1; #38, review round 1 | ugrep's complexity limit found in #37's round 1; `/usr/bin/grep`'s limit of 255 found in #38's round 1 |
| A bounded repeat on a very long line is slow in `/usr/bin/grep` | #40, review round 1 and check of facts | The slow grep over the binary's strings found in #40's round 1; the slow `perl` lookahead in #40's check of facts |
| `unittest` runs `addCleanup` functions after `tearDown` | #40, review round 3's fixes | Found in #40's round 3 fixes |
| Build a file's new text before opening it for writing | #36 (2026-12-09) | The emptied CLAUDE.md was committed in #36, caught before the push and undone |
| `pathlib` reads "can't look" as "not there" in newer Pythons | #40, review round 3 | Found in #40's round 3 |
| A squash merge's subject and message are set by the repository's settings | #11, #12 | GitHub's squash merge stored the messages of #11 and #12 with no trailing newline; this repository's settings are those named in the lesson (this file, GitHub and GitHub Actions) |
| `gh api` refuses a response holding terminal escape codes | #41, review round 2 | Every job of a **Security scan** run, found in #41's round 2 |
| `gh pr checks` exits 1 for two different outcomes | #43, review rounds 2 and 3 | The exit statuses found in #43's round 2; `fail` and `skipping` in round 3 |
| `gh pr diff <n>` takes no path filter | #42, review round 5 | Found in #42's round 5 |
| GitHub's documentation source names a control through a variable | #39, review round 5 | The page that showed "Security and quality" was this repository's own (2026-12-09), found in #39's round 5 |
| Dependabot's npm cooldown reaches past the packages it names | #41, review round 1 | The security updates' behaviour found in #41's round 1 |
| npm's `min-release-age` counts back from now | #42's builder check | Found in #42's builder check; the comparison with our scanners' cutoff is this file's lesson "npm's wait and our scanners' wait differ" |
| Dependabot raises an alert on each manifest that names a package | 2026-12-08 | This file's lesson "Dependabot's alerts for our scanners count twice" |
| A Dependabot security update on a requirements file compiled with uv | #16 (2026-12-07) | This file's lesson "A Dependabot security update rewrote a uv-compiled file unseen" |
| Claude Code's safety checks won't let it run code fetched from a CDN | PR #11 | This file, Checking the live site |
| Read a tool's licence before running it on your code | 2026-12-08 | This repository has no licence (this file, Writing and reviewing) |
| Comments and docs drift from the code | This repository | Each of the four quoted claims was made, wrongly, in this repository's comments or documents |
| A negative sample must look like the real thing | Merging #39 (2026-12-09) | The control was the merge check's (`.claude/tools/merge-check.sh`, the maintainer's local tool) negative control |
| A test that something didn't happen must also show the run worked | #24, review round 5 | Found in #24's round 5 |
| Say in a spec when an acceptance check can only be seen after the merge | Spec 0003's R5; spec 0001's R3 | Spec 0003's R5 asks for a Markdown-only push that shows each check skipping; the spec template asks this since spec 0001's R3 |
| Fill each round's brief from its template | #17 | Round 3's brief in #17 was copied from round 2's |
| Define an exception by what it covers, not by what it leaves out | #20 | The exception for a correction (spec 0001, R4), in #20's rounds 1 to 5 |
| Point to a rule where it is set; don't restate it | #26 | The spec in #26 restated CLAUDE.md's review rules |
| A pipe inside backticks still splits a Markdown table's cell | #40's check of facts | Found in #40's check of facts |
| A whole-word search finds only the form it names | #39, review round 1 | The four places counted were before this lesson added its own use of the word; found in #39's round 1 |
| Search for the files a rule touches, and record the searches | #36, review rounds 3 and 6 | The sweep for spec 0008's rules (#36, round 3) brought spec 0001's R10 into line and missed spec 0005's R5, which says what `.github/pull_request_template.md` gives; round 6 found it |
| A fork carries the main session's habits | The pull request after #42 (#43, 2026-12-09) | The fork committed and pushed #43's branch |
| Two writers lose rows unless they take a lock | #42, review round 3 | Found in #42's round 3; the progress table is `.claude/state/progress.md` |
| Report time so far as measured, as a clock reading, every time | #29, #30 | The drift into prose and the "0:30" guess were in #29 and #30 |
| Time running work from when it started, not from its state file | #42, review round 3 | The rewritten state file was a reviewer's in #42's round 3 |
| Watch running work more often than you report it | #29, #30 | The watcher that printed once a minute was #29's and #30's |
| A session's transcript can be gone when its session is | 2026-12-09 | The checkout was this repository's; this file's lesson "A deleted session's transcript is outside spec 0002's R5" |
| Find typed commands in a transcript by the entry, not the tag | 2026-12-09 | The transcript was this checkout's |
| One kind of entry doesn't show how another is recorded | #35, review round 2 | The rule was written into spec 0002 in #35's round 2; the transcripts were this checkout's |
| A plugin can bring commands as well as skills | Spec 0002's build of T98 (2026-12-09) | This file's lesson "`check-claude-setup.py` reads a plugin's commands" |
| Claude Code loads a file it reaches twice only once | #40, review round 5 | Found in #40's round 5 |
| Search minified code by what tells a thing apart | #42, review round 3 | The missed `statusline` and the prompt commands named by a variable were found in #42's round 3 |
| A plugin's skill can share its plain name with one of Claude Code's own commands | #40, review round 4 | Found in #40's round 4 |
| Claude Code names a command by its path below the commands folder | #39's builder check; #40, review round 2 | The naming found in #39's builder check; the per-folder rule in #40's round 2 |
| Dividing the work, "Don't change the checkout while a reviewer reads it" (lesson merged into the rule) | #27, review round 1 | A lesson committed in the checkout during #27's round 1 changed CLAUDE.md under the reviewer and moved the checkout's head past the commit its brief named |
| Tracking work, "Clear items together" (lesson merged into the rule) | 2026-12-08 | By 2026-12-08 TODO.md held 103 items, a debt that kept the work from the site itself; the rules that asked for "a pull request of its own" were changed to match on 2026-12-08, at the maintainer's request (spec 0005) |
| Specifying a change, "Writing one", the search of other specs and ADRs (lesson merged into the rule) | #36, review rounds 1 and 3 (2026-12-09) | Spec 0008 changed how specs are written, reviewed and built; rounds 1 and 3 of #36 found spec 0001's R3, R11 and R6 and spec 0004's R6 still stating the old rule, a sweep found spec 0001's R10 and spec 0004's R3, R5 and R7, and three accepted ADRs it adds to (0004, 0007, 0015); the maintainer asked for the search on 2026-12-09 |
| Claude Code warns when its instruction files are too long, and counts imports | #44, R2's session check (2026-12-09) | The maintainer's session showed CLAUDE.md (116.6k) and `docs/this-repository.md` (33.8k) over the 150.0k limit; on `main` CLAUDE.md was 125,110 characters; TODO.md, T162 |
| The desktop app's Claude Code isn't on the shell's path, and running it installs another | #44, R2's session check (2026-12-09) | The maintainer ran the app's copy in a Terminal tab to check R2; `~/.local/bin/claude` was absent before and linked to 2.1.341 at 23:09 |
| A claim that updating a tool fixes something holds only for a release you may use now | 2026-12-08 | This repository's wait is the scanners' seven-day wait, set in `.github/scan/README.md` |
| `git ls-files -- <path>` exits 0 for a path git doesn't track | #44, the first lessons review (2026-12-09) | Found running F1's case of spec 0012, with `docs/this-repository.md` renamed in a throwaway clone; the brief's import check names `--error-unmatch` since |
