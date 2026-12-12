"""Tests for .github/scripts/scan-needed.sh and check-reads.sh (spec 0003, R9).

    python3 -m unittest discover -s scripts/tests

Each test builds a throwaway "main" repository holding copies of the
decision's files and a few files of each kind, clones it (so origin/main is
there, as in a CI checkout with its full history), makes a branch or a push
on main, and runs the decision as a workflow does, reading what it prints,
its exit status and what it writes to $GITHUB_OUTPUT. The last tests run
security-scan.sh's shellcheck refusal on a copy, when shellcheck is
installed. Needs bash 4.4 or later (on a Mac, Homebrew's), git and jq.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
COPIED = [
    ".github/scripts/scan-needed.sh",
    ".github/scripts/check-reads.sh",
    ".github/scripts/security-scan.sh",
    ".githooks/file-types",
]
SCANNERS = ["actionlint", "shellcheck", "trufflehog", "cfn-lint", "checkov",
            "bandit", "zizmor", "semgrep", "exiftool", "eslint"]
CHECKS = SCANNERS + ["gitleaks", "accessibility", "script-tests"]
TEMPLATE = 'AWSTemplateFormatVersion: "2010-09-09"\nResources:\n  B:\n    Type: AWS::S3::Bucket\n'
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def find_bash() -> str:
    """The first bash at version 4.4 or later."""
    for candidate in [shutil.which("bash"), "/opt/homebrew/bin/bash", "/usr/local/bin/bash", "/bin/bash"]:
        if not candidate or not Path(candidate).exists():
            continue
        out = subprocess.run([candidate, "-c", "echo ${BASH_VERSINFO[0]} ${BASH_VERSINFO[1]}"],
                             capture_output=True, text=True).stdout.split()
        if out and (int(out[0]), int(out[1])) >= (4, 4):
            return candidate
    raise unittest.SkipTest("needs bash 4.4 or later")


BASH = None


def setUpModule():
    global BASH
    BASH = find_bash()
    for tool in ("git", "jq"):
        if not shutil.which(tool):
            raise unittest.SkipTest(f"needs {tool}")


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True,
                          env={**os.environ, **GIT_ENV}).stdout


def write(root: Path, path: str, text: str) -> None:
    p = root / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


class Repo:
    """A main repository and a clone of it, as CI checks one out."""

    def __init__(self, tmp: Path, extra: dict | None = None):
        self.main = tmp / "main"
        self.main.mkdir()
        git(self.main, "init", "-q", "-b", "main")
        for rel in COPIED:
            dest = self.main / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / rel, dest)
        files = {
            "README.md": "# readme\n",
            "docs/guide.md": "a guide\n",
            "infra/site.yaml": TEMPLATE,
            "config/plain.yaml": "a: 1\n",
            "scripts/run.sh": "#!/bin/sh\n# shellcheck source=lib/common\n. lib/common\necho hi\n",
            "lib/common": "x=1\n",
            "tools/hook": "#!/usr/bin/env bash\necho hook\n",
            "app.js": "console.log(1)\n",
            "tool.py": "print(1)\n",
            "src/index.html": "<p>hi</p>\n",
            "src/site.css": "p{}\n",
            "src/admin/training/lesson.md": "a lesson\n",
            ".github/workflows/w.yml": "on: push\n",
            ".github/dependabot.yml": "version: 2\n",
            ".github/scan/tools.env": "X=1\n",
            ".github/a11y/check.mjs": "// check\n",
            ".gitleaks.toml": "# rules\n",
            "pic.jpg": "not really a picture\n",
        }
        files.update(extra or {})
        for path, text in files.items():
            write(self.main, path, text)
        git(self.main, "add", "-A")
        git(self.main, "commit", "-q", "-m", "main")
        self.clone = tmp / "clone"
        git(tmp, "clone", "-q", str(self.main), str(self.clone))
        self.tmp = tmp

    def branch(self, name: str = "feature") -> None:
        git(self.clone, "checkout", "-q", "-b", name)

    def commit(self, changes: dict, message: str = "change") -> str:
        for path, text in changes.items():
            if text is None:
                git(self.clone, "rm", "-q", "--", path)
            else:
                write(self.clone, path, text)
                git(self.clone, "add", "--", path)
        git(self.clone, "commit", "-q", "--allow-empty", "-m", message)
        return git(self.clone, "rev-parse", "HEAD").strip()

    def run(self, check: str, ref: str = "refs/heads/feature", event: str = "push",
            before: str | None = None, cwd: Path | None = None):
        out_file = self.tmp / "output"
        summary = self.tmp / "summary"
        event_file = self.tmp / "event.json"
        out_file.write_text("")
        summary.write_text("")
        event_file.write_text(json.dumps({"before": before} if before is not None else {}))
        env = {**os.environ, **GIT_ENV, "GITHUB_EVENT_NAME": event, "GITHUB_REF": ref,
               "GITHUB_EVENT_PATH": str(event_file), "GITHUB_OUTPUT": str(out_file),
               "GITHUB_STEP_SUMMARY": str(summary)}
        where = cwd or self.clone
        p = subprocess.run([BASH, str(where / ".github/scripts/scan-needed.sh"), check],
                           cwd=where, capture_output=True, text=True, env=env)
        skipped = "skip=true" in out_file.read_text()
        return p.returncode, p.stdout + p.stderr, skipped, summary.read_text()


SECRETS = ("trufflehog", "gitleaks")
# Reads every tracked file, but, unlike the secrets checks, not a commit
# that changes none (spec 0014, R10).
READS_EVERY_FILE = ("script-tests",)
# Reads Markdown, among the other kinds it lints (spec 0016, R2).
READS_MARKDOWN = ("eslint",)


def why_for(check: str, why: str) -> str:
    """The reason a check gives for scanning: the secrets checks scan any
    commit, before looking at what it changed."""
    return "reads every one" if check in SECRETS else why


class DecisionTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def repo(self, extra=None) -> Repo:
        return Repo(self.tmp, extra)

    def assertScans(self, result, why: str | None = None):
        code, out, skipped, _ = result
        self.assertEqual(code, 0, out)
        self.assertFalse(skipped, out)
        self.assertIn(": scan: ", out)
        if why:
            self.assertIn(why, out)

    def assertSkips(self, result):
        code, out, skipped, summary = result
        self.assertEqual(code, 0, out)
        self.assertTrue(skipped, out)
        self.assertIn(": skip: nothing it reads changed between", out)
        self.assertIn("skipped", summary)

    # --- a change only to files a check doesn't read ---

    def test_markdown_outside_src_skips_every_check_but_the_secrets_checks_and_script_tests(self):
        r = self.repo()
        r.branch()
        r.commit({"docs/guide.md": "changed\n"})
        for check in CHECKS:
            with self.subTest(check=check):
                if check in SECRETS:
                    self.assertScans(r.run(check), "reads every one")
                elif check in READS_EVERY_FILE or check in READS_MARKDOWN:
                    self.assertScans(r.run(check), "docs/guide.md changed")
                else:
                    self.assertSkips(r.run(check))

    def test_a_branch_with_no_commits_skips_even_the_secrets_checks(self):
        r = self.repo()
        r.branch()
        for check in ("trufflehog", "gitleaks"):
            with self.subTest(check=check):
                code, out, skipped, _ = r.run(check)
                self.assertTrue(skipped, out)
                self.assertIn("no commits between", out)

    def test_a_commit_that_changes_no_file_scans_the_secrets_checks(self):
        # Check for secrets reads each commit's message too.
        r = self.repo()
        r.branch()
        r.commit({}, "a message only")
        for check in CHECKS:
            with self.subTest(check=check):
                if check in SECRETS:
                    self.assertScans(r.run(check), "reads every one")
                else:
                    self.assertSkips(r.run(check))

    def test_a_yaml_file_that_isnt_a_template_skips_cfn_lint(self):
        r = self.repo()
        r.branch()
        r.commit({"config/plain.yaml": "a: 2\n"})
        self.assertSkips(r.run("cfn-lint"))
        self.assertSkips(r.run("checkov"))

    # --- a change to a file each check reads ---

    def test_a_file_each_check_reads_scans(self):
        reads = {
            "actionlint": ".github/workflows/w.yml",
            "shellcheck": "scripts/run.sh",
            "cfn-lint": "infra/site.yaml",
            "checkov": "infra/site.yaml",
            "bandit": "tool.py",
            "zizmor": ".github/dependabot.yml",
            "semgrep": "app.js",
            "exiftool": "pic.jpg",
            "eslint": "app.js",
            "accessibility": "src/index.html",
            "trufflehog": "README.md",
            "gitleaks": "README.md",
            "script-tests": "README.md",
        }
        for check, path in reads.items():
            with self.subTest(check=check, path=path):
                tmp = self.tmp / check
                tmp.mkdir()
                r = Repo(tmp)
                r.branch()
                text = TEMPLATE + "# changed\n" if path.endswith("site.yaml") else "#!/bin/sh\n# changed\n" if path.endswith(".sh") else "changed\n"
                r.commit({path: text})
                self.assertScans(r.run(check), why_for(check, f"{path} changed"))

    def test_a_local_action_scans_actionlint(self):
        # A workflow can use a local action from any folder (uses: ./path),
        # and actionlint loads it wherever it is.
        action = "name: x\nruns:\n  using: composite\n  steps: []\n"
        for path in (".github/actions/x/action.yml",
                     ".github/actions/group/x/action.yaml",
                     "tools/my-action/action.yml"):
            with self.subTest(path=path):
                tmp = self.tmp / path.replace("/", "_")
                tmp.mkdir()
                r = Repo(tmp, {path: action})
                r.branch()
                r.commit({path: action.replace("name: x", "name: x2")})
                self.assertScans(r.run("actionlint"), f"{path} changed")

    def test_script_tests_reads_every_tracked_file(self):
        for path in ("docs/guide.md", "pic.jpg", "src/site.css", "lib/common",
                     ".gitleaks.toml", "new/file.txt"):
            with self.subTest(path=path):
                tmp = self.tmp / path.replace("/", "_")
                tmp.mkdir()
                r = Repo(tmp)
                r.branch()
                r.commit({path: "changed\n"})
                self.assertScans(r.run("script-tests"), path + " changed")

    def test_the_accessibility_check_reads_all_of_src(self):
        for path in ("src/site.css", "src/admin/training/lesson.md"):
            with self.subTest(path=path):
                tmp = self.tmp / path.replace("/", "_")
                tmp.mkdir()
                r = Repo(tmp)
                r.branch()
                r.commit({path: "changed\n"})
                self.assertScans(r.run("accessibility"), f"{path} changed")

    def test_a_template_named_file_that_isnt_text_scans_cfn_lint_and_checkov(self):
        # The scan refuses it ("isn't text"), so the decision must not skip it.
        r = self.repo()
        r.branch()
        p = r.clone / "infra/queue.json"
        p.write_bytes('{"AWSTemplateFormatVersion": "2010-09-09"}\n'.encode("utf-16"))
        git(r.clone, "add", "-A")
        git(r.clone, "commit", "-q", "-m", "utf-16")
        for check in ("cfn-lint", "checkov"):
            with self.subTest(check=check):
                self.assertScans(r.run(check), "infra/queue.json changed")

    def test_a_script_known_only_by_its_first_line_scans_shellcheck(self):
        r = self.repo()
        r.branch()
        r.commit({"tools/hook": "#!/usr/bin/env bash\necho changed\n"})
        self.assertScans(r.run("shellcheck"), "tools/hook changed")

    def test_a_new_python_script_without_an_extension_scans_bandit_and_semgrep(self):
        r = self.repo()
        r.branch()
        r.commit({"bin/tool": "#!/usr/bin/env python3\nprint(1)\n"})
        self.assertScans(r.run("bandit"), "bin/tool changed")
        self.assertScans(r.run("semgrep"), "bin/tool changed")

    # --- a check's own files, and the files it refuses ---

    def test_a_checks_own_file_scans(self):
        own = {**{c: ".github/scan/tools.env" for c in SCANNERS},
               "accessibility": ".github/a11y/check.mjs", "gitleaks": ".gitleaks.toml",
               "script-tests": ".github/workflows/script-tests.yml"}
        for check, path in own.items():
            with self.subTest(check=check):
                tmp = self.tmp / check
                tmp.mkdir()
                r = Repo(tmp)
                r.branch()
                r.commit({path: "changed\n"})
                self.assertScans(r.run(check), why_for(check, f"{path} changed (one of the check's own files)"))

    def test_a_change_to_the_decision_or_its_definitions_scans_every_check(self):
        r = self.repo()
        r.branch()
        path = ".github/scripts/check-reads.sh"
        r.commit({path: (r.clone / path).read_text() + "\n# changed\n"})
        for check in CHECKS:
            with self.subTest(check=check):
                self.assertScans(r.run(check), why_for(check, "one of the check's own files"))

    def test_a_configuration_file_a_check_refuses_scans(self):
        refused = {"actionlint": ".github/actionlint.yaml", "cfn-lint": ".cfnlintrc",
                   "checkov": ".checkov.yaml", "zizmor": "zizmor.yml"}
        for check, path in refused.items():
            with self.subTest(check=check):
                tmp = self.tmp / check
                tmp.mkdir()
                r = Repo(tmp)
                r.branch()
                r.commit({path: "x: 1\n"})
                self.assertScans(r.run(check), why_for(check, f"{path} changed"))

    # --- what ESLint reads (spec 0016, R2) ---

    def run_one_change(self, name: str, path: str, text: str = "changed\n"):
        tmp = self.tmp / name
        tmp.mkdir()
        r = Repo(tmp)
        r.branch()
        r.commit({path: text})
        return r.run("eslint")

    def test_eslint_reads_every_kind_it_lints(self):
        for path in ("app.js", "lambda/fn/index.mjs", "tools/x.cjs", "src/index.html", "src/old/PAGE.HTM",
                     "src/site.css", "src/content.json", "docs/guide.md", "src/admin/training/lesson.md"):
            with self.subTest(path=path):
                self.assertScans(self.run_one_change(path.replace("/", "_"), path), f"{path} changed")

    def test_eslint_reads_its_own_files(self):
        for path in (".github/eslint/node.env", ".github/eslint/package-lock.json",
                     ".github/eslint/eslint.config.mjs", ".github/workflows/lint.yml",
                     ".github/scripts/security-scan.sh", ".github/scripts/install-scanner.sh",
                     ".github/scan/eslint-allowed.txt"):
            with self.subTest(path=path):
                self.assertScans(self.run_one_change(path.replace("/", "_"), path),
                                 f"{path} changed (one of the check's own files)")

    def test_eslint_reads_every_file_it_refuses_at_the_top_and_below(self):
        for path in ("eslint.config.js", "lambda/eslint.config.ts", ".eslintrc", "src/.eslintrc.yml",
                     ".eslintignore", "src/admin/.eslintignore", "eslint-suppressions.json",
                     "src/eslint-suppressions.json"):
            with self.subTest(path=path):
                self.assertScans(self.run_one_change(path.replace("/", "_"), path), f"{path} changed")

    def test_eslint_skips_a_file_of_no_kind_it_reads(self):
        for path in ("tool.py", "config/plain.yaml", "scripts/run.sh", ".github/workflows/security-scan.yml",
                     "notes.txt"):
            with self.subTest(path=path):
                self.assertSkips(self.run_one_change(path.replace("/", "_"), path))

    # --- what shellcheck reads: every file but kinds that can't be shell ---

    # One file of each kind spec 0003's R3 lists, some in capitals.
    NOT_SHELL = ["README.MD", "page.HTML", "page.htm", "style.css", "app.js", "mod.mjs",
                 "mod.cjs", "tool.py", "tool.ps1", "data.json", "config/plain.yaml", "w.YML",
                 "cfg.toml", "feed.xml", "pic.png", "pic.JPG", "pic.jpeg", "anim.gif",
                 "pic.webp", "pic.avif", "favicon.ico", "logo.svg", "photo.heic", "photo.heif",
                 "scan.tif", "scan.tiff", "pic.bmp", "song.mp3", "song.m4a", "song.wav",
                 "song.ogg", "song.aac", "song.flac", "clip.mp4", "clip.webm", "clip.mov",
                 "clip.m4v", "clip.3gp", "font.woff", "font.woff2", "font.ttf", "font.otf",
                 "doc.pdf", "doc.rtf", "doc.doc", "doc.docx", "doc.docm", "sheet.xls",
                 "sheet.xlsx", "sheet.xlsm", "sheet.xlsb", "sheet.xltx", "deck.ppt",
                 "deck.pptx", "deck.pptm", "doc.odt", "sheet.ods", "deck.odp", "doc.pages",
                 "sheet.numbers", "deck.key", "data.csv", "data.tsv", "mail.eml", "mail.msg",
                 "pack.zip", "pack.7z", "pack.rar", "pack.tar", "pack.gz", "pack.tgz",
                 "pack.xz", "pack.bz2", "notes.txt", "reqs.in", ".gitignore",
                 "sub/.gitignore", ".gitattributes", "sub/.gitkeep"]

    def test_a_change_only_to_kinds_that_cant_be_shell_skips_shellcheck(self):
        r = self.repo()
        r.branch()
        r.commit({path: "changed\n" for path in self.NOT_SHELL})
        self.assertSkips(r.run("shellcheck"))

    def test_a_file_of_any_other_kind_scans_shellcheck(self):
        for path in ("LICENSE", "lib/common", "cfg.env", "app.conf", "x.gitignore.bak", "notes.txt.sh"):
            with self.subTest(path=path):
                tmp = self.tmp / path.replace("/", "_")
                tmp.mkdir()
                r = Repo(tmp)
                r.branch()
                r.commit({path: "changed\n"})
                self.assertScans(r.run("shellcheck"), f"{path} changed")

    def test_a_listed_kind_whose_first_line_runs_a_shell_scans_shellcheck(self):
        r = self.repo()
        r.branch()
        r.commit({"notes.txt": "#!/bin/sh\necho $1\n"})
        self.assertScans(r.run("shellcheck"), "notes.txt changed")

    def test_a_listed_kind_deleted_skips_shellcheck(self):
        r = self.repo({"old.md": "gone soon\n"})
        r.branch()
        git(r.clone, "rm", "-q", "old.md")
        git(r.clone, "commit", "-q", "-m", "remove")
        self.assertSkips(r.run("shellcheck"))

    def test_shellchecks_own_workflow_scans_shellcheck(self):
        r = self.repo()
        r.branch()
        r.commit({".github/workflows/security-scan.yml": "on: push\n"})
        self.assertScans(r.run("shellcheck"), "one of the check's own files")

    # --- what the history holds, and odd names ---

    # A path each check reads, under a name with an accent and a space.
    ODD_NAMES = {
        "actionlint": ".github/workflows/Señor café.yml",
        "shellcheck": "scripts/Señor café.sh",
        "cfn-lint": "infra/Señor café.yaml",
        "checkov": "infra/Señor café.yaml",
        "bandit": "Señor café.py",
        "zizmor": ".github/workflows/Señor café.yml",
        "semgrep": "Señor café.js",
        "exiftool": "photos/Señor café.jpg",
        "accessibility": "src/Señor café.css",
        "trufflehog": "Señor café.txt",
        "gitleaks": "Señor café.txt",
        "script-tests": "docs/Señor café.md",
        "eslint": "src/Señor café.css",
    }

    def test_a_file_added_and_removed_within_the_branch_scans(self):
        self.assertEqual(sorted(self.ODD_NAMES), sorted(CHECKS))
        for check, path in self.ODD_NAMES.items():
            path = path.replace("Señor café", "extra")
            with self.subTest(check=check):
                tmp = self.tmp / check
                tmp.mkdir()
                r = Repo(tmp)
                r.branch()
                r.commit({path: TEMPLATE})
                r.commit({path: None})
                self.assertScans(r.run(check), why_for(check, f"{path} changed"))

    def test_a_name_with_an_accent_or_a_space_scans(self):
        for check, path in self.ODD_NAMES.items():
            with self.subTest(check=check):
                tmp = self.tmp / check
                tmp.mkdir()
                r = Repo(tmp)
                r.branch()
                r.commit({path: TEMPLATE})
                self.assertScans(r.run(check), why_for(check, f"{path} changed"))

    # --- runs on main ---

    def test_on_main_only_what_the_push_brought_counts(self):
        r = self.repo()
        before = git(r.clone, "rev-parse", "HEAD").strip()
        r.commit({"docs/guide.md": "changed\n"})
        self.assertSkips(r.run("semgrep", ref="refs/heads/main", before=before))
        r.commit({"app.js": "2\n"})
        self.assertScans(r.run("semgrep", ref="refs/heads/main", before=before), "app.js changed")

    # --- when it can't tell, it scans ---

    def test_a_run_that_isnt_a_push_scans(self):
        r = self.repo()
        r.branch()
        for check in CHECKS:
            for event in ("schedule", "workflow_dispatch", ""):
                with self.subTest(check=check, event=event):
                    self.assertScans(r.run(check, event=event), "not a push")

    def test_no_origin_main_scans(self):
        r = self.repo()
        r.branch()
        r.commit({"docs/guide.md": "changed\n"})
        git(r.clone, "update-ref", "-d", "refs/remotes/origin/main")
        for check in CHECKS:
            with self.subTest(check=check):
                self.assertScans(r.run(check), "origin/main isn't in the checkout")

    def test_a_shallow_checkout_scans(self):
        r = self.repo()
        shallow = self.tmp / "shallow"
        git(self.tmp, "clone", "-q", "--depth", "1", f"file://{r.main}", str(shallow))
        git(shallow, "checkout", "-q", "-b", "feature")
        for check in CHECKS:
            with self.subTest(check=check):
                self.assertScans(r.run(check, cwd=shallow), "shallow")

    def test_on_main_a_push_without_a_usable_earlier_commit_scans(self):
        r = self.repo()
        r.commit({"docs/guide.md": "changed\n"})
        cases = {
            "no earlier commit": (None, "names no earlier commit"),
            "all zeros": ("0" * 40, "names no earlier commit"),
            "not in the checkout": ("1" * 40, "isn't in the checkout"),
        }
        for check in CHECKS:
            for name, (before, why) in cases.items():
                with self.subTest(check=check, name=name):
                    self.assertScans(r.run(check, ref="refs/heads/main", before=before), why)

    def test_on_main_a_rewritten_history_scans(self):
        r = self.repo()
        git(r.clone, "checkout", "-q", "-b", "other")
        old = r.commit({"docs/guide.md": "other\n"})
        git(r.clone, "checkout", "-q", "main")
        r.commit({"docs/guide.md": "changed\n"})
        for check in CHECKS:
            with self.subTest(check=check):
                self.assertScans(r.run(check, ref="refs/heads/main", before=old), "rewritten")

    def test_a_ref_that_isnt_a_branch_scans(self):
        r = self.repo()
        for check in CHECKS:
            with self.subTest(check=check):
                self.assertScans(r.run(check, ref="refs/tags/v1"), "not a branch")

    def test_a_check_without_a_definition_scans(self):
        r = self.repo()
        r.branch()
        r.commit({"docs/guide.md": "changed\n"})
        self.assertScans(r.run("newchecker"), "no definition")

    def test_an_error_in_the_decision_scans(self):
        r = self.repo()
        r.branch()
        r.commit({"docs/guide.md": "changed\n"})
        # A broken git: every git command the decision runs fails.
        fake = self.tmp / "bin"
        fake.mkdir()
        (fake / "git").write_text('#!/bin/sh\nexit 3\n')
        (fake / "git").chmod(0o755)
        env_path = f"{fake}:{os.environ['PATH']}"
        p = subprocess.run([BASH, str(r.clone / ".github/scripts/scan-needed.sh"), "semgrep"],
                           cwd=r.clone, capture_output=True, text=True,
                           env={**os.environ, "PATH": env_path, "GITHUB_EVENT_NAME": "push",
                                "GITHUB_REF": "refs/heads/feature", "GITHUB_OUTPUT": str(self.tmp / "o")})
        out = p.stdout + p.stderr
        self.assertEqual(p.returncode, 0, out)
        self.assertIn(": scan: ", out)
        self.assertFalse((self.tmp / "o").exists() and "skip" in (self.tmp / "o").read_text(), out)


# The whole line the decision prints when it hits an error: an error message
# read back as a changed path would end in " changed" instead.
ERROR_SCAN = r"(?m)^{check}: scan: the decision hit an error \(line \d+\), so it scans in full$"


class PartialFailureTest(unittest.TestCase):
    """A git command that fails part-way through the decision means a scan."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_with_failing_git(self, r: Repo, check: str, fails_on: str):
        # Fails only in the clone, so the self-test, in a repository of its
        # own, still works and the failure is the decision's own.
        real = shutil.which("git")
        fake = self.tmp / "bin"
        fake.mkdir(exist_ok=True)
        (fake / "git").write_text(
            "#!/bin/sh\n"
            f'case "$PWD" in "{r.clone.resolve()}"*) case " $* " in *" {fails_on} "*) exit 128 ;; esac ;; esac\n'
            f'exec "{real}" "$@"\n')
        (fake / "git").chmod(0o755)
        out_file = self.tmp / "output"
        out_file.write_text("")
        env = {**os.environ, **GIT_ENV, "PATH": f"{fake}:{os.environ['PATH']}",
               "GITHUB_EVENT_NAME": "push", "GITHUB_REF": "refs/heads/feature",
               "GITHUB_OUTPUT": str(out_file)}
        p = subprocess.run([BASH, str(r.clone / ".github/scripts/scan-needed.sh"), check],
                           cwd=r.clone, capture_output=True, text=True, env=env)
        return p.returncode, p.stdout + p.stderr, "skip=true" in out_file.read_text()

    def test_a_failure_listing_the_changes_scans(self):
        r = Repo(self.tmp)
        r.branch()
        r.commit({"docs/guide.md": "changed\n"})
        for check in CHECKS:
            with self.subTest(check=check):
                code, out, skipped = self.run_with_failing_git(r, check, "--name-only")
                self.assertEqual(code, 0, out)
                self.assertFalse(skipped, out)
                if check in SECRETS:   # they scan before listing anything
                    self.assertIn(f"{check}: scan: the push brings commits", out)
                else:
                    self.assertRegex(out, ERROR_SCAN.format(check=re.escape(check)))


class WiringTest(unittest.TestCase):
    """Each job skips its steps only on an explicit skip=true (spec 0003, R5, R9)."""

    WORKFLOWS = ["security-scan.yml", "accessibility.yml", "secrets-scan.yml", "script-tests.yml", "lint.yml"]

    def steps(self, name: str):
        text = (REPO / ".github/workflows" / name).read_text()
        body = text.split("    steps:\n", 1)[1]
        return re.split(r"\n(?=      - )", body)

    def test_every_step_after_the_decision_runs_unless_it_said_skip(self):
        for name in self.WORKFLOWS:
            with self.subTest(workflow=name):
                steps = self.steps(name)
                ids = [i for i, s in enumerate(steps) if re.search(r"^        id: decide$", s, re.M)]
                self.assertEqual(len(ids), 1)
                decide = steps[ids[0]]
                self.assertIn(".github/scripts/scan-needed.sh", decide)
                self.assertIn("continue-on-error: true", decide)
                before = steps[:ids[0]]
                after = steps[ids[0] + 1:]
                self.assertTrue(all("actions/checkout" in s and "fetch-depth: 0" in s for s in before[:1]))
                guard = after[-1]
                self.assertIn("if: steps.decide.outcome == 'failure'", guard)
                self.assertIn("exit 1", guard)
                for s in after[:-1]:
                    cond = re.search(r"^        if: (.*)$", s, re.M)
                    self.assertIsNotNone(cond, s)
                    self.assertTrue(cond.group(1).startswith("steps.decide.outputs.skip != 'true'"), s)
                text = (REPO / ".github/workflows" / name).read_text()
                self.assertNotRegex(text, r"outputs\.skip\s*==")

    def test_no_job_declares_a_container(self):
        for name in self.WORKFLOWS:
            with self.subTest(workflow=name):
                text = (REPO / ".github/workflows" / name).read_text()
                self.assertNotRegex(text, r"^    container:", )
                self.assertNotIn("docker://", text)

    def test_no_run_on_main_shares_a_concurrency_group(self):
        for name in self.WORKFLOWS:
            with self.subTest(workflow=name):
                text = (REPO / ".github/workflows" / name).read_text()
                self.assertIn("github.ref == 'refs/heads/main' && github.run_id", text)
                self.assertIn("cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}", text)


class ShellcheckRefusalTest(unittest.TestCase):
    """security-scan.sh refuses shellcheck's disable directive in the files it reads."""

    def setUp(self):
        if not shutil.which("shellcheck"):
            self.skipTest("needs shellcheck")
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.repo = Repo(self.tmp).main
        (self.repo / "scripts/run.sh").chmod(0o755)

    def tearDown(self):
        self._tmp.cleanup()

    def scan(self):
        git(self.repo, "add", "-A")
        p = subprocess.run([BASH, str(self.repo / ".github/scripts/security-scan.sh"), "shellcheck", "gate"],
                           cwd=self.repo, capture_output=True, text=True, env={**os.environ, **GIT_ENV})
        return p.returncode, p.stdout + p.stderr

    def test_a_directive_in_a_sourced_file_without_an_extension_fails(self):
        write(self.repo, "lib/common", "# shellcheck disable=SC2034\nx=1\n")
        code, out = self.scan()
        self.assertEqual(code, 1, out)
        self.assertIn("a shellcheck disable directive found", out)
        self.assertIn("lib/common", out)

    def test_a_directive_in_a_file_of_an_unlisted_kind_fails(self):
        write(self.repo, "app.conf", "# shellcheck disable=SC2034\n")
        code, out = self.scan()
        self.assertEqual(code, 1, out)
        self.assertIn("a shellcheck disable directive found", out)
        self.assertIn("app.conf", out)

    def test_a_directive_in_a_listed_kind_with_a_shell_first_line_fails(self):
        write(self.repo, "notes.txt", "#!/bin/sh\n# shellcheck disable=SC2034\nx=1\n")
        code, out = self.scan()
        self.assertEqual(code, 1, out)
        self.assertIn("a shellcheck disable directive found", out)
        self.assertIn("notes.txt", out)

    def test_a_directive_in_shellchecks_own_workflow_fails(self):
        write(self.repo, ".github/workflows/security-scan.yml", "# shellcheck disable=SC2034\non: push\n")
        code, out = self.scan()
        self.assertEqual(code, 1, out)
        self.assertIn("a shellcheck disable directive found", out)
        self.assertIn("security-scan.yml", out)

    def test_a_directive_in_a_file_sourced_at_a_second_level_fails(self):
        write(self.repo, "lib/common", ". lib/deeper\nx=1\n")
        write(self.repo, "lib/deeper", "# shellcheck disable=SC2034\ny=1\n")
        code, out = self.scan()
        self.assertEqual(code, 1, out)
        self.assertIn("a shellcheck disable directive found", out)
        self.assertIn("lib/deeper", out)

    def test_a_directive_in_a_listed_kind_is_not_searched(self):
        for path in ("docs/guide.md", "notes.TXT", "config/plain.yaml"):
            with self.subTest(path=path):
                write(self.repo, path, "# shellcheck disable=SC2034\n")
                code, out = self.scan()
                # The scan must have run and passed, or "not found" proves nothing.
                self.assertEqual(code, 0, out)
                self.assertIn("PASS: shellcheck found nothing", out)
                self.assertNotIn("disable directive found", out)
                (self.repo / path).unlink()


if __name__ == "__main__":
    unittest.main()
