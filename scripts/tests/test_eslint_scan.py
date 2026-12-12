"""Tests for the ESLint scan in .github/scripts/security-scan.sh (spec 0016, R6, R7, R8, R10).

    python3 scripts/run-tests.py

Each test builds a throwaway repository holding copies of the scan's
scripts, ESLint's configuration from .github/eslint/ and the exceptions
file, with a few files of the kinds ESLint lints, and runs
`security-scan.sh eslint` there as the Lint workflow does, reading its exit
status and what it prints.

Three kinds of test:

- The refusals (R6) run without ESLint: the scan refuses before it runs it.
- The tests of how the scan reads ESLint's report put a stub in place of
  ESLint (`.github/eslint/node_modules/.bin/eslint`), which answers as
  ESLint would for the known-bad samples and then as each test asks: an
  exit status of 2, a file left out, a message with no rule, and so on.
- The rest run the pinned ESLint, linked from this checkout's
  `.github/eslint/node_modules` (`.github/scripts/install-scanner.sh eslint`
  installs it, as Script tests does in CI). Without it they skip, saying so.

Needs bash 4.4 or later (on a Mac, Homebrew's), git, jq and sha256sum.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NODE_MODULES = REPO / ".github/eslint/node_modules"
ESLINT = NODE_MODULES / ".bin/eslint"
COPIED = [
    ".github/scripts/security-scan.sh",
    ".github/scripts/check-reads.sh",
    ".githooks/file-types",
    ".github/scan/eslint-allowed.txt",
    ".github/eslint/eslint.config.mjs",
    ".github/eslint/tsconfig.json",
    ".github/eslint/package.json",
]
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
# Text the stub puts in a report's `source` and `message`, which must never
# be printed (R6, R8).
SECRET_SOURCE = "SOURCE-TEXT-NEVER-PRINTED"
SECRET_MESSAGE = "MESSAGE-TEXT-NEVER-PRINTED"

# A stand-in for ESLint: answers for the known-bad samples as the real
# configuration does, then for the files given as $STUB_MODE asks.
STUB = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
files, skip = [], False
for a in args:
    if skip:
        skip = False
        continue
    if a in ("--config", "--format"):
        skip = True
        continue
    if a.startswith("-"):
        print("stub: unexpected option " + a, file=sys.stderr)
        sys.exit(2)
    files.append(a)
mode = os.environ.get("STUB_MODE", "")
SAMPLES = {
    "browser.js": ["no-eval"], "node.mjs": ["no-debugger"],
    "page.html": ["no-debugger", "@html-eslint/require-img-alt"],
    "style.css": ["css/no-invalid-properties"], "data.json": ["json/no-duplicate-keys"],
    "doc.md": ["markdown/heading-increment"],
}
def message(rule, severity=2, **extra):
    m = {"ruleId": rule, "severity": severity, "message": "MESSAGE-TEXT-NEVER-PRINTED", "line": 1, "column": 1}
    m.update(extra)
    return m
report = []
if any("/known-bad/" in f for f in files):
    for f in files:
        rules = SAMPLES.get(os.path.basename(f), [])
        if mode == "miss-sample" and f.endswith("browser.js"):
            rules = []
        report.append({"filePath": f, "messages": [message(r) for r in rules],
                       "suppressedMessages": [], "source": "SOURCE-TEXT-NEVER-PRINTED"})
    print(json.dumps(report))
    sys.exit(1)
if mode == "exit2":
    print("stub: ESLint failed", file=sys.stderr)
    sys.exit(2)
if mode == "crash":
    # A rule that throws, as ESLint prints it: the cause first, then frames.
    frame = "    at applyStep (" + os.getcwd() + "/.github/eslint/node_modules/eslint/lib/linter/x.js:1:1)"
    print("\nOops! Something went wrong! :(\n\nESLint: 10.16.0\n\n"
          "TypeError: Cannot read properties of undefined (reading 'ignorePatternRegExp')\n"
          "Occurred while linting " + files[0] + ":1\n"
          "Rule: \"capitalized-comments\"\n" + "\n".join([frame] * 10), file=sys.stderr)
    sys.exit(2)
status = 0
for f in files:
    entry = {"filePath": f, "messages": [], "suppressedMessages": [], "source": "SOURCE-TEXT-NEVER-PRINTED"}
    if mode == "findings":
        entry["messages"] = [message("stub/rule")]
        status = 1
    report.append(entry)
first = report[0]
if mode == "missing":
    report.pop()
elif mode == "extra":
    report.append({"filePath": "/elsewhere/x.js", "messages": [], "suppressedMessages": []})
elif mode == "null-rule":
    first["messages"] = [message(None, 1)]
elif mode == "fatal":
    first["messages"] = [message(None, 2, fatal=True)]
elif mode == "fatal-no-line":
    m = message(None, 2, fatal=True)
    del m["line"], m["column"]
    first["messages"] = [m]
elif mode == "line0":
    first["messages"] = [message("stub/file-level", 2, line=0)]
    status = 1
elif mode == "suppressed":
    first["suppressedMessages"] = [message("stub/rule", suppressions=[{"kind": "file"}])]
elif mode == "warn":
    first["messages"] = [message("stub/warned", 1)]
elif mode == "one-line":
    # One rule three times on one line: two columns, one of them twice.
    first["messages"] = [message("stub/rule", column=1), message("stub/rule", column=5),
                         message("stub/rule", column=5)]
    status = 1
print(json.dumps(report))
sys.exit(status)
'''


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


BASH = ""


def setUpModule():
    global BASH
    BASH = find_bash()
    for tool in ("git", "jq", "sha256sum"):
        if not shutil.which(tool):
            raise unittest.SkipTest(f"needs {tool}")


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True,
                          env={**os.environ, **GIT_ENV}).stdout


class Repo:
    """A repository with the scan's files, ESLint's configuration and some files to lint."""

    def __init__(self, tmp: Path, files: dict, eslint: str = "real", track_config: bool = True):
        self.root = tmp / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "main")
        for rel in COPIED:
            dest = self.root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / rel, dest)
        modules = self.root / ".github/eslint/node_modules"
        if eslint == "real":
            modules.symlink_to(NODE_MODULES, target_is_directory=True)
        elif eslint == "stub":
            stub = modules / ".bin/eslint"
            stub.parent.mkdir(parents=True)
            stub.write_text(STUB)
            stub.chmod(0o755)
        for path, text in files.items():
            self.write(path, text)
        git(self.root, "add", "-A", "--", ".")
        if not track_config:
            git(self.root, "rm", "-q", "--cached", "-r", "--", ".github/eslint")
        git(self.root, "commit", "-q", "--allow-empty", "-m", "files")

    def write(self, path: str, text: str) -> None:
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def scan(self, mode: str = "report", actions: bool = False, stub: str = ""):
        env = {k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"}
        env.update(GIT_ENV)
        env["STUB_MODE"] = stub
        if actions:
            env["GITHUB_ACTIONS"] = "true"
        p = subprocess.run([BASH, str(self.root / ".github/scripts/security-scan.sh"), "eslint", mode],
                           cwd=self.root, capture_output=True, text=True, env=env, timeout=600)
        return p.returncode, p.stdout + p.stderr


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name).resolve()

    def tearDown(self):
        self._tmp.cleanup()

    def assertCouldntLook(self, result, why: str):
        code, out = result
        self.assertEqual(code, 1, out)
        self.assertIn("::error title=eslint::", out)
        self.assertIn(why, out)
        self.assertNotIn("REPORT:", out)
        self.assertNotIn(SECRET_SOURCE, out)
        self.assertNotIn(SECRET_MESSAGE, out)

    def assertNoSamplesLeft(self, repo: Repo):
        self.assertFalse((repo.root / ".github/eslint/known-bad").exists(),
                         "the known-bad samples were left in the checkout")


FILES = {"src/js/app.js": "document.title = \"x\";\n", "docs/guide.md": "# Guide\n"}


class RefusalTest(Base):
    """R6: any other configuration or suppressions file git tracks, anywhere, is refused."""

    def test_each_configuration_and_suppressions_file_is_refused_at_the_top_and_below(self):
        for path in ("eslint.config.js", "lambda/eslint.config.ts", ".eslintrc", ".eslintrc.json",
                     "src/.eslintrc.yml", ".eslintignore", "src/admin/.eslintignore",
                     "eslint-suppressions.json", "src/eslint-suppressions.json"):
            with self.subTest(path=path):
                tmp = self.tmp / path.replace("/", "_")
                tmp.mkdir()
                repo = Repo(tmp, {**FILES, path: "{}\n"}, eslint="stub")
                self.assertCouldntLook(repo.scan(), f"{path} found: ESLint's configuration is named")
                self.assertNoSamplesLeft(repo)

    def test_an_eslintconfig_key_in_a_package_json_is_refused(self):
        repo = Repo(self.tmp, {**FILES, "lambda/fn/package.json": '{"name": "x", "eslintConfig": {}}\n'},
                    eslint="stub")
        self.assertCouldntLook(repo.scan(), "lambda/fn/package.json has an eslintConfig key")

    def test_a_package_json_without_one_passes_the_refusal(self):
        repo = Repo(self.tmp, {**FILES, "lambda/fn/package.json": '{"name": "x"}\n'}, eslint="stub")
        code, out = repo.scan()
        self.assertEqual(code, 0, out)
        self.assertIn("REPORT: eslint, 0 finding(s)", out)

    def test_a_page_with_an_eslint_plugin_html_directive_comment_is_refused(self):  # R6
        page = "<!DOCTYPE html>\n<html lang=\"en\">\n<body>\n{}\n<script>\ndebugger;\n</script>\n</body>\n</html>\n"
        comments = {"src/a.html": "<!-- eslint-disable-next-script -->",
                    "src/admin/b.htm": "<!--eslint-disable-->",
                    "c.HTML": "<!--\n  eslint-enable\n-->"}
        for path, comment in comments.items():
            with self.subTest(path=path):
                tmp = self.tmp / path.replace("/", "_")
                tmp.mkdir()
                repo = Repo(tmp, {**FILES, path: page.format(comment)}, eslint="stub")
                self.assertCouldntLook(repo.scan(), f"an eslint-plugin-html directive comment (it hides a "
                                                    f"page's script from ESLint) found (not allowed; exceptions "
                                                    f"go in .github/scan/): {path}")
                self.assertNoSamplesLeft(repo)

    def test_a_page_without_one_passes_the_refusal(self):
        page = "<!DOCTYPE html>\n<html lang=\"en\">\n<body>\n<!-- a comment -->\n</body>\n</html>\n"
        repo = Repo(self.tmp, {**FILES, "src/index.html": page}, eslint="stub")
        code, out = repo.scan()
        self.assertEqual(code, 0, out)
        self.assertIn("REPORT: eslint, 0 finding(s)", out)

    def test_nothing_to_scan_fails(self):  # F7
        repo = Repo(self.tmp, {"tool.py": "print(1)\n"}, eslint="stub", track_config=False)
        self.assertCouldntLook(repo.scan(), "nothing to scan")

    def test_a_missing_exceptions_file_fails(self):  # R7: it may be empty, but must exist
        repo = Repo(self.tmp, FILES, eslint="stub")
        git(repo.root, "rm", "-q", "--", ".github/scan/eslint-allowed.txt")
        self.assertCouldntLook(repo.scan(), "missing .github/scan/eslint-allowed.txt")


class ReportReadingTest(Base):
    """R6, F5, F6, F10: how the scan reads ESLint's report, with a stub in ESLint's place."""

    def repo(self) -> Repo:
        return Repo(self.tmp, FILES, eslint="stub")

    def test_a_clean_run_passes_and_names_how_many_files_it_linted(self):
        repo = self.repo()
        code, out = repo.scan()
        self.assertEqual(code, 0, out)
        self.assertIn("ok   catches its known samples", out)
        # The two files, and the configuration folder's three, which are linted too.
        self.assertIn("eslint linted 5 file(s)", out)
        self.assertIn("REPORT: eslint, 0 finding(s)", out)
        self.assertNoSamplesLeft(repo)

    def test_eslint_failing_is_couldnt_look(self):
        result = self.repo().scan(stub="exit2")
        self.assertCouldntLook(result, "eslint failed (exit 2)")

    def test_a_crash_names_its_error_file_and_rule_and_no_absolute_path(self):  # F15
        repo = self.repo()
        code, out = repo.scan(stub="crash")
        self.assertCouldntLook((code, out), "eslint failed (exit 2): TypeError: Cannot read properties")
        self.assertRegex(out, r"Occurred while linting [^/ ][^ ]*:1 ")  # relative to the checkout
        self.assertIn('Rule: "capitalized-comments"', out)
        self.assertNotIn(str(repo.root), out)
        self.assertNotIn("applyStep", out)

    def test_a_file_left_out_of_the_report_is_couldnt_look(self):
        self.assertCouldntLook(self.repo().scan(stub="missing"), "couldn't look: eslint left out of its report")

    def test_a_file_reported_that_wasnt_given_is_couldnt_look(self):
        self.assertCouldntLook(self.repo().scan(stub="extra"), "file(s) it wasn't given")

    def test_a_message_with_no_rule_is_couldnt_look(self):  # F6
        self.assertCouldntLook(self.repo().scan(stub="null-rule"), "a message with no rule")

    def test_a_fatal_message_is_couldnt_look(self):  # F5
        self.assertCouldntLook(self.repo().scan(stub="fatal"), "a fatal message (a file ESLint could not parse)")

    def test_a_fatal_message_with_no_line_is_couldnt_look(self):  # F5, F14
        self.assertCouldntLook(self.repo().scan(stub="fatal-no-line"), "a fatal message (a file ESLint could not parse)")

    def test_a_finding_at_line_0_is_hashed_as_line_1(self):  # R7: a finding about the whole file
        repo = self.repo()
        code, out = repo.scan(mode="gate", stub="line0")
        self.assertEqual(code, 1, out)
        # The stub puts it on the first file it was given, whichever that is.
        m = re.search(r"^stub/file-level\t([^\t:]+):1:1\t([0-9a-f]{64})$", out, re.M)
        self.assertIsNotNone(m, out)
        path, digest = m.group(1), m.group(2)
        first = (repo.root / path).read_text().splitlines()[0].strip()
        self.assertEqual(digest, hashlib.sha256(first.encode()).hexdigest())
        allowed = repo.root / ".github/scan/eslint-allowed.txt"
        allowed.write_text(allowed.read_text() + f"finding\tstub/file-level\t{path}\t{digest}\ta test\n")
        code, out = repo.scan(mode="gate", stub="line0")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS: eslint found nothing", out)

    def test_a_suppressed_message_is_couldnt_look(self):
        self.assertCouldntLook(self.repo().scan(stub="suppressed"), "suppressed messages (a suppression)")

    def test_a_known_sample_not_caught_fails(self):
        repo = self.repo()
        self.assertCouldntLook(repo.scan(stub="miss-sample"),
                               "did not catch its known sample .github/eslint/known-bad/browser.js with no-eval")
        self.assertNoSamplesLeft(repo)

    def test_a_finding_at_warn_still_counts(self):  # F10
        code, out = self.repo().scan(stub="warn")
        self.assertEqual(code, 0, out)
        self.assertIn("REPORT: eslint, 1 finding(s)", out)

    def test_the_gate_names_each_finding_by_rule_file_and_line_and_never_its_message(self):
        code, out = self.repo().scan(mode="gate", actions=True, stub="findings")
        self.assertEqual(code, 1, out)
        self.assertIn("stub/rule\tsrc/js/app.js:1:1", out)
        self.assertNotIn(SECRET_MESSAGE, out)
        self.assertNotIn(SECRET_SOURCE, out)

    def test_findings_on_one_line_count_once_each_and_alike_in_both_modes(self):  # R8
        repo = self.repo()
        for actions in (True, False):
            code, out = repo.scan(actions=actions, stub="one-line")
            self.assertEqual(code, 0, out)
            self.assertIn("REPORT: eslint, 2 finding(s)", out)
        code, out = repo.scan(mode="gate", stub="one-line")
        self.assertEqual(code, 1, out)
        self.assertEqual(len(re.findall(r"^stub/rule\t[^\t:]+:1:(1|5)\t[0-9a-f]{64}$", out, re.M)), 2, out)

    def test_the_report_prints_only_the_count(self):  # R8
        code, out = self.repo().scan(actions=True, stub="findings")
        self.assertEqual(code, 0, out)
        self.assertIn("REPORT: eslint, 5 finding(s)", out)
        for text in ("stub/rule", "src/js/app.js", "docs/guide.md", SECRET_MESSAGE, SECRET_SOURCE):
            self.assertNotIn(text, out)


@unittest.skipUnless(ESLINT.exists(), "ESLint isn't installed in .github/eslint/node_modules: "
                     "run .github/scripts/install-scanner.sh eslint (Script tests installs it in CI)")
class PinnedEslintTest(Base):
    """The scan with the pinned ESLint and the repository's configuration."""

    @staticmethod
    def findings(out: str) -> list[tuple[str, str, int, str]]:
        """The findings a gate run outside Actions prints (rule, file:line:column,
        hash), as rule, file, line, hash."""
        return [(m[1], m[2], int(m[3]), m[4])
                for m in re.finditer(r"^(\S+)\t([^\t:]+):(\d+):\d+\t([0-9a-f]{64})$", out, re.M)]

    def test_a_run_over_a_file_of_each_kind_reports_its_count_and_leaves_no_samples(self):
        files = {
            "src/js/app.js": "document.title = \"x\";\n",
            "src/index.html": "<!DOCTYPE html>\n<html lang=\"en\">\n<head><title>t</title></head>\n<body><p>x</p></body>\n</html>\n",
            "src/css/site.css": "p {\n  color: red;\n}\n",
            "src/content.json": "{\n  \"a\": 1\n}\n",
            "docs/guide.md": "# Guide\n\nText.\n",
            "lambda/fn/index.mjs": "export const handler = async () => 1;\n",
        }
        repo = Repo(self.tmp, files)
        code, out = repo.scan(actions=True)
        self.assertEqual(code, 0, out)
        self.assertIn("ok   catches its known samples", out)
        tracked = [p for p in git(repo.root, "ls-files").splitlines()
                   if re.search(r"\.(js|mjs|cjs|html?|css|json|md)$", p, re.I)]
        self.assertIn(f"eslint linted {len(tracked)} file(s)", out)
        self.assertRegex(out, r"REPORT: eslint, \d+ finding\(s\)")
        # The public log names no rule and no linted file (R8).
        for path in tracked:
            self.assertNotIn(path, out.replace(".github/scan/eslint-allowed.txt", ""))
        self.assertNotRegex(out, r"\b(no-undef|@stylistic/|unicorn/|n/)\S*")
        self.assertNoSamplesLeft(repo)

    def test_globals_and_imports(self):  # F3, F4
        files = {
            "src/js/app.js": "document.title = \"x\";\nnotDeclaredAnywhere.go();\n",
            "lambda/fn/index.mjs": ("import { S3Client } from \"@aws-sdk/client-s3\";\n"
                                    "import thing from \"not-a-provided-package\";\n"
                                    "export const handler = () => [S3Client, thing];\n"),
        }
        repo = Repo(self.tmp, files)
        code, out = repo.scan(mode="gate")
        self.assertEqual(code, 1, out)
        found = self.findings(out)
        undef = {(f, line) for rule, f, line, _ in found if rule == "no-undef"}
        self.assertIn(("src/js/app.js", 2), undef, out)       # not declared: reported
        self.assertNotIn(("src/js/app.js", 1), undef, out)    # document: declared
        missing = {line for rule, f, line, _ in found
                   if f == "lambda/fn/index.mjs" and rule in ("n/no-missing-import", "import-x/no-unresolved")}
        self.assertIn(2, missing, out)                        # not provided: reported
        self.assertNotIn(1, missing, out)                     # the AWS SDK: named as provided

    def test_javascript_in_any_folder_is_linted_not_refused(self):  # R4: the tsconfig names every file R2 picks
        # Folders the repository doesn't have today, dot-folders among them:
        # a file the TypeScript project left out would draw a fatal message.
        files = {path: "export const a = 1;\n"
                 for path in ("top.js", ".github/scripts/helper.mjs", "tools/run.cjs", "src/.hidden/x.js")}
        repo = Repo(self.tmp, files)
        code, out = repo.scan()
        self.assertEqual(code, 0, out)
        self.assertNotIn("couldn't look", out)
        tracked = [p for p in git(repo.root, "ls-files").splitlines()
                   if re.search(r"\.(js|mjs|cjs|html?|css|json|md)$", p, re.I)]
        self.assertIn(f"eslint linted {len(tracked)} file(s)", out)

    def test_unicorn_rules_its_presets_turn_off_are_on(self):  # R4: e.g. a javascript: link in Markdown
        repo = Repo(self.tmp, {"docs/guide.md": "# Guide\n\nA [link](javascript:void(0)).\n"})
        code, out = repo.scan(mode="gate")
        self.assertEqual(code, 1, out)
        self.assertIn(("unicorn/no-javascript-url", "docs/guide.md", 3),
                      {f[:3] for f in self.findings(out)}, out)

    def test_a_deprecated_rule_a_preset_turns_on_stays_off(self):  # R4: deprecated
        # eslint-plugin-n's `all` turns on n/shebang, deprecated for n/hashbang;
        # both look for a package.json to say whether the file may have one.
        repo = Repo(self.tmp, {"lambda/fn/run.mjs": "#!/usr/bin/env node\nexport const a = 1;\n",
                               "lambda/fn/package.json": "{\n  \"private\": true\n}\n"})
        code, out = repo.scan(mode="gate")
        self.assertEqual(code, 1, out)
        rules = {f[0] for f in self.findings(out) if f[1] == "lambda/fn/run.mjs"}
        self.assertIn("n/hashbang", rules, out)
        self.assertNotIn("n/shebang", rules, out)

    def test_a_directive_comment_is_couldnt_look(self):
        repo = Repo(self.tmp, {"src/js/app.js": "/* eslint-disable */\ndocument.title = \"x\";\n"})
        self.assertCouldntLook(repo.scan(), "src/js/app.js: a message with no rule")

    def test_a_file_it_cant_parse_is_couldnt_look(self):  # F5
        repo = Repo(self.tmp, {"src/css/site.css": "p {\n  color: red;\n}\n", "src/content.json": "{ \"a\": \n"})
        self.assertCouldntLook(repo.scan(), "src/content.json: a fatal message")

    def test_a_file_eslint_ignores_is_couldnt_look(self):  # F6: picked, but not linted
        repo = Repo(self.tmp, {"src/css/site.css": "p {\n  color: red;\n}\n",
                               "docs/node_modules/x.css": "p {\n  color: red;\n}\n"})
        self.assertCouldntLook(repo.scan(), "docs/node_modules/x.css: a message with no rule")

    def test_a_suppressions_file_git_doesnt_track_is_still_caught(self):
        repo = Repo(self.tmp, {"src/js/app.js": "notDeclaredAnywhere.go();\n"})
        # Untracked, so not refused; ESLint applies it by itself.
        repo.write("eslint-suppressions.json",
                   json.dumps({"src/js/app.js": {"no-undef": {"count": 1}}}) + "\n")
        self.assertCouldntLook(repo.scan(), "src/js/app.js: suppressed messages")

    def test_exceptions_listed_changed_and_stale(self):  # R7, F9, F14
        # No line break at the end: a finding at one point, with no endLine.
        repo = Repo(self.tmp, {"src/js/app.js": "document.title = \"x\";"})
        code, out = repo.scan(mode="gate")
        self.assertEqual(code, 1, out)
        found = self.findings(out)
        self.assertTrue(found, out)
        eol = [f for f in found if f[0].endswith("eol-last")]
        self.assertTrue(eol, f"expected an eol-last finding: {out}")
        allowed = repo.root / ".github/scan/eslint-allowed.txt"
        header = allowed.read_text()
        entries = sorted({f"finding\t{rule}\t{f}\t{h}\ta test" for rule, f, _, h in found})
        allowed.write_text(header + "".join(e + "\n" for e in entries))
        # Every finding listed: the gate passes.
        code, out = repo.scan(mode="gate")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS: eslint found nothing", out)
        self.assertIn(f"{len(entries)} of {len(entries)} exception(s) in use", out)
        # A changed line under the listed findings: they count again, and the
        # entries for the old line are stale.
        repo.write("src/js/app.js", "document.title = \"y\";")
        code, out = repo.scan(mode="gate")
        self.assertEqual(code, 1, out)
        self.assertTrue(any(f[0].endswith("eol-last") for f in self.findings(out)), out)
        self.assertIn("no longer match; remove them", out)
        # Back as it was, with one entry more that matches nothing: the
        # report warns and passes, the gate fails.
        repo.write("src/js/app.js", "document.title = \"x\";")
        stale = f"finding\tno-eval\tsrc/js/app.js\t{'0' * 64}\ta test\n"
        allowed.write_text(header + "".join(e + "\n" for e in entries) + stale)
        code, out = repo.scan(mode="report")
        self.assertEqual(code, 0, out)
        self.assertIn("::warning title=eslint::1 exception(s) in .github/scan/eslint-allowed.txt no longer match", out)
        code, out = repo.scan(mode="gate")
        self.assertEqual(code, 1, out)
        self.assertIn("1 exception(s) in .github/scan/eslint-allowed.txt no longer match", out)


class ScanLocallyNodeTest(Base):
    """F13: scan-locally.sh eslint stops when npm refuses the Node version."""

    def test_npm_refusing_the_node_version_stops_the_scan(self):
        repo = Repo(self.tmp, FILES, eslint="stub")
        shutil.copy2(REPO / ".github/scripts/scan-locally.sh", repo.root / ".github/scripts/scan-locally.sh")
        bindir = self.tmp / "bin"
        bindir.mkdir()
        (bindir / "node").write_text("#!/bin/sh\necho v18.0.0\n")
        (bindir / "npm").write_text(
            "#!/bin/sh\n"
            "echo 'npm error code EBADENGINE' >&2\n"
            "echo 'npm error notsup Required: {\"node\":\">=20.19.0\"}' >&2\n"
            "echo 'npm error notsup Actual:   {\"npm\":\"11.20.0\",\"node\":\"v18.0.0\"}' >&2\n"
            "exit 1\n")
        for f in bindir.iterdir():
            f.chmod(0o755)
        env = {k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"}
        env.update(GIT_ENV)
        env["PATH"] = f"{bindir}:{os.environ['PATH']}"
        p = subprocess.run([BASH, str(repo.root / ".github/scripts/scan-locally.sh"), "eslint"],
                           cwd=repo.root, capture_output=True, text=True, env=env, timeout=120)
        out = p.stdout + p.stderr
        self.assertEqual(p.returncode, 2, out)
        self.assertIn("EBADENGINE", out)
        self.assertIn('Required: {"node":">=20.19.0"}', out)
        self.assertIn("npm ci in .github/eslint refused or failed with Node v18.0.0", out)
        self.assertNotIn("catches its known samples", out)
        self.assertTrue(out.rstrip().endswith("WORK COMPLETE: scan-locally exit 2"), out)


if __name__ == "__main__":
    unittest.main()
