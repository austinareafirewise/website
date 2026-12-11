# Spec 0002: Record, and keep copies of, what Claude Code uses in our work

- **Status:** approved
- **Asked for by:** the maintainer, 2026-12-07
- **Decisions** (all by the maintainer, 2026-12-07):
  - no plugin or skill a developer has loaded is switched off for this
    repository; instead, every plugin, skill, agent, MCP server or tool
    actually used in our work is documented, and copied into the
    repository where its licence allows, pinned, so future sessions can
    bring it back if it is missing;
  - what can't be copied is documented as fully as possible, so a future
    session can bring it in if it is needed;
  - a plugin or skill found useful later is brought in the same way;
  - a copy is a pinned reference copy, kept where Claude Code doesn't load
    it, so a developer who already has the plugin doesn't get it twice;
    SeniorGate's skills stay loaded copies in `.claude/skills/` (ADR 0004);
  - pins are re-checked for newer versions on a schedule (T88);
  - this repository's rules come first over anything that comes from
    outside it;
  - the auto-memory folder moves into the checkout, in a folder git
    ignores, so it stays with the repository without being published;
  - at the start of every development cycle, what is installed and used
    is checked against what the repository records and pins, and any
    difference is recorded;
  - the maintainer's own skills, uploaded to the Claude account, may be
    named publicly with what each is for; they have no public home yet,
    and the document says so;
  - the app's plugin ids and marketplace ids are account details, kept
    out of the document and the check's output like the account folders;
  - with more than one account folder in one of the app's plugin places,
    the check says it can't look;
  - two earlier drafts were turned down after the maintainer read their
    consequences: one only documented what loads from outside; the next
    switched off every plugin not copied in (ADR 0005).
- **Later decisions:**
  - A skill a user starts by typing its name isn't counted in R5's usage
    listing (the maintainer, 2026-12-07, in review of #19); counting them
    is TODO.md, T98.
  - 2026-12-08, in the pull request of spec 0005, with review rounds, as
    spec 0001's R8 asks of a change that alters requirements: R5 and R6
    are brought in step with what the check already reports and how
    `docs/claude-code-setup.md` already has each kind handled (TODO.md,
    T97), R5 says what its usage listing leaves out, R6 has a copy
    restored in a pull request whose scope names it rather than one of
    its own (spec 0005, R1 and R2), and R8 adds the
    models, Claude Code versions and effort levels sessions used (T94, at
    the maintainer's request in #18). The status stays *approved*.
  - 2026-12-08, by the maintainer, in a pull request of specs and ADRs,
    with review rounds, as spec 0001's R8 asks of a change that alters
    requirements; the status stays *approved*:
    - T98: a skill a user starts by typing its name (`/name`) is counted
      in R5's usage listing when the name matches a skill the check
      finds: one in an installed plugin, in `~/.claude/skills/`, or
      bundled with Claude Code; how a bundled skill is found, and what a
      typed name matching none of them is, were settled with the
      questions below. This reverses the decision of 2026-12-07 above.
    - T99: Claude Code's version is taken from the transcripts R5 reads,
      as the version the newest session in this repository ran, not from
      the desktop app's folders. On 2026-12-08 the app's folder held, as
      well as `claude-code/` (2.1.337), `claude-code-vm/` (2.1.337),
      `claude-code-fixed/` (holding only `a` and `a.checked`) and
      `claude-code-spare/`; and after an update, `claude-code/` held two
      version folders, which the check reported as "couldn't look" until
      the app was restarted.
    - Answering the questions the draft of these left open:
      - T98: the record decides, both ways. A typed `/name` counts as a
        skill when it matches a skill the check finds installed (a
        plugin's, in `~/.claude/skills/` or its `synced/` folder) or a
        bundled skill the document lists. One that matches neither, and
        isn't in a list of Claude Code's own commands kept in the
        document (`/model` and the like), is a difference, cleared by
        adding it to the document as a bundled skill or as one of
        Claude Code's own commands (R1, R5). Review round 1 of #35 found
        this left out the repository's own `.claude/skills/`
        (SeniorGate's, ADR 0004) and said nothing of qualified names; its
        fix read the decision as covering both: a typed name matches a
        skill in the repository's `.claude/skills/` too, and matches a
        skill by its qualified name (`<plugin>:<skill>`) or, failing
        that, its unqualified name, an unqualified name matching more
        than one skill being a difference (R5). The maintainer confirmed
        that reading on 2026-12-09. Round 3 found a plugin's commands
        (`commands/<name>.md`) and typed MCP prompts left out; the
        maintainer decided on 2026-12-09 that a plugin's command counts
        as a skill the check finds, keyed `<plugin>:<name>` like its
        skills, and that a typed `/mcp__<server>__<prompt>` counts as
        that MCP server used (R5).
      - T99: when two transcript entries share the latest `timestamp`
        but name different versions, the check can't look (R5).
  - 2026-12-09, in a pull request of specs and ADRs, with review rounds,
    as spec 0001's R8 asks of a change that alters requirements; the
    status stays *approved*:
    - T140, by the maintainer: the command folders Claude Code reads
      are taken into the record and the check like `~/.claude/skills/`:
      each command in them is listed and hashed, a folder that isn't
      there is recorded as absent, and a command typed from them is
      counted as used (R1, R5, R6). Neither `~/.claude/commands/` nor
      the repository's `.claude/commands/` existed on the maintainer's
      computer that day. Claude Code 2.1.337 loads the commands in them
      with its skills, counting them as "legacy commands" (What it
      relies on).
    - By the maintainer, after the builder check of this amendment
      (spec 0008, R1): every place Claude Code 2.1.337 reads commands
      from for a session in this checkout is read, not only the two
      folders first named (R5 lists them); and at the build the
      maintainer makes a throwaway command in `~/.claude/commands/`,
      types it once in a session and deletes it, so the build has a
      real sample of how one is recorded (What it relies on).
    - By Claude, open to review: a command's name is the one Claude Code
      2.1.337 gives it, from its path below the commands folder (What it
      relies on); two commands that get the same name, in one place or
      in two, are a difference, as a typed name matching two skills is
      (R5). A used command is recorded by its row in the commands list
      and an entry in the used list keyed `command:<name>`, and needs no
      folder hash of its own, its row holding its file's. Each place is
      recorded as present or absent, so a place recorded as present that
      is now gone is a difference, and so is one the document doesn't
      mention at all (R5); revised on 2026-12-09, answering review round
      6, from "can't look", since the script finds the places from
      Claude Code's rules, not from the record, and so always knows
      whether one is there: what is missing is a row, which recording
      clears. T140 is built with T98, in
      the same pull request, since both change what a typed name matches.
  - 2026-12-09, in a pull request of specs and ADRs, with review rounds,
    as spec 0001's R8 asks of a change that alters requirements; the
    status stays *approved*:
    - T146 and T151, by the maintainer: R5 is amended before either is
      built, so that no typed name can only be cleared by recording
      something false (found in #40's rounds 1 and 4).
    - The maintainer, 2026-12-09, asked after the builder check (first
      drafted as Claude's call): a typed name is told apart by the shape
      of the entry that records it. One that begins with the
      `command-name` tag records one of Claude Code's own commands, run
      directly rather than sent to the model, and is checked only
      against the document's list of them; one that begins with the
      `command-message` tag records a skill, or a command that sends a
      prompt, and is matched as before, never against that list (R5;
      What it relies on). This settles T151 without an order of lookup,
      which a later plugin could defeat by naming a skill after one of
      Claude Code's commands.
    - The maintainer, 2026-12-09, asked after review round 2: Claude
      Code's own commands that send a prompt (in 2.1.337,
      `commit-push-pr`, `init`, `insights`, `security-review`,
      `statusline` and `team-onboarding`) take the `command-message`
      shape, so one typed beside a plugin skill of the same plain name
      is counted as that skill. This is a known limit, as F13 is, not a
      difference (F16); no installed plugin's skill had any of those
      names that day, and a TODO.md item is added if a clash appears.
    - The maintainer, 2026-12-09, asked after the builder check: every
      skill or command the document records as used, typed or called,
      that R5 finds in no place it reads (the plugins,
      `~/.claude/skills/`, the repository's `.claude/skills/`, the
      bundled skills the document lists, and the command places) is a
      difference unless the document lists it as removed, not only a
      typed name (R5). The answer also keeps the way to clear it drafted
      as Claude's call, which T146's own wording ("a way to clear it
      that keeps the record true") already asks for: a skill or command
      used here and since
      removed is listed in the document as removed, with the date it was
      found removed. Its row in the used list stays, since it was used;
      its row in the table of used skills or of commands goes, since
      there is nothing left to hash (R1, R5, R6). This is the way to
      clear T146's difference that keeps the record true, and it clears
      a used skill found in none of R5's places for the same reason,
      whether it was typed or called.
    - Claude's calls, 2026-12-09, from the builder check (open to
      review): the removed list is a table of its own, keyed as the used
      list is, and "installed again" matches its kind and name exactly,
      in any place R5 reads (R1, R5); a typed plain name that matches
      nothing installed and more than one recorded or removed name is a
      difference, and commands match by their exact name only (R5); a
      removed row with no row in the used list is a difference (R5); a
      typed `mcp__` name is an MCP server's, decided before the entry's
      shape is read (R5); a removed skill's or command's descriptive row
      stays, marked removed (R1); and, following the maintainer's answer
      on the entry's shape, the list of Claude Code's own commands holds
      only names from entries that begin with the `command-name` tag
      (R1).
    - T148, a correction: R5 and What it relies on said a folder holding
      a `SKILL.md` "gives only that file". Claude Code 2.1.337 applies
      that rule per folder, as the check built in #40 does: the folder's
      own other `.md` files don't load, its subfolders' still do, and a
      `SKILL.md` at the top of a place is named after the place's own
      folder (found in #40's round 2).
  - 2026-12-09, in the pull request of spec 0012 (ADR 0022): R3 points to
    spec 0012, which may place what it names in the repository's file
    CLAUDE.md imports. No requirement here is added, removed or altered,
    so the status stays *approved*.
  - 2026-12-10, in a pull request of specs and ADRs, with review rounds,
    as spec 0001's R8 asks of a change that alters requirements; the
    status stays *approved*:
    - By the maintainer: a used skill found in more than one place
      counts as one when every copy is identical, byte for byte, by the
      hash of its folder R5 already takes, and stays a difference when
      any copy differs (R5, R6). On the maintainer's computer that day,
      a Claude Code installed apart from the desktop app had synced
      copies of all four skills used here, each identical to the
      desktop app's (What it relies on), and the check reported each as
      a difference that only removing a copy could clear, though which
      copy a session loaded made no difference to what it read. This
      applies to skills only, as decided; a plugin installed more than
      once in one place, and two commands with one name, stay
      differences as before. It adds to ADR 0005, which isn't edited:
      identical copies no longer need one removed, which this spec's
      non-goals ("Switching off or removing any plugin, skill or
      setting a developer has") and ADR 0005's decision to switch
      nothing off favour.
    - By the maintainer ("Add it to the amendment"): the amendment also
      covers how the check reads the synced folders, as the pull request
      of T165 built it ahead of this text (R5, F21 to F25). A Claude
      Code installed apart from the desktop app keeps what it syncs from
      the account one folder deeper than Claude Code's documentation
      describes, in a folder per account and organization, with
      bookkeeping entries beside and inside it (What it relies on). R5
      named the two `synced/` folders without saying how deep in them a
      plugin or skill sits, so the check, which read one level only,
      stopped at the plugins folder with "can't look" and would have
      passed the skills folder without reading the 18 skills in it.
    - Claude's call, 2026-12-10 (open to review): the record keeps a
      row of the table of used skills for each place a used skill is
      found, as `--list` prints them already, and each row is compared
      with its own place, both ways, so a copy that appears or goes
      shows as a difference cleared by recording its row (R1, R5, R6).
    - By the maintainer, answering the builder check of this amendment
      (spec 0008, R1):
      - The folder hash R5 takes stops the check with "can't look" on any
        folder in it that it can't list, wherever it is taken (a used
        skill's, a plugin's with hooks, a skill's in `~/.claude/skills/`)
        (R5, F26). Python's `os.walk`, without an error handler, skips
        such a folder and says nothing: a hash of a folder whose top was
        at mode 000 came out as an empty folder's, and one with a
        subfolder at mode 000 left that subfolder out (Python 3.15.2,
        2026-12-10). An identical-copies rule resting on that hash would
        otherwise count an unreadable copy as matching whatever hashes
        the same as nothing.
      - The identical-copies rule covers a plugin's command the check
        counts among used skills (`claude-md-management:revise-claude-md`,
        a single file, compared by its file's SHA-256) as it covers a
        skill's folder (R5, F27).
      - A plugin installed more than once in one place, and two
        commands with one name, stay differences, identical or not, as
        drafted.
      - A skill synced into more than one account folder stays a
        difference, identical or not, since two account folders mean two
        accounts signed in, which the record, keeping account ids out
        (Decisions), can't tell apart; it is cleared as a plugin
        installed more than once is (R6). Identical copies count as one
        only across the places R5 reads, not across accounts in one
        place. (Drafted as Claude's call; decided by the maintainer.)
    - Claude's calls, 2026-12-10, answering the builder check (open to
      review):
      - A synced copy's "Updated" value, in its row of the table of used
        skills, comes from the account folder's `manifest.json` (the one
        beside the plugins, or the skills, in `synced/<account folder>/`):
        for a synced skill its entry's `updatedAt`, for a synced plugin's
        skill or command its plugin's entry's `updatedAt`, as the desktop
        app's rows take theirs from the app's manifests. An entry is the
        one whose `name` is the folder's name: the skill's folder, or the
        plugin's folder, not the name in its `plugin.json` (the folder is
        often named by an id). The manifest is an object whose list of
        entries is under `plugins` in the plugins account folder and
        `skills` in the skills one. A manifest that is there but can't
        be parsed, or isn't that shape (its top level not an object, its
        list missing or not a list, an entry not an object, or two
        entries with one `name`), stops the check (can't look, 2); a manifest that isn't
        there, no matching entry, or an entry with no `updatedAt` gives
        "none given", as does the documented layout, plugins and skills
        straight under `synced/`, which has no manifest (F30). "Identical" is still
        judged by the folder hash alone; each row's "Updated" is compared
        with its own place, so a date that moves is a difference as for
        any used skill (R1, R5).
      - "One skill" is one qualified name. Two qualified names whose
        files are identical stay two skills: a skill the account
        uploaded, which Claude Code syncs both as a plugin of its own
        (`<name>:<name>`) and as `anthropic-skills:<name>` (What it
        relies on), is two skills, and a typed plain name matching both
        stays a difference, as before (R5, F28).
      - A place is the label `--list` prints in the table's "Loads from"
        column (`desktop app`, `synced plugin`,
        `~/.claude/skills/synced/<name>`, and so on). Where two copies
        share a label, that is already a plugin installed more than once
        in one place (R5).
      - The run on the maintainer's computer for the identical-copies
        rule is recorded in the description of the pull request that
        builds it; the pull request of T165 (#47) records its run for
        the layout (R5's Check).
      - A skill found both straight under `synced/` and in an account
        folder is synced into more than one place, a difference, cleared
        as a skill in two account folders is: the maintainer removes a
        copy (R5, R6, F29).


## Problem

A Claude Code session in this repository loads more than the repository
provides. On the maintainer's computer, on 2026-12-07, that was 13
plugins installed through the maintainer's Claude account (108 skills, 7
agents, 1 command and 11 MCP servers between them, two with hooks that add
instructions at every session start), 7 plugins built into the desktop
app, the app's own tools, Claude Code's bundled skills and agents, and an
auto-memory folder kept outside the checkout under `~/.claude/projects/`.

Some of that is used in our work. This repository's session history shows
Anthropic's `pdf` skill and the desktop app's `built-in-browser` skill
used, Claude Code's bundled `claude-api` skill, its `general-purpose` and
`web-fetch` agents, and the app's terminal, browser and session tools.
None of it is recorded in the repository. If a plugin we rely on is
removed, renamed or changed, or a new developer's setup lacks it, nothing
says what it was, where it came from or which version was used, and
nothing keeps a copy. Nor does anything say what happens when instructions
from outside the repository differ from CLAUDE.md. Some do: superpowers'
session-start text, for one, tells the session that its skills must be
used whenever one might apply and that they override default behaviour.

## Goals

- **G1.** Everything from outside the repository that is used in our work
  is documented, and copied in, pinned, where its licence allows; what
  can't be copied is documented well enough to bring back.
- **G2.** This repository's rules come first over anything from outside
  it.
- **G3.** At the start of every development cycle, a check shows whether
  what is installed and used matches what the repository records and
  pins, and a difference is recorded.

## Non-goals

- Switching off or removing any plugin, skill or setting a developer has
  (ADR 0005).
- Documenting or copying what isn't used in our work, beyond the list of
  installed plugins R1 keeps so a change shows.
- Checking the copies in GitHub Actions: TODO.md, T86.
- Checking for newer upstream versions: TODO.md, T88.
- Running the check script's tests in GitHub Actions: TODO.md, T93.
- Listing plugins on a computer other than macOS with the Claude desktop
  app: there, the check script says it can't look, and the developer
  checks by hand, as the document says.

## Requirements

- **R1. The record.** `docs/claude-code-setup.md` documents, as of a date
  it states, each plugin, skill, agent, MCP server and tool from outside
  the repository that has been used in our work (as R5's usage listing and
  the history to date show). For each: what it is and what we use it for;
  where it comes from; its version or pin; its licence; whether a
  reference copy is kept (R2) and where, or why not; and, where none is
  kept, enough to bring it back: where to get it, what it does and how a
  session uses it. To begin with that is: SeniorGate's skills (loaded
  copies, ADR 0004); Anthropic's `pdf` skill and Claude Code's bundled
  `claude-api` skill (reference copies, R2); the desktop app's
  `built-in-browser` skill (licensed "Proprietary" and not in Anthropic's
  public skills repository, so documented only); and the other bundled
  agents and tools named in the Problem, which come with Claude Code and
  the desktop app and are versioned with them.

  Claude Code's own built-in tools (reading and editing files, running
  commands, fetching web pages and the like) are documented as a group,
  versioned with Claude Code, with the names of those used.

  It also lists each place Claude Code reads commands from (T140; R5
  names them), with a row saying whether it is there or absent, and
  each command in a place that is there, by its name and its path below
  the folder, with the SHA-256 of its file, which R5 compares.

  It also lists, by name, each skill bundled with Claude Code that is
  used here, and Claude Code's own commands that users have typed here:
  the names of typed entries that begin with the `command-name` tag
  (R5), the commands that run directly rather than send a prompt
  (`/model`, `/autocompact` and the like), which aren't skills, so that
  R5 can tell a typed skill from a typed command (T98). Until the
  pull request that builds T98, it held no list of commands, since typed
  names weren't counted at all.

  It also lists, by name, each skill or command used here and since
  removed from where it loaded, with the date it was found removed, so
  that a name the transcripts still hold is known for what it is (T146).
  It is a table marked `<!-- check: removed -->`, with the columns
  `Kind`, `Name` and `Removed` (the date it was found removed), each name
  written as the used list writes it (a skill by its qualified name, a
  command by the name Claude Code gives it, with the kind `command`).
  The used list keeps its row, since it was used; the table of used
  skills, or of commands, drops it, as there is nothing left to hash.
  Its descriptive row (what it is for, where it loaded from, its
  licence) stays, its purpose ending "Removed <date>.", so the record of
  what was used is kept.
  Until the pull request that builds T146, no such list was kept, and a
  removed skill or command could only be recorded as something it
  wasn't.


  It also lists every plugin installed for Claude Code on the maintainer's
  computer, through the Claude account or Claude Code's own plugin
  commands, as of its date, with its name, version, source, whether it is used here,
  and whether it has hooks and, for each hook, when it runs and what it
  runs, and, for a plugin with hooks, the hash of its folder R5 compares,
  so a change shows. Each skill used here that loads from an installed
  plugin also has the hash of its own folder R5 compares (for a used
  plugin command, `commands/<name>.md`, which is a single file, the
  SHA-256 of that file, in the same column), in a row for each place
  it is found (since 2026-12-10, when identical copies became one, R5),
  and the date the
  app's manifest gives for it (`updatedAt`), or, for a synced copy, the
  account folder's `manifest.json` (its own entry's, or its plugin's,
  an entry being the one whose `name` is the skill's or the plugin's
  folder name; "none given" when the manifest isn't there, as in the
  documented layout, or has no such entry, or the entry no `updatedAt`;
  can't look, 2, when the manifest can't be parsed or isn't an object
  with its entries listed under `plugins` or `skills`, each an object,
  no two with one `name`, R5),
  where there is one, since a
  plugin's version needn't move when one of its skills changes
  (`anthropic-skills` stayed at 1.0.0 while its `pdf` skill was updated). Plugins built into the desktop app are
  listed by id only, with the desktop app's version, since the app's
  record of them gives no version of their own; the document says that a
  removed one may not show. The source
  is the manifest's `repository`; failing that, the repository the desktop
  app records for it; failing that, where the app says it came from
  (Anthropic's catalog, the plugin directory, uploaded to the account, or
  built into the app). A field not given is "none given". The maintainer's
  own uploaded skills (printable-form-design, editorial-standards,
  policy-commentary) are named with what each is for, and the document
  says they have no public home yet. Authors are named only, never with an
  email address or other contact. The document holds no personal data: no
  account details, no user name, none of the app's account identifiers: the two
  `<id>` folder levels under `local-agent-mode-sessions/`, the
  `plugin_*` folder names (each plugin's id in the app's
  `rpm/manifest.json`) and the marketplace ids that manifest gives (a
  plugin is named by its name, and the folders are written `<id>` and
  `plugin_<id>`), and no path under a home folder other than in the form
  `~/...`. It records the desktop app's and
  Claude Code's versions, which R5 compares.
  - *Check:* every name R5's usage listing prints, and every name in the
    removed table, has an entry with each point above; R5's plugin listing and the document agree, plugin for
    plugin; the maintainer compares the count with the plugins the desktop
    app shows as installed; a search of the document finds neither the
    maintainer's user name, nor any email address, nor any of those
    identifiers, searched for by their values as R5 finds them.

- **R2. Reference copies.** A used plugin or skill whose licence allows it
  is copied into `vendor/claude/<source>/<name>/` from its public source,
  with its licence, at a commit recorded with each file's git blob SHA in
  a record file per source (`vendor/claude/<SOURCE>.md`), kept as
  SeniorGate's copies are: third-party text, never edited here; read in
  full before it is committed; outside `.claude/`, so Claude Code doesn't
  load it. To begin with, that is two skills from Anthropic's public
  repository, <https://github.com/anthropics/skills>, both Apache 2.0:
  `pdf` (`skills/pdf/`) and `claude-api` (`skills/claude-api/`). Where the
  copy a session loads differs from the public one, the document says so,
  and that the public one is what is copied.
  Copied files are checked by **Check for secrets** (gitleaks, with the
  pre-commit hook) and **Security scan** like any other. A finding in a
  copy is never settled by editing it: each is put to the maintainer
  before the building pull request asks for approval, who decides it. A
  false result, or a true one in code this repository never runs (a
  reference copy is kept to read, not to run), is settled by an exception
  keyed to that copy's file and what was matched, whose reason says which
  it is, where that check keeps its exceptions: an allowlist entry in
  `.gitleaks.toml` (docs/08 §4.1), or an entry in
  `.github/scan/semgrep-allowed.txt` (`.github/scan/README.md`). Each is
  read line by line in review, and the decisions are recorded in the pull
  request's description. A finding the maintainer won't except leaves
  that skill uncopied and documented only, as one that can't be copied
  is. On 2026-12-07, with the pinned tools and rules, the upstream copies
  drew: from gitleaks, two `cli-password-argument` findings in `pdf`
  (`qpdf --password=` examples in `SKILL.md` and `REFERENCE.md`), none in
  `claude-api`; from Semgrep, 15 findings, six in `pdf`'s scripts (all
  `unspecified-open-encoding`) and nine in `claude-api`'s `shared/`
  files; from Bandit, none. The document says how to bring a reference copy into a
  session that lacks it (installing the plugin from its source, or copying
  the reference copy into the developer's own `~/.claude/skills/`).
  - *Check:* each copied file's `git hash-object` equals the blob SHA its
    record gives, which equals the file's blob at the recorded commit in
    the public repository (`gh api`); no copy is under `.claude/`; the pull
    request's description lists the files read and the scan's result.

- **R3. This repository's rules come first.** CLAUDE.md says:
  - that anything a session reads as instructions that the repository
    doesn't provide (skills, agents, commands, text a hook adds, memory)
    is guidance at most: where it differs from CLAUDE.md, an accepted ADR
    or an approved spec, those win;
  - that a setting or hook Claude Code enforces, from any settings file
    (managed, user, project or local) or any installed plugin, is never
    worked around: where it
    stops something CLAUDE.md asks for, the session tells the maintainer
    and waits;
  - that a session doesn't run code from outside the repository that a
    skill, agent or command tells it to run until it has read it in full
    and told the maintainer what it does;
  - that a session that uses a plugin, skill, agent, MCP server or tool
    from outside the repository that `docs/claude-code-setup.md` doesn't
    record says so, and it is recorded (R6);
  - that the auto-memory folder is a working aid, not a record: what
    should last goes into CLAUDE.md, TODO.md or `.claude/state/` (or,
    once spec 0012 is built, the repository's file CLAUDE.md imports,
    where that spec places it);

  and it links `docs/claude-code-setup.md`. The skills copied into
  `.claude/skills/` stay governed by ADR 0004. CLAUDE.md's three
  exceptions for the third-party text in `.claude/skills/` (in "The
  standard", "Keeping the documents right" and "Recording decisions")
  name the reference copies in `vendor/claude/` too: they are kept exactly
  as published, outside the rules for our own documents and the
  standard's list of things to fix elsewhere, and a problem found in one
  goes to TODO.md for its next pin.
  Once spec 0012 is built, the CLAUDE.md text this names may be in
  `docs/this-repository.md`, which CLAUDE.md imports; "CLAUDE.md" here
  means either file (spec 0012, R4).
  - *Check:* read CLAUDE.md for each point, the link, and each of the
    three exceptions naming `vendor/claude/`.

- **R4. The memory moved.** Auto-memory points at `.claude/state/memory/`
  in the main checkout, which git already ignores. Claude Code shares one
  memory folder across a repository's worktrees by default
  (code.claude.com, read 2026-12-07), and this keeps that.
  `scripts/setup-claude-memory.py`, run from the main checkout or any of
  its worktrees, finds the main checkout (the folder holding the shared
  git directory, `git rev-parse --git-common-dir`) and writes the absolute
  path of its `.claude/state/memory/` into its untracked
  `.claude/settings.local.json`, since Claude Code takes only an absolute
  path or one starting `~/` for `autoMemoryDirectory`. It leaves any other
  key there as it is, and writes nothing in a worktree: from v2.1.211,
  Claude Code reads a worktree's local settings from the main checkout's
  file (code.claude.com, settings, read 2026-12-07). The document says to
  run it once in each clone, and that Claude Code v2.1.211 or later is
  needed for its worktrees to share the setting; an earlier version reads
  each worktree's own file, so a worktree there keeps Claude Code's
  default memory folder. The
  notes in the old folder under `~/.claude/projects/` are copied to the new
  one, and the old folder's notes are removed only with the maintainer's
  OK.
  - *Check:* in a new session in the main checkout, and in one in a
    worktree of it, a memory written lands in the main checkout's
    `.claude/state/memory/`; the new folder holds every note the old one
    held (by name and content); `git check-ignore` reports
    `.claude/settings.local.json` and `.claude/state/memory/x.md` as
    ignored; the pull request's description says what became of the old
    folder.
  - Since spec 0013's amendment of 2026-12-11 (T184), the memory
    folder is `memory/` in the state root beside the main checkout,
    which spec 0013's R4 sets, as the desktop app refuses a worktree
    session's writes to the main checkout's `.claude/`; where this
    spec names `.claude/state/memory/`, the script writes, and the
    check expects, that folder. For it, the `git check-ignore` part of
    this check, and the script's matching safeguard, become a check
    that the folder is outside every checkout, since `git check-ignore`
    exits 128 on a path outside the repository; the script stops with
    its "couldn't look" status when the state root is missing and
    makes at most `memory/` inside one that is there (spec 0013, R4).

- **R5. The check at the start of every development cycle.**
  `scripts/check-claude-setup.py`, read-only, checks and reports (and,
  once spec 0014 is built, the scripts under the main checkout's
  `.claude/` and in the state root, as its R12 sets; added 2026-12-11):
  - each copy in `.claude/skills/` and `vendor/claude/` against its
    record's blob SHAs, the records being `.claude/skills/SENIORGATE.md`
    and each `vendor/claude/<SOURCE>.md`: a file changed, missing or not
    recorded is a difference. The record files themselves aren't copies,
    and aren't counted as files not recorded;
  - every plugin installed in the desktop app's two plugin places, every
    one in Claude Code's own install record,
    `~/.claude/plugins/installed_plugins.json`, and every one Claude Code
    has synced from the account into `~/.claude/plugins/synced/` (Design;
    under the folder `CLAUDE_CODE_PLUGIN_CACHE_DIR` names instead, when it
    is set; read as the synced folders' layout below says), with R1's
    fields,
    against the document's list: one added, removed or at another version,
    or with a hook added, removed or changed, is a difference. For a
    plugin with hooks, "changed" is judged by a SHA-256 hash of the whole
    plugin folder, since a hook can run or read any file in it
    (superpowers' adds a skill file from outside `hooks/`), together with
    the command each hook runs. No install record, and no `synced/`
    folder, mean none is installed that way;
  - each skill in the developer's own `~/.claude/skills/`, including
    those Claude Code syncs from the account into `~/.claude/skills/synced/`
    (Design), with R1's fields, against the document: one added, removed
    or changed (by a SHA-256 hash of its folder) is a difference. No such
    folder means none is there. A skill synced into more than one account
    folder (below), or found both straight under `synced/` and in an
    account folder, is a difference, identical or not, its copies never
    merged into one;
  - in each of the two `synced/` folders (`~/.claude/plugins/synced/`
    and `~/.claude/skills/synced/`), the layout as found: a plugin
    folder (with `.claude-plugin/plugin.json`) or skill folder (with
    `SKILL.md`) may sit straight under `synced/`, as Claude Code's
    documentation describes, or one level down, in a folder per
    account and organization, named `<id>_<id>` (two UUIDs, written in
    lower case, joined by `_`); every such account
    folder is read. Entries known to be neither are skipped by name:
    beside the account folders, a file `.bucket-<id>_<id>` and Finder's
    `.DS_Store`; inside an account folder, `.staging`,
    `.last-complete-round`, `manifest.json` and `.DS_Store`, and, in the
    plugins folder only, `.marketplaces.json` and each
    `<folder>.meta.json` beside a plugin folder of that name. A folder
    straight under the plugins' `synced/` is read as a plugin, so one
    without a manifest can't be parsed. The account and organization ids
    are kept out of the output, as R1's are. The same plugin in two
    account folders is a plugin installed more than once in one place
    (below). Until 2026-12-10 the check read only folders straight
    under `synced/`;
  - each command in each place Claude Code 2.1.337 reads commands from
    for a session started in the main checkout (as R4 finds it), against
    the document (R1, T140). The places: `~/.claude/commands/`; the
    `.claude/commands/` of the main checkout and of each folder above
    it, up to where Claude Code stops looking; the commands folder of
    its managed settings folder (on macOS, under `/Library/Application
    Support/ClaudeCode`); and that of each added directory this
    checkout's settings name. Each is named in output and in the
    document by a label, never by an absolute path. A command is what
    Claude Code loads, named as it names them (What it relies on): every
    `.md` file below the folder, `sub/x.md` named `sub:x`, except that a
    folder holding a `SKILL.md` gives that file in place of its own
    other `.md` files, named after the folder. The rule is per folder:
    its subfolders' files still load (`foo/deeper/x.md` beside
    `foo/SKILL.md` is `foo:deeper:x`), and a `SKILL.md` at the top of a
    place is named after the place's own folder. One added, removed or changed (by the SHA-256 of its file) is
    a difference, and so are two that get the same name. A place that
    isn't there is recorded as absent; one recorded as absent that is
    now there, or as present that is now gone, is a difference; and so
    is a place the document doesn't mention (1), cleared by recording
    its state, present or absent, in the carry-over (R6).
    A directory added for one session only (`--add-dir`) can't be known
    ahead: a command typed from one matches nothing recorded, and is a
    difference as below. Until the pull request that builds T140, no
    commands folder is read;
  - each skill used here that loads from an installed plugin or from
    `~/.claude/skills/`, by a SHA-256 hash of its own folder (for a
    plugin command, a single file, the SHA-256 of that file) against the
    one R1 records: a change is a difference, whether or not its plugin's
    version moved. A used skill whose qualified name is found in more
    than one of these places (the desktop app's `anthropic-skills:pdf`
    and a synced copy of the same name, say; a place being the label
    `--list` prints in the table's "Loads from" column) counts as one
    skill when every copy has the same hash (its folder's, or, for a
    plugin command, its file's), since which one a session loaded then
    makes no difference to what it read: each copy is compared, as
    above, with the document's row for its own place, its hash and its
    "Updated" date (R1) both, and a place found with no row, or a row
    whose place isn't found, is a difference, cleared by recording the
    rows `--list` prints (R6). "Identical" is judged by the hash alone,
    never by the date. When the copies' hashes differ, it is a
    difference, since which one a session loaded can't be told from the
    transcript. A copy that can't be read can't be compared, and the
    check can't look. Two qualified names stay two skills, whatever
    their files hold (a skill the account uploaded, synced both as
    `<name>:<name>` and `anthropic-skills:<name>`, is two). Until
    2026-12-10 every used skill found in more than one place was a
    difference, identical or not. A difference too are a skill or
    command the document records as used, typed or called, that is
    found in no place R5 reads (the plugins, `~/.claude/skills/`, the
    repository's `.claude/skills/`, the bundled skills the document
    lists, and the command places), unless the document lists it as
    removed (R1, T146), a row of the table of used skills or of
    commands left in place for one listed as removed, and a used skill
    with no folder hash recorded; and so is a row of the removed table
    whose kind and name match exactly something found installed in any
    of those places, and one with no row in the used list (cleared by
    adding the used row, since it was used here, or deleting the removed
    row);
  - a plugin installed more than once in one place, as a difference, for
    the same reason, whether or not its installs are identical;
  - every folder hash it takes (a used skill's, a plugin's with hooks, a
    skill's in `~/.claude/skills/`), over every file in the folder and
    in each folder below it, leaving out only macOS's `.DS_Store`, as
    built: a symbolic link in it, to a file or a folder, is hashed by
    where it points (the link's own text) and never followed, so what a
    link points at isn't hashed through the link (a target inside the
    folder is hashed as a file of its own; one outside isn't hashed); the folder itself may be a link to
    a folder, and then its target is hashed the same way; a path that
    isn't a folder can't be hashed (it can't look). A folder in it that
    can't be listed, the top one or one below, stops the check (it
    can't look), never left out of the hash; a link to a folder isn't
    listed, so it can't be one. Until
    2026-12-10 such a folder was skipped without a word, so a copy whose
    top folder couldn't be listed hashed as an empty folder;
  - each table of the document against itself: a row it lists twice (a
    new row pasted under the old one, say) is a difference, since the
    later would otherwise hide the earlier;
  - the desktop app's version (`CFBundleShortVersionString` in
    `/Applications/Claude.app/Contents/Info.plist`) and Claude Code's
    against those the document records: either changed is a difference,
    since the built-in plugins, bundled skills and agents, and built-in
    tools change with them. Claude Code's is the `version` of the entry
    with the latest `timestamp` among the entries that name both a
    `version` and a `timestamp`, in the transcripts the usage listing
    below reads, which is the version the newest session in this
    repository ran (T99); many entries carry a `timestamp` and no
    `version` (`queue-operation`, `pr-link` and `file-history-delta`
    entries, seen 2026-12-09), and those aren't considered. Until the pull request that builds T99, it is
    the version folder under
    `~/Library/Application Support/Claude/claude-code/`; but the app keeps
    other Claude Code folders beside that one (`claude-code-vm/`,
    `claude-code-fixed/`, `claude-code-spare/`), so that folder needn't
    hold the Claude Code sessions run, and it holds two version folders
    for a while after an update, when the check couldn't look (Later
    decisions);
  - the ids of plugins built into the app, from the app's own record
    (`~/.claude.json`'s `pluginUsage`, a usage count that keeps ids, not
    versions), against the document: one not listed is a difference;
  - usage: the names of skills, agents, MCP servers and tools used in
    this repository's sessions, from Claude Code's session transcripts
    under `~/.claude/projects/`, against the document: one used but not
    recorded is a difference. It reads the transcript folder for this
    checkout and for each of its git worktrees (`git worktree list`),
    subagents' transcripts included (in each session's `subagents/`
    folder), and prints which folders it read; transcripts from paths no
    longer in use aren't read, and the document says so. A skill a user
    starts by typing its name (`/name`) is counted as a skill used when
    the name matches a skill the check finds installed (in a plugin,
    where a plugin's commands, `commands/<name>.md`, count as its skills;
    in the repository's own `.claude/skills/`; in `~/.claude/skills/`
    or its `synced/` folder; or, from the pull request that builds T140,
    a command in one of the places above, by its name, which may hold
    `:` as a qualified name does) or a bundled skill the document
    lists (R1). A typed name that matches both a command and a skill is
    a difference, as one matching two skills is.
    A typed `/mcp__<server>__<prompt>` is an MCP server's prompt, and is
    counted as that server used, decided before the entry's shape is
    read, so it is neither one of Claude Code's own commands nor a skill
    (no typed `mcp__` entry was in this checkout's transcripts on
    2026-12-09); a server named by an id is written
    `<id>`, as `docs/claude-code-setup.md` and the check already write
    one for its tool calls, with the prompt's name among the
    names that tell such servers apart, and the id itself never printed
    or recorded. Claude Code 2.1.337 records what the user typed in an
    entry of `type` `user`, marked neither `isMeta` nor
    `isCompactSummary`, whose `message.content` is a string beginning
    with a `command-name` tag (its own commands, such as `/model`, as
    seen on 2026-12-08) or with a `command-message` tag followed by the
    `command-name` tag (a plugin's skill or command, as typed by the
    maintainer on 2026-12-09); the name is the `command-name` tag's text
    after its `/`. The entry's shape says which kind of name it is
    (T151): a name from an entry that begins with the `command-name` tag
    is one of Claude Code's own commands, run directly rather than sent
    to the model, and is checked only against the document's list of
    those commands (R1), one not listed being a difference, cleared by
    adding it there; a name from an entry that begins with the
    `command-message` tag is a skill, or a command that sends a prompt,
    and is matched as this item says, never against that list. Until
    the pull request that builds T151, every typed name was matched
    against the skills first, so one of Claude Code's own commands
    (`/status`) that shared its plain name with an installed plugin's
    skill was counted as that skill used. Its own transcript reader also looks for either tag at
    the start of a text block's `text` (2.1.337's binary, read as text),
    so an entry of the same kind whose `message.content` is a list, and
    whose first text block begins with either tag, is read the same way,
    though none has been seen. The name is read only from such an entry: a skill's
    text, which follows in a separate `isMeta` entry, isn't read. Claude Code writes other `user` entries with string content
    (task notifications carrying an agent's report, compaction
    summaries, a subagent's prompt, text the user pastes), and the same
    tag appears in other kinds of entry (`assistant`, `attachment`,
    `api-request-shape` and `api-request-blob` entries, and tool
    results) whenever a session reads text that quotes it; none of
    those is counted. A typed name matches a skill when it equals the skill's
    qualified name (`<plugin>:<skill>`, as plugin and desktop-app
    skills are keyed) or, failing that, its unqualified name; an
    unqualified name that matches more than one skill is a difference,
    since which one ran can't be told (copies of one used skill under
    one qualified name, in two of the places the rule above covers,
    whose hashes are identical, are one skill; a repository, bundled or
    user copy sharing a plain name stays a separate skill). A typed name that
    matches a skill is counted under that skill's qualified name, so the
    checks of a used skill's hash above apply to it; one that matches a
    command is counted as `command:<name>`, and the command's own row
    holds its file's hash. A
    typed name that sends a prompt and matches neither is a difference.
    When the document records it as used (in its used list, a skill row
    matched by its qualified name or, failing that, its plain name, and
    a command row by its exact name only), it is reported as recorded but no longer
    installed, and cleared by listing it as removed (R1, T146); a name
    the document lists as removed, matched the same way, isn't a
    difference and isn't counted. A typed plain name that matches
    nothing installed and more than one distinct recorded name (its
    kind and name) among the used list's and the removed table's skill
    and command rows is a difference ("typed name matches N recorded
    names"), as one matching more than one installed skill is; a used
    row and a removed row for the same skill or command are one name, so
    a removed skill typed by its plain name isn't a difference; command
    rows count only when matched by their exact name, as installed
    commands are. Any other is cleared by adding it to
    the document as a bundled skill, or, when it was a skill or command
    since removed that the document never recorded, by recording it as
    used and listing it as removed (T98, T146, T151; Later decisions). A
    name matched to something installed is counted as that, even where
    the document lists another of the same plain name as removed: a
    transcript can't tell which one an old entry started, and the
    check judges it by what is installed now. Until the pull request
    that builds T146 and T151, the only way offered to clear a typed
    name that matched nothing was to record it as a bundled skill or as
    one of Claude Code's own commands, which for a removed plugin's
    skill was false. Until the pull request that builds T98, no
    typed skill is counted, as the maintainer decided in #19 (Later
    decisions); a skill call
    that names no skill is counted by the names of its input's fields, so
    a call of a new shape shows as a difference. It also says how
    far back the history goes, as Anthropic's documentation gives it
    (code.claude.com, `.claude` directory, read 2026-12-07): Claude Code
    deletes a session's transcript, its subagents' with it, once it is
    older than `cleanupPeriodDays` (30 days by default), but keeps one
    started or last continued in the desktop app at any age (from Claude
    Code v2.1.248, unless `desktopSessionCleanupPeriodDays` is set);
  - the main checkout's `.claude/settings.local.json` (as R4 finds it,
    whether the script runs in the main checkout or in a worktree): an
    `autoMemoryDirectory` missing, or other than the main checkout's
    `.claude/state/memory/`, is a difference.

  It exits 0 only when it has looked at all of the above and found no
  difference, 1 when it finds one, and 2, with its own message, when it
  can't look (either of the desktop app's plugin places empty, or holding
  more than one `<id>/<id>/` folder, as after signing in to a second
  account; a manifest, install record, transcript or record file it can't
  parse; a record file missing; the desktop app's version unreadable;
  no transcript entry naming both a `version` and a `timestamp`; two
  of those entries sharing the latest `timestamp` but naming different
  versions; an entry in a `synced/` folder, or in an account folder in
  one, that is none of those the layout above names; a synced skill
  folder in an account folder with no `SKILL.md`; a `synced/` folder or
  an account folder that can't be listed; a folder that a folder hash
  (above) can't list, the top one or one below;
  no transcripts found; not macOS). Its output holds no absolute path, no user name, no
  email address, none of the app's account identifiers R1 names (shown
  as `<id>` and `plugin_<id>`), and nothing from a
  transcript but the names it counts. It reads hooks and MCP servers only
  from a plugin's manifest and its top-level `hooks/hooks.json` and
  `.mcp.json`. It has tests, using Python's standard library only, with a
  made-up home folder, app folder and transcripts, covering: everything
  matching (0); each kind of difference above (1, its own message); a
  changed, a missing and an extra copied file; a plugin in a session's
  working folder (ignored); a hook added to a plugin, one changed, and a
  file outside `hooks/` changed in a plugin with hooks (1 each); a file
  changed in a used skill of a plugin without hooks whose version didn't
  move (1); a plugin in Claude Code's install record not in the document
  (1); no install record (none counted); an install record that can't be
  parsed (2); a synced plugin not in the document (1), and one whose
  manifest can't be parsed (2); the app's or Claude Code's version changed
  (1 each); Claude Code's version taken from the entry with the latest
  `timestamp`, when an older transcript, or an older entry of the same
  one, names another version (0 when the latest matches the document, 1
  when only an older one does); the newest entry naming no `version`
  and an older one naming one, judged on the older one's (0 when it
  matches the document, 1 when it doesn't); the app's `claude-code/` folder holding
  two version folders, or none (no effect on the result); no transcript
  entry naming a version (2); two entries sharing the latest
  `timestamp` with different versions (2), and with the same version
  (0); a skill typed as `/name` matching a plugin's skill and one in
  `~/.claude/skills/`, each not recorded (1 each), and each recorded
  (0); a typed name matching a bundled skill the document lists (0);
  a typed `/model` listed as one of Claude Code's own commands (0); a
  typed name that matches nothing installed and is in neither list (1,
  its own message naming both ways to clear it), passing once it is
  added to the bundled skills, or once it is recorded as used and
  listed as removed, still a difference when it is only listed as
  removed (1, F15), and still a difference when it is added only to
  the own commands (1); for T151, a name from an entry that
  begins with the `command-name` tag that is also the plain name of an
  installed plugin's skill (`/status`), listed as one of Claude Code's
  own commands (0, the skill not counted as used) and not listed (1,
  its own message naming the own commands), and a name from such an
  entry that matches nothing installed, not listed (1), and, as the
  known limit F16 names, a typed `/init` from an entry that begins with
  the `command-message` tag beside an installed plugin skill `init`,
  counted as that skill (0), and the same for a typed `/statusline`
  beside an installed plugin skill `statusline` (0); for T146, a
  typed name that matches nothing installed that the used list records
  as a skill, by its qualified name and by its plain name, and as a
  command (1 each, reported as recorded but no longer installed),
  each 0 once listed as removed; a used skill from a skill call, found
  in none of R5's places, listed as removed (0) and not (1), and a used
  command found in none, likewise; a used skill from the repository's
  `.claude/skills/` and one the document lists as bundled, each found
  (0); a removed skill whose row in the table of used skills is left in
  place (1); a skill
  and a command listed as removed and installed again (1 each), and a
  different plugin's skill of the same plain name installed (0, not
  installed again); a removed row with no row in the used list (1); a
  typed plain name matching nothing installed and two recorded names
  (1), and a removed skill, with its row in the used list and in the
  removed table, typed by its plain name (0, one name, not two); a
  typed plain name matching only a recorded command
  `sub:x` by its last part (not matched); a name
  typed by its plain name matching an installed skill, while another
  of that plain name is listed as removed (counted as the installed
  one); a typed skill from the repository's own
  `.claude/skills/`, recorded (0); a typed qualified name
  (`<plugin>:<skill>`) matching a recorded plugin skill (0); a typed
  unqualified name matching one plugin skill, recorded (0), one whose
  plugin skill's folder has changed since it was recorded (1), and one
  matching one skill whose copies in two places differ (1), and one
  whose copies in two places are identical, each place recorded (0);
  entries of both shapes Claude
  Code writes, one beginning with the `command-name` tag and one with
  the `command-message` tag, each read (fixtures copied from the
  maintainer's samples of 2026-12-08 and 2026-12-09); a typed plugin
  command (`commands/<name>.md`), recorded (0) and not recorded (1),
  and a file changed in a used plugin command (1); a
  typed `/mcp__<server>__<prompt>` counted as that server used, 0 when
  the server is recorded and 1 when it isn't, from an entry of either
  shape, and one on a server named
  by an id written `<id>`, the id absent from the output; a typed entry
  whose content is a list whose first text block begins with either
  tag, read like the string form; the `command-name` tag
  in an entry of another kind (a tool result, an `assistant` entry),
  and in a `user` entry that begins with neither tag (a task
  notification, a compaction summary, a subagent's prompt), each not
  counted (0, with a name that would otherwise be a difference);
  for T140: a command in each kind of place, recorded (0), not
  recorded (1), changed (1) and removed (1); a command in a subfolder,
  named `sub:x` and recorded (0); a folder holding a `SKILL.md` and
  another `.md` file, only the first loaded, named after the folder
  (0), with a subfolder whose file still loads (0); a `SKILL.md` at the
  top of a place, named after the place's own folder (0); two commands with the same name, in one place and in two (1); a
  place recorded as absent and not there (0), one recorded as absent
  that is there (1), one recorded as present that is gone (1), and one
  the document doesn't mention (1, naming it); a command typed from a place,
  recorded (0) and not recorded (1); a typed name matching a command and
  a plugin's skill (1); a commands folder that can't be read (2), with
  no absolute path in the message;
  two `<id>/<id>/` folders in one plugin place (2); the made-up
  app folder's `<id>` folder names, `plugin_*` names and marketplace ids
  absent from the output; a skill in
  `~/.claude/skills/` and one in its `synced/` folder, each not in the
  document (1 each); a used skill found both in a plugin and in
  `synced/`, the copies different (1), identical with a row for each
  place (0), identical with a row for only one place (1, naming the
  place with no row), and with a row for a place where it isn't found
  (1); a used skill's copy that can't be read (2); a used plugin
  command (`commands/<name>.md`) found in the desktop app and in a
  synced plugin, the files identical with a row for each place (0), and
  different (1); a synced copy's "Updated" taken from the synced
  folder's `manifest.json`, for a synced plugin whose folder is named by
  an id unlike the name in its `plugin.json` (its row matching, 0; the
  manifest's date changed, 1, though the hash didn't move; no entry
  whose `name` is the folder's, "none given"); for a synced skill, its
  entry matched by its folder's name (0), and for synced copies: the
  account folder's `manifest.json` missing ("none given"), there but
  not parseable (2), its top level not an object (2), its `plugins` or
  `skills` list missing (2) or not a list (2), an entry that isn't an
  object (2), two entries with one `name` (2), with no entry for the copy ("none given"), with an
  entry that has no `updatedAt` ("none given"), and plugins and skills
  in the documented layout straight under `synced/` ("none given"); a skill the account
  uploaded, synced as `<name>:<name>` and as `anthropic-skills:<name>`
  with identical files, counted as two skills, and a typed plain name
  matching both (1); a typed name matching a repository copy and an
  identical user copy (1, two skills); for the folder hash: a used skill's folder, and a
  plugin with hooks' folder, whose top folder can't be listed (2) and
  whose subfolder can't be listed (2), each, and the same for a skill
  in `~/.claude/skills/` (2), each seen to have passed, or hashed as
  an empty folder, before the change; for the synced
  folders' layout: an account folder holding plugins and skills, with
  every bookkeeping entry the layout names and a `.bucket-` file
  beside it, recorded (0), with no account id in the output or the
  `--list` rows; a plugin in an account folder not recorded (1), and
  one without a manifest (2, naming it with `<id>`); `.DS_Store` beside
  and inside the account folders (0); in an account folder, a stray
  file, a `.meta.json` with no plugin folder of its name, and, in the
  skills folder, a `.marketplaces.json` (2 each); a stray file beside
  the account folders (2); a skill folder in an account folder with no
  `SKILL.md` (2); a folder straight under `~/.claude/skills/synced/`
  with no `SKILL.md` (2, a case the old `*/SKILL.md` glob skipped
  without a word); the same plugin and the same skill in two account
  folders (1 each: "plugin installed more than once", "skill synced
  into more than one account folder"), the copies identical (still 1
  each); a skill both straight under `synced/` and in an account folder
  (1); a skill in an account folder
  not recorded (1, a case the old one-level read passed with exit 0);
  and one sharing its name with a used skill (as a used skill found in
  more than one place, above); run in a
  worktree, the main checkout's setting read (0 when it is right, 1 when
  it isn't);
  a built-in plugin id not in the document (1); transcripts in a
  worktree's folder (read, and named in the output); a tool used only in
  a subagent's transcript (read, and a difference when not recorded); one
  plugin place
  empty (2); a manifest with no
  version or author ("none given"); an author with an email address (not
  printed); an unparsable manifest (2); a record file missing, and one
  whose table can't be read (2 each); a transcript line that isn't JSON
  (2); no transcripts (2).
  - *Check:* run the tests: each passes, and each failing case fails with
    its own message and exit code; run the script on the maintainer's
    computer once R1, R2 and R4 are in place: exit 0, and its output holds
    no absolute path, user name or email address. Seen in the repository
    as the pull request that builds the later changes leaves it, except
    the run on the maintainer's computer, recorded in that pull request's
    description; for T98 and T99, the pull request that builds each, with
    its run on the maintainer's computer recorded the same way; for
    T146 and T151, the pull request that builds them, likewise; for the
    synced folders' layout, the pull request of T165 (#47), its run on
    the maintainer's computer recorded in its description; and for the
    identical-copies rule and the folder hash's unlistable folders
    (2026-12-10), the pull request that builds them, its run on the
    maintainer's computer, with the four used skills' identical copies
    there, recorded in its description.

- **R6. Running the check, and recording what it finds.** CLAUDE.md's step
  at the start of every pull request ([Nothing waits outside the
  repository](../../CLAUDE.md#tracking-work-todomd-and-changelogmd)), and
  the same step in `docs/08-making-changes.md` §2.3, add running the
  script on the maintainer's computer. Each kind of difference is handled
  its own way:
  - a plugin installed, removed or changed; a used skill changed, or
    with no folder hash recorded; a typed name not recorded (added to
    the bundled skills; from an entry that records one of Claude Code's
    own commands, to that list; or, for a skill or command since
    removed, recorded as used and listed as removed; T98, T146, T151); a skill in
    `~/.claude/skills/` added, changed or removed; a command added,
    changed or removed, a place recorded as absent now there, one
    recorded as present now gone, or one the document doesn't mention
    (T140); a built-in plugin id not
    listed; or something used but not recorded (R8's included): the
    document is updated
    in that pull request's first commit, as a carry-over (in a pull
    request brought in from a fork, the first commit of ours: spec
    0010, R1). Something newly
    used that can be copied also gets a TODO.md item in the same commit,
    and its reference copy comes in a pull request of its own, read and
    pinned as R2 says;
  - a copied file changed, missing or not recorded in the working tree
    only: it is restored from what git has committed, before the pull
    request's own work starts, and nothing is committed;
  - a copied file that differs from its record in what is committed (on
    `main` or on the branch): the carry-over records it in TODO.md, and
    the copy is restored from its pinned commit in a pull request whose
    scope names that item, as [Nothing waits outside the
    repository](../../CLAUDE.md#tracking-work-todomd-and-changelogmd)
    says of anything found below the standard (spec 0005, R1); a deliberate change to a
    copy is a new pin, in a pull request of its own;
  - a skill or command recorded as used but no longer installed,
    whether it was typed or called, found in none of R5's places (T146):
    the carry-over lists it as removed, with the date, and takes its row
    out of the table of used skills or of commands (a row left in place
    is a difference); the used list keeps it, since it was used, and its
    descriptive row stays, marked removed. One listed as removed that is found installed
    again: the carry-over takes it off that list and records it as R1
    says;
  - a used skill found in more than one place whose copies differ, a
    plugin installed more than once in one place, or a skill synced
    into more than one account folder, or both straight under `synced/`
    and in an account folder (identical or not): updating the document
    can't clear it,
    so the session tells the maintainer, who decides which copy stays
    and removes the other from their own computer; the check reports it
    until only one is left, or, for a used skill in more than one of
    R5's places, until its copies are identical. A synced copy is
    cleared by removing it. Whether Claude Code syncs a removed copy
    back, and how to stop it, hasn't been tried (trying would change the
    folders), so if one returns, the difference stands until it is
    understood, and what was seen is recorded as a lesson;
  - a typed plain name matching both copies of a skill the account
    uploaded (`<name>:<name>` and `anthropic-skills:<name>`; F28): no
    step is known to clear it, since Claude Code syncs both copies and
    whether one removed comes back hasn't been tried. The setup record
    says so; the difference stands until it is understood, and what is
    seen is recorded as a lesson. It arises only where a Claude Code
    installed apart from the desktop app syncs the account's skills;
  - a used skill's identical copy with no row of its own, or a row for
    a place where it is no longer found: the carry-over records the rows
    `--list` prints for it;
  - a row the document lists twice: the stale row is taken out in the
    carry-over;
  - the memory setting missing or wrong: `scripts/setup-claude-memory.py`
    is run again; nothing is committed;
  - the desktop app's or Claude Code's version changed: the document is
    updated in the carry-over, as for a plugin changed.

  When the script can't look (exit 2), the session stops before the pull
  request's own work and tells the maintainer what it couldn't read;
  the pull request's work goes on only once it is fixed or the maintainer
  says so in the conversation. A layout that has changed gets a TODO.md
  item in the carry-over, to change the script.

  A pull request that brings in a new reference copy, or a new pin of
  one, builds against this spec's R2: like any implementation pull
  request, it names spec 0002 and R2, and its reviewers get them as their
  yardstick, so it needs no spec of its own and no new exception in
  CLAUDE.md or spec 0001. The document says so where it says how a copy
  is added or re-pinned. CLAUDE.md's list of the files a carry-over commit may touch gains
  `docs/claude-code-setup.md`. On another developer's computer the script
  is run and its differences are reported to the maintainer, not
  recorded.
  - *Check:* read CLAUDE.md, docs/08 §2.3 and the document for these
    steps, one for each kind of difference, one for the script being
    unable to look, and for how a pull request adding or re-pinning a copy
    names spec 0002 and R2. Seen in the repository as the pull request
    that builds the later changes leaves it.

- **R7. Links and records.** `docs/08-making-changes.md` §1 and
  `docs/README.md` link the document, and it names the record files.
  CHANGELOG.md has the building pull request's entry.
  - *Check:* read each file.
- **R8. Models, versions and effort levels used.** The document lists
  each model, Claude Code version and effort level that this
  repository's sessions used, as R5 reads their transcripts: the model
  an assistant entry names (leaving out `<synthetic>`, which Claude Code
  writes for entries no model made), the `version` an entry names, and
  the `effort` it names. The script's usage listing (`--list`) prints
  them in the document's own format, and one used but not recorded is a
  difference, handled as R6 says for something used but not recorded.
  An entry without the field is left out of that count, not an error.
  R5's tests gain: a model, a version and an effort level each used but
  not recorded (1 each); `<synthetic>` not counted (0); an entry missing
  the fields (0).
  - *Check:* the document has the list; the tests pass, each failing
    case failing with its own message; the script on the maintainer's
    computer exits 0 once the document is updated. Seen in the
    repository as the building pull request leaves it, except the run on
    the maintainer's computer, recorded in that pull request's
    description.

## Failure cases

For what the amendment of 2026-12-09 adds (T140; spec 0008, R3); the
rest of this spec was approved before that section existed.

- **F1.** No commands folder exists, as on the maintainer's computer on
  2026-12-09. The document records each place as absent and the check
  passes (0). Under R1 and R5.
  - *Check:* R5's tests (a place recorded as absent and not there, 0).
- **F2.** A place appears later, empty or with a command in it, or one
  recorded as present goes. The check reports a difference (1), cleared
  by recording the place's state, and each command in it, in the
  carry-over (R6). Under R5.
  - *Check:* R5's tests (recorded as absent and there, 1; recorded as
    present and gone, 1).
- **F3.** A command sits in a subfolder (`~/.claude/commands/<sub>/x.md`).
  It is named `<sub>:x`, as Claude Code names it, recorded by that name
  and its path, and matched when typed as `/<sub>:x`. Under R1 and R5.
  - *Check:* R5's tests (a command in a subfolder, named `sub:x`,
    recorded, 0).
- **F4.** Two commands get the same name: `x.md` and `x/SKILL.md` in one
  place, or the same name in two places. Which one a typed name ran
  can't be told, so it is a difference, cleared as a used skill whose
  copies differ is (R6: the maintainer removes one). Under R5.
  - *Check:* R5's tests (two commands with the same name, in one place
    and in two, 1).
- **F5.** A commands folder, or a file in it, can't be read. The check
  can't look (2), naming the place by its label, never by its absolute
  path. Under R5.
  - *Check:* R5's tests (a commands folder that can't be read, 2, with no
    absolute path in the message).
- **F6.** A typed name matches both a command and a skill (`/x`, or
  `/sub:x` against a plugin `sub`'s skill `x`). It is a difference, as a
  name matching two skills is. Under R5.
  - *Check:* R5's tests (a typed name matching a command and a plugin's
    skill, 1).
- **F7.** The document doesn't mention a place at all. That is a
  difference (1), naming the place and whether it is there: the script
  finds the places from Claude Code's rules, not from the record, so it
  always knows; recording the place's state, present or absent, in the
  carry-over (R6) clears it. Under R5.
  - *Check:* R5's tests (a place the document doesn't mention, there
    and not there: 1 each, naming it; recorded, then 0).

For what the second amendment of 2026-12-09 adds (T146, T151; spec
0008, R3):

- **F8.** A skill or command used here is removed, and the transcripts
  still hold the entries that typed or called it, for as long as R5
  says they are kept. The check reports it as recorded but no longer
  installed (1), cleared by listing it as removed (R6); then 0, though
  the entries remain. Under R1, R5 and R6.
  - *Check:* R5's tests (a typed name the used list records, as a skill
    and as a command, 1 each, then 0 once listed as removed; a used
    skill from a skill call, and a used command, found nowhere, 1, then
    0 once listed as removed; a removed skill's row left in the table
    of used skills, 1).
- **F9.** A skill or command listed as removed is installed again. The
  check reports it (1), cleared by taking it off the list and recording
  it as R1 says. Under R5 and R6.
  Installed again means the removed row's kind and name match exactly
  something found installed; a different plugin's skill of the same
  plain name isn't (F13).
  - *Check:* R5's tests (a skill and a command listed as removed and
    installed again, 1 each; another plugin's skill of the same plain
    name, 0).
- **F10.** A typed name matches nothing installed and isn't recorded as
  used at all: a removal from before the record began, or a skill never
  recorded. It is reported as matching nothing installed (1), cleared
  by adding it as a bundled skill if it is one, or, if it was a skill
  or command since removed, by recording it as used and listing it as
  removed, both true of it: the transcript shows it was used here.
  Under R5 and R6.
  - *Check:* R5's tests (a typed name in neither list, 1, its message
    naming both ways to clear it; 0 once recorded as used and listed
    as removed; 1 when only listed as removed, F15).
- **F11.** One of Claude Code's own commands shares its plain name with
  an installed plugin's skill (`/status` and a plugin's `status`, as on
  2026-12-09). The entry's shape decides: one that begins with the
  `command-name` tag is the command, checked against the document's
  list of Claude Code's own commands, and the skill isn't counted as
  used. Under R5.
  - *Check:* R5's tests (`/status` from such an entry beside a plugin
    skill `status`, listed, 0, and not listed, 1).
- **F12.** An entry beginning with the `command-name` tag names
  something the document doesn't list as one of Claude Code's own
  commands: a command new in a later Claude Code. It is a difference
  (1), cleared by adding it to that list. Under R5 and R6.
  - *Check:* R5's tests (such a name, not listed, 1).
- **F13.** A typed plain name matches an installed skill while another
  of the same plain name is listed as removed, and an old entry may
  have started the removed one. The check counts it as the installed
  one, as the transcript can't tell them apart; this is a known limit,
  not a difference. Under R5.
  - *Check:* R5's tests (counted as the installed one).
- **F14.** A typed plain name matches nothing installed and more than
  one recorded or removed name (two plugins' `status` skills, both
  since removed). It is a difference (1), as one matching more than one
  installed skill is: which one was typed can't be told. Under R5.
  - *Check:* R5's tests (two recorded names, 1; one removed skill's
    used and removed rows, one name, 0).
- **F15.** A row of the removed table has no row in the used list (one
  added by hand). It is a difference (1), cleared by adding the used
  row or deleting the removed one. Under R5.
  - *Check:* R5's tests (such a row, 1).
- **F16.** One of Claude Code's own commands that sends a prompt
  (in 2.1.337, `commit-push-pr`, `init`, `insights`,
  `security-review`, `statusline` or `team-onboarding`) is typed while an
  installed plugin's skill shares its plain name. Its entry begins with
  the `command-message` tag, as a skill's does, so it is matched as a
  skill: the plugin's skill is counted as used. This is a known limit,
  as F13 is, not a difference: the entry can't tell them apart, and
  the maintainer chose not to list Claude Code's prompt commands by
  name (2026-12-09). Under R5.
  - *Check:* R5's tests (a typed `/init` from an entry beginning with
    the `command-message` tag, beside an installed plugin skill `init`,
    counted as that skill, exit 0; and the same for `/statusline`
    beside a plugin skill `statusline`).

For what the amendment of 2026-12-10 alters (identical copies of a used
skill):

- **F17.** A used skill is found in two places with identical copies,
  as on the maintainer's computer on 2026-12-10. It counts as one: no
  difference when the document has a row for each place with that
  hash (0). Under R5.
  - *Check:* R5's tests (identical copies, a row for each place, 0).
- **F18.** A Claude Code run for the first time syncs an identical copy
  of a used skill, so a place appears with no row. It is a difference
  naming the place (1), cleared by recording the row `--list` prints
  (R6); the same when a copy goes and its row stays. Under R5 and R6.
  - *Check:* R5's tests (identical, a row for one place only, 1; a row
    for a place where it isn't found, 1).
- **F19.** One copy is updated and the other isn't (the desktop app
  updates its skills while a terminal Claude Code hasn't synced since),
  so the hashes differ. It is a difference, as before 2026-12-10,
  cleared by the maintainer removing a copy, or by the copies becoming
  identical again and their rows recorded. Under R5 and R6.
  - *Check:* R5's tests (copies that differ, 1).
- **F20.** A copy can't be read (its folder's mode, say). Its hash
  can't be taken, so the check can't look (2), naming it by label,
  never by absolute path. Under R5.
  - *Check:* R5's tests (a used skill's copy that can't be read, 2).

For what the amendment of 2026-12-10 adds on the synced folders' layout:

- **F21.** A Claude Code run apart from the desktop app syncs the
  account into an account folder, as on the maintainer's computer on
  2026-12-10. The check reads the plugins and skills in it, skips its
  bookkeeping by name, and compares them with the record as R5 says
  (0 when recorded, 1 when not). Under R5.
  - *Check:* R5's tests (an account folder recorded, 0; a plugin and a
    skill not recorded, 1 each).
- **F22.** Claude Code adds an entry the layout doesn't name (a new
  bookkeeping file, say). The check can't look (2), naming the folder by
  label with ids masked, never passing it unread; the setup record and
  the script are brought up to date in a pull request that names a
  TODO.md item for it (R6). Under R5 and R6.
  - *Check:* R5's tests (a stray file inside and beside the account
    folders, a `.meta.json` with no plugin folder, a
    `.marketplaces.json` in the skills folder: 2 each).
- **F23.** A synced skill folder holds no `SKILL.md`, in an account
  folder or straight under `~/.claude/skills/synced/`, or a synced
  plugin folder no manifest (a sync interrupted, say). The check can't
  look (2). Under R5.
  - *Check:* R5's tests (each, 2, the folder straight under
    `~/.claude/skills/synced/` among them).
- **F24.** The developer signs in to a second account, so a second
  account folder appears. Every account folder is read; a plugin or
  skill in both is a difference (1), cleared as a plugin installed more
  than once is (R6), whether or not the copies are identical. Under R5
  and R6.
  - *Check:* R5's tests (the same plugin and skill in two account
    folders, 1 each).
- **F25.** Claude Code goes back to the documented layout, plugins and
  skills straight under `synced/`. They are read as before (0 when
  recorded). Under R5.
  - *Check:* R5's tests from before 2026-12-10 (a synced plugin not in
    the document, 1; one whose manifest can't be parsed, 2; a skill in
    `synced/` not in the document, 1).

For what the builder check of the amendment of 2026-12-10 settled:

- **F26.** A folder in a folder R5 hashes can't be listed: the top one
  (its mode 000, say), or one below it, not counting a link to a
  folder, which R5 hashes by where it points and never lists. The hash isn't taken over what
  could be listed: the check can't look (2), naming it by label, never
  by absolute path. This holds for a used skill's folder, a plugin's
  with hooks, and a skill's in `~/.claude/skills/`. Under R5.
  - *Check:* R5's tests (top folder and subfolder that can't be
    listed, for a used skill, a plugin with hooks and a skill in
    `~/.claude/skills/`: 2 each, each seen to pass, or hash as an empty
    folder, on the script before the change).
- **F27.** A used plugin command (a single file) is found in two
  places, the desktop app's plugin and the same plugin synced. Identical
  files count as one, compared by the file's SHA-256; different files
  are a difference. Under R5.
  - *Check:* R5's tests (a used plugin command in two places, identical,
    0; different, 1).
- **F28.** A skill the account uploaded is synced twice, as a plugin of
  its own (`<name>:<name>`) and as `anthropic-skills:<name>`, with
  identical files. They are two skills, as two qualified names; a typed
  plain name matching both is a difference, as any name matching two
  skills is. No step is known to clear it: both copies are synced by
  Claude Code, and whether one removed comes back hasn't been tried, so
  it is a known limit, and R6 says so. It arises only where a Claude
  Code installed apart from the desktop app syncs the account's skills:
  on 2026-12-10 the desktop app held the three uploaded skills only as
  plugins. Under R5 and R6.
  - *Check:* R5's tests (an uploaded skill synced twice, counted as
    two; a typed plain name matching both, 1); R6's list names the
    case.
- **F29.** A skill is found both straight under `synced/` and in an
  account folder. It is synced into more than one place, a difference
  (1), identical or not, cleared by the maintainer removing a copy
  (R6). Under R5 and R6.
  - *Check:* R5's tests (a skill in both, 1).

For what review round 2 of the amendment found:

- **F30.** A synced copy's date can't be read from its account folder's
  `manifest.json`: the manifest isn't there (a sync interrupted, say,
  or the documented layout, which has none), has no entry whose `name`
  is the copy's folder name, or has one with no `updatedAt`; or the
  manifest can't be parsed, or isn't the shape R1 names (its top level
  not an object, its `plugins` or `skills` list missing or not a list,
  an entry not an object, or two entries with one `name`). The first
  three give "none given" in the row's "Updated", compared like any
  recorded value (R1); the others stop the check (can't look, 2), since
  a manifest Claude Code has changed the shape of can't be read as
  having no dates. Under R1 and R5.
  - *Check:* R5's tests (the manifest missing, not parseable, with no
    entry, with an entry without `updatedAt`, and the documented
    layout: "none given", 2, "none given", "none given", "none given";
    each wrong shape: 2).


## Threat model

Honest mistakes: a plugin or skill we rely on disappearing or changing
without anyone knowing what it was; a session following instructions from
outside the repository that differ from its rules; code from outside run
unread; something newly used without being recorded; personal data
reaching the repository; and a reference copy edited by accident. Not a
plugin author or upstream repository that sets out to do harm: copies are
pinned and read, but what a developer's own plugins load isn't contained.

## Principles and rules touched

- None of the principles in "How the website is run": nothing here changes
  the site.
- "Treat the repository as public": R1 and R5 keep personal data out; R4
  keeps the memory folder out of git.
- "Keeping the documents right": the check is a script the documents name
  (R5, R6); every document that describes Claude Code sessions is checked
  (R3, R7).
- "Nothing waits outside the repository": R6 adds to the check it
  describes.
- "Keeping state on local disk": the memory folder joins `.claude/state/`
  (R4).
- "Recording decisions": ADR 0005.
- ADR 0004's drivers, that third-party text every session loads is pinned
  and read, and that no third-party code runs unread: met for the copies
  (R2). Not met for what developers load themselves: installed plugins'
  hooks run their own scripts at every session start, before a session
  can read anything, and R3's rule on reading outside code can't reach
  them. That was accepted with the decision to switch nothing off (ADR
  0005); R1 and R5 record each hook and show when one is added or
  changed.

## Design

ADR 0005 records the choice: record what is used and keep pinned
reference copies, rather than doing nothing, only documenting, switching
off what the repository doesn't provide, or keeping loaded copies. It
relies on ADR 0004 for how copies are kept.

The desktop app installs plugins in two places under
`~/Library/Application Support/Claude/local-agent-mode-sessions/`:
`skills-plugin/<id>/<id>/` (Anthropic's own skills) and
`<id>/<id>/rpm/plugin_*/` (every other plugin, with the app's
`rpm/manifest.json` recording where each came from). Each plugin folder
holds `.claude-plugin/plugin.json`; nothing else under that folder, such
as a session's working folders, counts as installed. Plugins built into
the app have no files there; their ids (`<name>@builtin`) are in
`~/.claude.json`'s `pluginUsage`. Claude Code keeps each checkout's
session transcripts as `.jsonl` files under `~/.claude/projects/`, in a
folder named from the checkout's path, with each session's subagents'
transcripts one level down, in `<session>/subagents/`. Plugins installed
with Claude Code's own plugin commands are under `~/.claude/plugins/`,
listed in its `installed_plugins.json`; on the maintainer's computer
(2026-12-07) that folder exists but holds no install record. Plugins
synced from the Claude account to Claude Code in a terminal load from its
`synced/` folder, as `<name>@synced`, with no install record (code.claude.com,
plugins/loading, read 2026-12-07); there is none on the maintainer's
computer today. (On 2026-12-10 a Claude Code installed apart from the
app had made one, one folder deeper than documented: R5, What it relies
on.) Likewise, from Claude Code v2.1.273, a terminal session
signed in to the account downloads the account's skills into
`~/.claude/skills/synced/`, named as the desktop app names them
(`anthropic-skills:<name>`) (code.claude.com, skills, read 2026-12-07);
`~/.claude/skills/` didn't exist on the maintainer's computer on
2026-12-07; by 2026-12-10 it did, with a `synced/` folder in it, made by
the Claude Code installed apart from the app (R5, What it relies on). The
desktop app's version is in its `Info.plist` (18.35363.2 on
2026-12-07). Claude Code's is read from the transcripts (R5, T99): an entry that
names a `version` names the Claude Code that wrote it, so the newest of
those entries names the Claude Code the newest session ran; entries with
no `version` aren't considered. Until the pull request that builds
T99, it is read from the
folder named by its version under
`~/Library/Application Support/Claude/claude-code/` (2.1.335 on
2026-12-07), which isn't the only Claude Code folder the app keeps (R5). Each desktop app plugin place holds one
`<id>/<id>/` folder today. Claude Code's
own folders are described in Anthropic's documentation (code.claude.com,
`.claude` directory, read 2026-12-07); the desktop app's plugin places
aren't, so the script says it can't look, rather than reporting nothing,
when any of these isn't as expected. On 2026-12-07 the `claude` command
wasn't installed on the maintainer's computer, so the script reads these
files rather than asking Claude Code. Since 2026-12-09 a separate Claude
Code is installed at `~/.local/bin/claude` (2.1.341 on 2026-12-10), made
by running the app's copy in a terminal; the reason still holds, since
the app's own Claude Code isn't on the shell's path, and the check must
read what the app loads, not what another install reports.

The `pdf` skill the app installs differs from the public repository's in
four of its eight scripts (2026-12-07), and the `claude-api` skill
bundled with Claude Code is versioned with Claude Code, not with the
public repository; in both cases the public repository's is copied, since
its files can be checked against a commit anyone can see.

`autoMemoryDirectory` takes an absolute path or one starting `~/`
(code.claude.com, read 2026-12-07), so it can't name a folder inside
whichever checkout is in use from a tracked file; hence R4's script and
the untracked local settings file.

## What it relies on

For what the amendment of 2026-12-09 adds (T140; spec 0008, R2); the
rest of this spec was approved before that section existed. Each was
found in Claude Code 2.1.337's binary, read as text (its strings
extracted with `strings -a`) and not run, on 2026-12-09; the build
reads the version then current the same way, and records what it finds.

- **Where Claude Code reads commands.** R5 relies on Claude Code reading
  `.md` files as commands a user can type, loaded with its skills and
  counted as "legacy commands", from `~/.claude/commands/`, from the
  `.claude/commands/` of the session's working folder and each folder
  above it (a function its error text names `getProjectDirsUpToHome`,
  which appears to stop at the git top level or at home), from its
  managed settings folder (on macOS, `/Library/Application
  Support/ClaudeCode`), and from each added directory. Its help also
  names "Slash commands: `~/.claude/commands/*.md`". Where the walk
  upward stops, and where in the managed folder commands sit, the build
  confirms in the binary and records.
- **How a command is named.** R1 and R5 rely on Claude Code naming a
  command by its path below the commands folder, folders joined with
  `:` and `.md` dropped (`x.md` is `x`, `sub/x.md` is `sub:x`, `a/b/x.md`
  is `a:b:x`), and on a folder that holds a `SKILL.md` (in any case)
  loading that file in place of its own other `.md` files, named after
  the folder (`foo/SKILL.md` is `foo`, `sub/foo/SKILL.md` is
  `sub:foo`). The rule is per folder, as the loader groups files by
  their own folder: a subfolder's files still load
  (`foo/deeper/x.md` beside `foo/SKILL.md` is `foo:deeper:x`), and a
  `SKILL.md` at the top of a commands folder is named after that
  folder (found in #40's round 2, by running the same functions). Evidence: its command loader's
  functions, copied out of the binary and run in node, gave exactly
  those names (exit 0). Claude Code's documentation, as the author
  remembered it, said a subfolder shows only in a command's
  description: the binary disagrees, and the build follows the binary.
- **A typed command is recorded as a typed skill is.** R5 relies on a
  command typed from those places being recorded in the transcript in
  the shape R5 already reads for a typed skill or plugin command (a
  `user` entry beginning with a `command-message` tag, then the
  `command-name` tag). Evidence: the binary loads them by the same path
  as skills; and the maintainer's sample of a plugin's command, typed
  on 2026-12-09 (Later decisions), was recorded in that shape. No
  command from a user's folder has been typed here; at the build the
  maintainer types a throwaway one once (Later decisions), and the
    build records that sample, masked, before writing the code that reads
  it.

For what the second amendment of 2026-12-09 adds (T146, T151; spec
0008, R2), found in Claude Code 2.1.337's binary, read as text (its
strings extracted with `strings -a`) and not run, and in this
checkout's transcripts, on 2026-12-09:

- **The entry's shape tells a local command from a prompt.** R5 relies
  on Claude Code writing the entry for one of its own commands that
  runs directly with the `command-name` tag first (then
  `command-message` and `command-args`), and the entry for a skill, or
  any command that sends a prompt, with the `command-message` tag
  first. Evidence: the binary's function that writes a local command's
  entry puts `command-name` first, as its `/model` and `/restart`
  entries show, and the one that writes a prompt command's puts
  `command-message` first; this checkout's transcripts held 3 entries
  of the first shape (`/model` twice, `/autocompact`) and 2 of the
  second (`/claude-md-management:revise-claude-md`,
  `/superpowers:brainstorming`). Claude Code's own commands that send a
  prompt take the second shape too, as that function writes them, and
  are recorded as bundled skills: in 2.1.337 these are six,
  `commit-push-pr`, `init`, `insights`, `security-review`,
  `statusline` and `team-onboarding`, which is why a plugin skill of
  the same plain name is taken for one (F16). They were found in the
  binary's strings (`strings -a`, 2026-12-09; found in #42's rounds 2
  and 3) by what marks the kind, not by the order of its keys: each
  object with `type:"prompt"` that also has `source:"builtin"`, its
  name read from the match, whether written there (`name:"init"`),
  listed after other keys (`statusline`'s definition gives
  `description` first), or given by a variable whose value is set
  elsewhere (`name:XVa`, with `XVa="commit-push-pr"`; and
  `security-review`, made by a function that builds such an object
  from its `name` argument). A search for one key order,
  `type:"prompt",name:"<name>"`, found only three of the six. The
  build reads the version then current the same way, and records what
  it finds.
- **A removed skill's name stays in the transcripts.** R5 relies on
  Claude Code keeping a session's transcript, with what was typed in
  it, after a skill or command it used is removed, for the time R5
  gives (30 days by default, any age for a session started or continued
  in the desktop app), so a removed name keeps coming back to the
  check until its sessions go. Evidence: R5's own account of the
  history, from Anthropic's documentation, and T146's finding in #40's
  round 1.

For what the amendment of 2026-12-10 alters (spec 0008, R2):

- **A skill is the files in its folder.** R5 relies on what a session
  reads of a skill coming only from its own folder (its `SKILL.md` and
  the files beside it), so that two copies whose folder hashes match
  give a session the same text whichever one it loads; a plugin's other
  files, such as its hooks, are compared through the plugin's own row,
  as before. That isn't wholly so: superpowers' `brainstorming` skill
  has a script (`scripts/server.cjs`) that reads its plugin's
  `package.json` and `.codex-plugin/plugin.json` from the plugin's root
  (`path.join(__dirname, '../../..')`; read 2026-12-10). So "identical"
  judges the skill's folder only, and files outside it are compared
  only through its plugin's row, which hashes the whole plugin folder
  only for a plugin with hooks (R5); for a plugin without hooks, a
  change outside the skill's folder that doesn't move the plugin's
  version isn't seen. That is a known limit. So is a link: R5 hashes a
  link in the folder by where it points and doesn't follow it, so two
  copies whose links read the same but lead to different files
  outside the folder hash the same (two skill folders `A/x` and `B/x`,
  each holding `ref -> ../outA`, with `A/outA` and `B/outA` holding
  different text, hashed alike on the script's
  `folder_hash`, 2026-12-10), and what a link outside the folder leads
  to isn't compared at all. Evidence, 2026-12-10: the hash R5 takes
  covers every file in the folder but macOS's `.DS_Store`, and each
  link by its own text, not what it points at
  (`scripts/check-claude-setup.py`, `folder_hash`, at c2de604), but as
  built it walks the folder with Python's `os.walk` and no error
  handler, which skips a folder it can't list without a word: on a
  copy of the script's `folder_hash` (Python 3.15.2), a folder whose
  subfolder was at mode 000 hashed differently from the full folder
  with no error, and one whose top was at mode 000 hashed the same as
  an empty folder. So R5 now requires such a folder to stop the check
  (F26), and this reliance holds only once that is built; and Claude
  Code loads a skill from its folder's `SKILL.md` (What it relies on,
  above, "How a command is named").
- **A synced copy has a date of its own.** R1's "Updated" value for a
  synced copy relies on the synced folders' `manifest.json` giving one.
  Evidence, 2026-12-10: the skills folder's manifest gave all 18 skills
  an `updatedAt` (with `skillId`, `name`, `source` and, for the
  account's own, `isOwn`), and the plugins folder's gave all 12 plugins
  an `updatedAt` and a `version`; read with Python's `json`, ids masked.
  Each manifest was an object, the plugins one listing its entries
  under `plugins` and the skills one under `skills`, each entry an
  object, no two with one `name`.
  Each plugin entry's `name` was the plugin's folder name, not the name
  in its `plugin.json`: they matched for 5 of the 12, and the other 7
  folders, `superpowers` and `claude-md-management` among them, are
  named by an id. So an entry is matched to a plugin by its folder.
  Each skill entry's `name` was likewise the skill's folder name, for
  all 18 (read the same way). Nothing shows a manifest in the
  documented layout, straight under `synced/`, so there the rows are
  "none given" (F30).
- **An uploaded skill is synced under two names.** The rule that one
  skill is one qualified name (R5, F28) relies on what Claude Code syncs
  for a skill the account uploaded. Evidence, 2026-12-10: each of the
  three skills marked `isOwn` in the skills folder's manifest was also
  synced as a plugin of its own, `<name>/skills/<name>`, and a SHA-256
  over each copy's files, taken apart from the script, was the same for
  both copies of each.
- **The copies on the maintainer's computer are identical.** The
  decision rests on the four skills used here having identical copies
  in the desktop app and the terminal Claude Code's synced folders.
  Evidence, 2026-12-10: `python3 scripts/check-claude-setup.py --list`
  at c2de604 printed two rows for each of the four, with the same
  folder hash in both (kept, masked, in
  `.claude/state/amend-0002-identical/samples/used-skills-list.txt`);
  and a SHA-256 over each file of `pdf` and of `built-in-browser`, taken
  apart from the script, agreed.

- **The layout of the synced folders.** R5 relies on a Claude Code
  installed apart from the desktop app (2.1.341) keeping what it syncs
  from the account as found on the maintainer's computer: in each of
  `~/.claude/plugins/synced/` and `~/.claude/skills/synced/`, one
  `<id>_<id>` folder and a `.bucket-<id>_<id>` file beside it; inside
  the plugins one, a `.staging` folder, `.last-complete-round`,
  `.marketplaces.json`, `manifest.json`, and 12 plugin folders, each with
  a `<folder>.meta.json` beside it; inside the skills one, a `.staging`
  folder, `.last-complete-round`, `manifest.json` and 18 skill folders,
  each with a `SKILL.md`. Evidence, 2026-12-10: the folders listed and
  counted on the maintainer's computer, ids masked (kept in
  `.claude/state/amend-0002-identical/samples/synced-layout.txt`); every
  one of the 12 `.meta.json` files sat beside a plugin folder of its
  name. Claude Code's documentation (code.claude.com, plugins/loading
  and skills, read 2026-12-07, Design) describes plugins and skills
  straight under `synced/`, so the check reads both. That the account
  folder is named from the account's and the organization's ids is
  inferred from its matching the ids the desktop app's folders use
  (Decisions), not documented.

## Files and documents affected

- New: `vendor/claude/anthropic-skills/pdf/` and
  `vendor/claude/anthropic-skills/claude-api/` (copied),
  `vendor/claude/ANTHROPIC-SKILLS.md`, `docs/claude-code-setup.md`,
  `scripts/check-claude-setup.py` and its tests,
  `scripts/setup-claude-memory.py`.
- Changed: CLAUDE.md (R3, R6), `docs/08-making-changes.md` §1 and §2.3,
  `.gitleaks.toml` and `.github/scan/semgrep-allowed.txt` (R2, the
  copies' exceptions, as the maintainer decides them),
  `docs/README.md`, CHANGELOG.md, and this spec's status line and
  `docs/specs/README.md` (to *implemented*).
- For the later changes (R5, R6, R8): `scripts/check-claude-setup.py`
  and its tests, and `docs/claude-code-setup.md`, built in the pull
  request that builds spec 0005.
- For T98, T99 and T140: `scripts/check-claude-setup.py` and its tests;
  `docs/claude-code-setup.md` (what the usage listing counts, where
  Claude Code's version comes from, and the new list of Claude Code's
  own commands, with the bundled skills listed by name, R1); TODO.md (T98, T99 and T140 removed); and
  CHANGELOG.md. Searched, changed only if they say where the version
  comes from or that typed skills aren't counted: CLAUDE.md,
  `docs/08-making-changes.md` and `docs/README.md`.
- For T146 and T151: `scripts/check-claude-setup.py` and its tests;
  `docs/claude-code-setup.md` (the new removed table, a removed one's
  descriptive row marked removed, the own-commands list's description,
  how a typed name is told apart and each new difference cleared, R1,
  R6); TODO.md (T146 and T151 removed); and CHANGELOG.md.
  T148's correction changes only this spec.
- For the amendment of 2026-12-10 (identical copies, and the folder
  hash's unlistable folders): `scripts/check-claude-setup.py` (its
  comparison, its folder hash, and the "Updated" value of a synced row)
  and its tests; `docs/claude-code-setup.md` (the table of used skills,
  a row for each place with its date, and how a used skill found in
  more than one place is cleared, R1, R6); TODO.md (T169, the build of
  this amendment, removed); and CHANGELOG.md.
  Searched, changed only if they state the old rule: CLAUDE.md,
  `docs/this-repository.md` and `docs/lessons-evidence.md`.
- For the synced folders' layout (built in the pull request of T165,
  ahead of this text): `scripts/check-claude-setup.py` and its tests;
  `docs/claude-code-setup.md` (rows for the synced plugins and skills,
  where each is installed, and its account of the folders); TODO.md
  (T165 removed); CHANGELOG.md.
- Searched, changed only if they describe Claude Code sessions or what
  the security scan reads: README.md, `.claude/skills/SENIORGATE.md`
  (ours, not a copy), `docs/reviewing/`, `.github/scan/README.md`.

## Test plan

- R2: each copied file's blob SHA checked against its record and the
  public repository; the security scan's result on the copies.
- R4: a new session in this checkout, as R4's check says.
- R5: the tests, each checked by exit code and message, the failing cases
  seen to fail for their own reason; the script on the maintainer's
  computer. For T146 and T151, the same, in the pull request that
  builds them. For T98 and T99, the same, in the pull request that builds
  each.
- R1, R5: a search of the document and the script's output for the
  maintainer's user name, any email address and the app's account
  identifiers R1 names.

## Rollout and rollback

No site publish, no AWS, no setting changed in the repository. R4's local
settings take effect in the next session started in the checkout, once
the folder is trusted. Undone by reverting the pull request and removing
the `autoMemoryDirectory` line from the local settings file; the memory
notes are still in the old folder until the maintainer OKs removing them
(R4), which can't be undone.

## Open questions

None.

## Follow-ups

- T86: check the copies in GitHub Actions.
- T88: check the copies for newer upstream versions.
- T93: run the tests of `scripts/` in GitHub Actions.
