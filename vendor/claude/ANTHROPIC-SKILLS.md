# Anthropic's skills, as pinned here

This folder holds reference copies of skills from Anthropic's public skills
repository. They are kept to read, not to run, and Claude Code doesn't load
them: they are outside `.claude/`. Why we keep them, and how, is in
[spec 0002](../../docs/specs/SPEC-0002-record-and-copy-what-claude-code-uses.md)
(R2) and [ADR 0005](../../docs/decisions/ADR-0005-record-and-copy-what-claude-code-uses.md);
what each is used for is in
[docs/claude-code-setup.md](../../docs/claude-code-setup.md).

This file is the record of the current pin.

- **Source:** <https://github.com/anthropics/skills>
- **Commit:** `c82f95bc9d46711013adb11f692bcd915f559ce0` (2026-12-04)
- **Licence:** Apache 2.0, in each skill's own `LICENSE.txt`, copied
  unchanged.

| Copied from | Copied to | Git blob SHA |
| --- | --- | --- |
| `skills/pdf/FORMS.md` | `anthropic-skills/pdf/FORMS.md` | `13493857340a31c41970faf407327b57b0aac8e1` |
| `skills/pdf/LICENSE.txt` | `anthropic-skills/pdf/LICENSE.txt` | `7a4a3ea2424c09fbe48d455aed1eaa94d9124835` |
| `skills/pdf/REFERENCE.md` | `anthropic-skills/pdf/REFERENCE.md` | `7748e376a0f174cb36738599268c30227ebe1f3c` |
| `skills/pdf/SKILL.md` | `anthropic-skills/pdf/SKILL.md` | `9f606f1cd68dcab9dabb75b548e90c1de028b8a2` |
| `skills/pdf/scripts/check_bounding_boxes.py` | `anthropic-skills/pdf/scripts/check_bounding_boxes.py` | `2cc5e348f359b7aa7179e6a26772dacfdbbeba53` |
| `skills/pdf/scripts/check_fillable_fields.py` | `anthropic-skills/pdf/scripts/check_fillable_fields.py` | `36dfb9513e2f54e051820b58c3cdd1f09bc6ff37` |
| `skills/pdf/scripts/convert_pdf_to_images.py` | `anthropic-skills/pdf/scripts/convert_pdf_to_images.py` | `7939cef56c1220dd9dd0d04ec9594b2fe089ee74` |
| `skills/pdf/scripts/create_validation_image.py` | `anthropic-skills/pdf/scripts/create_validation_image.py` | `10eadd8124b1f94f9b1a78708c2d947a3f6773e7` |
| `skills/pdf/scripts/extract_form_field_info.py` | `anthropic-skills/pdf/scripts/extract_form_field_info.py` | `64cd4703a4af80bf6abe16f4c3065d8abd55d173` |
| `skills/pdf/scripts/extract_form_structure.py` | `anthropic-skills/pdf/scripts/extract_form_structure.py` | `f219e7d5b5e30616b2259abb924253afd0240aee` |
| `skills/pdf/scripts/fill_fillable_fields.py` | `anthropic-skills/pdf/scripts/fill_fillable_fields.py` | `51c2600f3895723cac15ec3ffcd8a482e42f95d7` |
| `skills/pdf/scripts/fill_pdf_form_with_annotations.py` | `anthropic-skills/pdf/scripts/fill_pdf_form_with_annotations.py` | `b430069fd016cff11560d0f2b95c63074736e5e4` |

Not copied yet: `skills/claude-api/`, which spec 0002 also names; it comes
in a pull request of its own (TODO.md, T95).

## Rules for these files

- **Third-party text, kept exactly as published.** The copies are not edited
  here, and they are outside CLAUDE.md's "Keeping the documents right" and
  the standard's list of things to fix elsewhere. A problem found in one goes
  to TODO.md, for the next pin or for its author.
- **A finding by the secrets check, Security scan or Lint** is never
  settled by editing a copy. The maintainer decides each, and a false
  result, or a true one in code this repository never runs, gets an
  exception keyed to the file and what was matched, in `.gitleaks.toml`,
  `.github/scan/semgrep-allowed.txt` or `.github/scan/eslint-allowed.txt`
  (spec 0002, R2; spec 0016, R4).
- **A new copy or a new pin** is a pull request of its own that builds
  against spec 0002's R2: it reads the new or changed files in full, copies
  them from the new commit, and updates this file's commit and SHAs.
- **Checking a copy:** each file's `git hash-object` must equal its SHA
  above. `scripts/check-claude-setup.py` checks this on the maintainer's
  computer; a check in CI is TODO.md, T86, and checking for new upstream
  versions is T88.
