#!/usr/bin/env python3
"""Fill a brief template from its arguments (spec 0014, R8).

    python3 -I scripts/fill-brief.py <template> <output>
        [--value <name>=<text>]... [--value-file <name>=<path>]... [--keep <block>]...

The template is a file in `docs/reviewing/` or `docs/sessions/` of the
checkout the session works in (its worktree, or the main checkout), found
from the current folder. It begins with a leading comment, `<!-- ... -->`,
that lists each of its names once with what it is to hold; the script drops
that comment. In the rest:

- `{{<name>}}` is a placeholder, `<name>` being lower-case letters, digits
  and `-`. Every one the output keeps must be given a value, with `--value
  <name>=<text>` (an empty value only as `--value <name>=`) or `--value-file
  <name>=<path>`, whose text is used with its trailing newlines taken off.
  A pull request's own text (a yardstick, the facts given) is written fresh
  in its state folder and given with `--value-file`.
- `{{> <file> <heading>}}`, on a line of its own, is replaced, before any
  value is put in, by the body of the `## <heading>` section (up to the
  next `## ` heading) of `<file>`, a template in the same folder.
- `{{#<name>}}` ... `{{/<name>}}` is a block, kept when `--keep <name>` is
  given and dropped otherwise. A marker alone on its line takes its line
  with it. A placeholder inside a block kept must be given a value; one
  only inside blocks dropped must not be.

Each value is put in place of every `{{<name>}}` for its name in one pass,
so a value holding `{{` is left as it is. The output is a new file under
the state root beside the main checkout (spec 0013, R4) or under the main
checkout's `.claude/state/`.

Exit status: 0 written; 1 refused, saying why, and nothing written (a name
given that the template doesn't hold, or holds only in blocks dropped; a
name the output keeps with no value; a name given twice; a value file
missing or unreadable; an output that exists already or lies elsewhere; a
`--keep` naming no block; a `{{>` line naming a file or heading that isn't
there; a template elsewhere or without its leading comment; a `{{` that
isn't one of the forms above); 2 couldn't look (not in a git checkout, or
anything unexpected, naming only the error's type). The home folder is
written as `~` in every message.
"""

import argparse
import importlib.util
import re
import sys
from pathlib import Path

NAME = r"[a-z0-9-]+"
PLACEHOLDER = re.compile(r"\{\{(" + NAME + r")\}\}")
INCLUDE = re.compile(r"^\{\{> (\S+) (.+?)\}\}[ \t]*$", re.M)
LINE_MARKER = re.compile(r"^[ \t]*(\{\{[#/]" + NAME + r"\}\})[ \t]*\n", re.M)
# Innermost first: a block whose body holds no other block's start.
BLOCK = re.compile(r"\{\{#(" + NAME + r")\}\}((?:(?!\{\{#).)*?)\{\{/\1\}\}", re.S)
TEMPLATE_FOLDERS = (("docs", "reviewing"), ("docs", "sessions"))


class CantLook(Exception):
    """The script couldn't look: exit 2."""


class Refused(Exception):
    """The script refuses: exit 1, nothing written."""


def load_pr_state():
    path = Path(__file__).resolve().parent / "pr-state.py"
    spec = importlib.util.spec_from_file_location("pr_state", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PR_STATE = load_pr_state()
shown = PR_STATE.shown


def checkout_top(cwd: Path) -> Path:
    """The checkout the session works in: its worktree, or the main checkout."""
    result = PR_STATE.git("rev-parse", "--show-toplevel", cwd=cwd)
    if result.returncode != 0 or not result.stdout.strip():
        raise CantLook("not in a git checkout")
    return Path(result.stdout.strip()).resolve()


def template_path(raw: str, cwd: Path) -> Path:
    top = checkout_top(cwd)
    path = (cwd / raw).resolve()
    if not any(path.parent == top.joinpath(*folder) for folder in TEMPLATE_FOLDERS):
        raise Refused(f"{shown(raw)}: not a template in docs/reviewing/ or docs/sessions/ "
                      f"of the checkout at {shown(top)}")
    if not path.is_file():
        raise Refused(f"{shown(raw)}: no such template")
    return path


def split_comment(text: str, name: str) -> str:
    """The template's text after its leading comment, which must be there."""
    if not text.startswith("<!--"):
        raise Refused(f"{name}: no leading comment (the template must begin with `<!--`)")
    end = text.find("-->")
    if end < 0:
        raise Refused(f"{name}: its leading comment is never closed (`-->`)")
    return text[end + 3:].lstrip("\n")


def section(folder: Path, file: str, heading: str) -> str:
    """The body of `## <heading>` in a template beside the one being filled."""
    if "/" in file or file in (".", ".."):
        raise Refused(f"{{{{> {file} {heading}}}}}: names a file outside the template's folder")
    path = folder / file
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        raise Refused(f"{{{{> {file} {heading}}}}}: no file {file} beside the template") from None
    try:
        start = lines.index(f"## {heading}")
    except ValueError:
        raise Refused(f"{{{{> {file} {heading}}}}}: {file} has no section `## {heading}`") from None
    body = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        body.append(line)
    return "\n".join(body).strip("\n")


def expand_includes(text: str, folder: Path) -> str:
    text = INCLUDE.sub(lambda m: section(folder, m.group(1), m.group(2)), text)
    if "{{>" in text:
        raise Refused("a `{{>` line not in the form `{{> <file> <heading>}}` on a line of its own, "
                      "or one brought in by another")
    return text


def check_syntax(text: str) -> None:
    """Every `{{` is a placeholder, a block marker or (already gone) an include (F10)."""
    stripped = re.sub(r"\{\{[#/]?" + NAME + r"\}\}", "", text)
    if "{{" in stripped or "}}" in stripped:
        line = next(n for n, l in enumerate(stripped.splitlines(), 1) if "{{" in l or "}}" in l)
        raise Refused(f"the template holds a `{{{{` or `}}}}` that isn't a placeholder or a block "
                      f"marker (near line {line} of its body)")


def apply_blocks(text: str, keep: set[str]) -> tuple[str, set[str]]:
    """The text with each block kept or dropped, and the names of the blocks."""
    text = LINE_MARKER.sub(r"\1", text)
    blocks: set[str] = set()

    def one(match: re.Match) -> str:
        blocks.add(match.group(1))
        return match.group(2) if match.group(1) in keep else ""

    while True:
        text, count = BLOCK.subn(one, text)
        if not count:
            break
    if re.search(r"\{\{[#/]" + NAME + r"\}\}", text):
        raise Refused("the template has a block marker without its other half")
    return text, blocks


def read_values(pairs_text: list[str], pairs_file: list[str], cwd: Path) -> dict[str, str]:
    values: dict[str, str] = {}

    def add(pair: str, option: str) -> tuple[str, str]:
        name, sep, rest = pair.partition("=")
        if not sep:
            raise Refused(f"{option} {shown(pair)}: not in the form <name>=...")
        if name in values:
            raise Refused(f"{name}: given twice")
        return name, rest

    for pair in pairs_text:
        name, text = add(pair, "--value")
        values[name] = text
    for pair in pairs_file:
        name, raw = add(pair, "--value-file")
        try:
            values[name] = (cwd / raw).read_text(encoding="utf-8").rstrip("\n")
        except (OSError, UnicodeDecodeError) as error:
            raise Refused(f"--value-file {name}={shown(raw)}: can't read it "
                          f"({type(error).__name__})") from None
        if not values[name].strip():
            # A file that came out empty (a write that failed or went elsewhere)
            # would fill a brief with nothing; an empty value is given only
            # as --value <name>= (spec 0014, R8).
            raise Refused(f"--value-file {name}={shown(raw)}: the file is empty; give an empty "
                          f"value only as --value {name}=")
    return values


def output_path(raw: str, cwd: Path) -> Path:
    main = PR_STATE.main_checkout(cwd).resolve()
    allowed = (PR_STATE.state_root_path(main).resolve(), (main / ".claude" / "state").resolve())
    path = (cwd / raw).resolve()
    if not any(path.is_relative_to(place) and path != place for place in allowed):
        raise Refused(f"{shown(raw)}: the output must be under the state root "
                      f"({shown(allowed[0])}) or the main checkout's .claude/state/")
    if path.exists() or path.is_symlink():
        raise Refused(f"{shown(raw)}: exists already (each round gets a fresh brief)")
    return path


def fill(a: argparse.Namespace, cwd: Path) -> Path:
    template = template_path(a.template, cwd)
    output = output_path(a.output, cwd)
    text = split_comment(template.read_text(encoding="utf-8"), template.name)
    text = expand_includes(text, template.parent)
    check_syntax(text)
    all_names = set(PLACEHOLDER.findall(text))
    keep = set(a.keep)
    if len(keep) != len(a.keep):
        raise Refused("a --keep given twice")
    text, blocks = apply_blocks(text, keep)
    if keep - blocks:
        raise Refused(f"--keep {min(keep - blocks)}: the template has no block of that name")
    values = read_values(a.value, a.value_file, cwd)
    kept_names = set(PLACEHOLDER.findall(text))
    for name in sorted(values):
        if name not in all_names:
            raise Refused(f"{name}: the template holds no such name")
        if name not in kept_names:
            raise Refused(f"{name}: only in a block dropped; give no value for it, or --keep its block")
    missing = sorted(kept_names - set(values))
    if missing:
        raise Refused("no value given for " + ", ".join(missing))
    filled = PLACEHOLDER.sub(lambda m: values[m.group(1)], text)
    try:
        with open(output, "x", encoding="utf-8") as handle:
            handle.write(filled)
    except FileExistsError:
        raise Refused(f"{shown(a.output)}: exists already (each round gets a fresh brief)") from None
    except OSError as error:
        raise CantLook(f"can't write {shown(a.output)} ({type(error).__name__})") from None
    return output


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(description="Fill a brief template (spec 0014, R8).")
    top.add_argument("template")
    top.add_argument("output")
    top.add_argument("--value", action="append", default=[], metavar="NAME=TEXT")
    top.add_argument("--value-file", action="append", default=[], metavar="NAME=PATH")
    top.add_argument("--keep", action="append", default=[], metavar="BLOCK")
    return top


def main() -> int:
    arguments = parser().parse_args()
    try:
        output = fill(arguments, Path.cwd())
    except Refused as error:
        print(f"refused: {shown(error)}", file=sys.stderr)
        return 1
    except (CantLook, PR_STATE.CantLook) as error:
        print(f"can't look: {shown(error)}", file=sys.stderr)
        return 2
    except Exception as error:  # any other failure means the script didn't look
        print(f"can't look: the script failed unexpectedly ({type(error).__name__})", file=sys.stderr)
        return 2
    print(f"wrote {shown(output)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
