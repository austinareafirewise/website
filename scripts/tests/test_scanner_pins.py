"""Tests for .github/scripts/scanner-pins.py (spec 0006, R1 and R3).

    python3 -m unittest discover -s scripts/tests

Each test builds a throwaway repository holding a copy of the script and
of the files it reads (tools.env, the install-gitleaks action and
security-scan.yml copied from this repository, so their real format is
what is parsed), and a made-up set of releases served from a fixtures
folder ($SCANNER_PINS_FIXTURES), so nothing goes to the network. The clock
is fixed at 2026-12-08T12:00:00Z, so the cutoff is 2026-12-01T00:00:00Z.
A fake uv on PATH stands in for the real one. Every test checks the exit
status and the output, and every refusal or failure that every file is
left byte for byte as it was.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / ".github/scripts/scanner-pins.py"
NOW = "2026-12-08T12:00:00Z"
CUTOFF = "2026-12-01T00:00:00Z"
OLD = "2026-10-01T10:00:00Z"            # well past the wait
NEWER_OK = "2026-11-20T10:00:00Z"       # past the wait, newer than OLD
TOO_NEW = "2026-12-05T10:00:00Z"        # not past the wait
CUTOFF_DAY = "2026-12-01T00:00:01Z"     # the cutoff's day, after 00:00
JUST_BEFORE = "2026-11-30T23:59:59Z"    # just before the cutoff

GH_TOOLS = {
    "actionlint": ("rhysd/actionlint", "actionlint_{v}_linux_amd64.tar.gz",
                   "actionlint_{v}_checksums.txt", "ACTIONLINT", "1.7.12"),
    "shellcheck": ("koalaman/shellcheck", "shellcheck-v{v}.linux.x86_64.tar.xz",
                   None, "SHELLCHECK", "0.11.0"),
    "trufflehog": ("trufflesecurity/trufflehog",
                   "trufflehog_{v}_linux_amd64.tar.gz",
                   "trufflehog_{v}_checksums.txt", "TRUFFLEHOG", "3.99.7"),
    "gitleaks": ("gitleaks/gitleaks", "gitleaks_{v}_linux_x64.tar.gz",
                 "gitleaks_{v}_checksums.txt", None, "8.30.1"),
}
PY_TOOLS = ["bandit", "cfn-lint", "checkov", "semgrep", "zizmor"]
EXIF_PATH = "https://cpan.metacpan.org/authors/id/E/EX/EXIFTOOL"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def commit_sha(n: int) -> str:
    """A made-up 40-character commit ID, the length of a git SHA."""
    return hashlib.sha256(f"commit {n}".encode()).hexdigest()[:40]


FAKE_UV = r'''#!/usr/bin/env python3
import os, sys
args = sys.argv[1:]
with open(os.environ["FAKE_UV_LOG"], "a") as log:
    log.write(" ".join(args) + "\n")
if os.environ.get("FAKE_UV_FAIL"):
    sys.stderr.write("  x No solution found when resolving dependencies\n")
    sys.exit(1)
src = args[-3]
out = args[-1]
if os.environ.get("FAKE_UV_OUT"):
    # The file a real uv would write for this test's case.
    with open(os.environ["FAKE_UV_OUT"]) as f:
        body = f.read()
    with open(out, "w") as f:
        f.write(body)
    sys.exit(0)
cut = args[args.index("--exclude-newer") + 1]
with open(src) as f:
    body = f.read()
with open(out, "w") as f:
    f.write(body + "    # via -r " + src + "\n" + "# exclude-newer " + cut + "\n")
'''


class World:
    """A made-up set of releases, and the repository files that pin them."""

    def __init__(self, root: Path, fixtures: Path):
        self.root, self.fixtures = root, fixtures
        self.urls: dict = {}
        self.n = 0
        self.gh: dict = {}       # repo -> list of releases
        self.pypi: dict = {}     # project -> {version: [files]}
        self.cpan: list = []
        self.cpan_checksums: dict = {}   # file name -> sha256
        self.commits: list = []  # newest first
        self.fail: set = set()   # URLs that fail
        self.pins: dict = {}

    # serving
    def serve(self, url: str, body: bytes) -> None:
        self.n += 1
        name = f"f{self.n}"
        (self.fixtures / name).write_bytes(body)
        self.urls[url] = name

    # GitHub releases
    def gh_release(self, tool, version, when, prerelease=False, draft=False,
                   digest=True, body=None, checksums_body=None,
                   digest_value=None, file_dates=None, sums_dates=None,
                   no_file=False, no_sums=False):
        """A release; its files' created_at and updated_at are its own
        time unless file_dates or sums_dates (created, updated) say
        otherwise ("undated" for a file with no dates; None, the default,
        for the release's own time); no_file and no_sums leave a file out."""
        repo, asset_fmt, sums_fmt, _, _ = GH_TOOLS[tool]
        tag = f"v{version}"
        name = asset_fmt.format(v=version)
        data = body if body is not None else f"{tool} {version}".encode()
        url = f"https://github.com/{repo}/releases/download/{tag}/{name}"
        self.serve(url, data)
        dated = when or OLD
        asset = {"name": name, "browser_download_url": url}
        asset.update(self.dates(file_dates, dated))
        if digest:
            asset["digest"] = "sha256:" + (digest_value or sha(data))
        assets = [] if no_file else [asset]
        if sums_fmt and not no_sums:
            sname = sums_fmt.format(v=version)
            surl = f"https://github.com/{repo}/releases/download/{tag}/{sname}"
            text = checksums_body if checksums_body is not None else \
                f"{sha(b'other')}  other.zip\n{sha(data)}  {name}\n"
            self.serve(surl, text.encode())
            sums = {"name": sname, "browser_download_url": surl,
                    "digest": "sha256:" + sha(text.encode())}
            sums.update(self.dates(sums_dates, dated))
            assets.append(sums)
        self.gh.setdefault(repo, []).insert(0, {
            "tag_name": tag, "published_at": None if draft else when,
            "prerelease": prerelease, "draft": draft, "assets": assets})
        return data

    @staticmethod
    def dates(given, default):
        if given is None:
            return {"created_at": default, "updated_at": default}
        if given == "undated":
            return {}
        return {"created_at": given[0], "updated_at": given[1]}

    # PyPI
    def py_release(self, project, version, when, yanked=False):
        self.pypi.setdefault(project, {})[version] = [
            {"upload_time_iso_8601": when, "yanked": yanked},
            {"upload_time_iso_8601": when.replace("10:00", "11:00"),
             "yanked": yanked}]

    # CPAN
    def cpan_release(self, version, when, maturity="released", status="cpan",
                     body=None, listed=True, listed_sha=None):
        name = f"Image-ExifTool-{version}.tar.gz"
        data = body if body is not None else f"exiftool {version}".encode()
        self.serve(f"{EXIF_PATH}/{name}", data)
        if listed:
            self.cpan_checksums[name] = listed_sha or sha(data)
        self.cpan.insert(0, {"version": version, "date": when.rstrip("Z"),
                             "maturity": maturity, "status": status,
                             "authorized": True})
        return data

    # Semgrep's rules
    def commit(self, when, parents):
        self.n += 1
        s = commit_sha(self.n)
        self.commits.append({"sha": s, "commit": {"committer": {"date": when}},
                             "parents": [{"sha": p} for p in parents]})
        return s

    def write(self) -> None:
        for repo, rels in self.gh.items():
            self.serve(f"https://api.github.com/repos/{repo}/releases"
                       "?per_page=100&page=1", json.dumps(rels).encode())
        for project, rels in self.pypi.items():
            self.serve(f"https://pypi.org/pypi/{project}/json",
                       json.dumps({"releases": rels}).encode())
        self.serve("https://fastapi.metacpan.org/v1/release/versions/"
                   "Image-ExifTool",
                   json.dumps({"releases": self.cpan}).encode())
        entry = ("  '{}' => {{\n    'mtime' => '2026-04-07',\n"
                 "    'sha256' => '{}',\n    'size' => 1\n  }},\n")
        text = "$cksum = {\n" + "".join(
            entry.format(n, s)
            for n, s in self.cpan_checksums.items()) + "};\n"
        self.serve(f"{EXIF_PATH}/CHECKSUMS", text.encode())
        self.serve("https://api.github.com/repos/semgrep/semgrep-rules",
                   json.dumps({"default_branch": "develop"}).encode())
        listed = sorted(self.commits,
                        key=lambda c: c["commit"]["committer"]["date"],
                        reverse=True)
        # The head of the branch comes first, as GitHub lists it.
        head = self.commits[-1]
        listed.remove(head)
        listed.insert(0, head)
        self.serve("https://api.github.com/repos/semgrep/semgrep-rules/"
                   "commits?sha=develop&per_page=100&page=1",
                   json.dumps(listed).encode())
        for url in self.fail:
            self.urls[url] = None
        (self.fixtures / "urls.json").write_text(json.dumps(self.urls))


class ScannerPinsTest(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.root = base / "repo"
        self.fixtures = base / "fixtures"
        self.bin = base / "bin"
        for d in (self.fixtures, self.bin):
            d.mkdir()
        for rel in (".github/scripts/scanner-pins.py", ".github/scan/tools.env",
                    ".github/actions/install-gitleaks/action.yml",
                    ".github/workflows/security-scan.yml"):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / rel, self.root / rel)
        req = self.root / ".github/scan/requirements"
        req.mkdir(parents=True)
        for tool in PY_TOOLS:
            (req / f"{tool}.in").write_text(f"{tool}==1.0.0\n")
            (req / f"{tool}.txt").write_text(f"{tool}==1.0.0 \\\n    --hash=x\n")
        (self.root / "TODO.md").write_text(
            "| ID | Item |\n| --- | --- |\n| T50 | Keep pins current |\n"
            "| T7 | Something else |\n")
        (self.root / ".github/scan/pin-holds.txt").write_text(
            "# holds\n\n")
        uv = self.bin / "uv"
        uv.write_text(FAKE_UV)
        uv.chmod(0o755)
        self.uv_log = base / "uv.log"
        self.w = World(self.root, self.fixtures)
        self.default_world()

    # --- the default world: every pin current ---------------------------
    def default_world(self):
        w = self.w
        for tool, (_, _, _, env, version) in GH_TOOLS.items():
            data = w.gh_release(tool, version, OLD)
            self.set_pin(tool, version, sha(data))
        exif = w.cpan_release("13.55", OLD)
        self.set_pin("exiftool", "13.55", sha(exif))
        for tool in PY_TOOLS:
            w.py_release(tool, "1.0.0", OLD)
        first = w.commit("2026-09-01T10:00:00Z", [])
        self.rules_pin = w.commit(OLD, [first])
        self.set_rules(self.rules_pin)

    def set_pin(self, tool, version, digest):
        if tool == "gitleaks":
            p = self.root / ".github/actions/install-gitleaks/action.yml"
            t = p.read_text()
            t = re.sub(r"(GITLEAKS_VERSION:\s*)\S+", rf"\g<1>{version}", t)
            t = re.sub(r"(GITLEAKS_SHA256:\s*)\S+", rf"\g<1>{digest}", t)
            p.write_text(t)
            return
        env = "EXIFTOOL" if tool == "exiftool" else GH_TOOLS[tool][3]
        p = self.root / ".github/scan/tools.env"
        t = p.read_text()
        t = re.sub(rf"^{env}_VERSION=.*$", f"{env}_VERSION={version}", t, flags=re.M)
        t = re.sub(rf"^{env}_SHA256=.*$", f"{env}_SHA256={digest}", t, flags=re.M)
        p.write_text(t)

    def set_rules(self, ref):
        p = self.root / ".github/workflows/security-scan.yml"
        t = p.read_text()
        t = re.sub(r"(repository: semgrep/semgrep-rules\n\s*ref: )\S+",
                   rf"\g<1>{ref}", t)
        p.write_text(t)

    # --- running ----------------------------------------------------------
    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()}

    def run_script(self, *args, uv_fail=False, uv_out=None):
        self.w.write()
        env = {k: v for k, v in os.environ.items()
               if k not in ("GH_TOKEN", "GITHUB_TOKEN")}
        env.update(SCANNER_PINS_FIXTURES=str(self.fixtures),
                   SCANNER_PINS_NOW=NOW, FAKE_UV_LOG=str(self.uv_log),
                   PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}")
        if uv_fail:
            env["FAKE_UV_FAIL"] = "1"
        if uv_out is not None:
            out_file = self.fixtures.parent / "uv-out.txt"
            out_file.write_text(uv_out)
            env["FAKE_UV_OUT"] = str(out_file)
        r = subprocess.run([sys.executable, "-I",
                            str(self.root / ".github/scripts/scanner-pins.py"),
                            *args], cwd=self.root, env=env,
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stderr, "", "nothing goes to stderr")
        return r.returncode, r.stdout

    def report(self):
        return self.run_script("report")

    def assert_line(self, out, pattern):
        self.assertRegex(out, re.compile(pattern, re.M))

    def assert_unchanged_after(self, before, code, out, expected_code):
        self.assertEqual(code, expected_code, out)
        self.assertIn("nothing changed", out)
        self.assertEqual(self.snapshot(), before, "a file changed")

    # ======================= report (R1) ================================
    def test_all_current(self):
        code, out = self.report()
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^cutoff 2026-12-01T00:00:00Z")
        for pin in ["actionlint", "shellcheck", "trufflehog", "exiftool",
                    "gitleaks", *PY_TOOLS, "semgrep-rules"]:
            self.assert_line(out, rf"^{pin}: current: ")
        self.assert_line(out, r"^result: 11 current, 0 behind, 0 held, "
                              r"0 couldn't look$")
        self.assert_line(out, r"^exit 0: every pin is current or held$")

    def test_one_behind(self):
        self.w.gh_release("trufflehog", "3.100.1", NEWER_OK)
        code, out = self.report()
        self.assertEqual(code, 1, out)
        self.assert_line(out, r"^trufflehog: behind: 3\.99\.7 \(2026-10-01\); "
                              r"newest past the wait 3\.100\.1 \(2026-11-20\)$")
        self.assert_line(out, r"^result: 10 current, 1 behind, 0 held, "
                              r"0 couldn't look$")

    def test_release_not_past_the_wait_ignored(self):
        self.w.gh_release("actionlint", "1.8.0", TOO_NEW)
        self.w.py_release("semgrep", "1.2.0", TOO_NEW)
        code, out = self.report()
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^actionlint: current: 1\.7\.12 .*newest past "
                              r"the wait 1\.7\.12 ")
        self.assert_line(out, r"^semgrep: current: 1\.0\.0 ")

    def test_cutoff_day_after_midnight_ignored(self):
        self.w.py_release("zizmor", "1.1.0", CUTOFF_DAY)
        code, out = self.report()
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^zizmor: current: 1\.0\.0 ")

    def test_just_before_cutoff_counted(self):
        self.w.py_release("zizmor", "1.1.0", JUST_BEFORE)
        code, out = self.report()
        self.assertEqual(code, 1, out)
        self.assert_line(out, r"^zizmor: behind: 1\.0\.0 .*newest past the "
                              r"wait 1\.1\.0 \(2026-11-30\)$")

    def test_prerelease_draft_and_yanked_ignored(self):
        self.w.gh_release("actionlint", "1.8.0", NEWER_OK, prerelease=True)
        self.w.gh_release("gitleaks", "8.31.0", NEWER_OK, draft=True)
        self.w.py_release("bandit", "1.1.0", NEWER_OK, yanked=True)
        self.w.py_release("checkov", "1.1.0rc1", NEWER_OK)
        self.w.py_release("cfn-lint", "1.1.0.dev3", NEWER_OK)
        self.w.cpan_release("13.60", NEWER_OK, maturity="developer")
        code, out = self.report()
        self.assertEqual(code, 0, out)
        for pin in ("actionlint", "gitleaks", "bandit", "checkov", "cfn-lint",
                    "exiftool"):
            self.assert_line(out, rf"^{pin}: current: ")
        self.assertNotIn("1.8.0", out)
        self.assertNotIn("rc1", out)

    def test_higher_version_uploaded_first_is_newest(self):
        self.w.py_release("semgrep", "1.2.0", "2026-11-01T10:00:00Z")
        self.w.py_release("semgrep", "1.1.5", "2026-11-10T10:00:00Z")
        self.w.gh_release("shellcheck", "0.12.0", "2026-11-01T10:00:00Z")
        self.w.gh_release("shellcheck", "0.11.1", "2026-11-10T10:00:00Z")
        code, out = self.report()
        self.assertEqual(code, 1, out)
        self.assert_line(out, r"^semgrep: behind: .*newest past the wait "
                              r"1\.2\.0 \(2026-11-01\)$")
        self.assert_line(out, r"^shellcheck: behind: .*newest past the wait "
                              r"0\.12\.0 \(2026-11-01\)$")

    def test_cpan_orders_decimal_versions(self):
        self.w.cpan_release("13.6", "2026-11-01T10:00:00Z")
        self.w.cpan_release("13.58", "2026-11-10T10:00:00Z")
        code, out = self.report()
        self.assertEqual(code, 1, out)
        self.assert_line(out, r"^exiftool: behind: 13\.55 .*newest past the "
                              r"wait 13\.6 \(2026-11-01\)$")

    def _merged_branch(self):
        """The pin, a newer commit past the wait on the branch's first-parent
        history, a commit made on a side branch before the cutoff and merged
        after it, and the merge at the head."""
        w = self.w
        main_new = w.commit("2026-11-20T10:00:00Z", [self.rules_pin])
        side = w.commit("2026-11-28T10:00:00Z", [self.rules_pin])
        merge = w.commit("2026-12-05T10:00:00Z", [main_new, side])
        return main_new, side, merge

    def test_rules_commit_merged_after_cutoff_not_taken(self):
        main_new, side, merge = self._merged_branch()
        code, out = self.report()
        self.assertEqual(code, 1, out)
        self.assert_line(out, rf"^semgrep-rules: behind: {self.rules_pin} .*"
                              rf"newest past the wait {main_new} \(2026-11-20\)$")
        self.assertNotIn(side, out)
        self.assertNotIn(merge, out)

    def test_pin_not_a_usable_release(self):
        cases = {
            "yanked": lambda: self.w.py_release("bandit", "1.0.0", OLD,
                                                yanked=True),
            "pre-release": lambda: self.w.gh["koalaman/shellcheck"][0]
            .update(prerelease=True),
            "missing": lambda: self.w.pypi["checkov"].pop("1.0.0"),
            "not past the wait": lambda: self.w.py_release("zizmor", "1.0.0",
                                                           TOO_NEW),
            "no longer on CPAN": lambda: self.w.cpan[-1]
            .update(status="backpan"),
        }
        expect = {
            "yanked": r"^bandit: couldn't look: 1\.0\.0 is a pre-release, "
                      r"draft or yanked release$",
            "pre-release": r"^shellcheck: couldn't look: 0\.11\.0 is a "
                           r"pre-release, draft or yanked release$",
            "missing": r"^checkov: couldn't look: 1\.0\.0 isn't a release on "
                       r"its source$",
            "not past the wait": r"^zizmor: couldn't look: 1\.0\.0 isn't past "
                                 r"the wait$",
            "no longer on CPAN": r"^exiftool: couldn't look: 13\.55 is no "
                                 r"longer on CPAN, so CPAN's CHECKSUMS can't "
                                 r"check it: move exiftool$",
        }
        for name, change in cases.items():
            with self.subTest(name):
                self.setUp()
                change()
                code, out = self.report()
                self.assertEqual(code, 2, out)
                self.assert_line(out, expect[name])
                self.assert_line(out, r"^result: 10 current, 0 behind, 0 held, "
                                      r"1 couldn't look$")
                self.assert_line(out, r"^exit 2: couldn't look")

    def test_rules_pin_not_on_first_parent_history(self):
        w = self.w
        side = w.commit("2026-10-05T10:00:00Z", [self.rules_pin])
        w.commit("2026-10-20T10:00:00Z", [self.rules_pin, side])
        self.set_rules(side)
        code, out = self.report()
        self.assertEqual(code, 2, out)
        self.assert_line(out, rf"^semgrep-rules: couldn't look: {side} isn't on "
                              r"the default branch's first-parent history$")

    def test_pin_missing_from_a_file(self):
        p = self.root / ".github/scan/tools.env"
        p.write_text(re.sub(r"^SHELLCHECK_SHA256=.*\n", "", p.read_text(),
                            flags=re.M))
        code, out = self.report()
        self.assertEqual(code, 2, out)
        self.assert_line(out, r"^shellcheck: couldn't look: no single VERSION "
                              r"and SHA256 pair in tools.env$")
        self.assertNotRegex(out, r"(?m)^shellcheck: current")

    def test_named_in_file_missing(self):
        (self.root / ".github/scan/requirements/zizmor.in").unlink()
        code, out = self.report()
        self.assertEqual(code, 2, out)
        self.assert_line(out, r"^zizmor: couldn't look: requirements/zizmor\.in "
                              r"is missing$")

    def test_extra_pins(self):
        cases = {
            "tools.env": lambda: self.append(
                ".github/scan/tools.env",
                "\nFOO_VERSION=1.0\nFOO_SHA256=" + "0" * 64 + "\n"),
            "in file": lambda: (self.root / ".github/scan/requirements/"
                                "ruff.in").write_text("ruff==0.1.0\n"),
            "in line": lambda: self.append(
                ".github/scan/requirements/bandit.in", "six==1.0\n"),
            "rules": self._second_rules_checkout,
        }
        expect = {
            "tools.env": r"^tools\.env FOO: couldn't look: a pin the record "
                         r"doesn't name$",
            "in file": r"^requirements/ruff\.in: couldn't look: a pin the record "
                       r"doesn't name$",
            "in line": r"^requirements/bandit\.in: couldn't look: a line other "
                       r"than the tool's own$",
            "rules": r"^security-scan\.yml: couldn't look: 2 checkouts of "
                     r"semgrep/semgrep-rules; the record names one$",
        }
        for name, change in cases.items():
            with self.subTest(name):
                self.setUp()
                change()
                code, out = self.report()
                self.assertEqual(code, 2, out)
                self.assert_line(out, expect[name])
                self.assert_line(out, r"^exit 2: couldn't look")

    def append(self, rel, text):
        with (self.root / rel).open("a") as fh:
            fh.write(text)

    def _second_rules_checkout(self):
        p = self.root / ".github/workflows/security-scan.yml"
        p.write_text(p.read_text() + (
            "      - name: More rules\n"
            "        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1\n"
            "        with:\n"
            "          repository: semgrep/semgrep-rules\n"
            f"          ref: {self.rules_pin}\n"
            "          path: .scan/more\n"))

    def test_source_fails(self):
        self.w.fail.add("https://pypi.org/pypi/checkov/json")
        code, out = self.report()
        self.assertEqual(code, 2, out)
        self.assert_line(out, r"^checkov: couldn't look: its source failed "
                              r"\(ConnectionError\)$")
        self.assertNotIn("http", out, "no URL or error message printed")
        self.assertNotIn("fixture:", out)

    def test_held_pin(self):
        self.w.gh_release("trufflehog", "3.100.1", NEWER_OK)
        (self.root / ".github/scan/pin-holds.txt").write_text(
            "# holds\ntrufflehog T50 Waiting for a fix to land\n")
        code, out = self.report()
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^trufflehog: held: 3\.99\.7 \(2026-10-01\); "
                              r"newest past the wait 3\.100\.1 \(2026-11-20\); "
                              r"held for T50: Waiting for a fix to land$")
        self.assert_line(out, r"^result: 10 current, 0 behind, 1 held, "
                              r"0 couldn't look$")

    def test_stale_holds(self):
        cases = {
            "item gone": ("bandit T99 Waiting\n",
                          r"^\.github/scan/pin-holds\.txt line 2: couldn't "
                          r"look: T99 is no longer in TODO\.md; remove the line$"),
            "unknown pin": ("ruff T50 Waiting\n",
                            r"^\.github/scan/pin-holds\.txt line 2: couldn't "
                            r"look: names ruff, a pin the report doesn't know; "
                            r"remove the line$"),
        }
        for name, (line, pattern) in cases.items():
            with self.subTest(name):
                self.setUp()
                holds = self.root / ".github/scan/pin-holds.txt"
                holds.write_text("# holds\n" + line)
                code, out = self.report()
                self.assertEqual(code, 2, out)
                self.assert_line(out, pattern)
                holds.write_text("# holds\n")
                code, out = self.report()
                self.assertEqual(code, 0, out)
                self.assert_line(out, r"^exit 0: every pin is current or held$")

    # ======================== move (R3) ==================================
    def test_move_release_file_with_checksums(self):
        data = self.w.gh_release("actionlint", "1.7.13", NEWER_OK)
        code, out = self.run_script("move", "actionlint")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved actionlint: 1\.7\.12 -> 1\.7\.13$")
        env = (self.root / ".github/scan/tools.env").read_text()
        self.assertIn("ACTIONLINT_VERSION=1.7.13\n", env)
        self.assertIn(f"ACTIONLINT_SHA256={sha(data)}\n", env)
        self.assertIn("SHELLCHECK_VERSION=0.11.0\n", env, "other pins kept")
        self.assert_line(out, r"Left to do by hand")
        self.assert_line(out, r"its own Security scan run must")
        self.assertNotIn("gitleaks", out)

    def test_move_shellcheck_digest_only(self):
        data = self.w.gh_release("shellcheck", "0.11.1", NEWER_OK)
        code, out = self.run_script("move", "shellcheck")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved shellcheck: 0\.11\.0 -> 0\.11\.1$")
        env = (self.root / ".github/scan/tools.env").read_text()
        self.assertIn(f"SHELLCHECK_SHA256={sha(data)}\n", env)

    def test_move_gitleaks(self):
        data = self.w.gh_release("gitleaks", "8.30.2", NEWER_OK)
        before = (self.root / ".github/actions/install-gitleaks/action.yml"
                  ).read_text()
        code, out = self.run_script("move", "gitleaks")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved gitleaks: 8\.30\.1 -> 8\.30\.2$")
        after = (self.root / ".github/actions/install-gitleaks/action.yml"
                 ).read_text()
        self.assertIn("GITLEAKS_VERSION: 8.30.2\n", after)
        self.assertIn(f"GITLEAKS_SHA256: {sha(data)}\n", after)
        self.assertEqual(len(before.splitlines()), len(after.splitlines()))
        # gitleaks runs in Check for secrets, not Security scan, and the
        # hooks run the maintainer's own copy.
        self.assert_line(out, r"its own Check for secrets run must")
        self.assertNotIn("Security scan", out)
        self.assert_line(out, r"brew upgrade gitleaks")

    def test_move_exiftool(self):
        data = self.w.cpan_release("13.58", NEWER_OK)
        code, out = self.run_script("move", "exiftool")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved exiftool: 13\.55 -> 13\.58$")
        env = (self.root / ".github/scan/tools.env").read_text()
        self.assertIn(f"EXIFTOOL_SHA256={sha(data)}\n", env)

    def test_move_python_tool(self):
        self.w.py_release("semgrep", "1.2.0", NEWER_OK)
        code, out = self.run_script("move", "semgrep")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved semgrep: 1\.0\.0 -> 1\.2\.0$")
        req = self.root / ".github/scan/requirements"
        self.assertEqual((req / "semgrep.in").read_text(), "semgrep==1.2.0\n")
        txt = (req / "semgrep.txt").read_text()
        self.assertIn("# via -r .github/scan/requirements/semgrep.in", txt)
        self.assertIn(f"# exclude-newer {CUTOFF}", txt)
        args = self.uv_log.read_text().split()
        for flag in ("--no-config", "--universal", "--generate-hashes",
                     "--no-header"):
            self.assertIn(flag, args)
        self.assertEqual(args[args.index("--python-version") + 1], "3.12")
        self.assertEqual(args[args.index("--exclude-newer") + 1], CUTOFF)
        self.assert_line(out, r"scan-locally\.sh semgrep")
        self.assertEqual((req / "bandit.in").read_text(), "bandit==1.0.0\n")

    def test_move_python_same_version_regenerates(self):
        code, out = self.run_script("move", "checkov", "1.0.0")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved checkov: 1\.0\.0 -> 1\.0\.0$")
        txt = (self.root / ".github/scan/requirements/checkov.txt").read_text()
        self.assertIn(f"# exclude-newer {CUTOFF}", txt)

    def test_move_rules(self):
        main_new, side, merge = self._merged_branch()
        code, out = self.run_script("move", "semgrep-rules")
        self.assertEqual(code, 0, out)
        self.assert_line(out, rf"^moved semgrep-rules: {self.rules_pin} -> "
                              rf"{main_new}$")
        wf = (self.root / ".github/workflows/security-scan.yml").read_text()
        self.assertIn(f"ref: {main_new}\n", wf)
        self.assertNotIn(side, wf)

    def test_move_refuses(self):
        cases = {
            "too new": (lambda: self.w.gh_release("actionlint", "1.8.0",
                                                  TOO_NEW),
                        ("move", "actionlint", "1.8.0"),
                        r"^refused: actionlint: 1\.8\.0 isn't past the wait"),
            "cutoff day": (lambda: self.w.py_release("zizmor", "1.1.0",
                                                     CUTOFF_DAY),
                           ("move", "zizmor", "1.1.0"),
                           r"^refused: zizmor: 1\.1\.0 isn't past the wait"),
            "pre-release": (lambda: self.w.py_release("bandit", "1.1.0rc1",
                                                      NEWER_OK),
                            ("move", "bandit", "1.1.0rc1"),
                            r"^refused: bandit: 1\.1\.0rc1 is a pre-release"),
            "yanked": (lambda: self.w.py_release("bandit", "1.1.0", NEWER_OK,
                                                 yanked=True),
                       ("move", "bandit", "1.1.0"),
                       r"^refused: bandit: 1\.1\.0 is a pre-release, draft or "
                       r"yanked release"),
            "no digest": (lambda: self.w.gh_release("shellcheck", "0.10.0",
                                                    OLD, digest=False),
                          ("move", "shellcheck", "0.10.0"),
                          r"^refused: shellcheck: shellcheck-v0\.10\.0\.linux"
                          r"\.x86_64\.tar\.xz has no digest on GitHub"),
            "digest mismatch": (lambda: self.w.gh_release(
                                    "trufflehog", "3.100.1", NEWER_OK,
                                    digest_value="0" * 64),
                                ("move", "trufflehog"),
                                r"^refused: trufflehog: .* doesn't match "
                                r"GitHub's digest"),
            "checksums mismatch": (lambda: self.w.gh_release(
                                       "gitleaks", "8.30.2", NEWER_OK,
                                       checksums_body=f"{'1' * 64}  "
                                       "gitleaks_8.30.2_linux_x64.tar.gz\n"),
                                   ("move", "gitleaks"),
                                   r"^refused: gitleaks: .* doesn't match "
                                   r"gitleaks_8\.30\.2_checksums\.txt"),
            "cpan mismatch": (lambda: self.w.cpan_release(
                                  "13.58", NEWER_OK, listed_sha="2" * 64),
                              ("move", "exiftool"),
                              r"^refused: exiftool: .* doesn't match CPAN's "
                              r"CHECKSUMS"),
            "unknown pin": (lambda: None, ("move", "ruff"),
                            r"^refused: ruff isn't a pin the record names"),
            "off CPAN": (lambda: self.w.cpan_release(
                             "13.44", OLD, status="backpan", listed=False),
                         ("move", "exiftool", "13.44"),
                         r"^refused: exiftool: 13\.44 is no longer on CPAN, "
                         r"so CPAN's CHECKSUMS can't check it: move exiftool"),
        }
        for name, (change, args, pattern) in cases.items():
            with self.subTest(name):
                self.setUp()
                change()
                before = self.snapshot()
                code, out = self.run_script(*args)
                self.assertEqual(code, 1, out)
                self.assert_line(out, pattern)
                self.assertEqual(self.snapshot(), before, "a file changed")
                self.assertFalse(self.uv_log.exists(), "uv ran")

    def test_move_default_skips_ineligible(self):
        # A plain move takes the highest release past the wait, passing
        # over higher ones that are too new, on the cutoff's day, a
        # pre-release, a draft or yanked.
        data = self.w.gh_release("actionlint", "1.7.13", NEWER_OK)
        self.w.gh_release("actionlint", "1.7.14", CUTOFF_DAY)
        self.w.gh_release("actionlint", "1.8.0", TOO_NEW)
        self.w.gh_release("actionlint", "1.9.0", NEWER_OK, prerelease=True)
        self.w.gh_release("actionlint", "2.0.0", NEWER_OK, draft=True)
        code, out = self.run_script("move", "actionlint")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved actionlint: 1\.7\.12 -> 1\.7\.13$")
        env = (self.root / ".github/scan/tools.env").read_text()
        self.assertIn("ACTIONLINT_VERSION=1.7.13\n", env)
        self.assertIn(f"ACTIONLINT_SHA256={sha(data)}\n", env)

    def test_move_default_skips_ineligible_python(self):
        self.w.py_release("bandit", "1.1.0", NEWER_OK)
        self.w.py_release("bandit", "1.2.0", NEWER_OK, yanked=True)
        self.w.py_release("bandit", "1.3.0rc1", NEWER_OK)
        self.w.py_release("bandit", "1.4.0", TOO_NEW)
        code, out = self.run_script("move", "bandit")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved bandit: 1\.0\.0 -> 1\.1\.0$")
        req = self.root / ".github/scan/requirements"
        self.assertEqual((req / "bandit.in").read_text(), "bandit==1.1.0\n")

    def test_move_higher_version_uploaded_first(self):
        self.w.py_release("cfn-lint", "1.2.0", "2026-11-01T10:00:00Z")
        self.w.py_release("cfn-lint", "1.1.5", "2026-11-10T10:00:00Z")
        code, out = self.run_script("move", "cfn-lint")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved cfn-lint: 1\.0\.0 -> 1\.2\.0$")

    def test_move_rules_given_branch_commit_refused(self):
        main_new, side, merge = self._merged_branch()
        before = self.snapshot()
        code, out = self.run_script("move", "semgrep-rules", side)
        self.assertEqual(code, 1, out)
        self.assert_line(out, rf"^refused: semgrep-rules: {side} isn't on the "
                              r"default branch's first-parent history; "
                              r"nothing changed$")
        self.assertEqual(self.snapshot(), before)

    def test_move_python_uv_fails(self):
        self.w.py_release("semgrep", "1.2.0", NEWER_OK)
        before = self.snapshot()
        code, out = self.run_script("move", "semgrep", uv_fail=True)
        self.assert_unchanged_after(before, code, out, 2)
        self.assert_line(out, r"^uv failed \(exit 1\):$")
        self.assert_line(out, r"No solution found")
        self.assert_line(out, r"^couldn't: semgrep: uv couldn't compile")
        self.assertTrue(self.uv_log.exists(), "uv was run, and failed")

    def test_move_rules_source_fails(self):
        self.w.fail.add("https://api.github.com/repos/semgrep/semgrep-rules/"
                        "commits?sha=develop&per_page=100&page=1")
        before = self.snapshot()
        code, out = self.run_script("move", "semgrep-rules")
        self.assert_unchanged_after(before, code, out, 2)
        self.assert_line(out, r"^couldn't: semgrep-rules: a source or step "
                              r"failed \(ConnectionError\); nothing changed$")
        self.assertNotIn("http", out)

    def test_move_release_source_fails(self):
        data = self.w.gh_release("actionlint", "1.7.13", NEWER_OK)
        self.w.fail.add("https://github.com/rhysd/actionlint/releases/download/"
                        "v1.7.13/actionlint_1.7.13_linux_amd64.tar.gz")
        before = self.snapshot()
        code, out = self.run_script("move", "actionlint")
        self.assert_unchanged_after(before, code, out, 2)
        self.assertNotIn(sha(data), out)

    # ============ release files' own dates (R1 and R3, T136) =============
    def test_release_file_too_new_skipped(self):
        # The newest release was published before the cutoff, but a file a
        # move would read was added or changed after it: the next older
        # release whose files are all past the wait is the newest.
        cases = {
            "file created": dict(file_dates=(TOO_NEW, TOO_NEW)),
            "file updated": dict(file_dates=(NEWER_OK, CUTOFF_DAY)),
            "checksums created": dict(sums_dates=(TOO_NEW, TOO_NEW)),
            "checksums updated": dict(sums_dates=(NEWER_OK, TOO_NEW)),
        }
        for name, kw in cases.items():
            with self.subTest(name):
                self.setUp()
                self.w.gh_release("trufflehog", "3.100.0", NEWER_OK)
                self.w.gh_release("trufflehog", "3.100.1", NEWER_OK, **kw)
                code, out = self.report()
                self.assertEqual(code, 1, out)
                self.assert_line(out, r"^trufflehog: behind: 3\.99\.7 "
                                      r"\(2026-10-01\); newest past the wait "
                                      r"3\.100\.0 \(2026-11-20\)$")
                self.assertNotIn("3.100.1", out)

    def test_newest_lacks_file_couldnt_look(self):
        cases = {
            "file": (dict(no_file=True),
                     r"^trufflehog: couldn't look: 3\.100\.1, the newest "
                     r"release past the wait, lacks "
                     r"trufflehog_3\.100\.1_linux_amd64\.tar\.gz$"),
            "checksums": (dict(no_sums=True),
                          r"^trufflehog: couldn't look: 3\.100\.1, the newest "
                          r"release past the wait, lacks "
                          r"trufflehog_3\.100\.1_checksums\.txt$"),
        }
        for name, (kw, pattern) in cases.items():
            with self.subTest(name):
                self.setUp()
                self.w.gh_release("trufflehog", "3.100.1", NEWER_OK, **kw)
                code, out = self.report()
                self.assertEqual(code, 2, out)
                self.assert_line(out, pattern)
                self.assert_line(out, r"^result: 10 current, 0 behind, 0 held, "
                                      r"1 couldn't look$")

    def _replace_pin_release(self, tool, version, **kw):
        """The pinned release again, with its files as kw says."""
        repo = GH_TOOLS[tool][0]
        self.w.gh[repo] = [r for r in self.w.gh[repo]
                           if r["tag_name"] != f"v{version}"]
        data = self.w.gh_release(tool, version, OLD, **kw)
        self.set_pin(tool, version, sha(data))

    def test_pin_file_too_new_couldnt_look(self):
        cases = {
            "file created": ("gitleaks", "8.30.1",
                             dict(file_dates=(TOO_NEW, TOO_NEW)),
                             "gitleaks_8.30.1_linux_x64.tar.gz"),
            "file updated": ("shellcheck", "0.11.0",
                             dict(file_dates=(OLD, CUTOFF_DAY)),
                             "shellcheck-v0.11.0.linux.x86_64.tar.xz"),
            "checksums": ("actionlint", "1.7.12",
                          dict(sums_dates=(OLD, TOO_NEW)),
                          "actionlint_1.7.12_checksums.txt"),
        }
        for name, (tool, version, kw, fname) in cases.items():
            with self.subTest(name):
                self.setUp()
                self._replace_pin_release(tool, version, **kw)
                code, out = self.report()
                self.assertEqual(code, 2, out)
                self.assert_line(out, rf"^{tool}: couldn't look: "
                                      rf"{re.escape(version)} isn't past the "
                                      rf"wait: {re.escape(fname)} was added or "
                                      r"changed 2026-12-0\d")
                self.assert_line(out, r"^result: 10 current, 0 behind, 0 held, "
                                      r"1 couldn't look$")

    def test_pin_file_missing_or_undated(self):
        cases = {
            "missing": (dict(no_file=True),
                        r"^actionlint: couldn't look: 1\.7\.12 lacks "
                        r"actionlint_1\.7\.12_linux_amd64\.tar\.gz$"),
            "undated": (dict(sums_dates="undated"),
                        r"^actionlint: couldn't look: "
                        r"actionlint_1\.7\.12_checksums\.txt has no dates on "
                        r"GitHub$"),
        }
        for name, (kw, pattern) in cases.items():
            with self.subTest(name):
                self.setUp()
                self._replace_pin_release("actionlint", "1.7.12", **kw)
                code, out = self.report()
                self.assertEqual(code, 2, out)
                self.assert_line(out, pattern)

    def test_move_named_file_too_new_refused(self):
        cases = {
            "file": dict(file_dates=(NEWER_OK, TOO_NEW)),
            "checksums": dict(sums_dates=(CUTOFF_DAY, CUTOFF_DAY)),
        }
        for name, kw in cases.items():
            with self.subTest(name):
                self.setUp()
                self.w.gh_release("gitleaks", "8.30.2", NEWER_OK, **kw)
                before = self.snapshot()
                code, out = self.run_script("move", "gitleaks", "8.30.2")
                self.assert_unchanged_after(before, code, out, 1)
                self.assert_line(out, r"^refused: gitleaks: 8\.30\.2 isn't past "
                                      r"the wait: gitleaks_8\.30\.2_\S+ was "
                                      r"added or changed 2026-12-0\d")

    def test_move_default_skips_file_too_new(self):
        data = self.w.gh_release("actionlint", "1.7.13", NEWER_OK)
        self.w.gh_release("actionlint", "1.7.14", NEWER_OK,
                          file_dates=(TOO_NEW, TOO_NEW))
        self.w.gh_release("actionlint", "1.7.15", NEWER_OK,
                          sums_dates=(NEWER_OK, TOO_NEW))
        code, out = self.run_script("move", "actionlint")
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved actionlint: 1\.7\.12 -> 1\.7\.13$")
        env = (self.root / ".github/scan/tools.env").read_text()
        self.assertIn(f"ACTIONLINT_SHA256={sha(data)}\n", env)

    def test_move_lacking_file_couldnt(self):
        cases = {
            "named, file": (dict(no_file=True), "3.100.1",
                            r"3\.100\.1 lacks trufflehog_3\.100\.1_linux_amd64"),
            "named, checksums": (dict(no_sums=True), "3.100.1",
                                 r"3\.100\.1 lacks trufflehog_3\.100\.1_checksums"),
            "chosen": (dict(no_file=True), None,
                       r"3\.100\.1, the newest release past the wait, lacks "
                       r"trufflehog_3\.100\.1_linux_amd64"),
        }
        for name, (kw, version, pattern) in cases.items():
            with self.subTest(name):
                self.setUp()
                self.w.gh_release("trufflehog", "3.100.1", NEWER_OK, **kw)
                before = self.snapshot()
                args = ("move", "trufflehog") + ((version,) if version else ())
                code, out = self.run_script(*args)
                self.assert_unchanged_after(before, code, out, 2)
                self.assert_line(out, r"^couldn't: trufflehog: " + pattern)

    # ============ refreshing named dependencies (R3, T135) ===============
    TXT = ("checkov==1.0.0 \\\n    --hash=sha256:aa\n"
           "    # via -r .github/scan/requirements/checkov.in\n"
           "commonmark==0.9.1 \\\n    --hash=sha256:dd\n    # via rich\n"
           "pygments==2.10.0 \\\n    --hash=sha256:cc\n    # via rich\n"
           "pywin32==311 ; sys_platform == 'win32' \\\n    --hash=sha256:ff\n"
           "rich==12.6.0 \\\n    --hash=sha256:bb\n    # via checkov\n"
           "soupsieve==3.0.4 \\\n    --hash=sha256:ee\n    # via checkov\n")

    def refresh_world(self):
        (self.root / ".github/scan/requirements/checkov.txt").write_text(
            self.TXT)

    def uv_args(self):
        return self.uv_log.read_text().split()

    def test_refresh_one(self):
        self.refresh_world()
        new = self.TXT.replace("soupsieve==3.0.4 \\\n    --hash=sha256:ee",
                               "soupsieve==3.1.0 \\\n    --hash=sha256:e1")
        in_before = (self.root / ".github/scan/requirements/checkov.in"
                     ).read_bytes()
        code, out = self.run_script("move", "checkov", "1.0.0",
                                    "--refresh", "soupsieve", uv_out=new)
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^moved checkov: 1\.0\.0 -> 1\.0\.0$")
        self.assert_line(out, r"^  moved soupsieve: 3\.0\.4 -> 3\.1\.0$")
        self.assertEqual(len(re.findall(r"(?m)^  (moved|added|removed) ",
                                        out)), 1, out)
        req = self.root / ".github/scan/requirements"
        self.assertEqual((req / "checkov.in").read_bytes(), in_before)
        self.assertEqual((req / "checkov.txt").read_text(), new)
        args = self.uv_args()
        self.assertEqual(args[args.index("--upgrade-package") + 1],
                         "soupsieve")
        self.assertEqual(args[args.index("--exclude-newer") + 1], CUTOFF)
        self.assert_line(out, r"compiled with: .*--upgrade-package soupsieve")

    def test_refresh_moves_and_drops_others(self):
        self.refresh_world()
        new = (self.TXT
               .replace("rich==12.6.0", "rich==15.0.0")
               .replace("pygments==2.10.0", "pygments==2.21.0")
               .replace("commonmark==0.9.1 \\\n    --hash=sha256:dd\n"
                        "    # via rich\n", "")
               + "markdown-it-py==3.0.0 \\\n    --hash=sha256:11\n")
        code, out = self.run_script("move", "checkov", "1.0.0",
                                    "--refresh", "rich", uv_out=new)
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^  moved rich: 12\.6\.0 -> 15\.0\.0$")
        self.assert_line(out, r"^  moved pygments: 2\.10\.0 -> 2\.21\.0$")
        self.assert_line(out, r"^  removed commonmark: 0\.9\.1$")
        self.assert_line(out, r"^  added markdown-it-py: 3\.0\.0$")
        self.assertNotRegex(out, r"(?m)^  \w+ soupsieve")

    def test_refresh_two(self):
        self.refresh_world()
        new = (self.TXT.replace("soupsieve==3.0.4", "soupsieve==3.1.0")
               .replace("pywin32==311", "pywin32==312"))
        code, out = self.run_script("move", "checkov", "1.0.0",
                                    "--refresh", "soupsieve",
                                    "--refresh", "pywin32", uv_out=new)
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^  moved soupsieve: 3\.0\.4 -> 3\.1\.0$")
        self.assert_line(out, r"^  moved pywin32: 311 -> 312$")
        args = self.uv_args()
        named = [args[i + 1] for i, a in enumerate(args)
                 if a == "--upgrade-package"]
        self.assertEqual(sorted(named), ["pywin32", "soupsieve"])

    def test_marker_only_changes_listed(self):
        # A line whose platform markers change while its version stays is
        # a line of <tool>.txt that changed, as #16's pycparser was: the
        # move lists it, old and new, and counts it.
        self.refresh_world()
        new = (self.TXT
               .replace("soupsieve==3.0.4", "soupsieve==3.1.0")
               .replace("pywin32==311 ; sys_platform == 'win32'",
                        "pywin32==311"))
        code, out = self.run_script("move", "checkov", "1.0.0",
                                    "--refresh", "soupsieve", uv_out=new)
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^  lines of checkov\.txt that changed: 2$")
        self.assert_line(out, r"^  moved soupsieve: 3\.0\.4 -> 3\.1\.0$")
        self.assert_line(out, r"^  changed pywin32: 311 ; sys_platform == "
                              r"'win32' -> 311$")

    def test_same_version_lines_markers_listed(self):
        # Two lines of one package at one version, told apart only by
        # their markers: losing one is listed, though the set of versions
        # is the same.
        old = self.TXT.replace(
            "pywin32==311 ; sys_platform == 'win32' \\\n    --hash=sha256:ff\n",
            "pywin32==311 ; sys_platform == 'win32' \\\n    --hash=sha256:ff\n"
            "pywin32==311 ; sys_platform == 'cygwin' \\\n    --hash=sha256:ff\n")
        self.assertNotEqual(old, self.TXT)
        (self.root / ".github/scan/requirements/checkov.txt").write_text(old)
        new = self.TXT.replace("soupsieve==3.0.4", "soupsieve==3.1.0")
        code, out = self.run_script("move", "checkov", "1.0.0",
                                    "--refresh", "soupsieve", uv_out=new)
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^  lines of checkov\.txt that changed: 2$")
        self.assert_line(out, r"^  changed pywin32: 311 ; sys_platform == "
                              r"'cygwin', 311 ; sys_platform == 'win32' -> "
                              r"311 ; sys_platform == 'win32'$")

    def test_hash_only_change_listed(self):
        # A line whose version and markers stay while its hashes change (a
        # file uploaded later to the same release) is a line of <tool>.txt
        # that changed: the move lists it, with how many hashes it gained
        # and lost, and counts it; it prints no hash.
        self.refresh_world()
        new = (self.TXT
               .replace("soupsieve==3.0.4", "soupsieve==3.1.0")
               .replace("rich==12.6.0 \\\n    --hash=sha256:bb\n",
                        "rich==12.6.0 \\\n    --hash=sha256:bb \\\n"
                        "    --hash=sha256:b2\n"))
        self.assertIn("sha256:b2", new)
        code, out = self.run_script("move", "checkov", "1.0.0",
                                    "--refresh", "soupsieve", uv_out=new)
        self.assertEqual(code, 0, out)
        self.assert_line(out, r"^  lines of checkov\.txt that changed: 2$")
        self.assert_line(out, r"^  rehashed rich: 12\.6\.0 \(1 hash added, "
                              r"0 removed\)$")
        self.assertNotIn("sha256:b2", out)

    def test_refresh_refused(self):
        unchanged = self.TXT
        partly = self.TXT.replace("soupsieve==3.0.4", "soupsieve==3.1.0")
        cases = {
            "not in txt": (("move", "checkov", "1.0.0", "--refresh", "six"),
                           None, r"^refused: checkov: six isn't pinned in "
                                 r"\.github/scan/requirements/checkov\.txt; "
                                 r"nothing changed$", False),
            "no newer": (("move", "checkov", "1.0.0", "--refresh",
                          "soupsieve"), unchanged,
                         r"^refused: checkov: soupsieve stays at 3\.0\.4: no "
                         r"newer release past the wait, or none the tool's own "
                         r"requirements allow; nothing changed$", True),
            # uv leaves a dependency where the tool's own pins hold it,
            # which looks the same to the script as no newer release.
            "blocked, one of two": (("move", "checkov", "1.0.0", "--refresh",
                                     "soupsieve", "--refresh", "rich"),
                                    partly,
                                    r"^refused: checkov: rich stays at "
                                    r"12\.6\.0: ", True),
            "not python": (("move", "actionlint", "--refresh", "six"), None,
                           r"^refused: actionlint: --refresh is only for a "
                           r"Python tool's dependencies; nothing changed$",
                           False),
            "tool itself": (("move", "checkov", "--refresh", "checkov"), None,
                            r"^refused: checkov: checkov is the tool itself, "
                            r"not a dependency: give its version instead; "
                            r"nothing changed$", False),
        }
        for name, (args, uv_out, pattern, uv_ran) in cases.items():
            with self.subTest(name):
                self.setUp()
                self.refresh_world()
                before = self.snapshot()
                code, out = self.run_script(*args, uv_out=uv_out)
                self.assert_unchanged_after(before, code, out, 1)
                self.assert_line(out, pattern)
                self.assertEqual(self.uv_log.exists(), uv_ran)

    def test_refresh_usage(self):
        for args in (("move", "checkov", "--refresh"),
                     ("move", "checkov", "1.0.0", "--refresh", "a", "extra"),
                     ("move", "checkov", "--refresh", "--refresh")):
            with self.subTest(args):
                self.setUp()
                before = self.snapshot()
                code, out = self.run_script(*args)
                self.assertEqual(code, 2, out)
                self.assert_line(out, r"^usage: scanner-pins\.py report$")
                self.assertEqual(self.snapshot(), before)
                self.assertFalse(self.uv_log.exists())

    def test_refresh_uv_fails(self):
        self.refresh_world()
        before = self.snapshot()
        code, out = self.run_script("move", "checkov", "1.0.0", "--refresh",
                                    "soupsieve", uv_fail=True)
        self.assert_unchanged_after(before, code, out, 2)
        self.assert_line(out, r"^couldn't: checkov: uv couldn't compile")


if __name__ == "__main__":
    unittest.main()
