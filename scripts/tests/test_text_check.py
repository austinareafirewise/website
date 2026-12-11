"""Tests for scripts/text-check.py (spec 0014, R5, F4, F5 and F20).

Each test builds a throwaway origin and a clone of it holding the
repository's secrets rule files, gitleaks' pin and scripts/fragments.py, in
a temporary folder, and runs the script there as a session would, checking
both its exit status and what it printed. The tests run the pinned gitleaks
itself, since a stub couldn't show a rule catching its sample; where it
isn't installed they fail, never skip. Every token and address they use is
made afresh from random characters (CLAUDE.md's lesson "A negative sample
must look like the real thing").
"""

import os
import re
import secrets
import shutil
import string
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOP = Path(__file__).resolve().parents[2]
SCRIPT = TOP / "scripts" / "text-check.py"
COPIED = (".gitleaks.toml", ".gitleaks-standard.toml",
          ".github/actions/install-gitleaks/action.yml", "scripts/fragments.py")
NOTHING_RULES = '[[rules]]\nid = "nothing"\ndescription = "matches nothing"\nregex = \'\'\'zq9xNEVERxq9z\'\'\'\n'
SWITCHED_OFF = '[extend]\nuseDefault = true\ndisabledRules = ["github-pat"]\n'


def random_text(length: int, alphabet: str = string.ascii_letters + string.digits) -> str:
    return "".join(secrets.choice(alphabet) for _ in range(length))


def token() -> str:
    return "ghp_" + random_text(36)


def address() -> str:
    return random_text(12, string.ascii_lowercase + string.digits) + "@gmail.com"


class Fixture(unittest.TestCase):
    """An origin, and a checkout cloned from it holding the rules, the pin and fragments.py."""

    def setUp(self) -> None:
        if shutil.which("gitleaks") is None:
            self.fail("gitleaks isn't installed: these tests need the pinned gitleaks")
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.env = {**os.environ, "HOME": str(self.home),
                    "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.org",
                    "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.org",
                    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            self.env.pop(name, None)
        self.origin = self.root / "origin.git"
        self.run_git("init", "-q", "--bare", "-b", "main", str(self.origin), cwd=self.root)
        self.repo = self.home / "src" / "repo"
        self.repo.parent.mkdir(parents=True)
        self.run_git("clone", "-q", str(self.origin), str(self.repo), cwd=self.root)
        self.git("checkout", "-q", "-b", "main")
        for name in COPIED:
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(TOP / name, self.repo / name)
        self.head = self.commit("the rules")
        self.git("push", "-q", "origin", "main")
        self.git("branch", "-q", "--set-upstream-to=origin/main")
        self.files = self.home / "texts"
        self.files.mkdir()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def run_git(self, *args: str, cwd: Path) -> str:
        result = subprocess.run(["git", *args], cwd=cwd, env=self.env, capture_output=True,
                                text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def git(self, *args: str) -> str:
        return self.run_git(*args, cwd=self.repo)

    def commit(self, message: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD").strip()

    def write(self, name: str, text: str) -> Path:
        path = self.files / name
        path.write_text(text, encoding="utf-8")
        return path

    def run_script(self, *args: str, env: dict | None = None,
                   cwd: Path | None = None) -> subprocess.CompletedProcess:
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd or self.repo,
                                env=env or self.env, capture_output=True, text=True,
                                check=False)
        self.assertNotIn(str(self.home), result.stdout + result.stderr)
        return result

    def squash(self, message: str | None, sha: str | None = None, subject: str = "A subject",
               extra: tuple = (), env: dict | None = None) -> subprocess.CompletedProcess:
        subject_file = self.write("subject.txt", subject + "\n")
        message_file = self.files / "message.txt"
        if message is not None:
            message_file.write_text(message, encoding="utf-8")
        return self.run_script("squash", "--sha", self.head if sha is None else sha, "--pr", "7",
                               "--subject-file", str(subject_file),
                               "--message-file", str(message_file), *extra, env=env)

    def assert_refused(self, result: subprocess.CompletedProcess, pattern: str,
                       status: int = 1) -> None:
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        self.assertRegex(result.stderr, pattern)
        self.assertNotIn("PASS", result.stdout)


class Squash(Fixture):
    def test_a_clean_text_passes(self) -> None:
        result = self.squash("Body.\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ok   fragments.py verify: no file under changes/", result.stdout)
        self.assertEqual(result.stdout.count("catches its sample"), 2)
        self.assertEqual(result.stdout.count("exit 0, no leaks found"), 2)
        self.assertRegex(result.stdout, r"PASS: the squash subject and message are clean")

    def test_a_token_fails_with_rule_and_line_but_not_the_token(self) -> None:
        secret = token()
        result = self.squash(f"Line one.\nLine two {secret}\n")
        self.assert_refused(result, r"\.gitleaks-standard\.toml .* found 1 leak\(s\) in the squash "
                                    r"subject and message: rule github-pat, line 4")
        self.assertNotIn(secret, result.stdout + result.stderr)
        self.assertNotIn(secret[4:], result.stdout + result.stderr)

    def test_the_subject_is_read_too(self) -> None:
        result = self.squash("Body.\n", subject=f"Contact {address()}")
        self.assert_refused(result, r"\.gitleaks\.toml .* rule personal-email-address, line 1")

    def test_an_allow_marker_doesnt_silence_a_finding(self) -> None:
        result = self.squash(f"x {token()} gitleaks:allow\n")
        self.assert_refused(result, r"rule github-pat, line 3")

    def test_a_gitleaksignore_where_it_runs_doesnt_silence_a_finding(self) -> None:
        # The fingerprint gitleaks gives a finding on standard input, in the
        # folder the script is run from and at the checkout's top.
        ignore = "".join(f":github-pat:{n}\n" for n in range(1, 6))
        (self.repo / ".gitleaksignore").write_text(ignore)
        (self.files / ".gitleaksignore").write_text(ignore)
        subject_file = self.write("subject.txt", "A subject\n")
        message_file = self.write("message.txt", f"x {token()}\n")
        for cwd in (self.repo, self.files):
            result = self.run_script("squash", "--sha", self.head, "--pr", "7",
                                     "--subject-file", str(subject_file),
                                     "--message-file", str(message_file), cwd=cwd)
            if cwd == self.files:  # not a checkout: it can't look
                self.assert_refused(result, r"not in a git checkout", status=2)
            else:
                self.assert_refused(result, r"rule github-pat, line 3")

    def test_options_for_gitleaks_are_refused(self) -> None:
        baseline = self.write("baseline.json", "[]\n")
        for extra in (("--exit-code", "0"), ("-b", str(baseline)), ("--baseline-path", str(baseline)),
                      ("--no-ignore",)):
            result = self.squash(f"x {token()}\n", extra=extra)
            self.assert_refused(result, r"refused: unrecognized arguments: .*takes no options "
                                        r"for gitleaks")
            self.assertEqual(result.stdout, "")

    def test_no_message_file(self) -> None:
        self.assert_refused(self.squash(None), r"refused: no message file at ~/texts/message\.txt")

    def test_an_empty_message_file(self) -> None:
        self.assert_refused(self.squash(""), r"refused: the message file .* is empty")
        self.assert_refused(self.squash("\n \n"), r"refused: the message file .* is empty")

    def test_a_subject_with_its_number_already(self) -> None:
        self.assert_refused(self.squash("Body.\n", subject="A subject (#7)"),
                            r"subject without its \(#N\)")

    def test_an_empty_or_short_sha(self) -> None:
        for sha in ("", self.head[:12]):
            self.assert_refused(self.squash("Body.\n", sha=sha),
                                r"--sha takes a commit's full 40-character SHA")

    def test_an_unknown_sha(self) -> None:
        unknown = secrets.token_hex(20)
        self.assert_refused(self.squash("Body.\n", sha=unknown),
                            rf"refused: {unknown} isn't a commit in this repository")

    def test_a_rule_file_missing(self) -> None:
        self.git("rm", "-q", ".gitleaks.toml")
        self.head = self.commit("no rules")
        self.assert_refused(self.squash("Body.\n"), r"refused: \.gitleaks\.toml isn't in")

    def test_a_rule_file_empty(self) -> None:
        (self.repo / ".gitleaks-standard.toml").write_text("")
        self.head = self.commit("empty rules")
        self.assert_refused(self.squash("Body.\n"), r"refused: \.gitleaks-standard\.toml is empty")

    def test_rules_that_match_nothing(self) -> None:  # F5
        (self.repo / ".gitleaks.toml").write_text(NOTHING_RULES)
        self.head = self.commit("rules matching nothing")
        self.assert_refused(self.squash("Body.\n"),
                            r"\.gitleaks\.toml at .* didn't catch its sample for "
                            r"personal-email-address \(gitleaks exit 0\)")

    def test_rules_switched_off(self) -> None:
        (self.repo / ".gitleaks-standard.toml").write_text(SWITCHED_OFF)
        self.head = self.commit("the token rule switched off")
        self.assert_refused(self.squash("Body.\n"),
                            r"\.gitleaks-standard\.toml at .* didn't catch its sample for github-pat")

    def test_a_tracked_fragment_fails(self) -> None:
        (self.repo / "changes" / "x").mkdir(parents=True)
        (self.repo / "changes" / "x" / "todo.md").write_text("withdraw: T1\n")
        self.head = self.commit("a fragment")
        self.assert_refused(self.squash("Body.\n"),
                            r"refused: fragments\.py verify at .*changes/x/todo\.md")

    def test_gitleaks_missing(self) -> None:  # F4
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        (bin_dir / "git").symlink_to(shutil.which("git"))
        env = {**self.env, "PATH": str(bin_dir)}
        self.assert_refused(self.squash("Body.\n", env=env),
                            r"can't look: gitleaks isn't installed: install 8\.30\.1", status=2)

    def test_gitleaks_another_version(self) -> None:  # F4
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        stub = bin_dir / "gitleaks"
        stub.write_text("#!/bin/sh\necho 8.29.0\n")
        stub.chmod(0o755)
        env = {**self.env, "PATH": f"{bin_dir}{os.pathsep}{self.env['PATH']}"}
        self.assert_refused(self.squash("Body.\n", env=env),
                            r"can't look: gitleaks is 8\.29\.0 .*not 8\.30\.1", status=2)

    def test_no_pin_in_the_action(self) -> None:  # F4
        action = self.repo / ".github/actions/install-gitleaks/action.yml"
        action.write_text(re.sub(r"(?m)^.*GITLEAKS_VERSION:.*\n", "", action.read_text()))
        self.head = self.commit("no pin")
        self.assert_refused(self.squash("Body.\n"),
                            r"can't look: can't read gitleaks' pin: .* 0 times", status=2)


class PullRequest(Fixture):
    def pr(self, title: str, body: str | None, cwd: Path | None = None) -> subprocess.CompletedProcess:
        title_file = self.write("title.txt", title + "\n")
        body_file = self.files / "body.md"
        if body is not None:
            body_file.write_text(body)
        return self.run_script("pr", "--title-file", str(title_file),
                               "--body-file", str(body_file), cwd=cwd)

    def test_a_clean_text_passes(self) -> None:
        result = self.pr("A title", "## Summary\n\nSome text.\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertRegex(result.stdout, r"PASS: the title and description are clean against "
                                        r"both rule files at origin/main")

    def test_a_token_in_the_title(self) -> None:
        secret = token()
        result = self.pr(f"A title {secret}", "Some text.\n")
        self.assert_refused(result, r"found 1 leak\(s\) in the title and description: "
                                    r"rule github-pat, line 1")
        self.assertNotIn(secret, result.stdout + result.stderr)

    def test_a_token_in_the_description(self) -> None:
        result = self.pr("A title", f"One.\nTwo {token()}\n")
        self.assert_refused(result, r"rule github-pat, line 4")

    def test_the_rules_are_read_at_origin_main(self) -> None:
        # A branch switches the token rule off; the approved rules still catch it.
        self.git("checkout", "-q", "-b", "weaker")
        (self.repo / ".gitleaks-standard.toml").write_text(SWITCHED_OFF)
        self.commit("the token rule switched off on the branch")
        result = self.pr("A title", f"Text {token()}\n")
        self.assert_refused(result, r"\.gitleaks-standard\.toml at .* rule github-pat, line 3")

    def test_a_failed_fetch_stops_before_reading_anything(self) -> None:  # F20
        self.git("remote", "set-url", "origin", str(self.root / "gone.git"))
        result = self.pr("A title", None)  # no description file: not read
        self.assert_refused(result, r"can't look: couldn't fetch origin/main", status=2)
        self.assertNotIn("description file", result.stderr)

    def test_no_description_file(self) -> None:
        self.assert_refused(self.pr("A title", None), r"refused: no description file")

    def test_an_empty_title(self) -> None:
        self.assert_refused(self.pr("", "Text.\n"), r"refused: the title file .* is empty")


if __name__ == "__main__":
    unittest.main()
