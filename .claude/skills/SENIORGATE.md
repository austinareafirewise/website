# SeniorGate's skills, as pinned here

This folder holds a copy of four Claude Code skills from SeniorGate, by
Mohamed Elsaka, under the MIT licence in [LICENSE](LICENSE). Claude Code
loads every skill in `.claude/skills/` in each session in this repository.
Why we use them, and how, is in
[ADR 0004](../../docs/decisions/ADR-0004-use-seniorgate-skills-with-review-cap.md)
and [spec 0001](../../docs/specs/SPEC-0001-spec-driven-development.md) (R11,
R12, R18).

This file is the record of the current pin. The first pin is also recorded
in spec 0001, R12.

- **Source:** <https://github.com/moelsaka01/seniorgate>
- **Commit:** `acdba327a9ee78f08613e5b2a18e38ddf8a7b62c` (skills version
  0.4.0)
- **Licence:** MIT, copied unchanged from the repository's `LICENSE`.

| Copied from | Copied to | Git blob SHA |
| --- | --- | --- |
| `dist/claude-plugin/skills/seniorgate-core/SKILL.md` | `seniorgate-core/SKILL.md` | `b1e6263fba263a3e02fa08a0f6a24790c5580fe1` |
| `dist/claude-plugin/skills/seniorgate-backend/SKILL.md` | `seniorgate-backend/SKILL.md` | `23dddf9f8d87281916d5898cbb9a74ed1a809ab9` |
| `dist/claude-plugin/skills/seniorgate-devops/SKILL.md` | `seniorgate-devops/SKILL.md` | `4cd29c619e922ee0ac1b11a73d2c2a9f177dfb79` |
| `dist/claude-plugin/skills/seniorgate-data-engineer/SKILL.md` | `seniorgate-data-engineer/SKILL.md` | `43ea6e45e804ef7f3abe79e75c0fdc979a635a45` |
| `LICENSE` | `LICENSE` | `12eef9da780750b41ae62c986e30b7cd343a7e51` |

Not copied: SeniorGate's hooks (`dist/claude-plugin/hooks/`), its gate
script (`seniorgate-core/checks/sg_check.py`) and its benchmark. No
third-party code from SeniorGate runs here.

## Rules for these files

- **Third-party text, kept exactly as published.** The copies are not edited
  here, and they are outside CLAUDE.md's "Keeping the documents right" and
  the standard's list of things to fix elsewhere. A problem found in one goes
  to TODO.md, for the next pin or for SeniorGate's author.
- **CLAUDE.md wins** wherever these skills differ from it, except where an
  accepted ADR adopts SeniorGate's rule (ADR 0004: the review cap of five
  findings and leaving out nits). `seniorgate-core`'s optional gate step
  doesn't apply: its script isn't copied.
- **A new pin** is a pull request of its own. It reads the changed skill
  text in full, copies the files from the new commit, and updates this file's
  commit and SHAs in the same pull request. Spec 0001's table stays as the
  record of the first pin.
- **Checking a copy:** each file's `git hash-object` must equal its SHA
  above. `scripts/check-claude-setup.py` checks this on the maintainer's
  computer at the start of every pull request (spec 0002, R5; see
  `docs/claude-code-setup.md`). Checking it in CI is TODO.md, T86; until
  then, a change to these files on a branch is also caught by reading its
  diff in review. Checking for new upstream versions is T88.
