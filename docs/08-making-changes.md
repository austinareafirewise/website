# 8 — Making a change: Claude Code, GitHub, AWS

How a change actually gets made and shipped on this site, start to finish.

Three separate things happen, and most confusion here comes from treating them
as one:

| | What it is | Who does it |
| --- | --- | --- |
| **1. Make the change** | Editing files in this folder, with Claude Code or any editor | you |
| **2. Push it** | Committing on a branch, pushing it, and merging a pull request into `main` (§2) | you |
| **3. Deploy it** | Getting it onto AWS | **depends on what changed** — see §3 |

Step 3 is the one that catches people. A change under `src/` deploys itself the
moment it is merged into `main`. A change anywhere else does not deploy at all until
somebody runs a command.

---

## 1 — Making a change with Claude Code

Claude Code is the assistant in the Claude desktop app's **Code** tab, opened
on this folder (your clone of the repository). It reads and edits
the files here, runs commands, and can use Git on your behalf.

### 1.1 Open the session

1. Open the Claude desktop app.
2. **Code** tab.
3. Pick the `austinareafirewise-website` session, or start a new one on this
   folder.

Each session keeps its own history. Starting a new one for an unrelated job is
usually better than continuing a long one, because a fresh session is not
carrying three hours of someone else's context.

Claude Code can work on several pull requests at once (spec 0013, ADR
0023). The session opened on this folder is then the *coordinating*
session: it stays on `main`, starts a session of its own for each pull
request, each in a git worktree the app makes under `.claude/worktrees/`,
keeps the list of what is open, and merges each pull request once you
approve it in its conversation. Each pull request's session does that
pull request's work in its worktree. `CLAUDE.md`, "Dividing the work",
and `docs/this-repository.md` say how. Until spec 0013 was built
(2026-12-10), one session worked one pull request at a time in this
folder, so the next waited until the last had merged. The sessions
keep their state (the list of what is open, each pull request's notes)
in one folder beside this one, `<name>-state/`, outside every checkout,
because the desktop app refuses a worktree session's writes inside this
folder's `.claude/` (spec 0013, R4, since 2026-12-11). Until the state
moved there, on 2026-12-11 at 03:27 Central, pull requests were again
worked one at a time in this folder (spec 0013, R1's exception), so
that nothing had to read the state from two places at once; the
exception ended when the state moved.

A session loads more than this repository provides: plugins installed
through your Claude account, and what the desktop app and Claude Code bring
with them. [claude-code-setup.md](claude-code-setup.md) records what our work
uses, where each comes from and how to get it back, and how to set up the
session's memory (`python3 scripts/setup-claude-memory.py`, once per clone).
`CLAUDE.md`, "Claude Code sessions", says how its rules come first.

### 1.2 Get the latest code first

Another person edits this repository. Before any work:

```bash
git pull
```

Or say "pull the latest code" and let the session do it. Doing this *after*
making edits is how merge conflicts are earned.

### 1.3 Ask for the change in plain words

Describe the outcome, not the file. "The burn ban bar at the top is too tall,
make it one line with the date on hover" is a better instruction than "edit
`src/js/content.js`". The session finds the file; you are the only one who
knows what the site is supposed to look like.

For every change apart from a few kinds CLAUDE.md lists (a typo or wording
fix that changes no meaning, a revert, a TODO.md-only update, a correction
that brings a document's prose into line with what it describes, and a few
more), the session doesn't start on the code.
It first writes a **spec** — what the change must do, what it guards
against, and what it leaves out — in `docs/specs/`. It searches the other
specs and decisions for any that the new one would contradict: it brings
any such spec into line, and names any decision the new one adds to or
replaces, since a decision, once accepted, is never rewritten. A fresh
agent then reads the draft as the person who must build it, where spec
0008's R1 says one does, and says where it would have to guess; the session answers what it
can and asks you the rest, with every other question the draft leaves open.
Fresh reviewers then check the spec in rounds, as they check code, and you
approve it by approving its pull request. Only then is the code written, in a pull request of its own that
shows each requirement met. A decision that shapes the site or how we work
is recorded alongside it as an ADR in `docs/decisions/`. Which changes need
a spec, and how it all works, is in CLAUDE.md ("Specifying a change",
"Recording decisions"). Until 2026-12-07 a change started straight away
from the request, with its scope written into the pull request beside the
code, so what the change had to do was first reviewed at the same time as
the code; agreeing it first means review checks the code against something
already settled. Until the pull request that built spec 0008 (2026-12-09)
nobody read a draft as its builder, and
nothing asked for the search of other specs, before review began, so the
rounds found those gaps a few at a time (spec 0008).

Two phrases worth using often:

- **"show me a preview first"** — the change is made and shown to you before
  anything is committed. Good for anything visible.
- **"is everything pushed"** — answers the only question that matters at the
  end of a session.

### 1.4 Look at the change before it goes anywhere

Ask to see the diff, or open the **Changes** pane in the app. Reviewing a diff
is not a formality on this site: every page repeats its own header and footer,
so a one-line change to the header is a twelve-file change, and the diff is
where you find out whether all twelve were touched.

### 1.5 Preview it

Static pages:

```bash
open src/index.html
```

Double-clicking the file in Finder does the same thing, and the whole site
works that way because every internal link is relative. Do **not** use the
desktop app's preview pane for these files — it renders them on a `data:`
origin, so the stylesheet never loads and the page looks broken when it is not.

Anything that reads published content (news, notices, resources, the board
roster, fire danger) needs a real server, because those pages fetch JSON:

```bash
python3 -m http.server 8080 --directory src
```

Then `http://localhost:8080`.

### 1.6 Admin training scripts and narration

If the change touches the admin screens, the training lessons in
`src/admin/training/` describe screens that just moved. Two gates:

```bash
node src/admin/training/check.mjs
```

This proves every lesson still points at something that exists on the page. It
fails the same day a button is renamed, which is the point of keeping the
scripts as text.

```bash
node src/admin/training/generate-audio.mjs --list
node src/admin/training/generate-audio.mjs --lesson edit-the-home-page --go
```

`--list` says what needs re-recording. Nothing is sent or billed without
`--go`. It needs `openai-api-key.local` at the repository root — that file is
gitignored by name and must stay that way.

---

## 2 — Pushing to GitHub

### 2.1 Where it goes

A fresh clone has one remote, `origin`: the Alliance's repository,
`github.com/austinareafirewise/website`. Branch is `main`. Treat it as
public whatever its setting says today: visibility is a switch, and
anything in it could be read by anyone later.

This section used to show a second remote, `rpdiscoverer`, for an unrelated
project. It was in the first maintainer's own checkout, not in the
repository, so a new volunteer's clone never has it; showing it only made a
fresh clone look wrong.

Remember too that anything committed by mistake is not gone when the file is
deleted. Git history keeps it. Secrets and
personal data must not be committed in the first place — see §4.

### 2.2 Every change goes through a pull request

Nothing is committed to `main` directly — not by a volunteer, not by the
webmaster, not for a one-word fix. Each change is made on a branch of its own
and arrives in `main` through a pull request on GitHub, even when the person
who opens it is the only one who reads it. That is the line every change
crosses, and it is where the checks in §4 get to say no before the change is
live.

Name the branch for who, what kind, when and what:

```
<github-username>/<type>/<YYYY-MM-DD>-<short-description>
bknowles/ci/2026-10-30-repo-hardening
```

`<type>` is one of `feat`, `fix`, `docs`, `ci` or `chore`. Keep the
description plain and neutral: on a public repository a branch name is
public the moment it is pushed, so `fix/2026-11-02-signup-limits` rather than
a name that describes a weakness before it is fixed.

What the pull request's description carries depends on the change. One
that builds a spec names the spec and the requirement IDs it builds, and
before you are asked to approve it, lists each requirement, and each
failure case it builds, with the evidence it is met, drawn from a plan the
session wrote before building (spec 0008, R4). One of specs and decisions
lists the search it made of the other specs and decisions (spec 0008,
R6). A correction, which brings a document's prose into line with
what it describes (CLAUDE.md, "Specifying a change"), names the source of
each change. Another that needs no spec (a typo fix, a revert, a TODO.md
update and the other exceptions CLAUDE.md lists) says instead what it is
for, what it guards against and what it deliberately doesn't. Whatever its
kind, it names by ID each TODO.md item it clears: a pull request takes on
as many items as share its files or rules, and never one its spec or scope
doesn't name (CLAUDE.md, "Tracking work", under "Clear items together";
until 2026-12-08 most pull requests took on one item each). Its sections
come from the pull request template, `.github/pull_request_template.md`.
Each ends
with its follow-ups and the log of its review rounds, or, for one that
gets only a check of its factual claims (the kinds CLAUDE.md's "Reviewing
a pull request" lists, such as a correction or a TODO.md-only update), of
that check.

When a review finding may show the spec wrong rather than the code, you
decide which. If the spec is wrong, work on the code stops until a pull
request changing the spec merges. A finding outside what the spec covers
becomes a TODO.md item, listed in the pull request's follow-ups, rather
than a reason to hold the merge.

### 2.3 The commands

```bash
git switch main
git pull
git switch -c bknowles/fix/2026-11-02-burn-ban-wording
```

Make the change, then:

```bash
git add <the files>
git commit -m "what changed"
git push -u origin HEAD
gh pr create --template pull_request_template.md
```

`--template` takes the template's bare file name, which `gh` looks up among
the templates on `main`, and it works only at a terminal, where `gh` asks
for the title and opens the template to fill in. Until 2026-12-08 this step
was `gh pr create --fill`, which writes the description from the commits;
the template now gives the sections a description needs.

Or tell the session "commit this on a branch and open a pull request". It
writes the message, which should say what changed in plain words — the
commit log is read later by whoever inherits this site.

On the pull request, wait for **Check for secrets**, **Security scan** and
**Accessibility check** to
pass (§4) and read the **Files changed** tab. GitHub doesn't let you approve
your own pull request; the approval is the maintainer saying so in the
coordinating session's conversation (CLAUDE.md, "Merging"). Before
that, it goes through rounds of independent review, or, for the few kinds
CLAUDE.md's "Reviewing a pull request" lists (a correction and a
TODO.md-only update among them), a check of its factual claims. If Claude Code is to merge it,
tell the coordinating session, in its conversation, that this pull
request, by number, is approved, after the last push to it (CLAUDE.md,
"Ground rules"); only that session merges, one pull request at a time
(spec 0013, R15).

Before it is merged, the pull request adds a short entry to
[`CHANGELOG.md`](../CHANGELOG.md) at the repository root (Dependabot's
dependency updates are the exception), and updates
[`TODO.md`](../TODO.md), the list of everything still to do, if it
finishes an item or turns up a new one. It writes both as small files of
its own under `changes/`, which `scripts/fragments.py` assembles into the
two files before you are asked to approve, so several pull requests open
at once don't each edit the same lines (spec 0013, R6); `changes/` itself
never reaches `main`. If the script refuses because one of its own
commits was changed by hand, its `drop <commit>` command starts the
step that clears it (`CLAUDE.md`, "Tracking work"). Until spec 0013 was
built (2026-12-10), each pull request edited the two files directly.
Its first commit brings in anything noted as waiting (the coordinating
session keeps that list in `.claude/state/session.md`, on the
maintainer's computer, and gives it to the next pull request's session),
such as a TODO.md item finished by changing a setting, or a lesson
learned after an approval. `CLAUDE.md` says how both files are kept. On
the maintainer's computer the
coordinating session also runs `python3 scripts/check-claude-setup.py`
before starting each pull request's session, which compares what Claude
Code has installed and used with
[claude-code-setup.md](claude-code-setup.md); that document says what to
do with each kind of difference, and that the session stops and asks
when the check can't look.

The coordinating session squash-merges it: the branch's commits become
one commit on `main`, so `main` reads as one line per change. In the
exceptional merge by hand (below), check the subject and message GitHub
proposes before confirming. With this repository's settings
the subject is the commit's own subject when the pull request has one
commit, and the pull request's title when it has more; the message is every
commit's message. Neither the title nor anything typed into the merge box is
checked until it is already on `main`, so make sure they name no one.

Merges are made by the coordinating session, as
`docs/this-repository.md` says under "Merging"; a merge made by hand on
GitHub is out of the norm, an exception the workflow doesn't plan for
(the maintainer, 2026-12-10; spec 0013). Until 2026-12-11 this passage
read as if either way were usual.
If you do merge it yourself, on GitHub or with `gh pr merge`, first run
`python3 scripts/fragments.py verify <sha>` in the checkout, with the
head's SHA (below). It passes, exit 0, when git tracks no file under
`changes/` at that commit. Exit 1 means a fragment is still tracked,
waiting to be assembled into CHANGELOG.md and TODO.md, and exit 2 that
it couldn't look; either way, don't merge (spec 0013, R6: no CI job
runs it). Spec 0013's R15 has the
coordinating session make merges one at a time under its merge lock
(`docs/this-repository.md`, "Merging"); a merge you make yourself on
GitHub isn't under that lock.

Pin the merge to the commit you read, so nothing pushed since slips in. Its
SHA is on the pull request's own page (not the repository's front page): the
**Commits** tab, beside **Conversation**, **Checks** and **Files changed**,
lists the commits oldest first, the opposite of `git log`, so the head is
the last one listed. Note its SHA when you read the pull request (the copy
button gives the full SHA; `gh pr view <number> --json headRefOid` prints it
too), and use that one: if something was pushed since, the merge then
refuses rather than taking a commit you haven't read. The session does
the merge; if you merge by hand, from the command line:

```bash
gh pr merge <number> --squash --delete-branch --match-head-commit <sha>
```

Claude Code also writes the subject and message itself, and the
coordinating session merges with `python3 scripts/merge.py merge`, which
checks the head's required checks, checks the subject and message for
secrets with `scripts/text-check.py`, merges pinned to the head with
`--subject` and `--body-file`, and compares what GitHub recorded
(CLAUDE.md, "Merging"; `docs/this-repository.md`, "Ground rules", sets
the steps; spec 0014, R4 and R5). If you merge by hand, run `python3
scripts/text-check.py squash` on the subject and message first
(`--help` gives its arguments). Until spec 0014 was built (2026-12-11),
those steps were commands written in `docs/this-repository.md` and a
local script of the maintainer's.

A change under `src/` is live about a minute after the merge (§3.1).

Afterwards, back on your computer (if you merged with `gh pr merge
--delete-branch`, skip the last line; see below):

```bash
git switch main
git pull
git branch -D bknowles/fix/2026-11-02-burn-ban-wording
```

Before the last line, check that the branch's head is the commit that
was merged, the SHA you pinned the merge to (`git rev-parse <branch>`
prints the head); then use `-D`. After a squash merge the branch's own
commits aren't in `main` — the squashed one is — so `-d` deletes the
branch only while its upstream, the remote-tracking branch `git push
-u` set it to follow, still contains its head, and then warns that it
is merged there but not yet to `HEAD`. Once that ref is gone (after
`git fetch --prune`, or when `git push --delete` removes the remote
branch), `-d` refuses, saying the branch is not fully merged, and only
`-D` removes it. After `gh pr merge --delete-branch` there is usually
nothing to delete: it removes the local branch as well, and `git branch
-D` reports that the branch isn't found. Run in the linked worktree
that holds the branch, though, it deletes only the remote branch and
leaves the local one, which the worktree's removal deletes
(`docs/this-repository.md`, "Merging").

### 2.4 Make GitHub hold the line

The rule is only a habit until GitHub enforces it. An organization owner sets
this once, under the repository's **Settings → Rules → Rulesets → New branch
ruleset**. On GitHub's free plan a ruleset works only while the repository
is public; a private one needs a paid plan (TODO.md, T5 and T43).

- **Target:** the default branch (`main`); enforcement **Active**
- **Restrict creations** and **Restrict deletions**, so `main` can't be
  replaced or removed
- **Block force pushes**, so history on `main` isn't rewritten
- **Require a pull request before merging**, so every change is reviewed
  and checked before it reaches `main`, with:
  - **0** required approvals — more would leave a lone maintainer unable
    to merge anything;
  - **Allowed merge methods** set to **Squash** only, so each change is
    one commit on `main`, whose message is written and checked before the
    merge;
  - the extra approval required for changes no one is attributed with
    (`require_extra_approval_for_unattributed_changes`) left on: a tool
    such as Copilot can make and commit changes without human review, and
    though we don't use Copilot, the setting guards against any other
    source of unattributed changes
- **Require status checks to pass**, with **Require branches to be up to
  date before merging** on, so every required check has passed on what
  `main` will hold: `gitleaks` (the job in **Check for
  secrets**), and the gate jobs of **Security scan**: `actionlint (gate)`,
  `shellcheck (gate)`, `trufflehog (gate)`, `cfn-lint (gate)`,
  `bandit (gate)`, `zizmor (gate)`, `exiftool (gate)` and `semgrep (gate)`
  (§4.3), and
  `accessibility (gate)`, the job in **Accessibility check** (§4.4)
- **Bypass list:** empty, so the rule applies to owners too

Also under **Settings → General → Pull Requests**, turn on **Automatically
delete head branches**, so no stale branch lingers on GitHub once merged.

A branch that has fallen behind `main` can't merge until it is brought up
to date. Merge `main` into it and push (on the pull request's page, GitHub's
**Update branch** button does this when it offers **Update with merge
commit**); no force-push is needed, and a rebase, which would need one,
isn't used. A push
runs the workflows in the pushed commit, so this also gives the branch any
check added to `main` since it was cut (CLAUDE.md, the lesson "A push runs
the workflows in the pushed commit").

If history ever has to be rewritten, turn **Block force pushes** off only
for that, and straight back on afterwards.

### 2.5 Undo a bad change

On a branch, the same way as any other change:

```bash
git revert <the-commit-id>
```

Then push and open a pull request for it. A revert is a new commit that
undoes the old one, and it deploys like any other merge. History is kept on
purpose: you can see what happened and why.

---

## 3 — Deploying to AWS

Everything lives in AWS account **773005956573** (alias `austinareafirewise`),
region **us-east-2**. There are three deploy paths, and which one you need is
decided entirely by which folder you edited.

### 3.1 Anything under `src/` — automatic

Merging a pull request with a change under `src/` into `main` triggers
[`.github/workflows/deploy.yml`](../.github/workflows/deploy.yml), which:

1. checks out the repository
2. scans `src/` for secrets and personal data, and stops before anything
   below if it finds any (§4.1)
3. asks GitHub for a short-lived AWS token and assumes
   `role/aafa-site-github-deploy` — **no AWS keys are stored in GitHub**
4. zips the contents of `src/`
5. creates an Amplify deployment, uploads the zip, starts it
6. waits for it to finish, and fails the run if it does not

No build step, because the site is static files served exactly as written.
Takes about a minute.

Watch it:

```bash
gh run watch
```

Or the **Actions** tab on GitHub. To republish the current contents of `main`
without a content change — useful after changing something on the AWS side —
run the **Deploy to Amplify** workflow from the Actions tab, or:

```bash
gh workflow run deploy.yml
```

The workflow only fires on changes under `src/`. A push that touches only
`lambda/`, `infra/` or `docs/` deploys nothing, correctly.

### 3.2 `lambda/` or `infra/` — by hand, from your computer

Lambda code and the infrastructure templates are **not** deployed by the push.
They need the AWS CLI and the `austinareafirewise` profile. Run from the
repository root.

Board content API, burn ban watch, fire danger and link check — stack `aafa-cms`:

```bash
export AWS_PROFILE=austinareafirewise
aws cloudformation package --region us-east-2 --template-file infra/cms-stack.yaml \
  --s3-bucket aafa-deploy-artifacts-773005956573 --s3-prefix cms \
  --output-template-file /tmp/cms-packaged.yaml
aws cloudformation deploy --region us-east-2 --template-file /tmp/cms-packaged.yaml \
  --stack-name aafa-cms --capabilities CAPABILITY_NAMED_IAM --no-fail-on-empty-changeset
```

Members, email and SMS — stack `aafa-comms`:

```bash
export AWS_PROFILE=austinareafirewise
aws cloudformation package --region us-east-2 --template-file infra/comms-stack.yaml \
  --s3-bucket aafa-deploy-artifacts-773005956573 --s3-prefix comms \
  --output-template-file /tmp/comms-packaged.yaml
aws cloudformation deploy --region us-east-2 --template-file /tmp/comms-packaged.yaml \
  --stack-name aafa-comms --capabilities CAPABILITY_NAMED_IAM --no-fail-on-empty-changeset
```

Hosting, domain and the deploy role — stack `aafa-site`, template
`infra/site-stack.yaml`. Rarely needed, and not the same shape as the
two above: the template holds no Lambda code, so `package` has nothing
to upload. See [02-deploy-stack.md](02-deploy-stack.md).

`package` uploads the Lambda folders and rewrites their `Code:` references;
`deploy` applies the result. A code-only change takes about a minute.
Parameters already set on a stack persist when they are not passed again.

**Prefer updating the stack over changing anything by hand in the console**, so
the template stays the truth about what exists.

### 3.3 Board-published content — neither of the above

Meeting notices, news articles, resources, the home banner and the board roster
are entered at `https://www.austinareafirewise.org/admin/` and published from
there. No Git, no deploy. The admin page writes to DynamoDB, and publishing
writes JSON and images into the `aafa-site-content` S3 bucket, which the site
reads at `/content/…`.

One trap, and it has bitten twice: **the content bucket's public-read policy
names its keys one at a time.** A newly published file whose key is not in that
policy is served a redirect to `/404.html` instead of the file. If a new
content file 404s, the fix is in `infra/cms-stack.yaml`, followed by §3.2.

### 3.4 Which did I need?

| You edited | Deploys by |
| --- | --- |
| `src/**` (pages, CSS, JS, images, admin screens, training scripts and audio) | merging into `main` — automatic |
| `lambda/**` | §3.2, the stack that owns that function |
| `infra/**` | §3.2, the matching stack |
| `docs/**`, `scripts/**`, `README.md` | nothing to deploy |
| Notices, news, resources, banner, roster | published from `/admin/`, §3.3 |

---

## 4 — Things not to commit

Already gitignored by name, and the rules exist because each of these has been
a real near-miss:

- `openai-api-key.local` — a live API key
- `users.txt` — board email addresses and the temporary password accounts are
  created with
- `*HOAs*.txt`, `* - cleaned.txt` — residents' names, phone numbers and home
  email addresses
- `.twilio`, `.env`, `.secret-*`

Account credentials and one-time passwords belong in a terminal or a password
manager. A private repository is not a safe place for them: everyone in the
organization can read it, history keeps what was removed, and a repository's
visibility is a setting somebody can change later.

### 4.1 The checks on every commit

A name in `.gitignore` only protects a file by that name. The same addresses
pasted into `notes.txt` would go straight in. So commits are also checked by
[gitleaks](https://github.com/gitleaks/gitleaks), which looks at what is being
committed rather than at file names. It runs with two sets of rules:
`.gitleaks.toml`, this repository's own — a password on a command line, a
home (Gmail, Road Runner, …) email address, an address on a board member's
own domain, and a list of email addresses — and `.gitleaks-standard.toml`,
gitleaks' standard set for keys and tokens. They are separate files because
the standard set skips some paths (images, minified libraries), and the
repository's own rules must not.

gitleaks reads text only, so every file is either read by it or refused.
Spreadsheets, Word files, PDFs, slide decks and archives are refused by
type, and so is anything else git stores as binary other than pictures,
sound and fonts — a roster saved as a spreadsheet, or as the "Unicode text"
Excel writes, would pass gitleaks unread. A file that belongs in the
repository is listed by path in `.githooks/allowed-documents.txt` — open it
and check it first.

The checks run in these places:

| Where | When | Checks |
| --- | --- | --- |
| Your computer (`.githooks/`) | each `git commit`, once turned on | staged files, documents, the commit message |
| GitHub (**Check for secrets**) | each push of any branch that brings a commit | the pushed commits including merges, their messages, documents |
| GitHub (**Security scan**) | each push of any branch, each scanner only when the push changes something it reads; all of them weekly on `main` | nine scanners over the workflows, scripts, templates, code, history and media (§4.3) |
| GitHub (**Lint**) | each push of any branch that changes a file ESLint reads or one of its own files; weekly on `main` | ESLint, as `eslint (report)`, over the JavaScript, pages, styles, JSON and Markdown (§4.3) |
| GitHub (**Accessibility check**) | each push of any branch that changes something under `src/` or the check itself; weekly on `main` | every page under `src/`, in a browser (§4.4) |
| GitHub (**Script tests**) | each push of any branch that changes a tracked file; weekly on `main` | the scripts' tests in `scripts/tests/`, run by `scripts/run-tests.py` on Python 3.12, the lowest version the scripts need; run them yourself with `python3 scripts/run-tests.py` (or `--copy` to run from a copy of the files git tracks) |
| The deploy (**Deploy to Amplify**) | before every publish of the site | everything under `src/`, as it is about to go live |

The GitHub checks, **Check for secrets**, the `(gate)` jobs of **Security
scan** and **Accessibility check**, are the ones a pull request must pass
(§2.4), and they run whether or not anyone turned the hooks on.
**Script tests** isn't yet one of them: it is made required once it has
passed reliably for a week (TODO.md, T198). Nor is **Lint**, whose
`eslint (report)` job passes unless it couldn't look: it becomes
`eslint (gate)` and a required check once its findings are dealt with
(TODO.md, T201; spec 0016, R8). Until then a failed **Lint** run on a
pull request's head isn't seen at its merge, and its weekly run on `main`
catches one meanwhile. Each
runs on every push, as a pull request needs its result, but first decides
whether the push brings anything new for it to read (spec 0003): on a
branch, anything changed since it left `main`; on `main`, anything since
the commit before the push. What each check reads is defined in
`.github/scripts/check-reads.sh`, and a change to a check's own files (its
workflow, scripts, configuration or pins) always counts. With nothing new,
the job's first step logs `skip:` with the commits compared, and the job
passes without scanning; when it can't tell, it logs `scan:` with the
reason and scans in full. The hooks add
catching a mistake before it leaves your computer at all. They don't run for
everything: a `git merge` with no conflict runs only the commit-message hook,
and a `cherry-pick`, `revert` or plain `rebase` with no conflict runs neither
(an interactive rebase's `reword` runs both). After a conflict, a continued
merge, `cherry-pick` or `revert` runs both, but `git rebase --continue` still
runs neither. The GitHub check covers all of these. To turn them on, once per
checkout:

```bash
brew install gitleaks
git config core.hooksPath .githooks
```

That setting *replaces* `.git/hooks/` for this checkout: any hook you already
had there stops running. Copy it into `.githooks/` if you still want it.

A finding names the file and line (or the commit, for a message). Take the
secret out and commit again. If the check is certain and wrong, add an
allowlist entry to `.gitleaks.toml`, so the exception is written down and
reviewed. That is the only place for one: the checks ignore `gitleaks:allow`
comments and refuse a `.gitleaksignore` file.

A pull request runs with its *own* copy of the rules, the document list
and the workflows, so a change to any of them can loosen the check that
judges it. The GitHub check rescans with `main`'s rules when a branch changes
them and warns if those find more — but read any change to the
`.gitleaks*.toml` files, `.githooks/` or `.github/` line by line regardless.

### 4.2 Updating gitleaks in the GitHub checks

(The security scan's tools are pinned separately; §4.3.)

Dependabot keeps the pinned *actions* current, but the GitHub checks download
gitleaks themselves, pinned by version and checksum in
[`.github/actions/install-gitleaks/action.yml`](../.github/actions/install-gitleaks/action.yml),
which Dependabot can't move. The **Scanner pins** workflow says once a
month, by failing, when that pin (or any of the security scan's) has a
newer release past the seven-day wait, and
`.github/scripts/scanner-pins.py move gitleaks` moves it, in a pull request:
it writes the version and checksum only when the download's checksum
matches both GitHub's record of the file and gitleaks' own
`gitleaks_<version>_checksums.txt`.
[`.github/scan/README.md`](../.github/scan/README.md) ("Moving a pin") says
how to run it and what a pass means. Until 2026-12-08 nothing said when
gitleaks fell behind, and it was moved by hand, from steps here that
checked the checksum against the project's checksums file alone; the
script makes every move the same and checks two records (spec 0006).

Update your own copy at the same time (`brew upgrade gitleaks`), so the
hooks and the checks agree.

### 4.3 The security scan

**Security scan** runs nine scanners, one job each, so no one
needs them on their own computer to check a change (to list a new Semgrep
finding as harmless, run Semgrep locally with
`.github/scripts/scan-locally.sh semgrep`, which prints the hash the list
needs): actionlint and zizmor (workflows),
shellcheck (shell), TruffleHog (secrets, in every commit and in the files
as they stand), cfn-lint and Checkov (CloudFormation), Bandit (Python),
Semgrep (JavaScript, Python, shell, HTML and YAML), and exiftool (names and
locations in pictures, sound, video and documents, in every version in the
history). ESLint, pinned with its plugins in `.github/eslint/`, runs
through the same scripts in a workflow of its own, **Lint**, over the
JavaScript, the pages (their HTML and inline scripts), the styles, the
JSON and the Markdown (spec 0016; ADR 0025); its findings are listed as
harmless in `.github/scan/eslint-allowed.txt`, and
`.github/scripts/scan-locally.sh eslint` prints, on your own computer,
the hash each one needs. A job named `(gate)` fails on any finding and its log names the
rule, file and line. Checkov runs as `(report)`: it prints only how many
findings there are, because Actions logs are as public as the repository,
until its existing findings are dealt with (TODO.md, T46), and so does
ESLint, as `eslint (report)`, until T201. Semgrep ran that
way too until 2026-11-02, while its findings were triaged; the ones judged
harmless are now listed, each with its reason, in
`.github/scan/semgrep-allowed.txt`, and anything else fails the job.

Every job runs on every push, but each scanner scans only when the push
brings something new that it reads (§4.1; spec 0003):

| Scanner | Scans when the push changes |
| --- | --- |
| actionlint | a workflow, any `action.yml` or `action.yaml` in any folder (a workflow can use a local action from anywhere, and actionlint checks the workflow's inputs against it), or a configuration file it would load by itself |
| shellcheck | any file except those of kinds that can't be shell (Markdown, web pages, styles and their scripts, Python, PowerShell, JSON, YAML, TOML, XML, pictures, audio, video, fonts, documents, archives, `.txt` and `.in` lists, and git's `.gitignore`, `.gitattributes` and `.gitkeep`; the full list is in spec 0003's R3 and in `.github/scripts/check-reads.sh`); a file of those kinds still counts when its first line runs a shell. A script can source a file of any name, which shellcheck follows; until 2026-12-08 the files sourced were found from the scripts' own lines, which review kept finding ways to miss (spec 0003, as amended in #25). |
| TruffleHog | anything: it reads every commit, even one that changes no file |
| cfn-lint, Checkov | a CloudFormation template, a file named like one that isn't text (the scan refuses it), or a configuration file either would load |
| Bandit | Python (by name or by its first line) |
| zizmor | anything under `.github/`, or a configuration file it would load |
| Semgrep | JavaScript, Python, shell, HTML or YAML, or a script known by its first line |
| exiftool | a picture, sound, video, document or archive |
| ESLint (in **Lint**) | JavaScript (`.js`, `.mjs`, `.cjs`), a page (`.html`, `.htm`), a stylesheet, JSON or Markdown, or, on any path, a configuration or suppressions file ESLint would load by itself (`eslint.config.*`, `.eslintrc*`, `.eslintignore`, `eslint-suppressions.json`); it lints every file of those kinds whenever it scans |

Each also scans when its own files change: its workflow, the scripts it
runs (the decision's own, `scan-needed.sh` and `check-reads.sh`,
included), `.github/scan/` and `.githooks/file-types`; for ESLint, its
workflow `lint.yml`, `security-scan.sh`, `install-scanner.sh`,
`.github/scan/`, `.github/eslint/` and the decision's scripts. The job's first step, "Decide whether
there is anything new to scan", says which: `skip:` with the commits
compared, and the job passes without installing anything; or `scan:` with
what was new, or why it couldn't tell, and the scan runs in full. Before
it can skip, the decision must see a scan for a sample of what its scanner
reads; if it doesn't, it says "the decision didn't say scan for a sample
change it must scan", the scan runs in full anyway, and the job's last step fails
it: the decision is broken, which is not a finding (§5).

Once a week, on Monday mornings, every scanner runs in full on `main`,
whatever changed, as a safety net; a failure there shows on `main` like any
other. GitHub turns off a public repository's scheduled workflows after
60 days with no activity in it. The workflow's page under the **Actions**
tab then shows it as disabled, and its **Enable workflow** button (or
`gh workflow enable security-scan.yml`) turns it back on; the same goes
for **Lint**, **Accessibility check** (§4.4) and **Scanner pins** (below). Whoever
enables **Scanner pins** again is then the one GitHub tells of its failed
runs.

The scanners themselves are pinned by version and checksum, so what runs
changes only when someone moves a pin. Once a month the **Scanner pins**
workflow (`.github/workflows/scanner-pins.yml`) runs
`.github/scripts/scanner-pins.py report`, and fails when a pin has a
newer release past the seven-day wait, when it couldn't look, or when a
pin held back has outlived its reason; GitHub's notice of the failed run
is how we're told. It runs only on its schedule and on demand, never on a
push, so it isn't one of the checks a pull request must pass. The same
script moves a pin. [`.github/scan/README.md`](../.github/scan/README.md)
("Moving a pin") says what a failed run means and what to do, how a pin
is held back, and what a move's pull request must show. ESLint's npm
packages aren't among those pins: Dependabot moves them, as it does the
accessibility check's, held to the same seven-day wait by
`.github/eslint/.npmrc`, and Node, which the ESLint scan runs on, is moved
by hand (`.github/eslint/README.md`; TODO.md, T204).

Every job first checks that its tool catches a known-bad sample, and fails
if the tool errors or reads nothing. The ways the tools offer to silence a
finding (inline comments, their own config files) are refused; the few
exceptions are in `.github/scan/` and `.github/scripts/security-scan.sh`,
each with its reason.
[`.github/scan/README.md`](../.github/scan/README.md) lists what each tool
reads and how to move a pinned version.

### 4.4 The accessibility check

**Accessibility check** opens every page under `src/` in a real browser,
with requests to any other site blocked. axe's WCAG A and AA
rules are checked in four modes (normal, dark, a 320-pixel phone, and no
JavaScript), and a keyboard check at desktop and phone widths makes sure Tab
reaches every control without getting stuck, and that focus can be seen.
Those fail the job. The content the pages fetch isn't checked yet, only how
they look without it (TODO.md, T76). Whether
anything scrolls sideways on a phone, and axe's best-practice rules (heading
order, landmarks), are listed in its log but don't fail it yet; each will
once the TODO.md item that fixes it is done. Like the scanners, it first
checks that it catches a known-bad sample.
[`.github/a11y/README.md`](../.github/a11y/README.md) says what it covers,
what it can't (a real screen reader, the admin pages behind sign-in), and
how to run it on your own computer.

It runs on every push, but checks only when the push changes something
under `src/` (the pages load the rest of it: styles, scripts, pictures,
the training lessons) or one of its own files: its workflow,
`.github/a11y/` and the decision's scripts (§4.1; spec 0003). Its first
step, "Decide whether there is anything new to check", says `skip:` or
`scan:` as in §4.3, and it decides before the browser image is pulled, so
a skip takes seconds. A broken decision is reported, and the check run in
full, as in §4.3. It also runs in full once a week on `main`; §4.3 says
what to do if GitHub has turned that schedule off.

---

## 5 — When it does not work

| What you see | Usually |
| --- | --- |
| Push succeeded, site unchanged | The change was not under `src/`. §3.1 — nothing deployed, by design |
| Actions run failed at "Configure AWS credentials" | The OIDC trust or role; [03-connect-github.md](03-connect-github.md) §3.5 |
| Page looks unstyled while previewing | The desktop app's preview pane on a `data:` origin. Open it in a real browser |
| News, notices or resources missing locally | Those pages fetch JSON; needs a real server, §1.5 |
| A new content file returns the 404 page | Bucket policy names keys individually, §3.3 |
| API change had no effect | Lambda deploys by hand, §3.2 |
| `git push` to `main` rejected | Working through pull requests is enforced (§2.4). Move the commit to a branch: `git switch -c <branch>`, push that |
| `git push` of a branch rejected | Somebody else pushed to it first. `git pull`, resolve, push again |
| **Check for secrets** failed | Its log names the rule, file and line, or the commit. Fix it on the branch and push again (§4.1) |
| **Accessibility check** failed | Its log names the check, the page and the rule, with an example element. Fix it on the branch and push again; if instead it says a check "didn't catch its known-bad sample", "axe ran no rules" or a page "didn't load", the check itself is broken (§4.4) |
| A check passed in seconds | Nothing it reads changed, so it didn't scan: its first step's `skip:` line names the commits it compared. It isn't a failure (§4.1) |
| A job failed at "Fail if the decision failed" | The decision whether to scan is broken (its self-test, or it couldn't run): its own step says which. The scan ran in full anyway, so any finding is in the log as usual; this failure is not one (§4.3) |
| A **Security scan** `(gate)` job failed | Its log names the rule, file and line. Fix it on the branch and push again; if instead it says the tool failed, read nothing, had nothing to scan or "did not catch its known sample", the check itself is broken (§4.3). Semgrep also fails on a file it couldn't parse, on one it timed out on (run it again), and on an entry in `.github/scan/semgrep-allowed.txt` that no longer matches: remove the entry (unless Semgrep also timed out, which can make good entries look stale: run it again first), or, for a new finding judged harmless, add one with its reason (the file's header says how) |
| **Lint**'s `eslint (report)` job failed | While it is a report it fails only when the scan couldn't look, never for a finding: its log says why (ESLint failed, read nothing, left a file out of its report, couldn't parse a file, met a directive comment or a suppressed finding, found a page with one of eslint-plugin-html's directive comments, or missed its known-bad sample), naming the file, never a rule's message. When ESLint failed because a rule stopped it on a file, add that file to the list of files beside the rule in `.github/eslint/eslint.config.mjs`, in the same pull request (spec 0016, F15; TODO.md, T210 and T211 say when to try the rule again). For a rule that throws in its own code, such as `capitalized-comments` or `@stylistic/spaced-comment` on a page with an HTML comment, the log names the error, the file and the rule; for some crashes, such as `@stylistic/indent` on a page, it names only the error, and the rule and file are found by turning rules on one at a time (`--rule`), file by file. Its findings are only counted there; `.github/scripts/scan-locally.sh eslint` lists them on your own computer, each with the hash `.github/scan/eslint-allowed.txt` needs (§4.3) |
| Deploy stopped at "Check the site" | Something under `src/` looks like a secret or personal data, and nothing was published. Its log says what |
| A page is blank in a browser | JavaScript may be off. Every page now says so rather than showing nothing |

Everything after the site is live — rollback, removing a person, costs,
sign-in trouble — is [05-runbook.md](05-runbook.md).
