# This repository

This file holds what is particular to this repository: what it is, the
principles its website is run by, its maintainers, settings, pinned tools
and scripts, and its own rules and lessons. Where the lessons in CLAUDE.md
were found is in `docs/lessons-evidence.md`, which nothing imports.
CLAUDE.md imports this file, so Claude Code loads it in every session
here, and the two are read as one; where they disagree, CLAUDE.md's text
wins until the regular review of lessons settles it. Its sections follow
CLAUDE.md's: this repository's rules under the section of CLAUDE.md they
belong to, and its lessons by topic. It imports nothing itself. Which file
a new lesson or rule goes in, and how one is moved, is in CLAUDE.md's
"Lessons learned" and its ground rule "Record every lesson learned".

Last reviewed: 2026-12-10, in #44: 3 conflicts, 0 no longer true, 0 in the wrong file, 1 under the wrong heading, 3 said twice, 0 only in memory, 0 about the import, 0 rows with no lesson (0 of them moved lessons'), 0 lessons with no row, 4 spec and ADR rules with no row, 0 about the evidence file, 2 unsettled.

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
    job is one that only reports (CLAUDE.md, Merging).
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
scripts, each with its evidence beside it; the general lessons are in
CLAUDE.md, and where each of those was found is in
`docs/lessons-evidence.md`.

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
