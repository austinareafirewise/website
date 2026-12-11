#!/usr/bin/env python3
"""Assemble a pull request's CHANGELOG.md and TODO.md fragments, and check them.

    python3 scripts/fragments.py assemble          # take out, then apply every fragment, and commit
    python3 scripts/fragments.py take-out          # take out the last assembly alone, and commit
    python3 scripts/fragments.py drop <commit>     # reset to before a commit, listing what to make again
    python3 scripts/fragments.py verify [<rev>]    # fail if git tracks a file under changes/ at <rev>
    python3 scripts/fragments.py approval-check <approved-sha> <new-sha>

Spec 0013, R6, R7, R14, F30 and F31. A pull request writes its changelog entry and
its TODO.md rows as fragments in `changes/<branch description>/`:

- `changelog.md`: a `## <YYYY-MM-DD>` line, the date the entry was
  written, then the entry as it will stand in CHANGELOG.md (a list item
  starting `- `, with no blank line inside it);
- `todo.md`: one line for each row, each a whole TODO.md table row after
  a word saying what to do with it: `add: | T<n> | ... |` for a new row;
  `found: | T<n> | ... |` followed by `to: | T<n> | ... |` for a changed
  row, as `main` has it and as it is to be; and
  `remove: | T<n> | ... |` for a removed row, as `main` has it (never
  as an earlier assembly left it: a row an earlier fragment added is
  changed by another `add:` line);
  and `withdraw: T<n>` to cancel every earlier fragment on the branch
  for that ID. Blank lines are allowed; nothing else is.

`assemble` runs only on a branch up to date with `origin/main`, fetched
first. It takes out what the branch's last assembly put in, unless a
take-out committed alone came after it, then applies all the branch's
fragments (those in `changes/` and those of every earlier assembly, a
later fragment for the same entry or row taking the place of an earlier
one, and a withdrawn row cancelling every earlier one for its ID), sorts
TODO.md's table by its stated order, removes `changes/`, and commits
CHANGELOG.md, TODO.md and `changes/` alone, with the subject "Assembly of
fragments", by which later runs find it. `take-out` does the take-out
alone, with the subject "Take-out of assembled fragments", before `main`
is merged into the branch. Both need a clean working tree, refuse on
`main` or a detached head, and refuse, naming the entry or row, a
fragment they can't apply or an assembly that isn't as it was left. Both
refuse a commit with either subject that isn't as the script made it (a
merge, or one that touches other files: F30).

Every refusal that a hand change causes is cleared by `drop <commit>`:
given the commit the refusal names, or the commit that changed by hand
what the script wrote, it checks that the commit is on the branch's
first-parent history since it left `main` and that nothing is
uncommitted, prints that commit and every later one that is neither the
script's own nor a merge of `main`, and resets the branch to the
commit's first parent. The session then makes again what is still
wanted, takes out if the branch holds an assembly, merges `main`,
assembles, and force-pushes with the maintainer's OK if it was pushed.

`verify` fails when git tracks any file under `changes/` at the commit
named (the merge check runs it). `approval-check` compares, for every file
the pull request changes against `main` (`git diff <merge base> <head>`),
the lines it adds and removes, each as a sorted list without `## <date>`
heading lines or blank lines, at the approved head and at the new one.

Exit status, for every command: 0 done or passed; 1 refused or found a
difference, with a message naming what; 2 couldn't look, naming only the
kind of error. Messages name files by their path in the repository.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

CHANGES = "changes"
ASSEMBLY_SUBJECT = "Assembly of fragments"
TAKE_OUT_SUBJECT = "Take-out of assembled fragments"
MAIN = "origin/main"
IMPORTANCE = {"High": 0, "Medium": 1, "Low": 2}
DIFFICULTY = {"Easy": 0, "Medium": 1, "Hard": 2}
DATE_HEADING = re.compile(r"^## (\d{4}-\d{2}-\d{2})$")
ID_CELL = re.compile(r"^T(\d+)$")
ANY_ID = re.compile(r"(?<![A-Za-z0-9_])T(\d+)(?!\d)")
CELL_SPLIT = re.compile(r"(?<!\\)\|")
COLUMNS = 7  # ID, Item, From, Importance, Difficulty, Needs, Depends on
# Git's output read by this script must not depend on the user's settings.
GIT = ["git", "-c", "color.ui=never", "-c", "core.quotePath=false", "-c", "diff.external="]


class Refused(Exception):
    """Exit 1: the script refuses, or found a difference; the message says what."""


class CantLook(Exception):
    """Exit 2: the script couldn't look; the message names only the kind of error."""


# ---------------------------------------------------------------- git


def git(top: Path, *args: str, ok: tuple[int, ...] = (0,)) -> subprocess.CompletedProcess:
    result = subprocess.run([*GIT, *args], cwd=top, capture_output=True, text=True, check=False)
    if result.returncode not in ok:
        raise CantLook(f"git {args[0]} failed (exit {result.returncode})")
    return result


def toplevel() -> Path:
    result = subprocess.run([*GIT, "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise CantLook("not in a git checkout")
    return Path(result.stdout.strip())


def resolve(top: Path, rev: str) -> str:
    result = git(top, "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}", ok=(0, 1))
    if result.returncode != 0:
        raise CantLook(f"no commit named {rev!r}")
    return result.stdout.strip()


def show(top: Path, rev: str, path: str) -> str:
    return git(top, "show", f"{rev}:{path}").stdout


def fetch(top: Path) -> None:
    git(top, "fetch", "--quiet", "origin")
    resolve(top, MAIN)


def ready_to_commit(top: Path) -> None:
    """Refuse on `main`, a detached head, or a working tree with changes."""
    branch = git(top, "symbolic-ref", "--quiet", "--short", "HEAD", ok=(0, 1))
    if branch.returncode != 0:
        raise Refused("refused: HEAD is detached; check out the pull request's branch")
    if branch.stdout.strip() == "main":
        raise Refused("refused: this is main; fragments are assembled on a pull request's branch")
    if git(top, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        raise Refused("refused: the working tree has uncommitted changes; commit them first")
    if git(top, "status", "--porcelain", "--untracked-files=all", "--", CHANGES).stdout.strip():
        raise Refused(f"refused: {CHANGES}/ holds files git doesn't track; add and commit them first")


# ---------------------------------------------------------------- TODO.md's table


def cells(line: str) -> list[str]:
    parts = CELL_SPLIT.split(line)
    if len(parts) < 3 or parts[0].strip() or parts[-1].strip():
        raise Refused(f"refused: not a table row: {line[:40]!r}")
    return [part.strip() for part in parts[1:-1]]


def row_id(line: str) -> int:
    row = cells(line)
    match = ID_CELL.match(row[0])
    if len(row) != COLUMNS or not match:
        raise Refused(f"refused: a row needs {COLUMNS} cells and an ID such as T12: {line[:40]!r}")
    return int(match.group(1))


@dataclass
class Table:
    before: list[str]
    rows: list[str]
    after: list[str]

    def text(self) -> str:
        return "\n".join([*self.before, *self.rows, *self.after])

    def find(self, number: int) -> int | None:
        for index, line in enumerate(self.rows):
            if row_id(line) == number:
                return index
        return None


def parse_todo(text: str) -> Table:
    lines = text.split("\n")
    for index, line in enumerate(lines[:-1]):
        if line.startswith("| ID |") and lines[index + 1].startswith("| ---"):
            start = index + 2
            end = start
            while end < len(lines) and lines[end].startswith("|"):
                end += 1
            table = Table(lines[:start], lines[start:end], lines[end:])
            for row in table.rows:
                row_id(row)
            return table
    raise Refused("refused: TODO.md has no table starting with '| ID |'")


def sort_rows(rows: list[str]) -> list[str]:
    """TODO.md's stated order: importance, then items depending on it directly
    (more first), then difficulty, then ID."""
    depended: dict[int, int] = {}
    parsed = []
    for line in rows:
        row = cells(line)
        number = row_id(line)
        for other in {int(n) for n in re.findall(r"T(\d+)", row[6])} - {number}:
            depended[other] = depended.get(other, 0) + 1
        if row[3] not in IMPORTANCE or row[4] not in DIFFICULTY:
            raise Refused(f"refused: T{number} has an importance or difficulty the order doesn't know")
        parsed.append((number, row, line))
    parsed.sort(key=lambda p: (IMPORTANCE[p[1][3]], -depended.get(p[0], 0), DIFFICULTY[p[1][4]], p[0]))
    return [line for _, _, line in parsed]


# ---------------------------------------------------------------- CHANGELOG.md's entries


def headings(lines: list[str]) -> list[tuple[int, str]]:
    return [(i, m.group(1)) for i, line in enumerate(lines) if (m := DATE_HEADING.match(line))]


def insert_entry(text: str, date: str, entry: list[str]) -> str:
    """The entry at the top of its date's list, adding the date's heading, in
    date order, when CHANGELOG.md has none."""
    lines = text.split("\n")
    found = headings(lines)
    for index, day in found:
        if day == date:
            if lines[index + 1] != "":
                raise Refused(f"refused: CHANGELOG.md's heading for {date} isn't followed by a blank line")
            lines[index + 2:index + 2] = [*entry, ""]
            return "\n".join(lines)
    for index, day in found:
        if day < date:
            lines[index:index] = [f"## {date}", "", *entry, ""]
            return "\n".join(lines)
    body = lines[:-1] if lines and lines[-1] == "" else lines
    if body and body[-1] != "":
        body.append("")
    return "\n".join([*body, f"## {date}", "", *entry, ""])


def remove_entry(text: str, date: str, entry: list[str]) -> str:
    """Undo insert_entry: the entry, and its date's heading when nothing is
    left under it. Refuse when the entry isn't there as it was put in."""
    lines = text.split("\n")
    marks = headings(lines)
    for position, (index, day) in enumerate(marks):
        if day != date:
            continue
        end = marks[position + 1][0] if position + 1 < len(marks) else len(lines)
        for start in range(index + 1, end - len(entry) + 1):
            if lines[start:start + len(entry)] == entry and lines[start - 1] == "":
                del lines[start:start + len(entry)]
                if start < len(lines) - 1 and lines[start] == "":
                    del lines[start]
                elif lines[start - 1] == "" and start - 1 > index:
                    del lines[start - 1]
                tail = next((i for i, _ in headings(lines) if i > index), len(lines))
                if all(line == "" for line in lines[index + 1:tail]):
                    del lines[index]
                    if index < len(lines) - 1 and lines[index] == "":
                        del lines[index]
                    elif index > 0 and lines[index - 1] == "":
                        del lines[index - 1]
                return "\n".join(lines)
    raise Refused(f"refused: the assembled changelog entry dated {date} isn't in CHANGELOG.md as the "
                  "assembly left it (edited by hand?); " + drop_hint())


# ---------------------------------------------------------------- fragments


@dataclass
class Fragments:
    entry: tuple[str, list[str]] | None = None
    rows: dict[int, tuple[str, str, str]] = field(default_factory=dict)  # number -> (kind, found, to)
    where: dict[int, str] = field(default_factory=dict)  # number -> the fragment file it came from
    named: set[int] = field(default_factory=set)  # every ID a fragment so far has named
    earlier_to: dict[int, set[str]] = field(default_factory=dict)  # number -> rows earlier fragments gave as `to`

    def update(self, later: Fragments, assembled: bool) -> None:
        """A later fragment takes an earlier one's place; a withdrawn row
        cancels every earlier fragment for its ID (F31: refuse one that
        cancels nothing)."""
        if later.entry is not None:
            self.entry = later.entry
        for number, (kind, found, to) in later.rows.items():
            if kind == "withdraw":
                if number not in self.named:
                    raise Refused(f"refused: {later.where[number]} withdraws T{number}, which no earlier fragment "
                                  "on the branch names; fix or delete that fragment")
                self.rows.pop(number, None)
                self.where.pop(number, None)
            else:
                if number in self.rows and self.rows[number][2]:
                    self.earlier_to.setdefault(number, set()).add(self.rows[number][2])
                self.rows[number] = (kind, found, to)
                self.where[number] = ("assembled" if assembled else "changes") + ":" + later.where[number]
            self.named.add(number)

    def empty(self) -> bool:
        return self.entry is None and not self.rows


def parse_changelog_fragment(text: str, where: str) -> tuple[str, list[str]]:
    lines = text.split("\n")
    while lines and lines[-1].strip() == "":
        lines.pop()
    while lines and lines[0].strip() == "":
        lines.pop(0)
    match = DATE_HEADING.match(lines[0]) if lines else None
    if not match:
        raise Refused(f"refused: {where} must start with a line '## <YYYY-MM-DD>'")
    entry = lines[1:]
    while entry and entry[0].strip() == "":
        entry.pop(0)
    if not entry or not entry[0].startswith("- "):
        raise Refused(f"refused: {where} must hold one entry, starting '- ', after its date")
    if any(line.strip() == "" or DATE_HEADING.match(line) for line in entry):
        raise Refused(f"refused: {where}'s entry must have no blank line and no heading inside it")
    return match.group(1), entry


WITHDRAW = re.compile(r"^withdraw: T(\d+)$")


def parse_todo_fragment(text: str, where: str) -> dict[int, tuple[str, str, str]]:
    rows: dict[int, tuple[str, str, str]] = {}
    lines = [line for line in text.split("\n") if line.strip() != ""]
    position = 0
    while position < len(lines):
        line = lines[position]
        word, _, row = line.partition(": ")
        withdrawn = WITHDRAW.match(line.strip())
        if withdrawn:
            number = int(withdrawn.group(1))
            if number in rows:
                raise Refused(f"refused: {where} names T{number} more than once")
            rows[number] = ("withdraw", "", "")
            position += 1
            continue
        if word in ("add", "remove"):
            kind, found, to = word, (row if word == "remove" else ""), (row if word == "add" else "")
            position += 1
        elif word == "found" and position + 1 < len(lines) and lines[position + 1].startswith("to: "):
            kind, found, to = "change", row, lines[position + 1][len("to: "):]
            if row_id(found) != row_id(to):
                raise Refused(f"refused: {where}: a 'found:' row and its 'to:' row must have the same ID")
            position += 2
        else:
            raise Refused(f"refused: {where}: can't read this line (lines start 'add: ', 'found: ' "
                          f"then 'to: ', 'remove: ', or 'withdraw: T<n>'): {line[:40]!r}")
        number = row_id(found or to)
        if number in rows:
            raise Refused(f"refused: {where} names T{number} more than once")
        rows[number] = (kind, found, to)
    return rows


def fragments_at(top: Path, rev: str) -> Fragments:
    """The fragments in `changes/` at a commit."""
    listing = git(top, "ls-tree", "-r", "-z", "--name-only", rev, "--", f"{CHANGES}/").stdout
    paths = [p for p in listing.split("\0") if p]
    folders = {p.split("/")[1] for p in paths if p.count("/") >= 2}
    result = Fragments()
    if not paths:
        return result
    if len(folders) != 1 or any(p.count("/") != 2 for p in paths):
        raise Refused(f"refused: {CHANGES}/ must hold one folder, the branch's own, with files directly in it")
    for path in paths:
        name = path.rsplit("/", 1)[1]
        text = show(top, rev, path)
        if name == "changelog.md":
            result.entry = parse_changelog_fragment(text, path)
        elif name == "todo.md":
            result.rows = parse_todo_fragment(text, path)
            result.where = {number: path for number in result.rows}
        else:
            raise Refused(f"refused: {path}: a fragment is changelog.md or todo.md")
    return result


@dataclass
class History:
    sources: list[str]          # assembly commits, oldest first
    last_take_out: str | None   # the latest assembly or take-out committed alone
    last_is_assembly: bool


@dataclass
class Commit:
    sha: str
    parents: list[str]
    subject: str
    kind: str | None  # "assembly", "take-out", "not-as-made" (F30), or None


def drop_hint(sha: str | None = None) -> str:
    if sha:
        return f"clear it with: python3 scripts/fragments.py drop {sha[:12]}"
    return ("clear it with: python3 scripts/fragments.py drop <commit>, naming the commit that changed "
            "by hand what the script wrote (a take-out reverted, an assembled entry or row edited)")


def kind_of(top: Path, sha: str, parents: list[str], subject: str) -> str | None:
    """F30: a commit is the script's only when its whole subject is one of the
    fixed ones, it has one parent, and it touches only the files that kind may."""
    if subject not in (ASSEMBLY_SUBJECT, TAKE_OUT_SUBJECT):
        return None
    if len(parents) != 1:
        return "not-as-made"
    names = [n for n in git(top, "diff", "--name-only", "-z", "--no-renames", parents[0], sha).stdout.split("\0")
             if n]
    for name in names:
        if name in ("CHANGELOG.md", "TODO.md"):
            continue
        if subject == ASSEMBLY_SUBJECT and name.startswith(f"{CHANGES}/"):
            continue
        return "not-as-made"
    return "assembly" if subject == ASSEMBLY_SUBJECT else "take-out"


def walk(top: Path) -> list[Commit]:
    """The branch's first-parent history since it left main, oldest first."""
    listing = git(top, "log", "--first-parent", "--reverse", "--format=%H%x00%P%x00%s%x1e",
                  f"{MAIN}..HEAD").stdout
    commits = []
    for record in listing.split("\x1e"):
        record = record.strip("\n")
        if not record:
            continue
        sha, parents, subject = record.split("\0")
        parent_list = parents.split()
        commits.append(Commit(sha, parent_list, subject, kind_of(top, sha, parent_list, subject)))
    return commits


def history(top: Path) -> History:
    """The branch's assembly commits and its last take-out, on its first-parent
    history since it left main; refuses a commit with either fixed subject
    that isn't as the script made it (F30)."""
    sources: list[str] = []
    last, last_is_assembly = None, False
    for commit in walk(top):
        if commit.kind == "not-as-made":
            raise Refused(f"refused: {commit.sha[:12]} has the subject {commit.subject!r} but isn't as the "
                          "script made it (a merge, or it touches other files); " + drop_hint(commit.sha))
        if commit.kind == "assembly":
            sources.append(commit.sha)
            last, last_is_assembly = commit.sha, True
        elif commit.kind == "take-out":
            last, last_is_assembly = commit.sha, False
    return History(sources, last, last_is_assembly)


def gather(top: Path, sources: list[str], current: str | None) -> Fragments:
    """Each assembly's fragments, read from its parent, in branch order, then
    those in `changes/` now: a later fragment takes an earlier one's place."""
    result = Fragments()
    for commit in sources:
        result.update(fragments_at(top, f"{commit}^1"), assembled=True)
    if current:
        result.update(fragments_at(top, current), assembled=False)
    return result


# ---------------------------------------------------------------- applying and taking out


def take_out(changelog: str, todo: str, made: Fragments) -> tuple[str, str]:
    if made.entry is not None:
        changelog = remove_entry(changelog, *made.entry)
    table = parse_todo(todo)
    for number, (kind, found, to) in sorted(made.rows.items()):
        index = table.find(number)
        if kind in ("add", "change"):
            if index is None or table.rows[index] != to:
                raise Refused(f"refused: T{number}'s row isn't as the assembly left it (edited by hand?); "
                              + drop_hint())
            if kind == "add":
                del table.rows[index]
            else:
                table.rows[index] = found
        else:
            if index is not None:
                raise Refused(f"refused: T{number}, which the assembly removed, is in TODO.md again; "
                              + drop_hint())
            table.rows.append(found)
    table.rows = sort_rows(table.rows)
    return changelog, table.text()


def apply(changelog: str, todo: str, wanted: Fragments, main_ids: set[int]) -> tuple[str, str]:
    if wanted.entry is not None and entry_in_place(changelog, *wanted.entry):
        raise Refused(f"refused: the changelog entry dated {wanted.entry[0]} is already in CHANGELOG.md "
                      "(a hand change, such as a take-out reverted); " + drop_hint())
    table = parse_todo(todo)
    for number, (kind, found, to) in sorted(wanted.rows.items()):
        index = table.find(number)
        if kind == "add":
            if number in main_ids:
                source, _, path = wanted.where[number].partition(":")
                if source == "changes":
                    raise Refused(f"refused: T{number} is already used on main; take a new ID from the counter "
                                  f"and rewrite {path} under it")
                raise Refused(f"refused: T{number} is already used on main, and was added by an earlier assembly; "
                              f"take a new ID from the counter and write, in changes/, 'withdraw: T{number}' "
                              "and the row added under the new ID")
            if index is not None:
                raise Refused(f"refused: T{number} is already in TODO.md, though main doesn't use it "
                              "(a hand change, such as a take-out reverted); " + drop_hint())
            table.rows.append(to)
        elif (index is None or table.rows[index] != found) and found in wanted.earlier_to.get(number, set()):
            raise Refused(f"refused: {wanted.where[number].partition(':')[2]} gives as found the row an earlier "
                          f"assembly left for T{number}; found: and remove: give the row as main has it, and a "
                          "row an earlier fragment added is changed by another add: line; fix the fragment, "
                          "in a commit touching only it")
        elif index is None or table.rows[index] != found:
            raise Refused(f"refused: T{number}'s row in TODO.md isn't the one the fragment found (another pull "
                          "request changed or removed it since); fix the fragment, in a commit touching only it")
        elif kind == "change":
            table.rows[index] = to
        else:
            del table.rows[index]
    table.rows = sort_rows(table.rows)
    if wanted.entry is not None:
        changelog = insert_entry(changelog, *wanted.entry)
    return changelog, table.text()


def entry_in_place(changelog: str, date: str, entry: list[str]) -> bool:
    """Whether the entry is already in its date's list, word for word."""
    lines = changelog.split("\n")
    marks = headings(lines)
    for position, (index, day) in enumerate(marks):
        if day == date:
            end = marks[position + 1][0] if position + 1 < len(marks) else len(lines)
            return any(lines[start:start + len(entry)] == entry and lines[start - 1] == ""
                       for start in range(index + 1, end - len(entry) + 1))
    return False


def ids_on_main(top: Path) -> set[int]:
    text = show(top, MAIN, "TODO.md") + show(top, MAIN, "CHANGELOG.md")
    return {int(n) for n in ANY_ID.findall(text)}


def write_and_commit(top: Path, changelog: str, todo: str, subject: str, remove_changes: bool) -> bool:
    """Write both files, built in full first, and commit them (and the removal
    of `changes/`) alone. Returns False when nothing changed."""
    for text in (changelog, todo):
        if not text.strip():
            raise CantLook("a file came out empty")
    (top / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
    (top / "TODO.md").write_text(todo, encoding="utf-8")
    git(top, "add", "--", "CHANGELOG.md", "TODO.md")
    if remove_changes:
        git(top, "rm", "-r", "-q", "--ignore-unmatch", "--", CHANGES)
    if git(top, "diff", "--cached", "--quiet", ok=(0, 1)).returncode == 0:
        return False
    git(top, "commit", "-q", "-m", subject, "-m", "Made by scripts/fragments.py (spec 0013, R6).")
    return True


def assemble(top: Path) -> tuple[int, list[str]]:
    ready_to_commit(top)
    fetch(top)
    if git(top, "merge-base", "--is-ancestor", MAIN, "HEAD", ok=(0, 1)).returncode != 0:
        raise Refused("refused: the branch is behind origin/main; run take-out, merge main, then assemble again")
    past = history(top)
    changelog = (top / "CHANGELOG.md").read_text(encoding="utf-8")
    todo = (top / "TODO.md").read_text(encoding="utf-8")
    out = []
    if past.last_is_assembly:
        made = gather(top, past.sources[:past.sources.index(past.last_take_out) + 1], None)
        changelog, todo = take_out(changelog, todo, made)
        out.append("took out the last assembly")
    wanted = gather(top, past.sources, "HEAD")
    if wanted.empty() and not past.last_is_assembly:
        return 0, ["nothing to assemble: no fragments on this branch"]
    changelog, todo = apply(changelog, todo, wanted, ids_on_main(top))
    rows = len(wanted.rows)
    entry = "an entry" if wanted.entry else "no entry"
    if write_and_commit(top, changelog, todo, ASSEMBLY_SUBJECT, remove_changes=True):
        out.append(f"assembled {entry} and {rows} row(s), and committed them")
    else:
        out.append(f"already assembled ({entry}, {rows} row(s)): nothing to commit")
    return 0, out


def take_out_alone(top: Path) -> tuple[int, list[str]]:
    ready_to_commit(top)
    resolve(top, MAIN)
    past = history(top)
    if not past.last_is_assembly:
        return 0, ["nothing to take out: no assembly since the last take-out"]
    changelog = (top / "CHANGELOG.md").read_text(encoding="utf-8")
    todo = (top / "TODO.md").read_text(encoding="utf-8")
    made = gather(top, past.sources[:past.sources.index(past.last_take_out) + 1], None)
    changelog, todo = take_out(changelog, todo, made)
    if not write_and_commit(top, changelog, todo, TAKE_OUT_SUBJECT, remove_changes=False):
        return 0, ["nothing to take out: the assembly left no change"]
    return 0, ["took out the last assembly, and committed it; now merge main, then assemble again"]


def drop(top: Path, rev: str) -> tuple[int, list[str]]:
    """Reset the branch to before a commit, listing the commits after it that
    the session may need to make again (R6's drop)."""
    ready_to_commit(top)
    resolve(top, MAIN)
    sha = resolve(top, rev)
    commits = walk(top)
    shas = [commit.sha for commit in commits]
    if sha not in shas:
        raise Refused(f"refused: {sha[:12]} isn't on the branch's first-parent history since it left main; "
                      "name a commit from git log --first-parent origin/main..HEAD")
    position = shas.index(sha)
    dropped = commits[position]
    listed = [dropped]
    for commit in commits[position + 1:]:
        if commit.kind in ("assembly", "take-out"):
            continue
        if len(commit.parents) > 1 and git(top, "merge-base", "--is-ancestor", commit.parents[1], MAIN,
                                           ok=(0, 1)).returncode == 0:
            continue
        listed.append(commit)
    git(top, "reset", "-q", "--hard", dropped.parents[0])
    out = [f"reset the branch to {dropped.parents[0][:12]}, before {sha[:12]}; these commits are gone:"]
    out += [f"  {commit.sha[:12]} {commit.subject}" for commit in listed]
    out += ["make again, each under a subject of its own, what they held that is still wanted (the",
            "dropped commit's own change among it); then take-out if the branch holds an assembly,",
            "merge main, and assemble; if the branch was pushed, force-push it with the maintainer's",
            "OK (--force-with-lease=<branch>:<sha>)"]
    return 0, out


# ---------------------------------------------------------------- checks


def verify(top: Path, rev: str) -> tuple[int, list[str]]:
    commit = resolve(top, rev)
    listing = git(top, "ls-tree", "-r", "-z", "--name-only", commit, "--", f"{CHANGES}/").stdout
    tracked = [p for p in listing.split("\0") if p]
    everything = [p for p in git(top, "ls-tree", "-r", "-z", "--name-only", commit).stdout.split("\0") if p]
    if not everything:
        raise CantLook("the commit holds no files")
    if tracked:
        return 1, [f"found: {path}" for path in tracked] + [
            f"{len(tracked)} fragment file(s) tracked under {CHANGES}/: assemble them before merging"]
    return 0, [f"no file under {CHANGES}/ at {commit[:12]} ({len(everything)} files read)"]


def own_changes(top: Path, head: str) -> dict[str, tuple[tuple[str, ...], tuple[str, ...]]]:
    """For each file a head changes against main, the lines it adds and removes,
    sorted, without date headings or blank lines."""
    base = git(top, "merge-base", head, MAIN).stdout.strip()
    names = [n for n in git(top, "diff", "--name-only", "-z", "--no-renames", base, head).stdout.split("\0") if n]
    result = {}
    for name in names:
        diff = git(top, "diff", "-U0", "--no-renames", "--no-ext-diff", "--no-textconv", base, head,
                   "--", f":(literal){name}").stdout.split("\n")
        added, removed, body = [], [], False
        for line in diff:
            if line.startswith("@@"):
                body = True
            elif line.startswith("Binary files"):
                added.append(f"(binary) {git(top, 'rev-parse', f'{head}:{name}', ok=(0, 128)).stdout.strip()}")
            elif body and line[:1] in ("+", "-"):
                text = line[1:]
                if text.strip() == "" or DATE_HEADING.match(text):
                    continue
                (added if line[0] == "+" else removed).append(text)
        result[name] = (tuple(sorted(added)), tuple(sorted(removed)))
    return result


def approval_check(top: Path, approved: str, new: str) -> tuple[int, list[str]]:
    fetch(top)
    approved, new = resolve(top, approved), resolve(top, new)
    before, after = own_changes(top, approved), own_changes(top, new)
    if not before:
        raise CantLook("the approved head changes nothing against main")
    differences = []
    for name in sorted(set(before) | set(after)):
        if before.get(name) != after.get(name):
            was, now = before.get(name, ((), ())), after.get(name, ((), ()))
            differences.append(f"differs: {name}: approved +{len(was[0])} -{len(was[1])} lines, "
                               f"now +{len(now[0])} -{len(now[1])}")
    if differences:
        return 1, differences + ["the pull request's own changes aren't as approved: it is approved again"]
    return 0, [f"the pull request's own changes against main are as approved ({len(before)} file(s) compared)"]


# ---------------------------------------------------------------- main


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("assemble")
    commands.add_parser("take-out")
    drop_parser = commands.add_parser("drop")
    drop_parser.add_argument("commit")
    verify_parser = commands.add_parser("verify")
    verify_parser.add_argument("rev", nargs="?", default="HEAD")
    check_parser = commands.add_parser("approval-check")
    check_parser.add_argument("approved")
    check_parser.add_argument("new")
    arguments = parser.parse_args()
    try:
        top = toplevel()
        if arguments.command == "assemble":
            status, lines = assemble(top)
        elif arguments.command == "take-out":
            status, lines = take_out_alone(top)
        elif arguments.command == "drop":
            status, lines = drop(top, arguments.commit)
        elif arguments.command == "verify":
            status, lines = verify(top, arguments.rev)
        else:
            status, lines = approval_check(top, arguments.approved, arguments.new)
    except Refused as refusal:
        print(refusal, file=sys.stderr)
        return 1
    except CantLook as error:
        print(f"can't look: {error}", file=sys.stderr)
        return 2
    except Exception as error:  # any other failure means the script didn't look
        # Only the error's type: its text can hold a path with the user name.
        print(f"can't look: failed unexpectedly ({type(error).__name__})", file=sys.stderr)
        return 2
    for line in lines:
        print(line)
    return status


if __name__ == "__main__":
    sys.exit(main())
