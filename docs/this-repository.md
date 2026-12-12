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
- **One worktree per pull request** (spec 0013, R1): every pull request
  is worked in a git worktree of its own, which the desktop app makes
  under `.claude/worktrees/` in the main checkout when the pull
  request's session starts, on a branch it names itself. Before any
  work, that session fetches `origin`, renames its branch to the
  pattern above with `git branch -m`, and resets it onto `origin/main`,
  so the branch starts from `main` as GitHub has it. Its first push
  sets the branch's upstream (`git push -u origin HEAD`), which the
  worktree's removal relies on to delete the branch with `git branch
  -d`. The main checkout stays on `main`, where the coordinating
  session works (CLAUDE.md, "Dividing the work"). Until spec 0013 was
  built (2026-12-10), each pull request was worked on its branch in the
  one checkout, one at a time, so a second pull request waited for the
  first to merge. Until the state moved to the state root (below), on
  2026-12-11 at 03:27 Central, there was one exception (spec 0013, R1;
  the maintainer, 2026-12-11): every pull request, the build that moved
  it included (#54, T184's build), was worked in the main checkout, one
  at a time, as before spec 0013: no line in `pull-requests.tsv`, no
  merge lock, CHANGELOG.md and TODO.md edited directly, and merged with
  the merge check and a pinned squash merge, as #52 was, so that
  nothing had to read the state from two places at once (spec 0013,
  Rollout). The exception ended when the state moved.
- **Merging** here (CLAUDE.md's ground rule "Merging" sets the rule):
  - Squash merges only. Only the coordinating session does them, and
    only once the maintainer has approved in that session's
    conversation; an approval another session reports isn't the
    maintainer's (spec 0013, R15).
  - One merge at a time, under the merge lock (spec 0013, R15). Before
    every attempt to merge, the coordinating session runs `python3
    scripts/pr-state.py merge-prepare --pr <n> --worktree <path>`, which
    takes the lock (a
    folder in the state root that one taker alone can make, holding
    the pull request's number and the time), fetches `origin/main`, and
    says whether the branch is behind it or up to date, releasing the
    lock itself if anything it does fails. Only when the branch is
    behind does the coordinating session then ask the pull request's
    session to take out the assembled fragments, merge `main`, assemble
    again and push (`scripts/fragments.py`; spec 0013, R3 and R6), and
    it goes on once that session reports. The lock is held, in this
    order, through that merge and the assembly, the check of facts on a
    commit that resolved a conflict in the lesson files, CI on the new
    head, the merge check, the merge itself (run in the pull request's
    worktree) and the check of what GitHub recorded, and released then
    with `python3 scripts/pr-state.py lock release --pr <n>`. When an
    attempt
    stops for a reason the coordinating session knows (CI fails, the
    approval check below fails, the check of facts finds a claim false
    or unsettled, the merge of `main` conflicts outside the lesson
    files, or `gh pr merge` refuses because the branch is behind `main`,
    as when someone merged another pull request on GitHub meanwhile,
    spec 0013's F32), it releases the lock itself and says why. A lock
    found held when no attempt of its own is under way (`python3
    scripts/pr-state.py lock status` names its holder and time) is never
    removed by a script or a session: the session stops and tells the
    maintainer, who decides.
  - An approval stands across a merge of `main` (spec 0013, R14) only
    when that merge conflicted nowhere but the lesson files, the check
    of facts on any commit that resolved such a conflict found nothing
    false or unsettled, CI passes on the new head, and `python3
    scripts/fragments.py approval-check <approved-sha> <new-sha>` passes,
    showing the pull request's own changes against `main` unchanged.
    Before merging, the coordinating session tells the maintainer which
    commit was approved, which commit merged `main`, and that the check
    passed; otherwise the pull request is approved again.
  - The merge steps are run by `scripts/merge.py` (spec 0014, R4), from
    the main checkout, under the lock: `python3 scripts/merge.py merge
    --pr <n> --sha <sha> --worktree <path> --subject-file <file>
    --message-file <file>`, the two files in the pull request's state
    folder, the subject written without the pull request number (the
    script adds ` (#<n>)`). It refuses unless it is the main checkout's
    own copy of the script, the main checkout is on `main` at
    `origin/main`, the lock names this pull request, and the worktree is
    the one `pull-requests.tsv` names; so a pull request that changes the
    script never judges its own merge, and its change takes effect from
    the next merge (spec 0014, F1). Its steps, each refusing when it
    fails:
    1. The checks that must have passed on the head commit: the
       `gitleaks` check (the job in **Check for secrets**), and every job
       of **Security scan** and **Accessibility check**, report jobs
       included, each there once for the head and completed with
       success, and no other job of those workflows there; the list is
       data the script holds, compared with what GitHub reports from both
       sides. A `(report)` job is one that only reports (CLAUDE.md,
       Merging). **Script tests** (spec 0014, R10) joins the list once
       the maintainer has made it required (spec 0014, Rollout, step 4).
    2. What will be recorded — the final subject line with its number, a
       blank line, the message — checked against both gitleaks rule
       files as they are in that commit by `scripts/text-check.py`'s
       `squash` check, which first runs that commit's own `python3
       scripts/fragments.py verify` (no file under `changes/` may reach
       `main`: spec 0013, R6), runs gitleaks with none of its ways of
       silencing a finding, and fails closed (spec 0014, R5).
    3. The merge, pinned to the commit checked, run in the pull request's
       worktree: `gh pr merge <n> --squash --delete-branch
       --match-head-commit <sha> --subject "<subject> (#<n>)" --body-file
       <message-file>`. There `--delete-branch` deletes the remote branch
       but leaves the local one (CLAUDE.md's lesson on it), which the
       worktree's removal deletes (spec 0013, R10).
    4. What GitHub recorded, read back and compared with what step 2
       checked; a difference is printed, exit 1, for the coordinating
       session to report.

    Before it asks for approval, a pull request's session runs the same
    form with `check` in place of `merge`, from its own worktree, which
    runs steps 1 and 2 without the lock. The rest of the merge
    (`merge-prepare`, the merge of `main` when behind, CI, releasing the
    lock) is as above. Until spec 0014 was built (2026-12-11), steps 1
    and 3 were commands written here and step 2 was the maintainer's
    local script, which git ignored and no test covered (TODO.md, T14
    and T55); that local script merged the pull request that built
    spec 0014, and was deleted on 2026-12-12, once `scripts/merge.py`
    had made two merges (spec 0014, Rollout).
  - A pull request's title and description are checked before they are
    posted (CLAUDE.md, "Treat the repository as public"): `python3
    scripts/text-check.py pr --title-file <file> --body-file <file>`, on
    the exact files, before `gh pr create` and before each `gh pr edit`
    that changes either, the review log's updates included. It checks
    them as one text against the rule files at `origin/main` after a
    fetch (spec 0014, R5; TODO.md, T19).
- **Removing a worktree** (spec 0013, R10): once a pull request has
  merged or closed, the coordinating session runs `python3
  scripts/check-claude-setup.py`, then `python3 scripts/pr-state.py
  removal-check --branch <branch>` (step 2 of CLAUDE.md's procedure in
  "Dividing the work"), checks that nothing runs there and archives the
  session (steps 3 and 4), and then runs `python3 scripts/pr-state.py
  remove --branch <branch>` (steps 5 and 6): it runs the removal check
  again, removes the worktree without `--force`, deletes the branch with
  `-d` or, for a squash-merged one, `-D` (a branch `-d` refuses is left
  and reported), confirms that git lists neither, and removes the pull
  request's line from `pull-requests.tsv`.
  Anything that fails stops the removal and is reported. The only
  ignored paths the removal check allows in a worktree (step 2) are
  `__pycache__/` folders and `.DS_Store` files anywhere in it,
  `.github/a11y/node_modules/`, `.github/eslint/node_modules/`,
  `.github/eslint/known-bad/` (spec 0016) and
  `.claude/settings.local.json`; it
  refuses any other ignored path, `.claude/state/` and `.claude/tools/`
  among them (`scripts/pr-state.py`, `ignored_allowed`; spec 0013,
  R10). When a session's branch rename failed (spec 0013, F3), its line
  names the branch it was to take, not the one its worktree has: the
  coordinating session first runs `python3 scripts/pr-state.py prs
  rename --branch <branch> --to <branch the session reports>`, which
  rewrites the line and renames its state folder to match, before the
  removal check (spec 0014, R15 and F16); when the new name is taken, it
  refuses, and the coordinating session tells the maintainer. Until spec
  0014 was built (2026-12-11), the line was removed and added again with
  `prs remove` and `prs add`, which left the state folder under the old
  name.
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
  note records it): each time the main checkout reaches a clean state
  (after a merge, and `main` fast-forwarded), the coordinating session
  runs `python3 scripts/backup.py` (spec 0014, R6); it refuses when
  anything is uncommitted or unpushed, when a destination is missing
  (it never makes one), or when a destination is, holds or is inside the
  other destination or either source, and fails when a copy fails. Its two
  destinations, the checkout's copy and the state root's, are read from
  the per-computer settings file ("Keeping state on local disk",
  below); `--dry-run` shows what would be copied. It leaves out
  `.claude/worktrees/`: a worktree's work is on GitHub once pushed, and
  its state is in the state root, which the tool copies, in a run of its
  own, to a sibling of its copy of the checkout,
  `…/Austin Area Firewise Alliance/website-state/` (spec 0013, R4), so
  neither copy's deletions reach the other. Until spec 0013 was built
  (2026-12-10), the backup ran after each push of the one checkout;
  until the state moved after T184's build (2026-12-11), it was in the
  main checkout's `.claude/state/` and copied with it. Until spec 0014
  was built (2026-12-11), the backup was the maintainer's local tool,
  with the folders written into it, which git ignored and no test
  covered; it was deleted on 2026-12-12, once the new merge script had
  made two merges (spec 0014, Rollout). The backup copy is never read from or worked in.
- **At the start of every pull request** (CLAUDE.md, "Nothing waits
  outside the repository"), on the maintainer's computer, the
  coordinating session runs `python3 scripts/check-claude-setup.py` in
  the main checkout before it starts the pull request's session, and
  puts what it finds in that session's brief; the pull request's
  session doesn't run it again (spec 0013, R2).
  `docs/claude-code-setup.md`, the setup record, says how each kind of
  difference is handled, and that when the check can't look, the
  coordinating session stops and tells the maintainer before starting
  the pull request's session. Since spec 0002 was built (2026-12-07);
  before, what Claude Code loaded from outside the repository wasn't
  recorded at all. Until spec 0013 was built (2026-12-10), the one
  session that did a pull request's work ran it at that pull request's
  start.

## Keeping state on local disk

Git ignores everything in `.claude/` except `.claude/skills/`
(`.gitignore`): the local preview settings, the state files and the
worktrees under `.claude/worktrees/` are never pushed to GitHub. Every
script the work runs is tracked in `scripts/`, with `.github/scripts/`
for what CI runs, and tested in `scripts/tests/` (CLAUDE.md, "Keeping
state on local disk"; spec 0014, R1, and ADR 0024); `.claude/` and the
state root hold only data. Until spec 0014 was built (2026-12-11),
`.claude/tools/` held the maintainer's local tools (the merge check and
the backup) and the work folders under `.claude/state/` held about a
hundred scripts of their own; what was left of them was listed in the
setup record's table of local scripts until it was deleted, the local
tools on 2026-12-12 (spec 0014, Rollout).

**The per-computer settings file** (spec 0014, R3) is `<state
root>/local-settings.json`, a JSON object outside every checkout, which
the backup copies with the rest of the state root. It holds the values
that differ from one computer to another and that a tracked script
needs: today the backup's two destinations
(`backup_checkout_destination` and `backup_state_destination`), each an
absolute path. The maintainer makes it from
`scripts/local-settings.example.json`; a script reads only the keys it
needs, never makes or changes the file, and stops with "couldn't look"
(exit 2), naming the key, when the file or a key is missing or a value
isn't an absolute path. `docs/claude-code-setup.md` lists each key, and a
later key is added by the pull request whose script needs it.

**The state root** (spec 0013, R4, since 2026-12-11) is the folder
beside the main checkout named after it with `-state` added
(`~/src/austinareafirewise/website-state/` on the maintainer's
computer), outside every checkout. It holds what more than one session
writes: `pull-requests.tsv`, the TODO.md ID counter, the merge lock and
the locks beside them, each pull request's state folder (`<work>/`),
the auto-memory folder (`memory/`) and the details files of specs about
weaknesses not yet fixed (`specs/`). The main checkout's
`.claude/state/` keeps only the coordinating session's own files:
`session.md`, its
progress table and watch list, the dashboard and its logs. The desktop
app refuses a worktree session's Edit and Write tools in the main
checkout's `.claude/`, so the shared state can't live there, and a
write the app refuses is never made by another route (CLAUDE.md's
lesson on it; spec 0013, F34). No script makes the state root as a side
effect: every one that needs it stops with "couldn't look" when it is
missing (spec 0013, F33); the session tells the coordinating session,
which tells the maintainer, and no session makes a new one except at
the first set-up below, since an empty one would hide the real state.
The maintainer adds it to the coordinating session's folders so the
file pane can open its tables.

The state was moved there once, on 2026-12-11 at 03:27 Central, after
T184's build (#54) merged and `main` was fast-forwarded, in this order,
with nothing open and no lock held (spec 0013, Rollout): `python3
scripts/pr-state.py make-state-root` (which also writes the list's
header) and the backup's new destination folder; `python3
scripts/pr-state.py move-state`, which moves the list, the counter,
`memory/` and `specs/` and refuses, moving nothing, while anything is
open or held or a target is in the way; `python3
scripts/setup-claude-memory.py`; and every running session
restarted. Folders of finished work stay in `.claude/state/`.

The scripts that keep the shared state are tracked, with tests in
`scripts/tests/` (spec 0013, R4, R5, R7 and R11; spec 0011, R6). Each
finds the main checkout, and from it the state root, for itself, and
exits 0 on a pass, 1 when it refuses or finds something (saying what),
and 2 when it couldn't look:

- `scripts/pr-state.py`: finds the main checkout (`main-checkout`) and
  the state root (`state-root`); makes the state root
  (`make-state-root`) and moves the old state into it once
  (`move-state`); deletes the stale copy of `.claude/state/` and
  `.claude/tools/` the app puts in a new worktree, refusing anywhere but
  a linked worktree (`delete-stale-copies`); keeps the state root's
  `pull-requests.tsv`,
  the open pull requests with their worktrees, state folders and stages
  (`prs add`, `set`, `remove`, `list`, `count`); hands out TODO.md IDs
  (`next-id`); checks a worktree before its removal (`removal-check`)
  and removes it with its branch (`remove`); and takes, reports and
  releases the merge lock (`merge-prepare`,
  `lock take`, `release`, `status`).
- `scripts/fragments.py`: assembles a pull request's CHANGELOG.md and
  TODO.md fragments (`assemble`), takes out an earlier assembly
  (`take-out`), starts the drop that clears a refusal a hand change
  caused (`drop <commit>`), fails when a file under `changes/` is
  tracked (`verify`), and checks that an approval still stands across
  a merge of `main` (`approval-check`). A fragment line is `add:`,
  `found:` then `to:`, or `remove:`, each followed by a whole row, or
  `withdraw: T<n>`, which cancels the branch's earlier fragments for
  that ID (spec 0013, R6).
- `scripts/progress.py`: keeps each piece of work's progress table and
  watch list (`start`, `add`, `retitle`, `watch`, `unwatch`), adds a
  session's own steps (`step <text>`, recorded in the folder's
  `progress.step`), writes the account's usage the coordinating session
  reads with the app's usage tool (`usage`, from lines `<limit>`, tab,
  `<used>`, tab, `<resets>` on its input, into
  `.claude/state/usage.md`), and runs the one watcher (`tick`), which
  copies each pull request's rows into the coordinating table, `#
  Progress: all sessions`, reads the end marker, flags a line unchanged
  for three rows, and rewrites `.claude/state/dashboard.md`, the view of
  the open pull requests with the usage under it (spec 0014, R13, R15,
  R16 and R17). A fork's watch line names its state file, in its state
  folder, and paths inside the checkout `pull-requests.tsv` names for it
  (the main checkout for the coordinating session's folder); `watch
  fork` refuses any other. Each pull request's state folder is named for
  its branch's description, the part after the branch's last `/`, which
  `prs add` checks; `prs rename` renames a line and its folder together.
  The coordinating session starts a session's table as it adds its line,
  with `start` and then `step launched`.

The scripts the work runs besides, tracked with tests in
`scripts/tests/` (spec 0014; same exit statuses):

- `scripts/merge.py` (`check`, `merge`) and `scripts/text-check.py`
  (`squash`, `pr`): the merge steps and the check of a text Claude
  publishes ([Merging](#ground-rules)).
- `scripts/backup.py`: the local backup ([The local
  backup](#ground-rules)).
- `scripts/fill-brief.py <template> <output> [--value <name>=<text>]…
  [--value-file <name>=<path>]… [--keep <block>]…`: fills a brief
  template in `docs/reviewing/` or `docs/sessions/`, whose leading
  comment lists its `{{<name>}}` values and blocks, into a new file in a
  state folder; each pull request's own text is written fresh there and
  given with `--value-file` (spec 0014, R8).
- `scripts/run-logged.py <name> <log> -- <command> [<argument>…]`: runs
  one long command, its output shown and written to a new log under the
  main checkout's `.claude/state/logs/` or the state root, and ends with
  the end marker `WORK COMPLETE: <name> exit <status>` (spec 0014, R7).
- `scripts/run-tests.py [--copy [<commit>]] [--log <path>]`: how the
  scripts' tests are run, locally and in CI (TODO.md, T157): every
  module in `scripts/tests/`, one at a time, on the interpreter running
  it, from the checkout or, with `--copy`, from a copy of the tracked
  files outside any checkout; it fails a module that fails, runs no
  tests or hangs, and ends with the end marker (spec 0014, R9). The
  lowest Python the scripts and their tests need is **3.12** (TODO.md,
  T150; the maintainer, 2026-12-11), stated in the script, which refuses
  an older one. The **Script tests** workflow runs it on every push, and
  weekly on `main`, on Python 3.12 (spec 0014, R10); it isn't yet a
  required check, which waits for a week of passing runs (spec 0014,
  Rollout, step 4). Specs that say tests run "as the repository's other
  script tests are" mean through it.
- `.github/scripts/scan-locally.sh <tool>… [gate|report] [--log
  <path>]`: the security scans on this computer, several tools in one
  run, ending with the end marker (spec 0014, R11). Neither it nor the
  two runners above is run through `run-logged.py`: each writes its own
  marker.

Until spec 0014 was built (2026-12-11), each session wrote its own
scripts to fill briefs, run the tests and run two scans one after
another, and nothing ran the tests in CI or said how to run them.

Until specs 0011 and 0013 were built (2026-12-10), the progress table
was kept by local tools in `.claude/tools/` (`progress-row.sh`,
`progress-ticker.sh`, `watch-work.sh`), which git ignores and no test
covered; they were deleted when `scripts/progress.py` replaced them.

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
The auto-memory folder, `<state root>/memory/`, is set up by
`scripts/setup-claude-memory.py`, after the state root is made (spec
0013, R4); until 2026-12-11 it was `.claude/state/memory/`, which the
desktop app refuses a worktree session's writes.

The coordinating session starts each pull request's session from the
brief `docs/sessions/pull-request-session.md`, filled in with
`scripts/fill-brief.py` (spec 0013, R2 and R4; ADR 0023; spec 0014,
R8).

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
