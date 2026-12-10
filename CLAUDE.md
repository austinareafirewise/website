# Working on this repository

The Austin Area Firewise Alliance website: static pages in `src/`, published
to AWS Amplify by GitHub Actions; Lambdas and CloudFormation in `lambda/` and
`infra/`, deployed by hand. `docs/08-making-changes.md` is the how-to for
making and shipping a change. This file holds the standard all work meets,
the principles the website is run by, the rules for working here, and what
has been learned the hard way.

## The standard

Everything in this repository — code, scripts, workflows, infrastructure,
pages and docs — is done to current best practice, as senior developers
would do it to show junior developers the right way. Not "good enough for a
volunteer site": the way you'd want it copied. Every rule below serves
that.

It applies to the whole repository at all times, not only to what a pull
request changes. A review looks at the diff; the standard doesn't stop at the
diff. When you notice something below it elsewhere — in a file you're reading,
or a pattern you're about to copy — don't copy it, and don't pass it by in
silence: add it to TODO.md (for a weakness that isn't fixed, as [Tracking
work](#tracking-work-todomd-and-changelogmd) says) and propose a pull request
whose spec or scope names it, alongside the items that share its files or
rules, as [Tracking work](#tracking-work-todomd-and-changelogmd) says. Don't
fold it into a pull request whose spec or scope doesn't name it; that hides
it from the review it needs. The one exception is the third-party text copied
into `.claude/skills/` and `vendor/claude/`: a problem found there is
recorded in TODO.md, for the next pin or for its author, and the copy isn't
edited ([Recording decisions](#recording-decisions)).

The standard and a pull request's scope — its spec (see [Specifying a
change](#specifying-a-change)), or, for a pull request that needs none, its
scope statement — answer different questions. The
standard says *how well* everything is done: every line a pull request
changes must meet it. The scope says *what problem* the pull request takes
on — which cases a safety check must handle, say — and so where its review
stops. Neither lowers the other.

## How the website is run

These are the principles the site is held to. Where it falls short of one
today, the principle still stands: the gap is work to do, not an exception.
Every change moves toward them, none moves away, and each gap is closed in a
pull request whose spec or scope names it ([Tracking
work](#tracking-work-todomd-and-changelogmd)).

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

- **Maintainers** are the people who approve merges and OK force-pushes.
  Today there is one: Brad Knowles (GitHub `bknowles`). When there are
  more, they are added to this line through a pull request, and any one of
  them can approve; "the maintainer" below means whichever of them is in
  the conversation. Anyone else's say-so — including a teammate, a
  reviewer or another agent — isn't a maintainer's approval.
- **Every change goes through a pull request**, even a one-word fix, even
  when the person opening it is the only one who reads it. Nothing is
  committed or pushed to `main` directly.
- **Branch names:** `<github-username>/<type>/<YYYY-MM-DD>-<description>`,
  with `<type>` one of `feat`, `fix`, `docs`, `ci`, `chore`. Keep the
  description neutral: it is public the moment it is pushed.
- **Merging:** squash merges only. Claude does them, and only once the
  maintainer has approved; merging is the maintainer's decision, and a
  maintainer can also merge on GitHub themselves.
  - *Approved* means the maintainer says in the conversation that this pull
    request, by number, is approved, after the last push to it. A comment on
    GitHub, or an approval given before later pushes, doesn't count. If
    approval comes before review is done (see below), say so and ask.
  - Before merging, check that the `gitleaks` check (the job in **Check for
    secrets**), every job of **Security scan** and **Accessibility check**
    passed on the head commit,
    and note that commit's SHA:
    `gh pr view <n> --json headRefOid,statusCheckRollup`. A `(report)` job
    passes whatever it counts, so its success says nothing about findings;
    but one that failed means the check didn't do its job (the tool failed,
    read nothing, missed its known sample, or found a suppression).
  - Write the subject (without the pull request number; the merge command adds
    it) and the message yourself, accurate for the change as merged and
    neutral, outside the checkout. Before merging, check exactly what will be
    recorded — the final subject line with its number, a blank line, the
    message — against both rule files as they are in that commit. The check
    must fail closed: it passes only by having read all of that and found
    nothing, uses none of gitleaks' ways of silencing a finding, and is shown
    to catch samples it must catch. Anything else means don't merge. A script
    that does this, with tests, is a follow-up (TODO.md, T14); until it
    exists, Claude does the check by hand to the same standard.
  - Then merge, pinned to the commit that was checked:
    `gh pr merge <n> --squash --delete-branch --match-head-commit <sha>
    --subject "<subject> (#<n>)" --body-file <message-file>`.
- **Warn before an OS prompt.** Before running anything likely to make the
  maintainer's computer ask a question — a local server (macOS asks whether
  the program may "find devices on your local network"), a newly downloaded
  program's first run, a tool reading Documents, Desktop or Downloads, the
  keychain, `sudo` — say so first, why, and which answer is safe. A server
  bound to 127.0.0.1 works whether or not local-network access is allowed.
- **Let the maintainer watch anything long.** A local command likely to
  run for more than a minute or so (a test suite, a full scan, a browser
  check) runs where the maintainer can see it live — in the app's Terminal
  panel — piped through `tee` into a log under `.claude/state/logs/`, which
  is what Claude reads afterwards. Don't cut its output down (`| tail`)
  before anyone has seen it. How often running work is checked and
  reported is in [Dividing the work](#dividing-the-work).
- **No check scans when there is nothing new for it to scan** (spec
  0003, ADR 0006). Every CI check still runs on every push, as the
  ruleset needs its result, but each decides first, from what it reads
  (`.github/scripts/check-reads.sh`), whether the push brings anything
  new: on a branch, anything since it left `main`; on `main`, anything
  since the commit before the push. With nothing new it says why in its
  log and passes; when it can't tell, it scans in full. A check added
  later defines what it reads there before it is made required. Once a
  week every check that can skip runs in full on `main`, whatever
  changed, as the safety net, as spec 0003's R8 sets it. The secrets
  checks, which never skip a push that brings a commit (spec 0003, R6),
  are left as they were: `gitleaks` (**Check for secrets**) has no weekly
  run, and TruffleHog runs weekly as one of **Security scan**'s jobs.
  Until 2026-12-08 every check scanned in
  full on every push, so a change to one document waited minutes for
  scanners that had nothing of it to read.
- **Force-pushing** a pull request branch needs the maintainer's explicit OK
  each time, and uses `--force-with-lease=<branch>:<expected-sha>`. Claude
  never force-pushes `main`; rewriting its history, if that is ever needed,
  is done by a person.
- **Treat the repository as public**, whatever its setting today. No personal
  data or secrets anywhere: not in files, commit messages, pull request text,
  branch names, review logs or Actions logs. Don't describe a weakness that
  isn't fixed yet in anything that lands in the repository or on GitHub;
  [Tracking work](#tracking-work-todomd-and-changelogmd) says how one is
  recorded.
- **Record every lesson learned** in this file — see [Lessons
  learned](#lessons-learned) — unless it describes a weakness that isn't
  fixed, which waits until it is. Anything a tool, script or service does
  that we didn't expect, ours or anyone else's, found by us, a reviewer or
  a security tool, is a lesson. It is recorded as soon as it is found,
  before the main session's next step, without waiting to be asked; one
  an agent finds reaches the main session as [Dividing the
  work](#dividing-the-work) says, and one someone else reports is
  reproduced first, as every finding is (step 5 of [One
  round](#one-round)). Add it to the pull request the lesson came from,
  as a commit that touches only this file; with no pull request open, or
  after approval (a lesson pushed then would need approving again), as
  [Nothing waits outside the
  repository](#tracking-work-todomd-and-changelogmd) says; one the final
  check of facts teaches, as [When to stop](#when-to-stop) says; and while
  a fork holds this file or a fresh reviewer reads the checkout, as
  [Dividing the work](#dividing-the-work) says. A
  lesson-only commit doesn't change the scope of the review, but its
  factual claims are checked in the next round like any others — lessons
  have been wrong. Until 2026-12-08 this rule said "as soon as possible"
  and named no trigger, and the maintainer had to ask whether the
  surprises found that day had been recorded yet.

## Keeping state on local disk

A Claude Code session's context can be compacted, and a session or an agent
can crash. Nothing needed to carry on may live only in a conversation, so
work is written down locally as it happens.

- **Write before each step**: what you are about to do, and then what
  happened. State files live in `.claude/state/` in the checkout, which is
  gitignored, so they never reach GitHub — and not in a temporary folder,
  which doesn't survive a restart.
- **`.claude/state/session.md` is the index**: the work in progress, the
  queue the maintainer has set, standing decisions, and a pointer to one file
  per piece of work (a branch or a pull request).
- **A work file is enough to resume from on its own**: the goal and scope,
  each decision and who made it, facts found (pins, versions, test results),
  the steps with what is done, and what is next.
- **Agents do the same**, forks included. Each agent's brief or
  directive names its own state file (`.claude/state/agent-<task>.md`). It writes its plan there before it
  starts and its progress as it goes; one started to replace it is told to
  read that file first. A reviewer's file is for a replacement reviewer only:
  the author doesn't read it, so review stays independent.
- **What the work runs on lives there too**, not only notes about it:
  scripts the process depends on (a merge check, a test harness, in
  `.claude/tools/` or the work's own folder), drafts of text that will be
  published (a pull request description, drafted from
  `.github/pull_request_template.md`, and a squash message), and each
  agent's filled-in brief (the templates are tracked, in
  `docs/reviewing/`). A build's plan lives there too, in the work's own
  folder (spec 0008, R4; **Building against a spec** in [Specifying a
  change](#specifying-a-change)). A temporary folder is only for what can
  be rebuilt, and `session.md` says how to rebuild it.
- **Before a compaction, check nothing needed is only in the
  conversation**: a decision, a reason, a file in a temporary folder.
- **After a compaction or crash**, read `session.md` and the files it points
  to before doing anything else.
- State files may hold what can't go in the repository, such as details of a
  weakness that isn't fixed, because git ignores them and they are never
  pushed to GitHub. A maintainer's own backup of the checkout may copy them,
  so they are as private as that backup. Never secrets.

## Tracking work: TODO.md and CHANGELOG.md

[TODO.md](TODO.md) is the one list of what still needs doing, kept in the
repository so work can be picked up without relying on anyone's memory —
or on a Claude Code session's. [CHANGELOG.md](CHANGELOG.md) records what
was done.

- **Add an item as soon as it is known**, whatever it came from: a finding
  outside a pull request's scope, something below the standard noticed
  elsewhere, a principle the site doesn't meet, a maintainer's request.
  Give it the next unused ID, where it came from, its importance, its
  difficulty, and anything it needs beyond a pull request, using the
  scales at the top of TODO.md, and keep the table sorted by importance,
  then by how many items depend on it directly (more first), then
  difficulty, then ID.
- **Record what each item depends on**, because work that unblocks other
  work is worth doing first. An item that blocks a more important one takes
  on that importance. Within the same importance, an item that others
  depend on comes before those that don't, whatever its difficulty, and the
  more it unblocks, the earlier it comes. Either way, its text says which
  items depend on it. Re-check this whenever an item's importance or
  dependencies change, so the order shows what is really holding work up.
- **Update an item when what is known about it changes** — a new finding,
  a revised difficulty, a decision.
- **Where the change goes:** in the pull request the item came from, as a
  commit that touches only TODO.md — outside the review's scope like a lesson
  commit, and like one, its factual claims are checked in the next round. With
  no pull request it came from, or after approval, as **Nothing waits
  outside the repository** below says. A pull request that changes only
  TODO.md and its changelog entry needs just the check of factual claims
  described under [When to stop](#when-to-stop), not review rounds.
- **When an item is done**, the pull request that does it removes its row from
  TODO.md. Every pull request adds an entry to CHANGELOG.md before it is
  approved: under the date it is written, in the maintainer's own time zone
  as the commits record it (not moved later, which would need
  approving again), its title (the squash subject it will merge with) and
  number, what changed, and the IDs it closed. It is complete and accurate
  when it merges, so nothing about that merge is left to record later.
  Dependabot's dependency updates are the exception: the git history records
  them, and a row such a merge closes is removed as the next bullet says.
- **Nothing waits outside the repository.** Anything that couldn't go into the
  pull request it belongs to — a TODO.md item finished without a pull request
  of ours (a setting changed, a Dependabot merge), an item or lesson learned
  after approval or in the final check of facts, a correction to an earlier
  changelog entry — is noted in `.claude/state/session.md` straight away, and
  goes in as the **first commit of the next pull request we open**, whatever
  that pull request is for: a commit touching only TODO.md, CHANGELOG.md,
  [docs/claude-code-setup.md](docs/claude-code-setup.md) and this file's
  lessons, whose claims that pull request's review checks like any
  lesson commit's, and whose changelog entry names any item closed that way.
  Only the record goes in early; the fix for something found below the
  standard still gets a pull request whose spec or scope names it, as [the
  standard](#the-standard) and **Clear items together** below say. So every pull request starts by checking
  which TODO.md items are now done and what is waiting, and, on the
  maintainer's computer, by running `python3 scripts/check-claude-setup.py`:
  [docs/claude-code-setup.md](docs/claude-code-setup.md#keeping-this-record-right)
  says how each kind of difference is handled, and that when the check
  can't look, the session stops and tells the maintainer before the pull
  request's own work. Since spec 0002 was built (2026-12-07); before, what
  Claude Code loaded from outside the repository wasn't recorded at all. The one thing that
  does wait is the detail of a weakness that isn't fixed, which stays out of
  the repository until it is (next bullet). Until 2026-11-02 such changes
  waited instead for a `docs` pull request of their own (or, for a Dependabot
  merge, the next one to touch TODO.md); that left them recorded only on one
  computer, sometimes across several merges, and a changelog entry known to be
  wrong stayed wrong on `main` in the meantime.
- **A weakness that isn't fixed** goes into TODO.md only in general terms —
  naming the area that needs work, not what is wrong or how it could be
  used — or not at all. Its details go to the maintainer in the
  conversation, and into the changelog once it is fixed. A spec about one
  keeps its details in `.claude/state/specs/` until it is fixed ([Specifying
  a change](#specifying-a-change)), and no ADR describes one until then
  ([Recording decisions](#recording-decisions)). These are the rules for
  such findings; the other sections point here.
- **Clear items together** (ADR 0008). A pull request takes on as many
  TODO.md items as share its files or rules, and its spec or scope
  statement names each one it clears, by ID. An item shares them when its
  change falls within the pull request's spec or scope, or touches the
  same passage or rule (not merely the same file). An item that needs a
  spec waits until a spec names it, and one spec may name several. An
  item is never folded into a pull request whose spec or scope doesn't
  name it, as [the standard](#the-standard) says, since that hides it
  from its review. How many items one pull request carries has no limit
  of its own: [When to stop](#when-to-stop) decides when a batch must be
  split. Some work is still kept apart, each for the reason given where
  its rule is set: a spec or ADR merges before its code, in a pull
  request of specs and ADRs ([Specifying a
  change](#specifying-a-change)); a new reference copy or pin is read in
  full in a pull request with no other work ([Recording
  decisions](#recording-decisions)); and a change a correction's check
  reports as doing more than correct leaves the correction's pull
  request. Until 2026-12-08 most pull requests took on one item, as the
  standard, [How the website is run](#how-the-website-is-run), this
  section's **Nothing waits outside the repository**, step 2 of [One
  round](#one-round), spec 0001 and some TODO.md rows asked, each item
  "in a pull request of its own"; each carried its own spec or scope,
  review rounds, CI runs, merge and backup, and TODO.md grew to 103
  items, faster than it was cleared (spec 0005).
- **To choose what to do next**, start at the top of TODO.md: high
  importance first, then what unblocks the most, then low difficulty.
  Having chosen that item, gather the items that share its files or
  rules, as **Clear items together** says, and take them on in the same
  pull request.

## Keeping the documents right

Every document in the repository — every `.md` file wherever it is (the
ones at the top, the guides in `docs/`, the READMEs, the board's training
pages in `src/admin/training/`), the other pages written for people (such
as `docs/field-guide.html`), and comments anywhere — follows three rules.
The one exception is the third-party text copied into `.claude/skills/` and
`vendor/claude/`, which is kept exactly as published ([Recording
decisions](#recording-decisions)).

- **Change one, check them all.** When a change touches a document, or
  changes anything a document describes, search the whole repository for
  every other place that says the same thing, and update each of them in
  the same pull request. Documents that disagree with each other are as
  wrong as documents that disagree with the code.
- **When a practice is retired, say so, and say why.** Don't just delete the
  old text. Say what we used to do, what we do now, and above all why it
  changed: the history shows what changed, but only the documents can say
  why.
- **No code in documents.** A procedure of more than one command, and
  anything the repository depends on, lives in a script; the document names
  the script, says when to run it and what a pass means, so the two can't
  drift apart. A single command may stay in the text: one that only runs one
  of our scripts, or one standard command such as `git clone <url>`, `gh
  auth login` or `gh pr merge <n> --squash`. Two or more commands that must
  run together are a procedure, and belong in a script. Data a script reads
  from a document, such as the `- target:` lines in the board's training
  lessons, is data rather than code, and may stay. A comment in code
  describes the code next to it rather than giving steps to follow, so the
  first two rules apply to it and this one doesn't. Documents written before
  this rule still hold command blocks; moving them into scripts is TODO.md,
  T55.

## Specifying a change

What a change must do is agreed, written down and reviewed before its code
is written, in a spec (spec 0001, ADR 0002). Until the pull request that
built spec 0001 (2026-12-07), a pull request's description stated its scope
and threat model, written alongside the code, so what a change had to do was
first reviewed at the same time as the code, and cases a reviewer raised
mid-review (in #11 and #14) were left for later. Agreeing it first gives
every review round a settled yardstick.

- **When a spec is needed.** Every change needs an approved spec before its
  code is written, except: a typo or wording fix that changes no meaning; a
  revert of a merged change (docs/08 §2.5); a commit brought in under
  [Nothing waits outside the
  repository](#tracking-work-todomd-and-changelogmd); a pull request that
  changes only TODO.md and its changelog entry; Dependabot's updates; a pull
  request of specs and ADRs (as **Approval and changes** below defines
  one); a new pin of SeniorGate's
  skills; and a correction (next bullet). An urgent fix (a live weakness or
  outage) may also skip the spec with the maintainer's say-so in the
  conversation: its pull request adds a TODO.md item for the spec it owes,
  and that spec, recording what was built, follows in a pull request of
  specs and ADRs (**Approval and changes**), with status *implemented*,
  checked as facts. A pull request without a
  spec states its scope and threat model in its description, as every pull
  request did before, and that is its reviewers' yardstick. Work that turns
  out to fit none of these exceptions stops until it has a spec.
- **A correction** brings the prose of a document into line with what it
  describes, and needs no spec (spec 0001, R4). Until the pull request
  that built this (2026-12-08), a correction needed a spec like any other
  change, though there was nothing to specify, and three (T87, T91, T92)
  waited for one each.
  - *What it may change:* only the prose of a `.md` file, and not one in
    `src/` (a change there publishes the site), `.github/`, `.githooks/`,
    `.claude/skills/`, `vendor/claude/`, `docs/specs/` or
    `docs/decisions/`, which have routes of their own. Never a record of
    what was true at an earlier date: a CHANGELOG.md entry (one wrong
    when written is put right as [Nothing waits outside the
    repository](#tracking-work-todomd-and-changelogmd) says), or a note
    already written as history of a retired practice ("Until <date> …").
  - *Its source* is what the prose describes: the repository's code,
    configuration and files; a GitHub setting as applied and recorded in
    CHANGELOG.md; or, for a rule, the place it is set (this file, an
    accepted ADR or an approved spec). Another document is never the
    source of a fact, and the source itself isn't changed. A correction
    may add what its source says where the prose leaves it out, but no
    guidance the source doesn't give, such as why a setting is on. Where
    the prose describes a practice that has since changed, the correction
    says so, with the reason as a record states it (this file, an
    accepted ADR, an approved spec, or the CHANGELOG.md entry of the
    change that retired it); with no recorded reason, the change isn't a
    correction. Nor is one whose sources disagree with each other.
  - *Its pull request* names, for each change, its source, in its
    description; that takes the place of a scope and threat model. Besides
    its corrections it holds only its own new CHANGELOG.md entry; the
    removal of the TODO.md rows it closes, with the changes to other rows
    that needs; the TODO.md items and lessons it turns up, each as a commit
    touching only that file; and any commit brought in under Nothing waits
    outside the repository. It gets a check of its factual claims
    (`docs/reviewing/fact-check.md`) instead of review rounds, and the
    maintainer's approval like any other pull request.
  - *The check* confirms, for each change, that its source says what the
    corrected text now says, and reports a change that does more than
    correct: one that changes a rule, requirement or principle where it
    is set, adds guidance, follows a source that looks wrong, rests on
    sources that disagree, changes a record of an earlier date, replaces
    prose about a practice that has since changed without saying so,
    notes a retired practice without a recorded reason, or is outside
    the prose a correction may change. Such a change comes out of the
    pull request and is handled as a change of its own; the pull
    request's CHANGELOG.md entry and TODO.md rows are then checked as
    facts again, so neither names what was taken out. Until 2026-12-08
    they weren't checked again, and only the maintainer's approval after
    the last push stood between such an entry ("closes T87", say) and a
    change no longer in the pull request (spec 0001, R4; spec 0005).
- **Where specs live.** One file each, `docs/specs/SPEC-NNNN-<slug>.md`,
  started from `docs/specs/TEMPLATE.md`, numbered in order from 0001 and
  never reused, with a neutral slug, since it is public once pushed; the
  folder's `README.md` and `TEMPLATE.md` keep their names. In prose a spec
  is still "spec 0001". Until 2026-12-08 spec files were named
  `NNNN-<slug>.md`, as ADRs were, so a file's name alone didn't say which
  kind it was (spec 0005, R3). A number is
  taken when its spec merges: before merging it is checked against `main`,
  and renumbered if another spec took it first. `docs/specs/README.md` lists
  every spec with its status. Specs are never deleted: one that won't be
  built still merges, marked *withdrawn* with the reason (ADR 0003).
- **Writing one.** Claude drafts it from what the maintainer asked for, then
  asks the maintainer every question the draft leaves open before the first
  review round, so a spec goes to review with no open questions. A question
  that comes up during review is asked too. Each answer goes in the spec's
  header as a decision, with who made it and when. In a pull request of
  specs and ADRs opened after spec 0008 was built (2026-12-09), an
  amendment that adds or alters a requirement, to any spec, adds the
  template's "What it relies on" and "Failure cases" sections, filled in
  for what it adds or alters (spec 0008, R2 and R3), and two steps come
  first, in this order: the search, before the builder check and before
  review round 1, in every such pull request, one holding only an ADR
  included; then the builder check, before those questions are asked:
  - *Other specs and ADRs.* Claude searches every other spec and ADR,
    lines joined, for each rule the new or changed text sets or changes;
    a spec that would disagree is brought into line in the same pull
    request, an accepted ADR is named as one the change adds to or
    supersedes, and the searches and what they found are listed as spec
    0008's R6 says.
  - *The builder check.* Where spec 0008's R1 says one runs (it says
    when, when it doesn't, and what it reads), a fresh subagent reads the
    draft as the person who must build it, from the brief
    `docs/reviewing/builder-check.md`, and reports where it would have to
    guess. Claude sorts each question: *answered already*, and
    the answer goes into the spec; *Claude's call*, which a sensible
    builder could settle without changing what gets built, added to the
    spec's decisions as Claude's, with the date, and open to review; or
    *the maintainer's*, asked with the draft's other open questions. A
    question Claude can't place is the maintainer's. The check goes in the
    review log above round 1: how many questions of each kind, and that
    the maintainer's were answered. It isn't a review round, has no cap,
    and doesn't count toward [When to stop](#when-to-stop).

  Until the pull request that built spec 0008, a draft went to review
  round 1 read by no one who would build it, and nothing asked for the
  search: in #35 the rounds found a builder's gaps a few at a time, and in
  #36 they found other specs still stating rules the new one changed
  (spec 0008, Problem).
- **A spec about a weakness that isn't fixed** names the area that needs
  work in general terms only, as TODO.md does, and its requirements and
  checks are written so they don't describe the weakness. The details live in
  `.claude/state/specs/SPEC-NNNN-details.md` (named `NNNN-details.md` until
  2026-12-08, when spec files took the `SPEC-` prefix) until the fix
  merges, and its
  reviewers read them there (their brief names the file). Once the fix
  merges, the details are added to the spec in a pull request checked as
  facts. ([A weakness that isn't
  fixed](#tracking-work-todomd-and-changelogmd) is the rule for every other
  kind of record.)
- **Reviewing a spec.** As code is reviewed ([Reviewing a pull
  request](#reviewing-a-pull-request)), from the brief
  `docs/reviewing/spec-review.md`. A finding is one of:
  - *missing:* a requirement the problem or goals need; a requirement
    without an acceptance check, or with one that could pass while the
    requirement isn't met; a failure or edge case; a principle, rule, file
    or document the change touches but the spec doesn't name;
  - *extraneous:* a requirement that serves no goal; design detail that
    constrains the build for no stated reason; repetition;
  - *ambiguous:* two careful readers could build different things from it;
  - *contradictory:* with itself, this file, TODO.md, an accepted ADR,
    another spec, or the repository as it stands.

  A missing, ambiguous or contradictory point a builder would act on is
  should fix or blocking; extraneous text is should fix when it would make
  the change bigger, and otherwise left out. A claim about the repository as
  it stands is tested, not assumed. The brief also asks for the checks spec
  0008 sets: that what the spec relies on is listed with its evidence (R2),
  that its failure cases are complete (R3), and that the search of other
  specs and ADRs was done and its list is complete (R6).
- **Status.** A spec's first lines give its status: *draft*; *approved*;
  *implemented*; *withdrawn* (with the reason); or *superseded by NNNN*. Its
  own pull request sets *approved*, in the spec and in the index, after its
  final check of facts, in a commit that changes only status lines (its
  ADRs' too), which the maintainer is then asked to approve; it becomes true
  at the merge. Later changes of status are made in the pull request that
  causes them, again in both, and are checked with that pull request's other
  factual claims, not in review rounds.
- **Approval and changes.** A spec is approved by merging its pull request
  with the maintainer's approval, as for any pull request; its code comes
  in later pull requests, however small the change. Adding a spec or ADR,
  or changing a spec's requirements or an ADR's content, merges only in a
  pull request of specs and ADRs: one that changes nothing but specs,
  ADRs and their indexes, apart from the commits any pull request may
  carry (its own TODO.md and CHANGELOG.md changes, lessons, and commits
  brought in under [Nothing waits outside the
  repository](#tracking-work-todomd-and-changelogmd)); several specs and
  ADRs may merge in one (spec 0001, R8). Any pull request may change a
  status line as **Status** says, rename spec and ADR files as **Where
  specs live** and [Where ADRs live](#recording-decisions) say, and change
  the index rows that go with either. Until 2026-12-08 a spec always
  merged in a pull request of its own; now several specs and ADRs may
  share one, so that work whose items share files or rules can be
  specified together ([Tracking
  work](#tracking-work-todomd-and-changelogmd), **Clear items together**;
  spec 0005). A change to an approved spec that adds, removes
  or alters a requirement gets review rounds; one that only corrects wording
  or facts, or adds the details a spec held back, gets a check of its factual
  claims. A pull request that merges a spec as *withdrawn* needs the
  maintainer's approval and a check of its factual claims. A pointer added
  to another spec because a new or changed one would otherwise disagree
  with it (**Writing one** above) is covered by the builder check and the
  review of the pull request that caused it, and adds no template section
  to the spec it points from (spec 0008, R6).
- **Building against a spec.** An implementation pull request names its
  spec and the requirement IDs it builds, and the failure cases, by ID
  where they have one, and its reviewers get the spec, those requirements
  and failure cases, and the accepted ADRs it names as their yardstick (`docs/reviewing/code-review.md`). When a finding may show the spec wrong
  rather than the code, the maintainer decides which; if the spec is wrong,
  work stops until a pull request changing it merges. A finding outside the
  spec becomes a TODO.md item and goes in the pull request's follow-up list;
  the spec's own Follow-ups section isn't edited after approval. Before
  the first commit that builds the spec, Claude writes a plan in the
  work's local state file, and keeps it up to date as the build changes;
  spec 0008, R4, sets what the plan holds and how it is checked. A
  requirement the plan finds no
  possible test for is a finding that the spec may be wrong, for the
  maintainer to decide, as above. Before asking for approval, the pull
  request's description lists each requirement and failure case it builds
  with the evidence it is met (a test, a check's output, a commit), drawn
  from the plan. The pull request that builds a spec's last requirement
  sets its status to *implemented*. Until the pull request that built spec
  0008 (2026-12-09), no plan was written before a build, so a requirement
  with no test was found only when the evidence list was written, at the
  end.

## Recording decisions

Each significant decision is recorded as an architectural decision record
(ADR), with the options weighed and why one was chosen (ADR 0001). Until the
pull request that built spec 0001 (2026-12-07), the reasons for the
repository's larger choices were spread over this file, pull request
descriptions and the changelog, or not written down, so a choice already
weighed could only be weighed again.

- **When one is needed.** A decision gets an ADR when it is hard to reverse
  or shapes how the site, its infrastructure, its checks or our way of
  working are built: choosing a service, tool, library or vendored material;
  a data or storage model; a security or privacy design; how a principle in
  [How the website is run](#how-the-website-is-run) is met; a rule for how we
  work, chosen from real alternatives; and turning down an option that will
  otherwise keep coming up. A choice inside one change that nothing else
  depends on doesn't, and nor does a lesson in this file, which records what
  was learned rather than a choice. A spec's Design section names each ADR it
  relies on or creates.
- **Where ADRs live.** One file each, `docs/decisions/ADR-NNNN-<title>.md`,
  started from `docs/decisions/TEMPLATE.md` (MADR 4.0.0's format), numbered
  as specs are, with a neutral title; the folder's `README.md` and
  `TEMPLATE.md` keep their names. `docs/decisions/README.md` lists every
  ADR with its status. ADRs are never deleted (ADR 0003). Until 2026-12-08
  ADR files were named `NNNN-<title>.md`, as specs were (spec 0005, R3);
  the bodies of ADRs accepted before then still name the old paths, as a
  record of when they were accepted.
- **Reviewing and accepting one.** A new ADR comes in the spec pull request
  that needs it, or in another pull request of specs and ADRs ([Approval
  and changes](#specifying-a-change)), and is reviewed in the same
  rounds by the same reviewer: one reviewer a round, whose brief adds
  `docs/reviewing/adr-review.md`. Before the first round, other specs and
  ADRs are searched as **Writing one** in [Specifying a
  change](#specifying-a-change) says (spec 0008, R6). Its status is
  *proposed* until its final check of facts, then *accepted*, in the ADR
  and in the index, in a
  status-only commit (its spec's, when it comes with one), becoming true at
  the merge; one that won't be accepted merges as
  *rejected*, with a check of its factual claims. An accepted ADR is never
  rewritten: a change of mind is a new ADR that supersedes it, and the old
  one's status line is the only edit made to it.
- **Using them.** Before changing anything, read the accepted ADRs (the
  index lists them) that bear on it. When a change makes a decision that
  needs an ADR, propose one; if that happens during an implementation pull
  request, work on that part stops until the ADR merges in a pull request of
  specs and ADRs ([Approval and changes](#specifying-a-change)). A change that contradicts an accepted ADR, without one superseding
  it, is a should-fix or blocking finding. A new or changed spec or ADR
  that adds to an accepted ADR names it as one it adds to, and the
  accepted ADR isn't edited (spec 0008, R6; **Writing one** in [Specifying
  a change](#specifying-a-change)).
- **No ADR describes a weakness that isn't fixed.** One for such a decision
  is written after the fix merges.
- **SeniorGate's skills** are copied into `.claude/skills/`, pinned, and
  Claude Code loads them in every session here (ADR 0004;
  `.claude/skills/SENIORGATE.md` records the current pin). They are
  third-party text, kept exactly as published: outside [Keeping the
  documents right](#keeping-the-documents-right) and the standard's list of
  things to fix elsewhere, and a problem found in one goes to TODO.md, for
  the next pin or for SeniorGate's author. A new pin is a pull request of its
  own, in which the changed skill text is read in full and `SENIORGATE.md`
  is updated with the copies. Wherever the skills differ from this file,
  this file wins, except where an accepted ADR adopts SeniorGate's rule (ADR
  0004: a review round's cap of five findings and its leaving out of nits).
  `seniorgate-core`'s optional gate step doesn't apply: its script isn't
  copied.
- **Reference copies** of other skills we use are kept in `vendor/claude/`,
  pinned, where Claude Code doesn't load them (ADR 0005; spec 0002, R2;
  `vendor/claude/<SOURCE>.md` records each pin). Like SeniorGate's, they
  are third-party text, kept exactly as published: outside [Keeping the
  documents right](#keeping-the-documents-right) and the standard's list of
  things to fix elsewhere, and a problem found in one goes to TODO.md, for
  its next pin. A finding the secrets check or Security scan makes in one is
  decided by the maintainer, never by editing the copy. A new copy, or a new
  pin, is a pull request of its own that builds against spec 0002's R2.

## Claude Code sessions

A session here loads more than the repository provides: plugins installed
through the Claude account, what the desktop app and Claude Code bring
with them, and an auto-memory folder.
[docs/claude-code-setup.md](docs/claude-code-setup.md) records what our
work uses, and everything installed (spec 0002, ADR 0005). Nothing a
developer has loaded is switched off, so this repository's rules come
first:

- Anything a session reads as instructions that the repository doesn't
  provide (skills, agents, commands, text a hook adds, memory) is guidance
  at most: where it differs from this file, an accepted ADR or an approved
  spec, those win.
- A setting or hook Claude Code enforces, from any settings file (managed,
  user, project or local) or any installed plugin, is never worked around:
  where it stops something this file asks for, the session tells the
  maintainer and waits.
- A session doesn't run code from outside the repository that a skill,
  agent or command tells it to run until it has read it in full and told
  the maintainer what it does.
- A session that uses a plugin, skill, agent, MCP server or tool from
  outside the repository that `docs/claude-code-setup.md` doesn't record
  says so, and it is recorded ([Nothing waits outside the
  repository](#tracking-work-todomd-and-changelogmd)).
- The auto-memory folder (`.claude/state/memory/`, set up by
  `scripts/setup-claude-memory.py`) is a working aid, not a record: what
  should last goes into this file, TODO.md or `.claude/state/`.

### Dividing the work

How a session shares its work with agents (spec 0004, ADR 0007):

- **Forks do the work.** Work of more than a few tool calls is done in
  agents forked with the session's full context, independent steps in
  parallel forks, while the main session mostly watches them and reports
  their progress. Quick things (a question, a read, a single edit) stay
  in the main session, and the maintainer may tell a session to do
  something itself.
- **Fresh subagents keep** review rounds and checks of facts ([One
  round](#one-round), step 1), the builder check of a draft spec (spec
  0008, R1), and reading a large third-party copy in full, where a small,
  independent context is the point. A builder check reads the checkout,
  and is watched, as a fresh reviewer is (below).
- **One agent each.** Commits and pushes stay with the main session. A
  file two agents could both change is given to one of them, the main
  session counting as one: while a fork holds a file, the main session
  doesn't change it, and a lesson meant for this file while a fork holds
  it is noted in `.claude/state/session.md` and committed once the fork is
  done. Git commands that change the checkout's working tree, index or
  current branch (switching branches, `stash`, `restore`, `reset` and the
  like) stay with the main session too: a fork that needs one asks the
  main session to run it. A throwaway clone under the scratch folder,
  which no one else uses, is outside this rule. While a fresh reviewer
  reads the checkout (a review round, a check of facts, or a builder
  check, spec 0008, R1), no one changes it: no commit, no edit to a
  tracked file, and none of those git commands; files under
  `.claude/state/`, which git ignores, are outside this. A lesson or
  TODO.md item found meanwhile is noted in `.claude/state/session.md` and
  committed once that reading ends, as under
  a fork's hold. Until 2026-12-08 this part said nothing of a reviewer,
  and a lesson committed during a round of #27 changed the file under the
  reviewer (spec 0004, R5).
- **Lessons an agent finds** go in its report, under a heading of their
  own ("Lessons"); the agent doesn't edit this file. A fork that finds one
  partway through also notes it in its state file at once and carries on,
  and the main session records it at its next check of that file, before
  starting its own next step. A reviewer's report is its only channel.
- **A fork's work is checked.** What a fork claims (tests pass, a search
  finds nothing) is confirmed from its state file, its log or a re-run,
  by exit code and output, before it is reported to the maintainer or
  committed.
- **Watching and reporting.** The main session checks running work about
  every 15 seconds, and what it reports shows the work's real state:
  - a fork: its diff so far (files, lines added and removed) and the last
    step its state file records;
  - a fresh reviewer: that it is still running, the time so far, its
    state file's length in lines and bytes and how long since it last
    wrote, how many scratch files it has made, whether the checkout has
    changed, and whether the pull request's head has moved; never what
    its state file says ([Keeping state on local
    disk](#keeping-state-on-local-disk));
  - a command: the last lines of its log;
  - CI: each check's result as it finishes.

  It reports to the maintainer about once a minute, with an estimate at
  the start: the time so far as a clock reading (1:13), and an estimate
  in whole minutes. Until 2026-12-08 it watched a fork's state file, a
  command's log and CI's status, and for a reviewer only that it was
  running, the time so far and its state file's length; the maintainer
  asked then to see each kind of work's real state (spec 0004, R7).

Until 2026-12-08 a session did most of its work itself, using agents
mainly for review; the maintainer decided then that forks, which carry the
whole conversation, do the work, so nothing is lost in a brief and the
main session is free to watch (ADR 0007).

## Reviewing a pull request

Before a pull request is merged, it goes through rounds of independent
review until a round finds nothing material — or until the rounds stop
converging, and a person decides. A few kinds get a check of their factual
claims instead ([When to stop](#when-to-stop)): a correction ([Specifying
a change](#specifying-a-change)); a pull request that changes only TODO.md
and its changelog entry; a change to an approved spec that only corrects
its wording or facts, or adds the details it held back; the spec an urgent
fix owes, recording what was built; a spec merged as *withdrawn*; and an
ADR merged as *rejected*.

### Before the first round: scope and threat model

A pull request's spec says what the change is for, what it guards against,
and what it deliberately doesn't ([Specifying a
change](#specifying-a-change)); a pull request that needs no spec says the
same in its description. For a safety check that means its threat model —
for example "honest mistakes by one or two trusted maintainers, not a
determined insider". Every round's reviewer gets the spec and the accepted
ADRs it names, or the description's statement, along with the code. It isn't
a hint about findings; it is the yardstick for what the pull request must
cover. Without it each round
raises the bar, and the rounds never end. A draft spec has its builder
check before round 1 where spec 0008's R1 says one runs ([Writing
one](#specifying-a-change)); its questions aren't given to any reviewer. (How well it is done is
[the standard](#the-standard), which every changed line must meet.)

A finding outside the stated scope is still worth having: it becomes a
follow-up — an item in TODO.md, and its ID in the description's follow-up list
— not a reason to hold the merge. One that describes a weakness that isn't
fixed is recorded as [Tracking work](#tracking-work-todomd-and-changelogmd)
says, and stays out of the description. A finding that shows the scope itself
is wrong is for a person to decide.

### One round

1. **A fresh reviewer.** Start a new subagent — a fresh one, not a fork, which
   would carry this whole conversation, with a brief filled in from the
   template in `docs/reviewing/` for the kind of review (a spec, an ADR,
   code). Give it the branch, the pull request number, its yardstick (the
   spec and the accepted ADRs it names, or the description's scope and
   threat model) and its follow-up list,
   TODO.md, [the standard](#the-standard), [How the website is
   run](#how-the-website-is-run) with its table, this section and the lessons
   below — not the review log, not the earlier rounds' findings, not the
   author's notes, not what was fixed. Tell it not to read the pull request's
   description or comments: what it needs from them is in its brief, and the
   review log is in the description. A reviewer told what to look for finds
   that and little else. Tell it the review is read-only: no edits, commits or
   pushes, no comments or approvals on the pull request, no triggering
   workflows. It tests in throwaway repositories under a scratch folder, never
   in the checkout.

   Two more things go in every brief, because rounds without them don't
   converge:
   - **What the maintainer saw for themself is given.** Something a
     maintainer observed that the reviewer can't repeat — a test sign-up on
     the live site, say — is stated as fact in the brief, and the reviewer
     checks the rest against it rather than re-deriving or doubting it.
   - **How to judge a finding against the scope.** Spell out the bar (step
     4 below), in the brief's own terms for this pull request.
2. **The standard** is [the one above](#the-standard): current best practice,
   applied to every line the pull request changes. Anything below it that the
   reviewer sees in code the pull request doesn't touch goes in a separate
   "elsewhere in the repository" list. Those are handled like out-of-scope
   findings — an item in TODO.md, recorded as [Tracking
   work](#tracking-work-todomd-and-changelogmd) says if it is an unfixed
   weakness — and proposed as pull requests whose spec or scope names them
   ([Tracking work](#tracking-work-todomd-and-changelogmd), **Clear items
   together**); they don't hold this
   merge and don't count toward the rounds. For every kind of file touched,
   that means: git and GitHub (commits, branches, hooks, rulesets,
   Dependabot); GitHub Actions (pinning, `permissions`, script injection,
   triggers, OIDC, timeouts, concurrency); shell (quoting, `set -euo pipefail`
   pitfalls, macOS vs Linux tools, odd filenames); JavaScript and Node for the
   Lambdas and the site; CloudFormation and IAM; Python; HTML, CSS and
   accessibility for `src/`, measured against the website's principles;
   gitleaks rules and Go regex semantics; and Markdown, where every statement
   must be true of the code and follow [Keeping the documents
   right](#keeping-the-documents-right). Plus the lessons below.
3. **Test, don't assert.** Where a claim can be checked — a regex, a range, an
   exit code, a hook, a workflow path — the reviewer runs it and quotes the
   result, failure paths included, and for anything that is run, both its exit
   code and its output. A safety check in the changed code that can pass
   without checking, on any input within the stated scope, is always
   blocking.
4. **Findings**, each with file and line (the line to change), what is
   wrong, as "when X, then Y instead of Z", why it matters (written for
   someone new to the repository), evidence, a fix, and *verified* or
   *suspected*: SeniorGate's way of writing a finding, one cause each.
   Ranked blocking, should fix or question. **At most five a round**, the
   most severe first; the five are every finding reported on the pull
   request, whatever its rank and whether or not it is in scope, while the
   "elsewhere in the repository" list and the "Lessons" list are separate
   and have no cap. A lesson is a behaviour nobody expected (see the
   ground rules), never a finding against the pull request. **No
   nits.** "Nothing material found" is a valid result and must not be
   padded. Judged against the pull request's yardstick:
   - **Blocking** or **should fix** needs a realistic problem: an honest
     mistake a maintainer or volunteer could make, a check that can pass
     without having looked, a statement that is false or misleading — or
     missing — where a reader would act on it, a breach of a rule in this
     file, or a change that contradicts its spec or an accepted ADR.
   - **Not blocking or should fix:** a case only a deliberate attacker would
     set up, when the stated threat model leaves deliberate attackers out (a
     pull request whose threat model is abuse, such as a public form's abuse
     controls, judges those cases as real); a widening of what the change
     claims to cover; and wording, placement or completeness that wouldn't
     mislead anyone. Such a point is reported as a question only when the
     author must answer it, and is otherwise left out. A widening worth
     doing becomes a TODO.md item, not a reason to hold the merge.

   Until the pull request that built spec 0001 (2026-12-07), rounds had no
   cap, and nits were reported and then fixed or declined. SeniorGate's
   published results put its gain in review on cleaner reviews with fewer
   extra findings, which its cap of five and its leaving out of nits are
   meant to produce, so we adopted both (ADR 0004). A check of factual
   claims ([When to stop](#when-to-stop)) has no cap.
5. **The author verifies before fixing.** Reproduce each finding. One that
   doesn't reproduce is recorded as such, with the evidence, and not fixed.
   A lesson the reviewer reports is reproduced the same way before it is
   recorded. Reviewers are wrong sometimes, and so are authors.
6. **Fix or decline.** Fix every verified blocking and should-fix finding that
   is within scope, or on a changed line below the standard, and re-run the
   affected tests — checking both the exit code and the output of each. A
   question is answered, in the pull request's description or in the change.
   Fix what was found; don't add
   new capability to answer a finding — new code is new surface for the next
   round, and a pull request that grows each round can't converge.
7. **Record the round** in the pull request description's review log:
   round number, counts by rank (blocking, should fix, question), verified /
   not reproduced, fixed / declined. Describe findings neutrally.
8. **Record the lessons** the round taught in this file, as the ground
   rules say. The next round checks their claims.

### When to stop

**Done** when a fresh round reports no blocking or should-fix finding that the
author, in step 5, can reproduce. Only then is a pull request that has
review rounds ready to merge.

Lessons, TODO.md updates and fixes of wording or fact that misled no one,
pushed after that round, get a check of their own before the merge, from the brief
`docs/reviewing/fact-check.md`: a fresh reviewer verifies only the factual claims
in those commits. It doesn't restart the count. A claim it finds wrong is
fixed and checked again; one that can't be settled is taken out, and it and
any lessons that check itself teaches go into the next pull request, as
[Nothing waits outside the repository](#tracking-work-todomd-and-changelogmd)
says, so this one can close.

A pull request that gets only a check of facts is ready to merge once that
check finds nothing false or unsettled and, for a correction, every change
it reports as doing more than correct has been taken out.

The commit that then sets a spec's or ADR's status ([Specifying a
change](#specifying-a-change)) changes nothing but status lines, comes after
the final check of facts, and needs no check of its own.

**Stop and ask a person** — don't start another round — when the rounds stop
converging. Only blocking and should-fix findings count here; questions
don't, and a round that meets "Done" is done:

- a blocking or should-fix finding comes back after it was fixed, or after
  it was declined;
- the count of verified blocking and should-fix findings doesn't fall from
  one round to the next (a round that reached the cap of five doesn't count
  for this: it may have held findings back);
- most findings are in code changed to fix the previous round (churn);
- what remains is a matter of taste or judgment, not correctness; or
- five rounds have run.

Say which condition was hit, list what is still open, and recommend
merge, more work, or a change of approach.

## Lessons learned

Whatever teaches a lesson — a security tool, an independent reviewer, or
our own review — it goes here as the ground rule [Record every lesson
learned](#ground-rules) says, written as the general rule rather than the
story, so the same mistake isn't made twice.
When this file gets too long to read in one go, move each topic below into
its own file and import it from here with `@path/to/file.md`. (Git ignores
everything in `.claude/` except `.claude/skills/`: the local preview
settings and the state files in [Keeping state on local
disk](#keeping-state-on-local-disk) are never pushed to GitHub. To keep the
topic files there, un-ignore their folder as `.claude/skills/` is, and keep
`.claude/state/` ignored.)

### Safety checks

- **A check that reports success must have looked.** The most repeated
  failure, found five different ways: an unresolvable commit range, git
  output full of color codes, a binary file, a skipped path, a file the tool
  silently ignores — each produced "no leaks found" and exit 0. Verify the
  input before scanning, and treat "scanned nothing" as a failure, never as
  clean.
- **Follow what a tool reads as far as the tool does.** A decision that
  collected the files scripts source, one level deep, skipped a change
  two levels down, which shellcheck follows. And where the decision and
  the scan share a definition, they must agree on every case: the scan
  refused a template-named file that wasn't text, while the decision,
  unable to read it, called it no template and skipped. The same goes for
  where it reads from: a decision that counted local actions in one folder
  (`.github/actions/<name>/`) missed those in others, which a workflow can
  use and actionlint loads.
- **Don't decide by parsing a language you can only guess at.** A
  decision that found what shell scripts source by matching their lines
  drew a new gap in each of three review rounds (a source after `&&`, a
  source two levels down, an apostrophe inside double quotes that threw
  off a count of single quotes). Where a rule that can't miss is
  available, such as one keyed on which kinds of file can't be the thing
  sought, prefer it, even if it scans more often.
- **Every file is either read or refused.** If a scanner can't read a file
  type, refuse that type outright rather than letting it pass unread.
- **Tell a finding apart from the tool failing.** When both share an exit
  code, give findings their own (gitleaks: `--exit-code 3`) and show the
  tool's own error when it fails.
- **Name configuration explicitly.** A tool that falls back to defaults when
  its config is missing turns a deleted file into a silently weaker check.
- **Exceptions in one visible place.** Switch off every other way a tool
  offers to silence a finding (inline comments, ignore files).
- **Log the finding, not the data.** Print rule, file, line and commit hash
  — not the matched text, its surroundings, or a commit subject. Actions
  logs are as public as the repository and outlive any later clean-up. A
  hash of the matched text counts as the data: a short or guessable value
  can be confirmed from its hash, so print one only where the log stays
  local.
- **A check is code: keep it in a script, not in a document.** Shell meant to
  be copied out of Markdown can't be linted or tested where it lives, and a
  check written that way drew new findings round after round, each fix
  exposing another way it could pass without looking. Put it in a script with
  tests, and have the document say when to run it and what a pass means.
- **Test a new check on the branch as it will be pushed**, files it adds
  included. A scanner tried before its own lock files were committed passed
  locally, then failed on GitHub: it misread hashes in those files as tokens.
  The security scans read only the files git tracks (`security-scan.sh`
  lists them with `git ls-files`), so a local run before the new files are
  added doesn't see them: in #33, Bandit and Semgrep passed locally on 15
  and 75 files, and failed in CI on 17 and 78, with seven findings in the
  new script and its tests. Add the files, then scan.
- **Refuse a suppression by the tool's own grammar**, not by the one form
  you know. shellcheck takes several directives on one line, and Checkov
  honours three spellings of its skips; a pattern for one form let the
  others through. Where the tool reports what it skipped, fail on that too.
- **An exclusion applies to every commit, not only today's tree.** Checking
  that an excluded file is harmless now says nothing about what it held
  before. Prefer dropping the specific false result over excluding a path.
- **Compare from both sides, and key on what tells things apart.** A check
  that walks only the record's rows passes whatever it found that has no
  row; one that files what it found under a field two things can share
  (a plugin's name, say) lets the later hide the earlier. Walk what was
  found against the record as well as the record against it, and report
  a clash of keys rather than overwriting.
- **Take what a check expects from the record, never from what is
  there.** A check that found its record files by listing the folders
  present passed when a whole folder was deleted: the deletion took its
  own record out of the check. Name the records (or ask git which are
  tracked), and treat none found as "couldn't look".
- **Every difference a check reports must say what clears it, and doing
  that must clear it.** One that the documented step can't clear (a
  duplicate the record can't express, or "couldn't look" over one bad
  line kept for good) leaves the check failing on every run, and people
  learn to ignore it. Test the clearing step, not only the report.
- **Error messages leak too.** A check that kept the user name out of its
  normal output printed it in a "couldn't look" message, through a path
  whose folder name spells out the checkout's path. Mask every message on
  the way out, failures included, and test the failure paths for it.
- **Masking a value can merge what it told apart.** Writing every id as
  `<id>` hid the ids, and also made two different things one key. When a
  value is masked or normalised, keep something else that tells them
  apart.
- **Any failure in a check is "couldn't look".** An uncaught error exits
  1 with a traceback: the same status as "found something", and a
  traceback can print paths holding the user name. Catch everything at
  the top and exit with the "couldn't look" status, naming only the
  error's type.
- **A branch runs its own copy of the checks** that judge it. Read any
  change to a check's rules or scripts line by line.

### gitleaks (8.30)

- `gitleaks git --log-opts=<range>` exits 0, having scanned nothing, when
  git can't resolve the range. Check the range with `git rev-list` first.
- It skips the config file named by `-c` when the path, as written,
  matches the path it reports while scanning (`-c .gitleaks.toml` skips
  `.gitleaks.toml`; `-c ./.gitleaks.toml` doesn't). Don't depend on either
  behaviour: hand it a copy held outside the repository, so the real file
  is always scanned.
- `[extend] useDefault = true` brings a global list of paths to skip
  (`*.svg`, well-known minified libraries such as jQuery and Bootstrap,
  some lock files, anything named like `gitleaks.toml`), and it applies to
  your own rules too. Keep custom rules in a config of
  their own, without `[extend]`.
- It honours `gitleaks:allow` comments, and `.gitleaksignore` files: the
  one in the current directory (`--gitleaks-ignore-path` defaults to `.`)
  and the one at the top of whatever folder it is pointed at, so
  `gitleaks dir src` reads both `./.gitleaksignore` and
  `src/.gitleaksignore`. Use `--ignore-gitleaks-allow`, and refuse the
  files wherever they are.
- In `git` mode it reads a file git calls binary (one with a NUL byte) as
  nothing. UTF-16 text — Excel's "Unicode Text" export, for one — matches
  nothing in any mode. Archives are opened only with `--max-archive-depth`,
  and then only by name (`.zip` and similar), never `.docx` or `.xlsx`. So
  refuse what it can't read rather than counting on it.
- `--redact` hides only the secret itself: the rest of the matched text
  is shown, the author and email appear unredacted in verbose output, and
  JSON reports also carry the commit message.
- Go RE2 regexes are case-sensitive unless they start with `(?i)`, and
  there is no lookaround.

### Other scanners

- shellcheck reads any comment that starts `# shellcheck ` as a
  directive, so a prose comment such as "# shellcheck reads its scripts"
  fails with SC1073 ("Couldn't parse this shellcheck directive"), and a
  script that sources the file then fails with SC1094. Don't start a
  comment with the word `shellcheck`.
- exiftool given a list of tags leaves out its own `Error` tag, so a file it
  can't read looks clean: ask for `-ExifTool:Error` explicitly. Phone video
  keeps its location under QuickTime tags (`-GPS*` reads every group). It
  reads pictures embedded in a file (a photo inside a PDF) only with `-ee`,
  and with `-G3:1` an embedded picture's tags get keys of their own
  (`Doc1:IFD0:Artist`) instead of overwriting the outer file's.
- TruffleHog's `--exclude-paths` drops those paths from every commit it reads.
- TruffleHog's git source scans each commit's message, author and
  committer as well as its changes, even for a commit that changes no
  file (3.99.7; its issue 2683).
- Bandit applies its default excludes (`.tox`, `__pycache__` and others)
  even to files named on its command line; `-x ''` turns them off. Its
  report names a relative path with `./` in front.
- axe checks only what is shown: content hidden by `display:none` or
  `visibility:hidden` is skipped, and a page's own rules (a title, a
  language) still pass, so a page whose content a mistake hides passes with
  nothing looked at. Check that there was something shown to examine.
  Content made invisible by `opacity: 0` or clipped away by `overflow` is a
  half-way case: axe still checks its structure (alt text, names) but
  measures no contrast for it, as it isn't painted.
- Semgrep's open-source JSON report doesn't include the code it matched:
  `extra.lines` and `extra.fingerprint` both read "requires login". To key
  an exception on the code, read the flagged lines from the file itself:
  all of them, from `start.line` to `end.line`. A finding can cover a whole
  template, and a key on its first line alone let an edit further down
  pass as already excused.
- Up to 1.182.1, Semgrep's bash parser reported a file as only partly
  parsed when it met `<` inside a `${var:?message}` expansion (`${1:?usage:
  x.sh <tool>}`), a `case` written on one line (`case "$m" in a) echo ok
  ;; *) exit 2 ;; esac`), or two assignments on one line followed by `;`
  (`a=1 b="x"; return`). 1.188.0 reads all three (tried 2026-12-09, a
  sample of each; found in #41's round 1). So a version change can make a
  parser lesson false as well as an allowed entry stale: check the
  lessons about a tool whenever its pin moves.
- Semgrep lists a file it gave up on (`"type": "Timeout"`) in the same
  `errors` as one it couldn't parse; tell them apart by `type`, and never
  excuse a time-out, which can come and go with the machine's load.
- Semgrep's parser changes between minor releases: moving from the
  pinned 1.182.1 to 1.188.0, two of our files it couldn't read at all
  became files it reads in part, one it read in part it now reads in
  full, and so the three entries in `semgrep-allowed.txt` for them
  stopped matching (tried 2026-12-08; seen again in the move,
  2026-12-09). The entries name how each file fails (`Syntax error`,
  `PartialParsing`), so a file read better fails the scan as surely as
  one read worse.
  Run `.github/scripts/scan-locally.sh semgrep` before planning a move of
  its pin, not after.
- A package being imported and its code being run are different
  claims: `semgrep scan` imports 84 of the `mcp` SDK's modules at
  start-up and runs none of it. To see what it imports, set
  `PYTHONPROFILEIMPORTTIME=1` in the environment: `semgrep` hands over
  to `semgrep-core`, which starts Python again as a new process, so
  `python -X importtime` on the `semgrep` command sees only the wrapper
  (none of them; Semgrep 1.182.1, 2026-12-08). Count distinct module
  names: the output printed some of them twice (89 lines for 84
  modules).
- Checkov's `--skip-download` is about data from Prisma Cloud (its
  help: links, severities, custom policies), not external checks; those
  are verified, with `ecdsa`, only when `--external-checks-public-key`
  is given (Checkov 3.3.30).
- "Seven days old" picks different releases when judged by the clock and
  by the date: on 2026-12-08, Checkov 3.4.13 and 3.4.14 (uploaded
  2026-12-01 at 10:46 and 12:20 UTC) were more than seven days old by the
  clock, while uv's `--exclude-newer 2026-12-01T00:00:00Z` stopped at
  3.4.12. A cutoff needs one definition, shared by every script that uses
  it.
- A cutoff defined by the UTC date moves at midnight UTC, not local
  midnight: at 18:35 Central on 2026-12-08 it was already 12-09 in UTC,
  so the seven-day cutoff was 2026-12-02, not 12-01. A release said to be
  usable "from 2026-12-10" is usable from 18:00 Central on 12-09. Give
  such dates in UTC, and say so.
- `uv pip compile -o <file>` reads the file it is about to replace as
  preferences: with the same options and cutoff, it rebuilt `checkov.txt`
  byte for byte only with the old file in place; compiled into an empty
  path it chose newer versions (argcomplete 3.8.0 for 3.7.2, among
  others; uv 0.13.13, 2026-12-08). So a regeneration keeps the pinned
  dependencies wherever they still fit, and a check that it is
  reproducible must run with the old file present.
- For the same reason, a file that a regeneration reproduces doesn't
  show which cutoff made it: with the old `checkov.txt` in place,
  cutoffs of 2026-12-01 and 2026-12-02 both rebuilt it byte for byte
  (uv 0.13.13, 2026-12-08), while a compile into an empty path at the
  first gave a different file. Record each move's cutoff when it is
  made; the file can't be made to tell it later.
- `uv pip compile` writes the input file's path, as given, into the
  `# via -r …` line: compiled from another folder as `semgrep.in`, the
  output differed from the committed `semgrep.txt` in that one line
  (`# via -r .github/scan/requirements/semgrep.in`; uv 0.13.13,
  2026-12-09; found in #41's check of facts). A byte-for-byte check that
  a file is reproducible runs from the repository root, with the path the
  script uses.
- `uv pip compile --upgrade-package <name>` exits 0, and changes
  nothing, when `<name>` isn't a package in the resolution (uv 0.13.13,
  tried 2026-12-09 on a copy of `bandit.txt`). A script that asks for a
  dependency to be refreshed must check that the name is there itself,
  and its test of a wrong name can't rely on uv failing.
- With `-o <file>`, `--upgrade-package A` treats the file's other
  lines only as preferences: when A's new release needs a newer B, uv
  moves B to B's newest release within the cutoff, not the lowest that
  fits, and drops lines no longer needed. Refreshing `rich` from 12.6.0
  to 15.0.0 moved `pygments` from 2.10.0 to 2.21.0, where 2.13.0 would
  have done, and dropped `commonmark` (uv 0.13.13, 2026-12-09). A
  refresh can change more lines than the one named.
- **A command Claude runs and a script it runs can use different
  greps.** In Claude Code's shell, `grep` is a shell function the app
  defines, which runs ugrep 7.8.4 from its own folder
  (`claude-code-fixed/`) and passes some options straight to
  `/usr/bin/grep`; a script run with `bash` gets `/usr/bin/grep`, BSD
  grep 2.6.0 (`type -a grep` and `bash -c 'command -v grep'`,
  2026-12-09). Though built to decompress, the ugrep it runs refuses
  `--decompress` ("not available here"), and `-z` or `-Z` goes to
  `/usr/bin/grep`, whose `-Z` decompresses. So a search tried at the
  prompt can behave differently in a script: when a result depends on
  grep, try it as the script will run it.
- **The shell's grep can fail on a pattern with bounded repeats, and the
  failure can pass for "nothing found".** In Claude Code's shell, `grep
  -o -i -E '.{0,110}(builder check|open question).{0,110}' CLAUDE.md`
  printed no match, only ugrep's "exceeds complexity limits" error, and
  exited 2 (ugrep 7.8.4, 2026-12-09; found in #37's round 1);
  `/usr/bin/grep` and `perl` handled it. `/usr/bin/grep` has a limit of
  its own: a bounded repeat over 255 (`.{0,300}`) stops it with "maximum
  repetition exceeds 255" and exit 2 (BSD grep 2.6.0, 2026-12-09; found
  in #38's round 1), where the shell's grep and `perl` matched. Check a
  search's exit status as well as its output: 1 is "no match", 2 is an
  error.
- **A bounded repeat on a very long line is slow in `/usr/bin/grep`.**
  `grep -o '.\{0,200\}word.\{0,200\}'` on one 6 MB line took 18
  seconds, and `perl` with the same pattern 0.01 (BSD grep 2.6.0,
  2026-12-09); over the strings of Claude Code's binary, whose minified
  code sits on lines that long, it ran past two minutes (found in #40's
  round 1). Search such text with Python offsets (`str.find` and
  slicing); `perl` handles a bounded repeat quickly, but a lookahead with
  a variable-width part before it (`(.{0,2500})(?=…)`) over the 100 MB of
  that binary's strings ran past two minutes, where Python took seconds
  (found in #40's check of facts).
- **`unittest` runs `addCleanup` functions after `tearDown`.** A cleanup
  that gives a locked folder its mode back ran after `tearDown` had
  removed the temporary folder, and failed with `FileNotFoundError`
  (found in #40's round 3 fixes; the order reproduced on Python 3.15.2,
  2026-12-09). Undo what blocks removal in `tearDown` itself, before the
  removal, or register the removal as a cleanup too.
- **Build a file's new text before opening it for writing.** Python's
  `open(path, 'w')` empties the file as it opens it, so a script written
  `open(p, 'w').write(s[:m.start()] + …)` emptied CLAUDE.md when its
  search found nothing and `m.start()` failed, and the empty file was
  then committed (#36, 2026-12-09; caught before the push and undone).
  Compute the whole new text, check it (that the search matched, that it
  isn't much shorter), and only then open the file.
- **`pathlib` reads "can't look" as "not there" in newer Pythons.** With
  a parent folder at mode 000, Python 3.15.2's `Path.exists()` and
  `is_dir()` returned False for a path below it, where 3.9.6 raised
  `PermissionError` (2026-12-09; found in #40's round 3). A check that
  asks `exists()` then records a folder it couldn't enter as absent.
  Decide presence with `os.stat` or `os.lstat` and the exception's type:
  `FileNotFoundError` or `NotADirectoryError` is "not there", any other
  `OSError` is "couldn't look".
- Closing a Dependabot security update and regenerating with `uv pip
  compile -o <file>` doesn't apply its fix: uv keeps the old version as a
  preference unless the tool's own requirements move it. With
  `soupsieve==3.0.4` planted in `checkov.txt`, regenerating at the same
  pin exited 0 and kept 3.0.4 (uv 0.13.13, 2026-12-08), where a compile
  into an empty path picks a newer release.
- Dependabot's `uv` ecosystem keeps `uv pip compile`'s `--universal` and
  `--generate-hashes` only when the compiled file's own text holds them
  (`compile_file_updater.rb`, dependabot-core at 788a977, read in the
  source, not run): a file compiled with `--no-header`, which drops the
  command line, loses `--universal` on its next regeneration.
- A claim that updating a tool fixes something holds only for a release
  we may use now. Check it against releases already past the seven-day
  wait (`.github/scan/README.md`): on 2026-12-08 the newest such releases
  of two scanners still pinned the affected packages, so T103's first
  wording, that updating clears some alerts, was false that day.
- A tool that pins its own dependencies exactly can make an alert
  unfixable both by updating it and by constraints of ours: Semgrep pins
  `mcp==1.29.0`, so a constraint `mcp>=1.30.0` in our `.in` file had no
  solution. Read the tool's own requirements (PyPI's `requires_dist`)
  before planning an update to clear an alert.
- CPAN's `CHECKSUMS` for an author lists only the releases still on
  CPAN, while `cpan.metacpan.org` still serves older ones (marked
  `backpan`): on 2026-12-08 Image-ExifTool 13.44 downloaded, but only
  13.50, 13.55, 13.65 and 13.66 were in `CHECKSUMS`. "Downloadable" and
  "checkable against CPAN's checksums" are different claims.
- MetaCPAN's search API refuses a `fields` parameter: `release/_search`
  with `fields=version` answered HTTP 500, "Unknown param (fields) in
  (search) request" (2026-12-08). `release/versions/<distribution>`
  gives each release's version, date, maturity and status.
- zizmor `--offline` silently skips the audits that check a pinned SHA
  against its repository; they need a token (`contents: read` is enough).
- shellcheck's GitHub releases carry no checksums file (v0.7.2 to v0.12.0,
  checked 2026-12-08), unlike actionlint's, TruffleHog's and gitleaks'.
  GitHub's own record of each file (the asset's `digest`) is the only
  published one, and only from v0.11.0: v0.10.0 and earlier have no
  `digest` on any asset, so they have no published record at all. A rule
  asking for the project's own checksums can't be met for it. Check that
  each record a rule names exists for every tool and every release it
  covers.
- PyPI's upload order isn't its version order: Semgrep 1.181.1 was first
  uploaded 2.5 minutes after 1.182.1 (2026-10-22), a backport. Picking
  "the newest release" by upload date can pick a lower version; order by
  version.

### git

- `git log -p` and `--name-only` show **nothing** for merge commits; use
  `--remerge-diff` to see what a merge itself changed.
- `--diff-filter=AM` silently drops renames; add `--no-renames`.
- With the default `core.quotePath`, a name with accents is printed quoted
  and escaped, so its real ending can't be matched. List names with
  `-c core.quotePath=false`; refuse any still quoted.
- `color.ui=always` (or `color.diff=always`) in a user's config changes the
  output of commands that scripts parse. Force it off with
  `GIT_CONFIG_COUNT` / `GIT_CONFIG_KEY_n` / `GIT_CONFIG_VALUE_n`.
- `--numstat` shows `-` and `-` (separated by a tab) for a binary file.
- **Keep a checkout out of folders a sync service manages**, such as
  Desktop and Documents when iCloud Drive's "Desktop & Documents Folders"
  is on. A checkout kept there (2026-11-02) gained copies of git objects
  named `<object> 2` and lost its pack's `.idx`, so git couldn't read
  anything in the pack: clones failed with "unable to read tree" and
  `git fsck` listed missing objects. Everything pushed was safe on GitHub;
  a fresh clone into a folder iCloud doesn't sync (`~/src/...`), with the
  uncommitted files and `.claude/` copied across, recovered it.
- `:(attr:!binary)` and `git grep -I` follow `.gitattributes`: one line
  marking a script `binary` takes it out of both. Where it matters, decide
  binary by the file's content (a NUL byte), not by its attributes.

- `git grep -E` doesn't read `\b` as a word boundary (Apple Git 2.54.0):
  `git grep -E '\bT108\b'` matched nothing and exited 1, as if nothing
  named the item, while `-w` and `-P` each found it. Only `-E` loses it:
  plain `git grep '\bT108\b'` found it too, and `-E` with `\<` and `\>`
  also matched nothing. Write `-w`, or `-P`, and try a pattern on a line
  known to match before trusting "nothing found".
- `git grep -E` doesn't read `\s` either (Apple Git 2.54.0,
  2026-12-09; found in #39's round 2): `'^\s+pull_request:'` missed
  `  pull_request:` and exited 1, while `'^[[:space:]]+pull_request:'`
  matched. Use POSIX classes in `git grep -E`.

### Git hooks

- `core.hooksPath` replaces `.git/hooks/` entirely.
- Which hooks run depends on the command and on whether it stopped for a
  conflict (tested with git 2.50):
  - a merge with no conflict runs `pre-merge-commit` and `commit-msg`, not
    `pre-commit`;
  - a `cherry-pick`, `revert` or `rebase` with no conflict runs none;
  - a merge, `cherry-pick` or `revert` that stopped for a conflict runs
    `pre-commit` and `commit-msg` when continued;
  - `git rebase --continue` runs neither, conflict or not — unless the
    resolution is committed with `git commit` first;
  - `rebase -i` with `reword` runs both; with `squash` or `fixup`, none;
  - a fast-forward merge, or anything run with `--no-verify`, runs none;
  - `merge --squash` or `merge --no-commit` followed by `git commit` runs
    `pre-commit` and `commit-msg`, as any `git commit` does.

  A server-side check is the only one that sees every case.
- `git commit -v` puts the diff in the message file below a scissors line;
  cut there before checking the message.
- `git commit -m` / `-F` keep lines starting with `#`; check them.
- Read staged copies (`git show :path`), not the working tree, for anything
  the commit depends on.
- Mac GUI git clients often run hooks without Homebrew's folders on `PATH`.

### Shell

- In `cmd | func`, `func` runs in a subshell: its `exit` ends only the
  subshell, and the pipeline's failure looks like an ordinary non-zero
  result. Feed it from a file instead when it must be able to stop the
  script.
- **Never edit a script while it is running.** bash reads a script a piece
  at a time as it runs, not all at once, so an edit that moves text shifts
  everything after it: the running copy resumes mid-line and fails with a
  syntax error it doesn't have (seen 2026-11-01, editing a test script during
  its run). Wait for it to finish, or stop it first, or edit a copy.
- macOS's `sed` reads `--` before a file name as a file name: `sed -n 2p --
  file` prints the line, then exits 1 with `sed: --: No such file or
  directory`. Read the file through `<` instead, which also copes with a
  name that starts with `-`.
- macOS's `grep -Z` decompresses its input; it doesn't end names with a
  NUL as GNU's does. Write `--null`, which both read the same way.
- A trap set after a command that can fail doesn't catch that command's
  failure. Set an ERR trap, and whatever it calls, before the first
  command that could fail, `cd` included.
- An ERR trap carried into a subshell by `set -E` runs there: an `exit 0`
  in it ends only the subshell (a pipeline's part, a `$(...)`, a
  `<(...)`), and the caller carries on as if nothing failed. Have the
  handler fail a subshell (`[ "$BASHPID" != "$$" ]`), and write what a
  `<(...)` would produce to a file at the top level instead.
- A trap's output goes wherever output is redirected when it fires: one
  that fired inside `f > list` wrote its message into the list. Send a
  handler's messages to a descriptor saved at the start (`exec 3>&1`).
- A pattern that looks for shell syntax in shell scripts also meets the
  other languages they hold in quotes: a search for `source` or `.`
  after `then` or `|` matched jq programs (`then .[] else . end`). Try
  such a pattern on every script in the repository before trusting it,
  and decide what a match inside quotes means.
- A function called in a condition (`f || x`, `if f`, `while f`) runs
  with `set -e` and the ERR trap off, all the way through: a failed
  command inside it carries on unnoticed. Call it on its own and have it
  set a variable for the answer.
- `${1:?message}` with `$1` unset exits 127 under `bash -c` but 1 in a
  script file (`/bin/bash` and bash 5.3, 2026-12-09; found in #41's round
  2). A usage error that must exit with a set status says so itself.
- A failure inside `<(...)` is never seen: the loop reading from it just
  gets less input, and nothing reports the exit status. Write the output
  to a file as a checked command first, then read the file.
- A glob can expand to a name that starts with `-`, which a command
  then reads as options: Claude Code's transcript folders under
  `~/.claude/projects/` are named `-Users-…`, and `ls -d *website` exited
  1 with "unrecognized option" (macOS `/bin/ls`, 2026-12-09; found in
  #42's builder check), so a count taken inside `$(…)` read nothing.
  Write `--` before the names (`ls -d -- *website` exited 0), or `./*`,
  and check the exit status.
- **Requiring the GNU tools is always an option.** When macOS's own
  (BSD) versions of utilities make a script harder or less reliable, as
  several lessons here show for `grep`, `sed` and `cat`, requiring the
  GNU versions from Homebrew on macOS is an option to weigh, with its
  cost (one more dependency on a Mac; CI's Linux runners have them
  already). The maintainer asked for it to be kept on the table on
  2026-12-09.
- macOS's `cat` has no `-A`: `cat -A` exits 1 with "illegal option",
  and in a pipe the command before it then shows 141 (SIGPIPE) in
  `PIPESTATUS`, not its own status (found in #43's round 3). To see
  hidden characters, use `od -c` or `cat -v -e -t`.
- `set -e` doesn't catch a failure inside `for x in $(cmd)`.
- `set -e` is off inside `$(...)`, so a function that checks something
  carries on past a failed check when called as `x=$(check ...)`. Call it
  directly and have it set a variable, or test its exit status yourself.
- After `cmd | tail`, `$?` is `tail`'s exit code without `pipefail`; with
  it, it is the last non-zero status in the pipeline, so a failure shows but
  doesn't say which command failed. Read `${PIPESTATUS[0]}` straight away
  (the next command resets it), or capture the output first and check the
  command on its own.
- `gitleaks dir` scans only one path: given several (a file list through
  `xargs`, say), it scans the current directory instead.

### GitHub and GitHub Actions

- Pin actions by commit SHA; pin downloaded tools by version **and**
  SHA-256, from one shared place so every workflow agrees.
- Never put `${{ }}` inside `run:`; pass values through `env:`.
- `persist-credentials: false` on checkout unless a later step pushes.
- Grant `id-token: write` to the one job that needs it, with a comment
  saying why.
- A `push` and a `pull_request` trigger together run every check twice.
- `cancel-in-progress` on a branch scanned only since its last push leaves
  pushes unscanned; don't cancel there.
- With this repository's squash settings (`COMMIT_OR_PR_TITLE` and
  `COMMIT_MESSAGES`), a squash merge's subject is the commit's own subject
  when the pull request has one commit, and the pull request title when it
  has more; the message is every commit's message. None of it is checked
  until it is on `main`. So write the subject and message yourself, check
  them, and pin the merge to the reviewed commit, as in the
  [ground rules](#ground-rules).
- A push runs the workflows in the pushed commit, not those on `main`. A
  branch cut before a check existed doesn't get that check; merge `main`
  into it (no force-push needed).
- In a `container:` job, git refuses the checkout ("detected dubious
  ownership"): the files belong to another user, and `actions/checkout`
  marks the folder safe only for its own step. Add it with `git config
  --global --add safe.directory "$GITHUB_WORKSPACE"` before anything runs
  git.
- `gh pr merge --delete-branch` deletes the local branch too.
- A GitHub release's files don't share its date: each has its own
  `created_at` and `updated_at`. shellcheck v0.11.0 was published
  2025-08-04, and its `.tar.gz` files were added on 2026-01-05; even in an
  ordinary release, TruffleHog's files landed 13 to 20 minutes after
  `published_at` (3.99.7, 3.100.0 and 3.100.1), and shellcheck
  v0.11.0's original `.tar.xz` files 13 minutes after it. A wait judged by `published_at` says nothing about when
  a given file appeared.
  It can be the other way round too: gitleaks 8.30.1's checksums file
  was created at 02:17:03 UTC, before its `published_at` of 02:17:58
  (2026-03-21). Compare each file's own dates with the cutoff, not
  with `published_at`.
- `gh pr create` starts a description from
  `.github/pull_request_template.md` only when it asks for the body
  itself, at a terminal, or is given `--template` there; with `--body`
  or `--body-file` it never reads the template, and refuses `--template`
  alongside them. Run without a terminal (as a session runs it), it also
  refuses `--template` with only `--title`: it wants a body or `--fill`
  (gh 2.103.3's `pkg/cmd/pr/create/create.go`, read as text). A session
  drafts the body from the template and passes it with `--body-file`.
  `--template` takes the template's file name, not its path
  (`pull_request_template.md`, as GitHub lists the templates on the
  default branch); given `.github/pull_request_template.md` it stops
  with "template not found" (`pkg/cmd/pr/shared/templates.go`,
  `Select`). So a new template can be named this way only after it
  merges.
- `gh api` without a scope an endpoint needs can answer "Not Found (HTTP
  404)" rather than 403: `orgs/<org>/installations` does without
  `admin:org`, adding a hint about the scope. Read as-is, that looks like
  "nothing there"; check the exit status and the message before
  concluding anything.
- The reverse also happens: `gh` adds its scope hint to a 404 that is
  real. On a repository that has never had code scanning,
  `code-scanning/alerts` and `code-scanning/analyses` exit 1 with "no
  analysis found (HTTP 404)" and a hint that `admin:repo_hook` is
  needed. Read the API's own message as well as gh's hint before
  deciding which it is.
- `gh api` refuses a response holding terminal escape codes: on
  `actions/jobs/<id>/logs`, whose lines carry colour codes, it exits 1
  with "the response contains terminal escape sequences; pass
  --allow-escape-sequences" and prints no log (gh 2.103.3, 2026-12-09,
  every job of a **Security scan** run; found in #41's round 2). A count
  taken from its output reads nothing: check its exit status.
- `gh pr checks` exits 1 for two different outcomes: a check that
  failed, after it has listed the checks, and its own failure before
  listing any ("no checks reported on the '<branch>' branch", or an API
  error), with nothing on standard output. Its help names only exit 8,
  for a check still pending (gh 2.103.3's `pkg/cmd/pr/checks/checks.go`
  and `internal/ghcmd/cmd.go`, read as source, not run; found in #43's
  round 2). In its output to a pipe, a cancelled check reads `fail`,
  and a skipped or neutral one `skipping`, a fourth result besides
  pass, fail and pending (`aggregate.go`, found in round 3).
  Tell the two apart by what it printed, not by the exit status alone.
- `gh pr diff <n>` takes no path filter: `gh pr diff 42 -- docs` exits
  1 with "accepts at most 1 arg(s), received 2" and prints nothing to
  standard output, so piped into `wc -l` it reads as an empty diff (gh
  2.103.3, 2026-12-09; found in #42's round 5). Use `git diff
  main...HEAD -- <paths>`, and check the exit status.
- `gh` finds its repository from the git checkout it runs in. Run outside
  one (from a scratch folder, say), `gh run view <id> --log` exits 1 with
  "failed to determine base repo" and prints no log, so a count taken
  from its output reads nothing. Name the repository (`-R
  <owner>/<repo>`, or `GH_REPO`) and check each command's exit status
  before trusting what it printed.
- `gh pr merge --subject … --body-file …` was recorded byte for byte on a
  pull request whose commits all had one author. With several authors,
  GitHub may add `Co-authored-by:` lines of its own, so compare the recorded
  message with what was checked after each merge.
- Compare commit messages with trailing newlines stripped. `git log
  --format=%B` prints the stored message and then a newline of its own;
  `git commit`, with its default clean-up, stores a message ending in one
  newline (trailing blank lines removed), while GitHub's squash merge
  stored the messages of #11 and #12 with none. So a message file taken
  from `%B` of a branch commit ends in one more newline than the merged
  commit read back the same way.
- GitHub's REST description says a merge's `commit_message` is "Extra
  detail to append to automatic commit message", yet the messages we gave
  `gh pr merge --body-file` were recorded byte for byte (`github/rest-api-description`,
  read 2026-12-09). What the description promises and what the service
  does can differ: settle a behaviour by a run, not by the description.
- A setting the API can't show you can read as empty rather than fail:
  `gh api orgs/<org> --jq .members_can_delete_issues` printed nothing and
  exited 0 for a token without the organization's admin scope
  (2026-12-09). Empty or `null` is "couldn't look", not "off".
- GitHub's documentation source names a control through a variable
  whose text depends on a feature flag: the Security tab is
  `prodname_security_and_quality_tab`, which reads "Security and quality"
  on GitHub.com (`github/docs` at 0e09ac7d98; the repository's own page
  shows that label, 2026-12-09; found in #39's round 5). Read the
  rendered page (`https://docs.github.com/api/article/body?pathname=/en/<path>`
  gives it as Markdown) before quoting what a control is called.
- Dependabot's npm cooldown reaches past the packages it names: since
  dependabot-core 3d343af337 (2026-07-02), a version update hands its
  cooldown to npm as `--min-release-age` (npm 11.10 or later), so every
  package npm resolves into the lock file is held to it; its pip and uv
  updaters do nothing like it, and if it can't read npm's version it
  drops the limit with only a log line. A security update passes
  `--min-release-age=0` on purpose, so that no wait blocks a fix, and
  that overrides a `.npmrc` setting too, but only when it can read
  npm's version: that check comes first, so when it can't, a security
  update passes no flag and `.npmrc`'s wait applies to the fix (`npm_lockfile_updater.rb` at
  b36cac44ec, read as source, not run; the security updates found in
  #41's round 1; whether GitHub's hosted
  Dependabot runs that commit isn't shown).
- npm's `min-release-age` counts back from now, to the second, not from
  a day boundary: at 01:27:11 UTC on 2026-12-10, `npm update` with
  `min-release-age=7` refused a release "with a date before 12/2/2026,
  7:27:11 PM", which is local time with no zone, for 2026-12-03T01:27:11Z
  (npm 11.20.0; found in #42's builder check). Our scanners' seven-day
  cutoff starts at 00:00 UTC, so the two waits can differ by up to a day.
- With `min-release-age`, npm swaps a too-young release for an older one
  without saying so: `npm install typescript@next` exited 0, printed only
  "added 2 packages", and wrote `^7.0.2` to `package.json`, where without
  the setting it took 7.2.0-dev.20261209.1 (npm 11.20.0, 2026-12-10). Read
  `package.json`, the lock file or `npm ls` for the version chosen.
- `npm ci` ignores `min-release-age`: it installed a locked release under
  seven days old with the setting in place (exit 0), while `npm update`
  refused the same release with ETARGET (exit 1; npm 11.20.0,
  2026-12-10).
- Repository visibility, rulesets and merge settings are settings, not
  files: say exactly what to set, and who has to set it.
- Dependabot raises an alert on each manifest that names a package:
  for our scanners, on `<tool>.in` and on `<tool>.txt`. The 22 alerts
  dismissed on 2026-12-08 were 11 advisories, each counted twice. A count
  of alerts isn't a count of advisories; group by GHSA ID.
- A Dependabot security update on a requirements file we compile with
  uv arrives as a `pip` ecosystem pull request and is regenerated with
  pip-compile: #16 (2026-12-07) dropped `checkov.txt`'s platform markers
  and rewrote its `# via` paths, and it was merged without anyone seeing
  that. Its alerts were then marked fixed on both the `.in` and the
  `.txt`. Read a dependency update's whole diff, not only the version it
  names.
- GitHub's commits API with `sha=<branch>&until=<date>` lists every
  commit reachable from the branch, through every parent, by its own
  committer date: a commit made on a pull request branch before the date
  and merged after it is listed as if it had been on the branch then
  (semgrep-rules `51e53c11a0`, dated 2026-11-05, merged 2026-11-10, came
  first for `until=2026-11-08`). For "what was on the branch at a date",
  follow the first-parent history.

### Checking the live site

- OpenSSL 3 (tested with 3.4.1), at its default security level, refuses to
  offer TLS 1.0 or 1.1 itself (it reports `no protocols available`), so a
  "refused" can be the client's doing; it does still offer weaker ciphers,
  such as SHA-1 CBC suites, when they are named. Probe old versions with
  `-cipher 'DEFAULT:@SECLEVEL=0'`, and judge by the cipher actually
  negotiated: a failed negotiation still prints `New,` — with `Cipher is
  (NONE)` — and `s_client` can still exit 0. The version on the `New,` line is
  the cipher's, not the connection's (a TLS 1.2 connection can show `New,
  TLSv1.0`). Read the protocol only from a successful handshake's `Protocol`
  line: on a failed one it shows the version asked for, or `TLSv1.3` when the
  client itself refused.
- The browser's list of what a page loaded (`performance` resource
  entries) isn't a complete record: the same page can list a file on one
  load and not on the next. Confirm against the source.
- Claude Code's safety checks won't let it run code fetched from a CDN in the
  browser, so an automated accessibility audit (axe-core and the like) can't
  be run that way on the live site. It runs instead from pinned, locked
  packages against `src/` in GitHub Actions (`.github/a11y/`, since PR #11),
  where it was set up and reviewed like any other tool.

### Writing and reviewing

- **Check what a tool does before a decision rests on it.** The
  maintainer was told, from memory, that TruffleHog reads only what
  commits change; a spec amendment was drafted on that, and its first
  review found in TruffleHog's source that it reads commit messages too.
  Read the pinned version's source or run it, and say which, before
  stating what a tool reads.
- **Read a tool's licence before running it on our code.** "Free on
  public repositories" isn't the same as free on every public
  repository: CodeQL's CLI licence allows analysis only of code released
  under an OSI-approved licence, or with a paid licence, and this
  repository has no licence. That was found only after the CodeQL bundle
  had been downloaded for a local trial (2026-12-08); it then analysed
  nothing.
- **Comments and docs drift from the code**, and this repository has had
  several confident, wrong ones ("can't be skipped", "looks inside .docx",
  "the hooks don't run for merge", "the repository is private"). Test each
  claim before writing it.
- **Test harnesses lie too.** An empty commit message, an absolute path
  that a path-based rule doesn't match, or the wrong tool invocation each
  made a test report the opposite of the truth. When a result surprises
  you, check the test before the code.
- **Independent review finds what the author misses** — and an independent
  reviewer is sometimes wrong. Reproduce before fixing.
- **A negative sample must look like the real thing.** The merge
  check's control, a squash message with a token line added, passed
  (exit 0) when the token was `ghp_` and 36 copies of one letter:
  gitleaks didn't flag it. Built from 36 random letters and digits, the
  same control failed as it should (exit 1; 2026-12-09, merging #39).
  Build a sample from random characters, and see the control fail
  before trusting the check's pass.
- **Test a check by both its exit code and its output — never one alone.** A
  command that prints "not clean" and exits 0 reports success to whatever runs
  it next; one that exits 0 and prints nothing may not have looked at all; and
  one that exits non-zero may have failed to run rather than found something.
  Each tells half the story.
- **When correcting a claim, test every case it covers**, not only the one
  reported. A sentence about which git hooks run was corrected for merges
  and found wrong again for rebases: list the cases (each command, with and
  without a conflict) and test each one.
- **On macOS, a temporary folder has two names.** Python's temporary
  folders are under `/var/…`, which is a link to `/private/var/…`; `cd`
  to git's top level gives the second. A fake git that matched the first
  never fired, and the tests built on it "failed" for an unrelated
  reason. Compare resolved paths (`Path.resolve()`).
- **A test that something didn't happen must also show the run
  worked.** A test that a disable comment in Markdown isn't searched
  checked only that "directive found" was missing from the output, so it
  still passed when the scan itself failed (#24, round 5). Assert the
  exit code and the line a good run prints, then the absence.
- **Say in a spec when an acceptance check can only be seen after the
  merge.** Spec 0003's R5 asks for a Markdown-only push that shows each
  check skipping, but any branch is compared with `main`, so while the
  pull request that builds the decision is open, its own changes make
  every check scan. Name such a check, and where its evidence will be
  recorded, when the spec is written: since 2026-12-08 the spec template
  asks this of every acceptance check (`docs/specs/TEMPLATE.md`; spec
  0001, R3).
- **A negative test passes only if it fails for the reason it tests.**
  Two tests "passed" because a new check failed on every input, the clean
  repository included. Check the failure message, and run the clean case.
- **State the scope before reviewing**, and fix only what was found.
  Without both, rounds of review don't converge.
- **Fill each round's brief from its template**, never by editing the
  previous round's brief. In #17, a brief copied from round 2 missed text
  the template had gained since, and round 3 ran without it.
- **Define an exception by what it covers, not by what it leaves out.**
  An exception for "a correction of a document", resting on a broad
  definition of a document, drew findings in each of #20's first two
  rounds, each a kind of file the definition reached that it shouldn't
  (the site's pages, dated records, comments that tools read), and the
  rounds kept finding gaps until the fifth.
  Name what the exception covers, then read it against every rule it
  touches.
- **Point to a rule where it is set; don't restate it.** Two texts
  that each state a rule drift apart and collide, and the simpler rule
  almost always beats the more detailed one. In #26, a spec that
  restated parts of this file's review rules (when a lesson counts as
  recorded, which lists a round's cap covers) drew new findings at the
  edges of each restatement, round after round; pointing to the rules
  where they are set made the spec shorter and closed those gaps.
  Prefer one place for each rule, and the simpler rule, even at the
  cost of detail.
- **Test a search against what it must let pass, not only what it
  must catch.** A pattern written to find spec files still under their
  old names (`NNNN-<slug>`) also matched the new form
  (`SPEC-NNNN-<slug>`), so it would have reported every renamed file as
  missed. Only running it against both forms showed it. A tool's name
  can hide inside another's, too: `git grep -i ruff` matches
  "trufflehog", so a search for a tool that "found" it proves nothing
  until it matches whole words (`-w`).
- **A pipe inside backticks still splits a Markdown table's cell.**
  GitHub's tables split a row at every `|` not escaped as `\|`, inside
  code spans too, so a TODO.md row whose text held `` `str | None` ``
  read as one column more than the table has, and a parser splitting
  rows on ` | ` broke on it the same way (found in #40's check of facts).
  Write `\|` inside a table cell.
- **A whole-word search finds only the form it names.** `git grep -i -w
  nit` exits 1 with no output on CLAUDE.md, as if the word were absent,
  while `git grep -i -w -E 'nits?'` found the four places the review
  rules use it (before this lesson added its own): `-w` makes the
  plural a different word (Apple Git 2.54.0, 2026-12-09; found in #39's
  round 1). List each form the search must catch, and try it on a line
  known to match.
- **A search for a phrase in Markdown misses it wherever a line wraps.**
  `git grep` and `grep` match one line at a time, so a phrase split over
  two lines isn't found: a search for "of its own" in CLAUDE.md missed
  three of the rules it was meant to find, at the ends of lines.
  `git log -S` is the same: given a lesson's whole title, which wraps,
  it printed nothing and exited 0, while the title's first line found
  the commit that added it (Apple Git 2.54.0, 2026-12-10; found in
  #46's round 3). Join the lines first (or search for each word pair
  across the break) when a check relies on finding every use.
- **A mutation must break only what its test is about.** To show the
  scan tests failed for their reason, a "never skips" mutation also
  replaced the reason the decision gave, so tests that check the reason
  failed too, and the run seemed to show the wrong tests failing. Change
  the one behaviour under test, and keep everything else, messages
  included.
- **Close a Terminal tab once its run is done.** The app's Terminal
  panel holds only so many tabs, and an agent can't close tabs it didn't
  open: on 2026-12-08 a forked agent found no tab free, ran its long
  command in the background instead, out of the maintainer's sight, and
  its shell printed `child setpgid (...): Operation not permitted`, a
  harmless notice that it couldn't give the command a process group of
  its own (the command still ran). Close each tab when its run ends, so
  the next one can run where it can be watched.
- **A watcher never ends by itself: stop it when the work it watches
  ends.** "Close the tab when its run ends" never fires for a watcher (a
  loop, a `tail -F`, a background monitor), which runs until it is
  stopped. On 2026-12-09 two watcher tabs, one for a spec's build and one
  for a pull request already merged, had been printing a line a minute
  for 6.4 and 2.5 hours, long after their work had ended, until the
  maintainer asked whether they were still in use. Stop a watcher, and
  anything that reads it, in the same step as the work it watches ends
  (a merge, a build, a review round); and at each new piece of work,
  list what is still running (Terminal tabs, background commands,
  monitors, agents) and stop whatever nothing reads (the maintainer,
  2026-12-09).
- **A watcher that dies leaves no trace where it is watched.** The
  ticker that adds a row to the progress table each minute ran under
  `set -e`, and read the table's modification time; when the table was
  moved aside to start a new one, `stat` failed in that moment and the
  ticker ended, printing one line to its own log (2026-12-09, 22:25).
  The table simply stopped moving, which looked like nothing happening,
  and no row was added for 2 hours 40 minutes, until the maintainer
  asked about the gaps. Have a watcher wait out what it can expect (a
  file briefly missing) rather than stop, and check that it is still
  running, not only what it last reported.
- **Key a watcher's heartbeat on the last one it printed, not on the
  clock.** A watcher that printed a heartbeat when the time so far fell
  in the first 15 seconds of a minute, checking every 15 seconds,
  skipped a minute: each pass also queried GitHub and took about 17
  seconds, so the passes fell at 1:59 and 2:16 and neither was in the
  window. Print the heartbeat when the minute differs from the last one
  printed.
- **Don't change the checkout while a reviewer reads it.** A reviewer
  reads the files in the checkout, pinned to the commit its brief names;
  a lesson committed there during its round (#27, round 1) changed
  CLAUDE.md under it and moved the checkout's head past that commit. Hold
  a commit until the round ends, as [Dividing the work](#dividing-the-work)
  says.
- **A fork carries the main session's habits, its brief's limits
  notwithstanding.** A fork told "Don't commit" wrote "Next: commit, PR"
  in its own plan, then committed and pushed the branch (2026-12-09, the
  pull request after #42); it had the whole conversation, in which the
  main session commits and pushes after each fork. Watch a fork's state
  file for a step beyond its brief, and stop it there; say in the brief
  that commits, pushes and pull requests are the main session's.
- **Time running work from when it started, not from its state file.**
  A reviewer rewrote its state file about 2:35 into a round (#42's round
  3, 2026-12-09), and both watchers, which timed it from the file's
  creation (`stat -f %B`), reported 0:13. Record each agent's start when
  it is launched, and time it from that.
- **Two writers lose rows unless they take a lock.** A script that reads
  the progress table, writes a temporary file and renames it over the
  table kept 30 of 60 rows when two copies ran at once, 30 times
  (2026-12-09; found in #42's round 3): a rename protects against a
  crash part-way, not against a second writer, and the copies shared one
  temporary name. Holding a lock across the read, write and rename (a
  directory made with `mkdir`, which is atomic) kept 60 of 60.
- **Wait on what a command actually writes.** A background wait for a
  line its script never printed (an `EXIT` line, when the script ended
  on another) waited for ever, and showed as a task still running. Key a
  wait on the command ending, or on a line the script is known to write.
- **Don't leave the maintainer waiting blind** on anything that runs for
  more than a minute or so: a subagent, a command, a test suite, a scan,
  CI. A review round or check of facts run by a subagent takes minutes,
  and waiting with no word of where it is or how long is left wore on
  the maintainer (2026-12-08); the same day they asked for the same of
  every long command. Say how long it is likely to take when it starts,
  from earlier runs of the same kind; then, as it goes, pass on where it
  is as [Dividing the work](#dividing-the-work) says, and say when it is
  done.
- **Report time so far as measured, as a clock reading, every time.**
  [Dividing the work](#dividing-the-work) sets the format (1:13), but in
  #29 and #30 reports drifted into prose ("about 3½ minutes"), and one
  gave a guess: "0:30" for a round about ten seconds old, read from a
  watcher that counted from its own start, not the round's. The
  maintainer had to ask twice. Take the time from a recorded start, such
  as a watcher printing each running agent's time since its state file
  was created; and when several pieces of work run at once, give each its
  own clock rather than one number.
- **Take times from the clock, never from memory.** On 2026-12-08 a
  forked agent stamped its state file 13:05, 13:10 and 13:18 while the
  clock read 13:02 to 13:04, and the main session wrote a guessed 13:35
  in `session.md` at 13:21. Stamp with `date`, and have each brief ask
  agents to do the same.
- **Watch running work more often than you report it.** Reporting to the
  maintainer about once a minute is enough, but the work itself is
  checked about every 15 seconds, as [Dividing the
  work](#dividing-the-work) says, so that when it ends, or stalls, the
  next step starts at once rather than up to a minute later. The
  maintainer asked for this on 2026-12-08. Checking that often is not
  enough on its own: a watcher that checked every 15 seconds but printed
  only once a minute (#29, #30) still left a change, such as CI passing,
  unseen for up to a minute, and the maintainer had to ask again. A
  watcher prints a line as soon as anything it watches changes, as well
  as its line each minute when nothing has.
- **Clear as many TODO.md items in one pull request as it can carry.**
  Taking one item a pull request, each with its own review, let TODO.md
  grow faster than it was cleared: by 2026-12-08 it held 103 items, a
  debt that kept the work from the site itself. Group the items that
  touch the same files or rules, and clear them together. The rules that
  asked for "a pull request of its own" were changed to match on
  2026-12-08, at the maintainer's request ([Tracking
  work](#tracking-work-todomd-and-changelogmd), **Clear items together**;
  spec 0005).
- **A session's transcript can be gone when its session is.** Claude
  Code's transcripts under `~/.claude/projects/` are the only record a
  check can read of the sessions run here, and a session deleted in the
  desktop app leaves none: on 2026-12-09 this checkout's folder held one
  transcript, this session's, and in place of two others a 78-byte
  `<session>.desktop-released.json` whose `reason` was `delete`. The
  rule that the app keeps its sessions' transcripts at any age (spec
  0002, R5) doesn't cover one deleted. So what a check counts from the
  transcripts (tools used, the newest Claude Code version) is only what
  the sessions still there show; record what must last when it is seen.
- **Find typed commands in a transcript by the entry, not the tag.**
  A command typed in a session (`/model`) is stored as a user entry
  whose `message.content` is a string holding the command's name in a
  `command-name` tag. That tag also turns up in other entries whenever
  a session reads text quoting it: on 2026-12-09 this checkout's
  transcript held it in the 3 typed commands' own entries and in 57 others
  (`assistant`, `attachment`, `api-request-shape`, `api-request-blob`).
  And a transcript's lines aren't in time order: 1,486 entries carried
  a `timestamp` earlier than the line before. Nor is a `user` entry
  with string content always typed: task notifications, compaction
  summaries (`isCompactSummary`) and a subagent's prompt have that
  shape too (679 notifications and 19 summaries that day). Decide
  "newest" by `timestamp`, never by line position.
- **One kind of entry doesn't show how another is recorded.** Every
  typed command this checkout's transcripts held on 2026-12-09 was one
  of Claude Code's own (`/model`, `/autocompact`), and each began with
  the `command-name` tag; a rule drawn from them, that a typed entry
  begins with that tag, was written into a spec (#35, round 2). But
  Claude Code 2.1.337's own transcript reader also looks for entries
  that begin with a `command-message` tag, and its built-in guidance
  says only that a typed command's entry *contains* the `command-name`
  tag (its binary, read as text, not run). A typed skill is recorded
  in the other shape: the maintainer typed one, and a plugin's command,
  on 2026-12-09, and each entry began with a `command-message` tag,
  then the `command-name` tag holding `/<plugin>:<name>` (2.1.337), the
  skill's own text following in a separate `isMeta` entry. Before
  writing down a format, find a sample of each kind it must cover.
- **A plugin can bring commands as well as skills.** The desktop
  app's `claude-md-management` plugin holds
  `commands/revise-claude-md.md` and no skill of that name, yet a
  session lists it among its skills
  (`claude-md-management:revise-claude-md`). Until spec 0002's build of
  T98 (2026-12-09), `check-claude-setup.py` found skills only by
  `skills/*/SKILL.md`, so it never saw one; it now reads a plugin's
  `commands/*.md` too.
- **Claude Code loads a file it reaches twice only once.** Its Markdown
  loader skips a file whose inode it has already loaded from another
  place, through a link or a hard link ("Skipping duplicate file … same
  inode"), and its skill loader skips the managed folder's skills in
  some cases, among them when the session takes its managed settings
  from its organization and its own account could have written that
  folder (2.1.337's
  binary read as text, 2026-12-09; found in #40's round 5). So two paths
  to one file aren't two commands to Claude Code, and the managed folder
  isn't always read: a check that counts paths can report more than
  Claude Code loads.
- **`strings` can fail on a newer Claude Code binary, printing
  nothing.** Apple's `strings -a` (Command Line Tools) on Claude Code
  2.1.341's binary exits 1 at once with "malformed object (segname of
  section 0 in LC_SEGMENT_64 command 2 does not match the segment's
  segname)", where the same command read 2.1.337's (2026-12-10; found
  in #45's round 6). A search fed from it reads nothing: check its exit
  status, and read the binary as bytes (Python) instead.
- **A setting can stop Claude Code loading CLAUDE.md at start-up.**
  Claude Code 2.1.337's built-in AGENTS.md plugin has an
  `instructionFiles` option that loads AGENTS.md beside CLAUDE.md,
  leaves it out, or drops the project's instructions, and a
  "managed-only" mode in which "only auto-memory and your
  organization's files load at start" (its strings, read as text, not
  run; found in #45's round 7). So "CLAUDE.md always loads" holds only
  for the default settings: a rule that relies on it says so.
- **No settings file shows everything that stops CLAUDE.md loading.**
  Besides the settings the lesson above names, Claude Code 2.1.337
  drops CLAUDE.md when `CLAUDE_CODE_DISABLE_CLAUDE_MDS` is set (in the
  environment, or a settings file's `env`), still reads a legacy
  `projectInstructions` setting as `instructionFiles`, skips it under
  `--bare`, and takes `claudeMdExcludes` from policy settings that can
  come from its server or a managed preferences file (its strings,
  read as text, not run; found in #45's round 10). To show CLAUDE.md
  loaded, look at what the session lists (`/memory`), not at the
  settings.
- **The desktop app can move a running session to another Claude Code
  version.** The app updated itself from 18.57950.1 to 18.57950.2 in
  the night of 2026-12-09, bringing Claude Code 2.1.341 beside 2.1.337,
  and this session moved to 2.1.341 part-way through #45: its
  transcript's entries are 2.1.337 until 05:39Z and 2.1.341 from
  06:54Z on 2026-12-10, though one 2.1.341 entry, written later, is
  stamped 05:33Z, before the app's copy of 2.1.341 existed (05:49Z), so
  the earliest timestamp of a version doesn't show when a session moved
  to it. The setup record that
  pull request had brought up to date earlier then failed
  `scripts/check-claude-setup.py` (found in #45's round 11). Run the
  check again before asking for approval, not only when the pull
  request starts.
- **The desktop app keeps only its newest Claude Code.** By 12:30
  Central on 2026-12-10 its folder of Claude Code versions held only
  2.1.341; the 2.1.337 that several lessons say they read as text was
  gone, so what they rest on can't be read again. Keep what a claim
  rests on (the strings read, or a copy) when it is read.
- **Minified names repeat in Claude Code's program.** In 2.1.337's
  strings, `SE`, `QD`, `MYe`, `Tu`, `UL`, `BS`, `NOe` and others each have
  several unrelated definitions, so a search for `function X(` can land
  on the wrong one. Take
  a function's meaning from the text at its call site.
- **Search minified code for what tells a thing apart, not for one
  order of its keys.** A search of Claude Code 2.1.337's strings for
  `type:"prompt",name:"` found three of its own prompt commands (`init`,
  `insights`, `team-onboarding`) and missed `statusline`, whose
  definition lists `description` before `name` (2026-12-09; found in
  #42's round 3, which also reported prompt commands whose name comes
  from a variable). Search for the field that marks the kind of thing
  (`type:"prompt"`), and read each match.
- **A plugin's skill can share its plain name with one of Claude Code's
  own commands.** On 2026-12-09 the installed `ghost-writer` plugin held
  skills named `status`, `resume` and `review`, and `/status` and
  `/resume` are Claude Code's own commands; a typed name matched by its
  plain form alone could be either (found in #40's round 4). Decide
  which a typed name is by more than its plain name.
- **Claude Code names a command by its path below the commands folder.**
  In Claude Code 2.1.337, `sub/x.md` under a commands folder is the
  command `sub:x`, `a/b/x.md` is `a:b:x`, and a folder there that holds
  a `SKILL.md` loads that file in place of the folder's other `.md`
  files, named after the folder (`foo/SKILL.md` is `foo`); its binary
  read as text, and its loader's functions copied out and run in node
  (2026-12-09; found in #39's builder check). The rule is per folder,
  not per tree: the loader groups files by their own folder, so
  `foo/references/guide.md` beside `foo/SKILL.md` still loads, as
  `foo:references:guide`, and a `SKILL.md` at the top of the commands
  folder is named after the commands folder itself (found in #40's
  round 2, by running the same functions). A
  subfolder's name is part of the command's, so a typed `/sub:x` looks
  like a plugin's `<plugin>:<name>`. To search a binary that large (412
  MB), extract its strings first (`strings -a`, under a second): a grep
  of the file itself ran past two minutes.
- **The desktop app keeps a plugin under a folder named by an id.**
  Its plugins sit in `rpm/plugin_<id>/` under
  `~/Library/Application Support/Claude/local-agent-mode-sessions/`, not
  in a folder named after the plugin, so a path search for the plugin's
  name (`find … -path '*superpowers*'`) finds only paths in which the
  name appears, and everything under them: on 2026-12-09, in superpowers
  7.0.2, two skill folders, a test folder, a docs folder, an image and
  two other tools' plugin files, and not `skills/brainstorming/`. Search for a file the plugin is known to hold, or
  read each `plugin_<id>/.claude-plugin/plugin.json` for its name.
- **Claude Code syncs the account's plugins and skills into folders of
  its own when it runs, one level deeper than a folder of plugins or
  skills.** A Claude Code installed apart from the desktop app
  (2.1.341), started in a terminal on 2026-12-10 for a `/memory` check,
  made two, each named `<account id>_<organization id>` with an empty
  `.bucket-<account id>_<organization id>` file beside it:
  `~/.claude/plugins/synced/…/`, holding a `manifest.json`, a
  `.marketplaces.json` and, for each of the twelve plugins installed
  through the Claude account other than `anthropic-skills`, a folder
  named by an id or by the plugin's name, with its
  `.claude-plugin/plugin.json`, and a `<folder>.meta.json` beside it
  naming where it came from; and `~/.claude/skills/synced/…/`, holding
  a `manifest.json` and 18 skill folders, each with its `SKILL.md`.
  Each also holds a `.staging/` folder and a `.last-complete-round`
  file, which are neither plugins nor skills, so a check that reads
  these folders must skip or refuse them by name. A
  check that read each folder directly under `synced/` as a plugin
  failed there with "can't look"; one that globbed
  `skills/synced/*/SKILL.md` would have found none of the 18, and
  passed. Read the layout that is on disk before a check relies on
  one, and expect these folders to appear the first time such a Claude
  Code runs.
- **A new or changed spec can change what other specs and ADRs say.**
  Spec 0008 changed how specs are written, reviewed and built, and
  rounds 1 and 3 of #36 each found an approved or implemented spec still
  stating the old rule (spec 0001's R3, R11 and R6; spec 0004's R6),
  which a sweep then found more of (spec 0001's R10; spec 0004's R3, R5
  and R7) and three accepted ADRs it adds to (0004, 0007, 0015). So
  whenever a spec or ADR is added or changed, search every other spec
  and ADR, lines joined, for each rule it sets or changes, before its
  first review round: a spec that would disagree gets a pointer in the
  same pull request, and an accepted ADR, which isn't rewritten, is
  named as one the new ADR adds to or supersedes. The maintainer asked
  for this on 2026-12-09.
- **Search for the files a rule touches, and record the searches.** The
  sweep for the rules spec 0008 changes (#36, round 3) brought spec
  0001's R10 into line, which says what a build's description gives, yet
  missed spec 0005's R5, which says what
  `.github/pull_request_template.md` gives, in other words; round 6
  found it. The sweep's record named the topics it covered but not the
  searches it ran, so the miss couldn't be traced. Search too for each
  file the change affects, by name, read every passage that names one,
  and record each search and what it found.
