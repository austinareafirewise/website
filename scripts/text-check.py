#!/usr/bin/env python3
"""Check a text Claude publishes against both secrets rule files, failing closed.

    python3 scripts/text-check.py squash --sha SHA --pr N --subject-file F --message-file F
    python3 scripts/text-check.py pr --title-file F --body-file F

Spec 0014, R5 (with F4, F5 and F20). Run in the checkout the text belongs
to (a pull request's worktree, or the main checkout).

- `squash` checks what a squash merge will record: the subject line with
  ` (#N)` added (the subject file holds the subject without it), a blank
  line, and the message, against the rule files as they are at the pull
  request's head, SHA. It first runs that commit's own
  `scripts/fragments.py verify`, which fails when a fragment file is
  tracked (spec 0013, R6). `scripts/merge.py` runs it as a module (R4).
- `pr` checks a pull request's title, a blank line and its description,
  as one text, against the rule files at `origin/main`, fetched first
  (the rules already approved, not a branch's). It is run on the exact
  files before `gh pr create`, and before each `gh pr edit` that changes
  the title or the description (T19).

It fails closed. gitleaks runs from an empty temporary folder, so no
`.gitleaksignore` is read, with copies of the rule files taken from the
commit and held outside the repository, always named with `-c`, and with
`--ignore-gitleaks-allow`, `--exit-code 3`, no baseline and no ignore
file; the script takes no options for gitleaks. Before reading the text,
it shows each rule file catches a sample it must catch, made afresh from
random characters at each run. It passes only on gitleaks' exit 0 with
"no leaks found", a count of bytes scanned above zero and an empty
report. A finding is reported by rule and line, from gitleaks' JSON
report with `--redact`, never with the matched text. gitleaks must be
the version pinned in `.github/actions/install-gitleaks/action.yml` at
the commit whose rules are read (F4).

Exit status: 0 the text is clean; 1 refused, or a finding, with a message
saying what; 2 couldn't look, with a message saying why. A message shows a
path under the home folder as ~/..., and an unexpected error by its type
only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import string
import subprocess
import sys
import tempfile
from pathlib import Path

RULE_FILES = (".gitleaks.toml", ".gitleaks-standard.toml")
ACTION = ".github/actions/install-gitleaks/action.yml"
FRAGMENTS = "scripts/fragments.py"
PIN = re.compile(r"^\s*GITLEAKS_VERSION:\s*['\"]?([0-9]+(?:\.[0-9]+)+)['\"]?\s*$", re.MULTILINE)
SHA = re.compile(r"[0-9a-f]{40}")
# Never a way of silencing a finding: no baseline, no ignore file read, allow
# comments ignored, findings given an exit status of their own, and a JSON
# report (to standard output) with the matched text redacted.
GITLEAKS_OPTIONS = ("--ignore-gitleaks-allow", "--redact", "--no-banner", "--no-color",
                    "--exit-code", "3", "--report-path", "-", "--report-format", "json")
# Git's output must not change with the user's configuration (CLAUDE.md, git lessons).
GIT_CONFIG = {
    "GIT_CONFIG_COUNT": "2",
    "GIT_CONFIG_KEY_0": "color.ui", "GIT_CONFIG_VALUE_0": "never",
    "GIT_CONFIG_KEY_1": "core.quotePath", "GIT_CONFIG_VALUE_1": "false",
}
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


class CantLook(Exception):
    """The script couldn't look: exit 2."""


class Refused(Exception):
    """The script looked and refuses, or found something: exit 1."""


def shown(text: object) -> str:
    """Show any path under the home folder as ~/..., never in full."""
    home = str(Path.home())
    text = str(text)
    return text.replace(home, "~") if home and home != "/" else text


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, **GIT_CONFIG}
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(name, None)
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, check=False, env=env)


def toplevel(cwd: Path) -> Path:
    result = git(cwd, "rev-parse", "--show-toplevel")
    if result.returncode != 0:
        raise CantLook("not in a git checkout")
    return Path(result.stdout.decode().strip())


def check_sha(repo: Path, sha: str) -> str:
    if not SHA.fullmatch(sha or ""):
        raise Refused("refused: --sha takes a commit's full 40-character SHA")
    result = git(repo, "rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}")
    if result.returncode != 0 or result.stdout.decode().strip() != sha:
        raise Refused(f"refused: {sha} isn't a commit in this repository")
    return sha


def file_at(repo: Path, commit: str, path: str) -> bytes:
    exists = git(repo, "cat-file", "-e", f"{commit}:{path}")
    if exists.returncode != 0:
        raise Refused(f"refused: {path} isn't in {commit[:12]}")
    result = git(repo, "show", f"{commit}:{path}")
    if result.returncode != 0:
        raise CantLook(f"git couldn't read {path} at {commit[:12]}")
    return result.stdout


def read_text_file(path_arg: str, what: str, one_line: bool = False) -> str:
    path = Path(path_arg)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise Refused(f"refused: no {what} file at {shown(path)}") from None
    except (OSError, UnicodeDecodeError) as error:
        raise Refused(f"refused: can't read the {what} file {shown(path)} "
                      f"({type(error).__name__})") from None
    if not text.strip():
        raise Refused(f"refused: the {what} file {shown(path)} is empty")
    if one_line:
        text = text.rstrip("\n")
        if "\n" in text or "\r" in text:
            raise Refused(f"refused: the {what} file {shown(path)} holds more than one line")
    return text


# --- gitleaks ----------------------------------------------------------------------


def pinned_version(repo: Path, commit: str) -> str:
    try:
        text = file_at(repo, commit, ACTION).decode("utf-8")
    except (Refused, UnicodeDecodeError):
        raise CantLook(f"can't read gitleaks' pin from {ACTION} at {commit[:12]}") from None
    found = PIN.findall(text)
    if len(found) != 1:
        raise CantLook(f"can't read gitleaks' pin: {ACTION} at {commit[:12]} sets "
                       f"GITLEAKS_VERSION {len(found)} times, not once")
    return found[0]


def check_gitleaks(pin: str) -> None:
    try:
        result = subprocess.run(["gitleaks", "version"], capture_output=True, text=True,
                                check=False, env=gitleaks_env())
    except FileNotFoundError:
        raise CantLook(f"gitleaks isn't installed: install {pin}, the pinned version") from None
    version = result.stdout.strip().removeprefix("v")
    if result.returncode != 0 or version != pin:
        raise CantLook(f"gitleaks is {version or 'unknown'} (exit {result.returncode}), "
                       f"not {pin}, the pinned version")


def gitleaks_env() -> dict[str, str]:
    """No configuration from the environment: the rules are always named with -c."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GITLEAKS")}


def scan(run_dir: Path, rules: Path, text: str) -> tuple[int, list[dict], str, int]:
    """gitleaks on one text: its exit status, its findings, its log lines and the bytes it read."""
    if any(run_dir.iterdir()):
        raise CantLook("the empty folder gitleaks runs in isn't empty")
    try:
        result = subprocess.run(
            ["gitleaks", "stdin", "-c", str(rules), *GITLEAKS_OPTIONS,
             "--gitleaks-ignore-path", str(run_dir)],
            input=text.encode("utf-8"), capture_output=True, cwd=run_dir, check=False,
            env=gitleaks_env())
    except FileNotFoundError:
        raise CantLook("gitleaks isn't installed") from None
    log = ANSI.sub("", result.stderr.decode("utf-8", "replace"))
    try:
        findings = json.loads(result.stdout.decode("utf-8") or "null")
    except (UnicodeDecodeError, json.JSONDecodeError):
        findings = None
    if not isinstance(findings, list):
        findings = None
    scanned = re.search(r"scanned ~([0-9]+) bytes", log)
    return result.returncode, findings, log, int(scanned.group(1)) if scanned else 0


def sample(rules_name: str) -> tuple[str, str]:
    """A text each rule file must catch, made afresh from random characters, and its rule."""
    if rules_name == ".gitleaks.toml":
        local = "".join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(14))
        return f"Contact: {local}@gmail.com\n", "personal-email-address"
    token = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(36))
    return f"token = ghp_{token}\n", "github-pat"


def check_text(repo: Path, commit: str, text: str, what: str) -> list[str]:
    """Each rule file at the commit catches its sample, then reads the text and finds nothing."""
    lines = []
    with tempfile.TemporaryDirectory() as temporary:
        rules_dir, run_dir = Path(temporary) / "rules", Path(temporary) / "run"
        rules_dir.mkdir()
        run_dir.mkdir()
        for index, name in enumerate(RULE_FILES):
            content = file_at(repo, commit, name)
            if not content.strip():
                raise Refused(f"refused: {name} is empty at {commit[:12]}")
            rules = rules_dir / f"rules-{index}.toml"
            rules.write_bytes(content)

            known, rule = sample(name)
            status, findings, log, _ = scan(run_dir, rules, known)
            caught = (status == 3 and re.search(r"leaks found: [1-9]", log)
                      and findings and any(f.get("RuleID") == rule for f in findings))
            if not caught:
                raise Refused(f"refused: {name} at {commit[:12]} didn't catch its sample for "
                              f"{rule} (gitleaks exit {status}): the check can't show it looks")
            lines.append(f"ok   {name} catches its sample ({rule})")

            status, findings, log, scanned = scan(run_dir, rules, text)
            if status == 3 and findings:
                found = "; ".join(f"rule {f.get('RuleID', '?')}, line {f.get('StartLine', '?')}"
                                  for f in findings)
                raise Refused(f"refused: {name} at {commit[:12]} found {len(findings)} leak(s) "
                              f"in the {what}: {found}")
            if not (status == 0 and "no leaks found" in log and scanned > 0 and findings == []):
                own = " ".join(line for line in log.splitlines() if "scanned ~" not in line)
                raise CantLook(f"gitleaks with {name} on the {what}: exit {status}, "
                               f"{scanned} bytes read: {shown(own.strip())}")
            lines.append(f"ok   {name} on the {what}: exit 0, no leaks found, ~{scanned} bytes read")
    return lines


# --- the two uses ---------------------------------------------------------------------


def squash_text(number: str, subject_file: str, message_file: str) -> str:
    """The final subject line, a blank line and the message, as the merge will record them."""
    if not re.fullmatch(r"[1-9][0-9]*", number or ""):
        raise Refused("refused: --pr takes a pull request's number")
    subject = read_text_file(subject_file, "subject", one_line=True).strip()
    if re.search(r"\(#[0-9]+\)$", subject):
        raise Refused("refused: the subject file holds the subject without its (#N), "
                      "which the script adds")
    message = read_text_file(message_file, "message")
    return f"{subject} (#{number})\n\n{message}"


def check_squash(repo: Path, sha: str, number: str, subject_file: str,
                 message_file: str) -> list[str]:
    text = squash_text(number, subject_file, message_file)
    sha = check_sha(repo, sha)
    check_gitleaks(pinned_version(repo, sha))
    lines = verify_fragments(repo, sha)
    lines += check_text(repo, sha, text, "squash subject and message")
    lines.append(f"PASS: the squash subject and message are clean against both rule files "
                 f"at {sha[:12]}")
    return lines


def verify_fragments(repo: Path, sha: str) -> list[str]:
    """The commit's own fragments.py verify: no file under changes/ may reach main."""
    script = file_at(repo, sha, FRAGMENTS)
    with tempfile.TemporaryDirectory() as temporary:
        copy = Path(temporary) / "fragments.py"
        copy.write_bytes(script)
        result = subprocess.run([sys.executable, "-I", str(copy), "verify", sha], cwd=repo,
                                capture_output=True, text=True, check=False)
    said = shown((result.stdout + result.stderr).strip())
    if result.returncode == 1:
        raise Refused(f"refused: fragments.py verify at {sha[:12]}: {said}")
    if result.returncode != 0:
        raise CantLook(f"fragments.py verify at {sha[:12]} exit {result.returncode}: {said}")
    return [f"ok   fragments.py verify: {said}"]


def check_pr(repo: Path, title_file: str, body_file: str) -> list[str]:
    # The fetch comes first, so a failure stops it before anything is read (F20).
    fetch = git(repo, "fetch", "--quiet", "origin", "+refs/heads/main:refs/remotes/origin/main")
    if fetch.returncode != 0:
        raise CantLook("couldn't fetch origin/main, so the approved rules can't be read: "
                       "don't post the text")
    resolved = git(repo, "rev-parse", "--verify", "--quiet", "refs/remotes/origin/main^{commit}")
    if resolved.returncode != 0:
        raise CantLook("can't find origin/main after the fetch")
    commit = resolved.stdout.decode().strip()
    title = read_text_file(title_file, "title", one_line=True)
    body = read_text_file(body_file, "description")
    check_gitleaks(pinned_version(repo, commit))
    lines = check_text(repo, commit, f"{title}\n\n{body}", "title and description")
    lines.append(f"PASS: the title and description are clean against both rule files "
                 f"at origin/main ({commit[:12]})")
    return lines


# --- the command line -------------------------------------------------------------------


class Parser(argparse.ArgumentParser):
    """A usage error, such as an option meant for gitleaks, is a refusal, never passed on."""

    def error(self, message: str) -> None:  # type: ignore[override]
        raise Refused(f"refused: {message} (the script takes no options for gitleaks)")


def parser() -> argparse.ArgumentParser:
    top = Parser(prog="text-check.py", description=__doc__.splitlines()[0], allow_abbrev=False)
    commands = top.add_subparsers(dest="command", required=True, parser_class=Parser)
    squash = commands.add_parser("squash", allow_abbrev=False)
    for name in ("--sha", "--pr", "--subject-file", "--message-file"):
        squash.add_argument(name, required=True)
    pr = commands.add_parser("pr", allow_abbrev=False)
    for name in ("--title-file", "--body-file"):
        pr.add_argument(name, required=True)
    return top


def run(argv: list[str], cwd: Path) -> list[str]:
    a = parser().parse_args(argv)
    repo = toplevel(cwd)
    if a.command == "squash":
        return check_squash(repo, a.sha, a.pr, a.subject_file, a.message_file)
    return check_pr(repo, a.title_file, a.body_file)


def main(argv: list[str] | None = None) -> int:
    try:
        lines = run(sys.argv[1:] if argv is None else argv, Path.cwd())
    except Refused as error:
        print(shown(error), file=sys.stderr)
        return 1
    except CantLook as error:
        print(f"can't look: {shown(error)}", file=sys.stderr)
        return 2
    except Exception as error:  # any other failure means the script didn't look
        # Only the error's type: its text can hold a path with the user name.
        print(f"can't look: the script failed unexpectedly ({type(error).__name__})",
              file=sys.stderr)
        return 2
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
