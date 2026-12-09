#!/usr/bin/env python3
"""Report how far behind the scanners' pins are, and move one (spec 0006).

    python3 .github/scripts/scanner-pins.py report
    python3 .github/scripts/scanner-pins.py move <pin> [<version-or-sha>]
            [--refresh <dependency>]...

The pins are the eleven in PINS below, the record of what is expected
(CLAUDE.md, "Take what a check expects from the record"): the four release
files in .github/scan/tools.env, gitleaks in the install-gitleaks action,
the five Python tools in .github/scan/requirements/, and the commit of
semgrep/semgrep-rules that security-scan.yml checks out. A new scanner's
pin is added to PINS.

A release may be used once it is past the seven-day wait: released before
00:00 UTC at the start of the day seven days back (CUTOFF below; the same
value is uv's --exclude-newer). Its release time is the earliest upload of
its files on PyPI, its published_at on GitHub, its date on MetaCPAN, or,
for the rules, a commit's committer date on the default branch's
first-parent history. A release on GitHub is past the wait only when the
files a move reads for it (the file, and the checksums file where the
tool publishes one) also have a created_at and an updated_at before the
cutoff, as a file can be added or replaced long after its release is
published: a release with such a file too new is passed over, and the
newest release past the wait lacking one of them can't be judged
("couldn't look"). Pre-releases, drafts and yanked releases (and, on
CPAN, releases no longer on CPAN) are never used, and "newest" is the
highest version by the source's own ordering (PEP 440 on PyPI; the tag's
version on GitHub; Perl's decimal versions on CPAN), not the latest
upload.

report: one line a pin, and a last line with the counts. Exit 0 when every
pin is current or held; 1 when one is behind (and none couldn't be looked
at); 2 when it couldn't look: a source that failed, a pin it couldn't
read, one it didn't expect, one it expected and didn't find, a pin that
isn't itself a usable release past the wait (its files' own dates
included), the newest release past the wait lacking a file a move reads,
or a stale hold. A hold is a line of
.github/scan/pin-holds.txt, "<pin> <TODO-ID> <reason ...>": while that
item is a row of TODO.md's table, a pin that would be behind is "held".

move: moves one pin to the newest release past the wait, or to the version
(or, for semgrep-rules, the full commit SHA) given. For a Python tool,
each --refresh names a dependency pinned in <tool>.txt to move to the
newest release past the wait that the tool's own requirements allow
(uv's --upgrade-package), whether or not the tool's version changes; the
output names every line of <tool>.txt that changed. Exit 0 when moved,
ending with what is left to do by hand; 1 when it refuses (a release not
past the wait, a pre-release, a yanked or missing release, a release file
with no digest on GitHub, a checksum that doesn't match both records; a
--refresh for a pin that isn't a Python tool, for the tool itself, for a
name not pinned in <tool>.txt, or one that leaves its dependency at the
version it had); 2 when it couldn't (a source or uv failed, or the
release lacks a file it reads). On any non-zero exit no file has been
changed. It changes only the pin's own files and commits
nothing. Python tools are recompiled with uv (needed on PATH), every
dependency held to the same cutoff; release files are downloaded and
their SHA-256 checked against two records before anything is written:
GitHub's digest and the project's checksums file (actionlint, TruffleHog,
gitleaks), GitHub's digest and our own download (shellcheck, which
publishes no checksums), or CPAN's CHECKSUMS and our own download
(exiftool). Downloaded files are hashed, never run.

Output holds tool names, versions, dates, commit SHAs, and for a hold its
reason and TODO ID. An error from Python or a library is reported by its
type only, never its message (CLAUDE.md, "Error messages leak too"); the
script's own refusals and couldn't-look errors print messages it writes
itself. The one exception is a failed uv compile in move, which prints
the last 15 lines of uv's own error output, with the home and work
folders masked.

Network: HTTPS only, to api.github.com (with $GH_TOKEN or $GITHUB_TOKEN
when set, for the rate limit), pypi.org, fastapi.metacpan.org,
cpan.metacpan.org and the hosts GitHub's downloads redirect to.

For tests only: when $SCANNER_PINS_FIXTURES names a folder, no request
goes to the network. Its urls.json maps each URL to a file in that folder
(its body), or to null (the request fails); any other URL fails. In that
mode $SCANNER_PINS_NOW (an ISO 8601 time) stands in for the clock, and
the script says it is using fixtures. Nothing else changes.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS_ENV = ".github/scan/tools.env"
GITLEAKS_ACTION = ".github/actions/install-gitleaks/action.yml"
REQUIREMENTS = ".github/scan/requirements"
SCAN_WORKFLOW = ".github/workflows/security-scan.yml"
HOLDS = ".github/scan/pin-holds.txt"
TODO = "TODO.md"
RULES_REPO = "semgrep/semgrep-rules"

GITHUB_API = "https://api.github.com"
MAX_PAGES = 20          # 2,000 releases or commits: more is "couldn't look"
MAX_DOWNLOAD = 200 * 1024 * 1024
TIMEOUT = 60

# The record: every pin expected, and where each comes from.
#   kind "env": a NAME_VERSION / NAME_SHA256 pair in tools.env
#   kind "gitleaks": GITLEAKS_VERSION / GITLEAKS_SHA256 in the action
#   kind "python": the tool's own line in requirements/<pin>.in
#   kind "rules": the semgrep-rules checkout's ref: in security-scan.yml
PINS = {
    "actionlint": {"kind": "env", "env": "ACTIONLINT", "source": "github",
                   "repo": "rhysd/actionlint",
                   "asset": "actionlint_{v}_linux_amd64.tar.gz",
                   "checksums": "actionlint_{v}_checksums.txt"},
    "shellcheck": {"kind": "env", "env": "SHELLCHECK", "source": "github",
                   "repo": "koalaman/shellcheck",
                   "asset": "shellcheck-v{v}.linux.x86_64.tar.xz",
                   "checksums": None},
    "trufflehog": {"kind": "env", "env": "TRUFFLEHOG", "source": "github",
                   "repo": "trufflesecurity/trufflehog",
                   "asset": "trufflehog_{v}_linux_amd64.tar.gz",
                   "checksums": "trufflehog_{v}_checksums.txt"},
    "exiftool": {"kind": "env", "env": "EXIFTOOL", "source": "cpan",
                 "dist": "Image-ExifTool", "author_path": "E/EX/EXIFTOOL"},
    "gitleaks": {"kind": "gitleaks", "source": "github",
                 "repo": "gitleaks/gitleaks",
                 "asset": "gitleaks_{v}_linux_x64.tar.gz",
                 "checksums": "gitleaks_{v}_checksums.txt"},
    "bandit": {"kind": "python", "source": "pypi", "project": "bandit"},
    "cfn-lint": {"kind": "python", "source": "pypi", "project": "cfn-lint"},
    "checkov": {"kind": "python", "source": "pypi", "project": "checkov"},
    "semgrep": {"kind": "python", "source": "pypi", "project": "semgrep"},
    "zizmor": {"kind": "python", "source": "pypi", "project": "zizmor"},
    "semgrep-rules": {"kind": "rules", "source": "commits",
                      "repo": RULES_REPO},
}

EXIT_OK, EXIT_BEHIND, EXIT_COULDNT = 0, 1, 2
EXIT_REFUSED = 1


class CouldntLook(Exception):
    """A pin or source that can't be judged. Its message is ours, never
    a library's, so it is safe to print."""


class NotOnHistory(CouldntLook):
    """A rules commit that isn't on the default branch's first-parent
    history."""


class Refused(Exception):
    """A move that isn't allowed. Its message is ours."""


def say(text: str = "") -> None:
    print(text, flush=True)


def err_type(exc: BaseException) -> str:
    return type(exc).__name__


# --- the clock and the cutoff -------------------------------------------

FIXTURES = os.environ.get("SCANNER_PINS_FIXTURES") or None


def now_utc() -> dt.datetime:
    if FIXTURES and os.environ.get("SCANNER_PINS_NOW"):
        return parse_time(os.environ["SCANNER_PINS_NOW"])
    return dt.datetime.now(dt.timezone.utc)


def cutoff_for(now: dt.datetime) -> dt.datetime:
    """00:00 UTC at the start of the day seven days back: the one
    definition of "past the wait", also given to uv's --exclude-newer."""
    day = (now.astimezone(dt.timezone.utc) - dt.timedelta(days=7)).date()
    return dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc)


def iso(t: dt.datetime) -> str:
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(text: str) -> dt.datetime:
    t = dt.datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    if t.tzinfo is None:          # MetaCPAN's dates are UTC, unmarked
        t = t.replace(tzinfo=dt.timezone.utc)
    return t


# --- versions -------------------------------------------------------------

PEP440 = re.compile(
    r"^v?(?:(?P<epoch>\d+)!)?(?P<release>\d+(?:\.\d+)*)"
    r"(?P<pre>[-_.]?(?:a|b|c|rc|alpha|beta|pre|preview)[-_.]?\d*)?"
    r"(?P<post>(?:-\d+)|(?:[-_.]?(?:post|rev|r)[-_.]?\d*))?"
    r"(?P<dev>[-_.]?dev[-_.]?\d*)?"
    r"(?P<local>\+[a-z0-9]+(?:[-_.][a-z0-9]+)*)?$", re.IGNORECASE)


@dataclass(frozen=True)
class PyVersion:
    epoch: int
    release: tuple
    post: int
    prerelease: bool
    local: bool


def pep440(text: str) -> PyVersion | None:
    """The parts of a PEP 440 version that order final releases; None if
    it isn't one. Pre-releases and development releases are marked, so
    they can be skipped rather than ordered."""
    m = PEP440.match(text.strip())
    if not m:
        return None
    release = tuple(int(p) for p in m["release"].split("."))
    while len(release) > 1 and release[-1] == 0:
        release = release[:-1]
    post = -1
    if m["post"]:
        digits = re.sub(r"\D", "", m["post"])
        post = int(digits) if digits else 0
    return PyVersion(int(m["epoch"] or 0), release, post,
                     bool(m["pre"] or m["dev"]), bool(m["local"]))


def py_key(v: PyVersion) -> tuple:
    return (v.epoch, v.release, v.post)


def tag_version(tag: str) -> tuple | None:
    """A GitHub tag's version, v1.2.3 or 1.2.3; None for any other tag."""
    m = re.fullmatch(r"v?(\d+(?:\.\d+)*)", tag)
    if not m:
        return None
    parts = tuple(int(p) for p in m[1].split("."))
    while len(parts) > 1 and parts[-1] == 0:
        parts = parts[:-1]
    return parts


def cpan_version(text: str) -> tuple | None:
    """CPAN's ordering: a decimal version (13.55 < 13.6) compares as a
    number, a dotted one (1.2.3) part by part. None for anything else."""
    text = text.strip()
    if re.fullmatch(r"\d+\.\d+", text):
        try:
            return (0, Decimal(text))
        except InvalidOperation:
            return None
    if re.fullmatch(r"v?\d+(?:\.\d+){2,}", text):
        return (1, tuple(int(p) for p in text.lstrip("v").split(".")))
    return None


# --- fetching ------------------------------------------------------------

_fixture_map: dict | None = None


def _fixture(url: str) -> bytes:
    global _fixture_map
    if _fixture_map is None:
        _fixture_map = json.loads(
            (Path(FIXTURES) / "urls.json").read_text(encoding="utf-8"))
    if url not in _fixture_map:
        raise CouldntLook(f"no fixture for a request ({url})")
    name = _fixture_map[url]
    if name is None:
        raise ConnectionError("fixture: this request fails")
    return (Path(FIXTURES) / name).read_bytes()


def fetch(url: str) -> bytes:
    """GET over HTTPS, following up to five redirects, HTTPS only."""
    if FIXTURES:
        return _fixture(url)
    for _ in range(6):
        parts = urllib.parse.urlsplit(url)
        if parts.scheme != "https" or not parts.hostname:
            raise CouldntLook("a request that isn't HTTPS")
        headers = {"User-Agent": "aafa-scanner-pins",
                   "Accept": "application/vnd.github+json"
                   if parts.hostname == "api.github.com" else "*/*"}
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if token and parts.hostname == "api.github.com":
            headers["Authorization"] = f"Bearer {token}"
            headers["X-GitHub-Api-Version"] = "2022-11-28"
        conn = http.client.HTTPSConnection(parts.hostname, parts.port,
                                           timeout=TIMEOUT)
        try:
            path = parts.path or "/"
            if parts.query:
                path += "?" + parts.query
            conn.request("GET", path, headers=headers)
            resp = conn.getresponse()
            if resp.status in (301, 302, 303, 307, 308):
                location = resp.getheader("Location")
                resp.read()
                if not location:
                    raise CouldntLook("a redirect with no address")
                url = urllib.parse.urljoin(url, location)
                continue
            if resp.status != 200:
                resp.read()
                raise CouldntLook(f"HTTP {resp.status}")
            body = resp.read(MAX_DOWNLOAD + 1)
            if len(body) > MAX_DOWNLOAD:
                raise CouldntLook("a download larger than the limit")
            return body
        finally:
            conn.close()
    raise CouldntLook("too many redirects")


def fetch_json(url: str):
    return json.loads(fetch(url).decode("utf-8"))


def github_pages(path: str) -> list:
    """Every item of a paged GitHub API list, 100 a page."""
    items: list = []
    sep = "&" if "?" in path else "?"
    for page in range(1, MAX_PAGES + 1):
        got = fetch_json(f"{GITHUB_API}{path}{sep}per_page=100&page={page}")
        if not isinstance(got, list):
            raise CouldntLook("an unexpected answer from GitHub")
        items.extend(got)
        if len(got) < 100:
            return items
    raise CouldntLook("more pages than the limit")


# --- releases from each source ------------------------------------------

@dataclass
class Release:
    version: str        # as the pin writes it (a version, or a full SHA)
    key: tuple          # the source's own ordering
    time: dt.datetime
    usable: bool        # not a pre-release, draft, yanked or withdrawn
    data: dict          # what a move needs (assets, files)


def github_releases(repo: str) -> list[Release]:
    out = []
    for r in github_pages(f"/repos/{repo}/releases"):
        key = tag_version(str(r.get("tag_name", "")))
        if key is None:
            continue
        version = str(r["tag_name"]).lstrip("v")
        usable = not r.get("prerelease") and not r.get("draft") \
            and bool(r.get("published_at"))
        when = parse_time(r["published_at"]) if r.get("published_at") \
            else dt.datetime.max.replace(tzinfo=dt.timezone.utc)
        out.append(Release(version, key, when, usable, r))
    return out


def pypi_releases(project: str) -> list[Release]:
    data = fetch_json(f"https://pypi.org/pypi/{project}/json")
    out = []
    for version, files in data.get("releases", {}).items():
        v = pep440(version)
        if v is None or not files:
            continue
        times = [parse_time(f["upload_time_iso_8601"]) for f in files]
        yanked = any(f.get("yanked") for f in files)
        out.append(Release(version, py_key(v), min(times),
                           not v.prerelease and not v.local and not yanked,
                           {"files": files}))
    return out


def cpan_releases(dist: str) -> list[Release]:
    data = fetch_json(f"https://fastapi.metacpan.org/v1/release/versions/{dist}")
    out = []
    for r in data.get("releases", []):
        key = cpan_version(str(r.get("version", "")))
        if key is None or not r.get("date"):
            continue
        usable = (r.get("maturity") == "released" and r.get("authorized", True)
                  and r.get("status") in ("latest", "cpan"))
        out.append(Release(str(r["version"]), key, parse_time(r["date"]),
                           bool(usable), r))
    return out


def releases_for(pin: str) -> list[Release]:
    spec = PINS[pin]
    if spec["source"] == "github":
        return github_releases(spec["repo"])
    if spec["source"] == "pypi":
        return pypi_releases(spec["project"])
    if spec["source"] == "cpan":
        return cpan_releases(spec["dist"])
    raise CouldntLook("no source for this pin")


def same_version(pin: str, a: str, b: str) -> bool:
    spec = PINS[pin]
    if spec["source"] == "pypi":
        va, vb = pep440(a), pep440(b)
        return bool(va and vb and va == vb)
    if spec["source"] == "cpan":
        return cpan_version(a) is not None and cpan_version(a) == cpan_version(b)
    return tag_version(a) is not None and tag_version(a) == tag_version(b)


def files_read(pin: str, version: str) -> list[str]:
    """The release files a move reads for a version of a pin on GitHub:
    the file itself, and its checksums file where the tool publishes one;
    none for a pin not released on GitHub."""
    spec = PINS[pin]
    if spec["source"] != "github":
        return []
    names = [spec["asset"].format(v=version)]
    if spec["checksums"]:
        names.append(spec["checksums"].format(v=version))
    return names


def file_problem(pin: str, release: Release, cutoff: dt.datetime) -> tuple | None:
    """For a release on GitHub, the first problem with the files a move
    reads: ("too new", name, time) when one has a created_at or updated_at
    on or after the cutoff, checked first; then ("missing", name, None)
    when one isn't among the release's files. None when all are past the
    wait, or the pin isn't released on GitHub. CouldntLook for a file with
    no dates."""
    names = files_read(pin, release.version)
    assets = {a.get("name"): a for a in release.data.get("assets", [])}
    for name in names:
        asset = assets.get(name)
        if asset is None:
            continue
        if not asset.get("created_at") or not asset.get("updated_at"):
            raise CouldntLook(f"{name} has no dates on GitHub")
        latest = max(parse_time(asset["created_at"]),
                     parse_time(asset["updated_at"]))
        if latest >= cutoff:
            return ("too new", name, latest)
    for name in names:
        if name not in assets:
            return ("missing", name, None)
    return None


def too_new_message(version: str, problem: tuple, cutoff: dt.datetime) -> str:
    return (f"{version} isn't past the wait: {problem[1]} was added or "
            f"changed {iso(problem[2])}; cutoff {iso(cutoff)}")


def newest_past_wait(pin: str, releases: list[Release],
                     cutoff: dt.datetime) -> Release | None:
    """The highest usable release released before the cutoff, passing over
    one with a file a move reads too new; CouldntLook when the release it
    would take lacks one of those files. None when there is none."""
    eligible = sorted((r for r in releases if r.usable and r.time < cutoff),
                      key=lambda r: r.key, reverse=True)
    for r in eligible:
        problem = file_problem(pin, r, cutoff)
        if problem is None:
            return r
        if problem[0] == "missing":
            raise CouldntLook(f"{r.version}, the newest release past the "
                              f"wait, lacks {problem[1]}")
    return None


@dataclass
class Judgement:
    pinned: Release
    newest: Release


def unusable_reason(pin: str, version: str, release: Release) -> str:
    """Why a release isn't usable, for report and move alike."""
    if pin == "exiftool" and release.data.get("status") not in ("latest",
                                                                "cpan"):
        # Off CPAN (MetaCPAN's "backpan"): it still downloads, but
        # CPAN's CHECKSUMS no longer lists it (CLAUDE.md's lesson).
        return (f"{version} is no longer on CPAN, so CPAN's CHECKSUMS "
                f"can't check it: move exiftool")
    return f"{version} is a pre-release, draft or yanked release"


def judge_release(pin: str, pinned: str, cutoff: dt.datetime,
                  releases: list[Release] | None = None) -> Judgement:
    """The pinned release and the newest past the wait, or CouldntLook
    when the pin isn't itself a usable release past the wait."""
    releases = releases_for(pin) if releases is None else releases
    matches = [r for r in releases if same_version(pin, r.version, pinned)]
    if not matches:
        raise CouldntLook(f"{pinned} isn't a release on its source")
    mine = matches[0]
    if not mine.usable:
        raise CouldntLook(unusable_reason(pin, pinned, mine))
    if mine.time >= cutoff:
        raise CouldntLook(f"{pinned} isn't past the wait")
    problem = file_problem(pin, mine, cutoff)
    if problem and problem[0] == "too new":
        raise CouldntLook(too_new_message(pinned, problem, cutoff))
    if problem:
        raise CouldntLook(f"{pinned} lacks {problem[1]}")
    newest = newest_past_wait(pin, releases, cutoff)
    if newest is None:        # can't happen: the pin itself is past the wait
        raise CouldntLook("no release past the wait")
    return Judgement(mine, newest)


# --- Semgrep's rules: the default branch's first-parent history ----------

@dataclass
class RulesHistory:
    chain: list          # first-parent commits from the branch head: (sha, time)


def rules_history(stop_at: str | None, cutoff: dt.datetime) -> RulesHistory:
    """Walk the default branch's first-parent history from its head, far
    enough to pass both the cutoff and stop_at (a commit to find)."""
    repo = PINS["semgrep-rules"]["repo"]
    branch = fetch_json(f"{GITHUB_API}/repos/{repo}").get("default_branch")
    if not branch or not re.fullmatch(r"[A-Za-z0-9._/-]+", branch):
        raise CouldntLook("no default branch")
    known: dict[str, dict] = {}
    order: list[str] = []
    page = 0

    def more() -> bool:
        nonlocal page
        page += 1
        if page > MAX_PAGES:
            raise CouldntLook("more pages than the limit")
        got = fetch_json(f"{GITHUB_API}/repos/{repo}/commits?"
                         f"sha={urllib.parse.quote(branch, safe='')}"
                         f"&per_page=100&page={page}")
        if not isinstance(got, list):
            raise CouldntLook("an unexpected answer from GitHub")
        for c in got:
            known[c["sha"]] = c
            order.append(c["sha"])
        return len(got) == 100

    has_more = more()
    if not order:
        raise CouldntLook("the default branch has no commits")

    def time_of(c: dict) -> dt.datetime:
        return parse_time(c["commit"]["committer"]["date"])

    sha = order[0]
    chain: list = []
    on_chain: set = set()
    while True:
        while sha not in known:
            if not has_more:
                raise CouldntLook("the first-parent history ends early")
            has_more = more()
        c = known[sha]
        when = time_of(c)
        chain.append((sha, when))
        on_chain.add(sha)
        found = stop_at is None or stop_at in on_chain
        if found and when < cutoff:
            return RulesHistory(chain)
        if not found and stop_at in known and when < time_of(known[stop_at]):
            # The history has gone back past the commit sought without
            # meeting it: it was made on a branch, not on this one.
            raise NotOnHistory(f"{stop_at} isn't on the default branch's "
                               "first-parent history")
        parents = c.get("parents") or []
        if not parents:
            if not found:
                raise NotOnHistory(f"{stop_at} isn't on the default branch's "
                                   "first-parent history")
            return RulesHistory(chain)
        sha = parents[0]["sha"]


def judge_rules(pinned: str, cutoff: dt.datetime) -> tuple:
    history = rules_history(pinned, cutoff)
    eligible = [(s, t) for s, t in history.chain if t < cutoff]
    if not eligible:
        raise CouldntLook("no commit past the wait")
    newest = eligible[0]
    mine = next((x for x in history.chain if x[0] == pinned), None)
    if mine is None:
        raise CouldntLook(f"{pinned} isn't on the default branch's "
                          "first-parent history")
    if mine[1] >= cutoff:
        raise CouldntLook(f"{pinned} isn't past the wait")
    return mine, newest


# --- reading the pins from the repository -------------------------------

@dataclass
class Found:
    pins: dict          # pin -> pinned version or SHA
    problems: list      # (pin or place, message): couldn't look
    unexpected: list    # (place, message)


def read_text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def env_pairs(text: str) -> dict:
    pairs: dict = {}
    for line in text.splitlines():
        m = re.match(r"^([A-Z0-9_]+)_(VERSION|SHA256)=(.*)$", line)
        if m:
            pairs.setdefault(m[1], {}).setdefault(m[2], []).append(m[3].strip())
    return pairs


def gitleaks_values(text: str) -> dict:
    vals: dict = {}
    for line in text.splitlines():
        m = re.match(r"^\s*GITLEAKS_(VERSION|SHA256):\s*(\S+)\s*$", line)
        if m:
            vals.setdefault(m[1], []).append(m[2])
    return vals


def in_lines(text: str) -> list:
    """The requirement lines of a <tool>.in: (name, version) pairs."""
    lines = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        m = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9._-]*)\s*==\s*(\S+)", line)
        lines.append((m[1], m[2]) if m else (None, line))
    return lines


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def rules_refs(text: str) -> list:
    """The ref: of each step whose with: names semgrep/semgrep-rules."""
    refs = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^(\s*)repository:\s*['\"]?([^'\"\s#]+)", line)
        if not m or m[2] != RULES_REPO:
            continue
        indent = len(m[1])
        block = []
        j = i - 1          # the with: block's lines above and below
        while j >= 0 and len(lines[j]) - len(lines[j].lstrip()) == indent \
                and lines[j].strip():
            block.append(lines[j]); j -= 1
        j = i + 1
        while j < len(lines) and len(lines[j]) - len(lines[j].lstrip()) == indent \
                and lines[j].strip():
            block.append(lines[j]); j += 1
        found = [re.match(r"^\s*ref:\s*['\"]?([^'\"\s#]+)", b) for b in block]
        found = [f[1] for f in found if f]
        refs.append(found[0] if len(found) == 1 else None)
    return refs


def find_pins() -> Found:
    f = Found({}, [], [])

    def guard(place, fn):
        try:
            fn()
        except CouldntLook as e:
            f.problems.append((place, str(e)))
        except Exception as e:  # any failure is "couldn't look"
            f.problems.append((place, f"couldn't read ({err_type(e)})"))

    def env():
        pairs = env_pairs(read_text(TOOLS_ENV))
        expected = {s["env"]: p for p, s in PINS.items() if s["kind"] == "env"}
        for name, vals in pairs.items():
            if name not in expected:
                f.unexpected.append((f"tools.env {name}",
                                     "a pin the record doesn't name"))
        for name, pin in expected.items():
            vals = pairs.get(name, {})
            ver, sha = vals.get("VERSION", []), vals.get("SHA256", [])
            if len(ver) != 1 or len(sha) != 1:
                f.problems.append((pin, "no single VERSION and SHA256 pair "
                                        "in tools.env"))
            elif not re.fullmatch(r"[0-9a-f]{64}", sha[0]):
                f.problems.append((pin, "its SHA256 in tools.env isn't one"))
            else:
                f.pins[pin] = ver[0]

    def gitleaks():
        vals = gitleaks_values(read_text(GITLEAKS_ACTION))
        ver, sha = vals.get("VERSION", []), vals.get("SHA256", [])
        if len(ver) != 1 or len(sha) != 1 or \
                not re.fullmatch(r"[0-9a-f]{64}", sha[0]):
            f.problems.append(("gitleaks", "no single GITLEAKS_VERSION and "
                                           "GITLEAKS_SHA256 in the action"))
        else:
            f.pins["gitleaks"] = ver[0]

    def python():
        folder = ROOT / REQUIREMENTS
        present = sorted(p.stem for p in folder.glob("*.in"))
        expected = [p for p, s in PINS.items() if s["kind"] == "python"]
        for name in present:
            if name not in expected:
                f.unexpected.append((f"requirements/{name}.in",
                                     "a pin the record doesn't name"))
        for pin in expected:
            path = folder / f"{pin}.in"
            if not path.is_file():
                f.problems.append((pin, f"requirements/{pin}.in is missing"))
                continue
            lines = in_lines(path.read_text(encoding="utf-8"))
            own = [v for n, v in lines if n and norm(n) == norm(PINS[pin]["project"])]
            others = [x for x in lines if not x[0] or
                      norm(x[0]) != norm(PINS[pin]["project"])]
            if len(own) != 1:
                f.problems.append((pin, f"no single {pin}==<version> line in "
                                        f"requirements/{pin}.in"))
            else:
                f.pins[pin] = own[0]
            for _ in others:
                f.unexpected.append((f"requirements/{pin}.in",
                                     "a line other than the tool's own"))

    def rules():
        refs = rules_refs(read_text(SCAN_WORKFLOW))
        if not refs:
            f.problems.append(("semgrep-rules", "no checkout of "
                               f"{RULES_REPO} in security-scan.yml"))
            return
        if len(refs) > 1:
            f.unexpected.append(("security-scan.yml", f"{len(refs)} checkouts "
                                 f"of {RULES_REPO}; the record names one"))
            return
        if refs[0] is None or not re.fullmatch(r"[0-9a-f]{40}", refs[0]):
            f.problems.append(("semgrep-rules", "its ref: isn't a full "
                                                "commit SHA"))
            return
        f.pins["semgrep-rules"] = refs[0]

    guard("tools.env", env)
    guard("gitleaks", gitleaks)
    guard("requirements", python)
    guard("semgrep-rules", rules)
    return f


# --- holds ---------------------------------------------------------------

@dataclass
class Hold:
    pin: str
    item: str
    reason: str
    line: int


def read_holds() -> tuple[dict, list]:
    """Holds by pin, and problems (line, message): couldn't look."""
    holds: dict = {}
    problems: list = []
    path = ROOT / HOLDS
    if not path.is_file():
        return holds, [(HOLDS, "missing")]
    todo_rows = set(re.findall(r"^\|\s*(T\d+)\s*\|", read_text(TODO), re.M))
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"(\S+)\s+(T\d+)\s+(\S.*)", line)
        if not m:
            problems.append((f"{HOLDS} line {n}", "not <pin> <TODO-ID> "
                             "<reason>; remove or correct the line"))
            continue
        pin, item, reason = m[1], m[2], m[3].strip()
        if pin not in PINS:
            problems.append((f"{HOLDS} line {n}", f"names {pin}, a pin the "
                             "report doesn't know; remove the line"))
        elif item not in todo_rows:
            problems.append((f"{HOLDS} line {n}", f"{item} is no longer in "
                             "TODO.md; remove the line"))
        elif pin in holds:
            problems.append((f"{HOLDS} line {n}", f"a second hold on {pin}; "
                             "remove one"))
        else:
            holds[pin] = Hold(pin, item, reason, n)
    return holds, problems


# --- report ---------------------------------------------------------------

def short_date(t: dt.datetime) -> str:
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%d")


def report() -> int:
    now = now_utc()
    cutoff = cutoff_for(now)
    if FIXTURES:
        say("using fixtures, not the network (tests only)")
    say(f"cutoff {iso(cutoff)}: a release must be older to be used")
    found = find_pins()
    holds, hold_problems = read_holds()
    counts = {"current": 0, "behind": 0, "held": 0, "couldn't look": 0}

    def couldnt(place, message):
        counts["couldn't look"] += 1
        say(f"{place}: couldn't look: {message}")

    for pin in PINS:
        if pin not in found.pins:
            continue
        pinned = found.pins[pin]
        try:
            if PINS[pin]["kind"] == "rules":
                (msha, mtime), (nsha, ntime) = judge_rules(pinned, cutoff)
                mine = f"{msha} ({short_date(mtime)})"
                newest = f"{nsha} ({short_date(ntime)})"
                current = msha == nsha
            else:
                j = judge_release(pin, pinned, cutoff)
                mine = f"{pinned} ({short_date(j.pinned.time)})"
                newest = f"{j.newest.version} ({short_date(j.newest.time)})"
                current = j.pinned.key >= j.newest.key
        except CouldntLook as e:
            couldnt(pin, str(e))
            continue
        except Exception as e:  # any failure is "couldn't look"
            couldnt(pin, f"its source failed ({err_type(e)})")
            continue
        if current:
            counts["current"] += 1
            say(f"{pin}: current: {mine}; newest past the wait {newest}")
        elif pin in holds:
            h = holds[pin]
            counts["held"] += 1
            say(f"{pin}: held: {mine}; newest past the wait {newest}; "
                f"held for {h.item}: {h.reason}")
        else:
            counts["behind"] += 1
            say(f"{pin}: behind: {mine}; newest past the wait {newest}")
    for place, message in found.problems:
        couldnt(place, message)
    for place, message in found.unexpected:
        couldnt(place, message)
    for place, message in hold_problems:
        couldnt(place, message)
    say("result: " + ", ".join(f"{v} {k}" for k, v in counts.items()))
    if counts["couldn't look"]:
        say("exit 2: couldn't look at everything (see above)")
        return EXIT_COULDNT
    if counts["behind"]:
        say("exit 1: a pin is behind; move it with "
            "scanner-pins.py move <pin>")
        return EXIT_BEHIND
    say("exit 0: every pin is current or held")
    return EXIT_OK


# --- move -------------------------------------------------------------------

def choose(pin: str, wanted: str | None, cutoff: dt.datetime,
           releases: list[Release]) -> Release:
    if wanted is None:
        newest = newest_past_wait(pin, releases, cutoff)
        if newest is None:
            raise Refused("no release past the wait")
        return newest
    matches = [r for r in releases if same_version(pin, r.version, wanted)]
    if not matches:
        raise Refused(f"{wanted} isn't a release on its source")
    r = matches[0]
    if not r.usable:
        raise Refused(unusable_reason(pin, wanted, r))
    if r.time >= cutoff:
        raise Refused(f"{wanted} isn't past the wait (released "
                      f"{iso(r.time)}; cutoff {iso(cutoff)})")
    problem = file_problem(pin, r, cutoff)
    if problem and problem[0] == "too new":
        raise Refused(too_new_message(wanted, problem, cutoff))
    if problem:
        raise CouldntLook(f"{wanted} lacks {problem[1]}")
    return r


def replace_one(text: str, pattern: str, new: str, what: str) -> str:
    out, n = re.subn(pattern, new, text, flags=re.M)
    if n != 1:
        raise CouldntLook(f"{what}: found {n} places to change, not one")
    return out


def write_all(changes: dict) -> None:
    """Write every file, each through a temporary copy beside it, only
    once all are ready."""
    temps = []
    try:
        for rel, data in changes.items():
            target = ROOT / rel
            fd, tmp = tempfile.mkstemp(dir=target.parent, prefix=".pins-")
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
            if target.exists():
                shutil.copymode(target, tmp)
            temps.append((tmp, target))
        for tmp, target in temps:
            os.replace(tmp, target)
        temps = []
    finally:
        for tmp, _ in temps:
            Path(tmp).unlink(missing_ok=True)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def checked_download(pin: str, release: Release) -> str:
    """The file's SHA-256, once it matches both of the tool's records."""
    spec = PINS[pin]
    v = release.version
    if spec["source"] == "cpan":
        name = f"{spec['dist']}-{v}.tar.gz"
        base = f"https://cpan.metacpan.org/authors/id/{spec['author_path']}"
        listed = cpan_checksum(fetch(f"{base}/CHECKSUMS").decode("utf-8"), name)
        if listed is None:
            raise Refused(f"{name} isn't in CPAN's CHECKSUMS")
        got = sha256(fetch(f"{base}/{name}"))
        if got != listed:
            raise Refused(f"{name}: the download doesn't match CPAN's "
                          "CHECKSUMS")
        return got
    name = spec["asset"].format(v=v)
    assets = {a.get("name"): a for a in release.data.get("assets", [])}
    asset = assets.get(name)
    if asset is None:
        raise Refused(f"{name} isn't among the release's files")
    digest = asset.get("digest") or ""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise Refused(f"{name} has no digest on GitHub, so it has no record "
                      "to check against")
    got = sha256(fetch(asset["browser_download_url"]))
    if got != digest.split(":", 1)[1]:
        raise Refused(f"{name}: the download doesn't match GitHub's digest")
    if spec["checksums"]:
        cname = spec["checksums"].format(v=v)
        casset = assets.get(cname)
        if casset is None:
            raise Refused(f"{cname} isn't among the release's files")
        listed = checksums_line(fetch(casset["browser_download_url"])
                                .decode("utf-8"), name)
        if listed is None:
            raise Refused(f"{name} isn't listed in {cname}")
        if listed != got:
            raise Refused(f"{name}: the download doesn't match {cname}")
    return got


def checksums_line(text: str, name: str) -> str | None:
    hits = []
    for line in text.splitlines():
        m = re.fullmatch(r"([0-9a-fA-F]{64})\s+\*?(\S+)\s*", line)
        if m and m[2] == name:
            hits.append(m[1].lower())
    return hits[0] if len(hits) == 1 else None


def cpan_checksum(text: str, name: str) -> str | None:
    m = re.search(r"'" + re.escape(name) + r"'\s*=>\s*\{(.*?)\}", text, re.S)
    if not m:
        return None
    s = re.search(r"'sha256'\s*=>\s*'([0-9a-f]{64})'", m[1])
    return s[1] if s else None


def move_release_file(pin: str, wanted: str | None, cutoff) -> dict:
    releases = releases_for(pin)
    release = choose(pin, wanted, cutoff, releases)
    digest = checked_download(pin, release)
    v = release.version
    if PINS[pin]["kind"] == "env":
        name = PINS[pin]["env"]
        text = read_text(TOOLS_ENV)
        text = replace_one(text, rf"^{name}_VERSION=.*$", f"{name}_VERSION={v}",
                           f"{name}_VERSION in tools.env")
        text = replace_one(text, rf"^{name}_SHA256=.*$", f"{name}_SHA256={digest}",
                           f"{name}_SHA256 in tools.env")
        return {TOOLS_ENV: text.encode("utf-8")}, v
    text = read_text(GITLEAKS_ACTION)
    text = replace_one(text, r"^(\s*GITLEAKS_VERSION:\s*)\S+\s*$",
                       rf"\g<1>{v}", "GITLEAKS_VERSION in the action")
    text = replace_one(text, r"^(\s*GITLEAKS_SHA256:\s*)\S+\s*$",
                       rf"\g<1>{digest}", "GITLEAKS_SHA256 in the action")
    return {GITLEAKS_ACTION: text.encode("utf-8")}, v


def uv_command(rel_in: str, rel_out: str, cutoff, refresh=()) -> list:
    """How every <tool>.txt is compiled: for every platform, Python 3.12,
    with hashes, each package held to the cutoff; each dependency named in
    refresh let move past the version <tool>.txt pins."""
    upgrade = [x for name in refresh for x in ("--upgrade-package", name)]
    return ["uv", "pip", "compile", "--no-config", "--universal",
            "--python-version", "3.12", "--generate-hashes", "--no-header",
            "--exclude-newer", iso(cutoff), *upgrade, rel_in, "-o", rel_out]


def pinned_lines(text: str) -> dict:
    """The packages a compiled <tool>.txt pins: normalised name -> (name
    as written, sorted versions, sorted lines, sorted hashes). A name can
    have several lines, one for each set of platform markers; each line is
    kept as its version and its markers, so a change of markers alone is
    seen, and the hashes on the lines under it are kept, so a change of
    hashes alone is seen too."""
    found: dict = {}
    current = None
    for line in text.splitlines():
        m = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==([^\s;\\]+)", line)
        if m:
            rest = line[m.end():].strip().removesuffix("\\").strip()
            markers = rest[1:].strip() if rest.startswith(";") else ""
            current = norm(m[1])
            name, versions, pinned, hashes = found.get(
                current, (m[1], [], [], []))
            versions.append(m[2])
            pinned.append(f"{m[2]} ; {markers}" if markers else m[2])
            found[current] = (name, versions, pinned, hashes)
        elif not line[:1].isspace():
            current = None
        elif current:
            found[current][3].extend(re.findall(r"--hash=(\S+)", line))
    return {k: (n, sorted(set(v)), sorted(set(p)), sorted(set(h)))
            for k, (n, v, p, h) in found.items()}


def changed_lines(old: dict, new: dict) -> list:
    """Each package whose lines differ, as a line of output: its versions
    when they moved; its lines, markers included, when only the markers
    changed; or, when only its hashes changed, how many were added and
    removed (never the hashes themselves)."""
    out = []
    for key in sorted(set(old) | set(new)):
        if key not in new:
            out.append(f"removed {old[key][0]}: {', '.join(old[key][1])}")
        elif key not in old:
            out.append(f"added {new[key][0]}: {', '.join(new[key][1])}")
        elif old[key][1] != new[key][1]:
            out.append(f"moved {new[key][0]}: {', '.join(old[key][1])} -> "
                       f"{', '.join(new[key][1])}")
        elif old[key][2] != new[key][2]:
            out.append(f"changed {new[key][0]}: {', '.join(old[key][2])} -> "
                       f"{', '.join(new[key][2])}")
        elif old[key][3] != new[key][3]:
            added = len(set(new[key][3]) - set(old[key][3]))
            removed = len(set(old[key][3]) - set(new[key][3]))
            out.append(f"rehashed {new[key][0]}: {', '.join(new[key][1])} "
                       f"({added} hash{'' if added == 1 else 'es'} added, "
                       f"{removed} removed)")
    return out


def move_python(pin: str, wanted: str | None, cutoff,
                refresh: list) -> tuple:
    rel_in = f"{REQUIREMENTS}/{pin}.in"
    rel_out = f"{REQUIREMENTS}/{pin}.txt"
    project = PINS[pin]["project"]
    old_txt = read_text(rel_out) if (ROOT / rel_out).exists() else ""
    old_pins = pinned_lines(old_txt)
    for name in refresh:
        if norm(name) not in old_pins:
            raise Refused(f"{name} isn't pinned in {rel_out}")
    releases = releases_for(pin)
    release = choose(pin, wanted, cutoff, releases)
    v = release.version
    lines = read_text(rel_in).splitlines(keepends=True)
    own = [i for i, l in enumerate(lines)
           if re.match(rf"^\s*{re.escape(project)}\s*==", l, re.I)]
    if len(own) != 1:
        raise CouldntLook(f"no single {project}==<version> line in {rel_in}")
    lines[own[0]] = f"{project}=={v}\n"
    new_in = "".join(lines).encode("utf-8")
    uv = shutil.which("uv")
    if not uv:
        raise CouldntLook("uv isn't on PATH")
    with tempfile.TemporaryDirectory(prefix="scanner-pins-") as work:
        # The same relative paths as in the repository, so the "# via"
        # lines name .github/scan/requirements/<tool>.in, and the current
        # <tool>.txt is there for uv to read, as the procedure always ran.
        w = Path(work)
        (w / REQUIREMENTS).mkdir(parents=True)
        (w / rel_in).write_bytes(new_in)
        if (ROOT / rel_out).exists():
            shutil.copyfile(ROOT / rel_out, w / rel_out)
        cmd = uv_command(rel_in, rel_out, cutoff, refresh)
        cmd[0] = uv
        done = subprocess.run(cmd, cwd=w, capture_output=True, text=True,
                              timeout=600, check=False)
        if done.returncode != 0:
            message = (done.stderr or "").replace(work, "<work>")
            message = message.replace(str(Path.home()), "~")
            say(f"uv failed (exit {done.returncode}):")
            for line in message.strip().splitlines()[-15:]:
                say(f"  {line}")
            raise CouldntLook("uv couldn't compile the requirements")
        new_txt = (w / rel_out).read_bytes()
    if not new_txt.strip():
        raise CouldntLook("uv wrote nothing")
    new_pins = pinned_lines(new_txt.decode("utf-8"))
    for name in refresh:
        key = norm(name)
        if new_pins.get(key, (None,) * 4)[1] == old_pins[key][1]:
            raise Refused(f"{old_pins[key][0]} stays at "
                          f"{', '.join(old_pins[key][1])}: no newer release "
                          "past the wait, or none the tool's own "
                          "requirements allow")
    return {rel_in: new_in, rel_out: new_txt}, v, \
        changed_lines(old_pins, new_pins)


def move_rules(wanted: str | None, cutoff) -> tuple:
    if wanted is not None and not re.fullmatch(r"[0-9a-f]{40}", wanted):
        raise Refused("give the rules' commit as a full 40-character SHA")
    try:
        history = rules_history(wanted, cutoff)
    except NotOnHistory as e:
        raise Refused(str(e)) from None
    eligible = [(s, t) for s, t in history.chain if t < cutoff]
    if wanted is None:
        if not eligible:
            raise Refused("no commit past the wait")
        sha = eligible[0][0]
    else:
        mine = next((x for x in history.chain if x[0] == wanted), None)
        if mine is None:
            raise Refused(f"{wanted} isn't on the default branch's "
                          "first-parent history")
        if mine[1] >= cutoff:
            raise Refused(f"{wanted} isn't past the wait")
        sha = wanted
    text = read_text(SCAN_WORKFLOW)
    refs = rules_refs(text)
    if len(refs) != 1 or refs[0] is None:
        raise CouldntLook("no single semgrep-rules checkout in security-scan.yml")
    text = replace_one(text, rf"^(\s*ref:\s*){re.escape(refs[0])}(\s*)$",
                       rf"\g<1>{sha}\g<2>", "the rules' ref:")
    return {SCAN_WORKFLOW: text.encode("utf-8")}, sha


LEFT_TO_DO = """\
Left to do by hand (.github/scan/README.md, "Moving a pin"):
- open a pull request with this change; its own {run} run must
  pass with the new version, and its log name it;
- check each row of the README's "Dependabot alerts on the scanners'
  dependencies" again against what this move brings in;"""

LEFT_GITLEAKS = """\
- for gitleaks: update your own copy (brew upgrade gitleaks), so the
  git hooks run the same version as the checks (docs/08 section 4.2);"""

LEFT_SEMGREP = """\
- for Semgrep or its rules: run .github/scripts/scan-locally.sh semgrep,
  and bring .github/scan/semgrep-allowed.txt up to date (no finding
  unlisted, no entry stale);"""


def move(pin: str, wanted: str | None, refresh: list) -> int:
    if pin not in PINS:
        say(f"refused: {pin} isn't a pin the record names "
            f"({', '.join(PINS)})")
        return EXIT_REFUSED
    kind = PINS[pin]["kind"]
    if refresh and kind != "python":
        raise Refused("--refresh is only for a Python tool's dependencies")
    for name in refresh:
        if norm(name) == norm(PINS[pin]["project"]):
            raise Refused(f"{name} is the tool itself, not a dependency: "
                          "give its version instead")
    now = now_utc()
    cutoff = cutoff_for(now)
    if FIXTURES:
        say("using fixtures, not the network (tests only)")
    say(f"cutoff {iso(cutoff)}: a release must be older to be used")
    found = find_pins()
    before = found.pins.get(pin)
    if before is None:
        msgs = [m for p, m in found.problems if p == pin] or ["not found"]
        say(f"couldn't: {pin}: {msgs[0]}")
        return EXIT_COULDNT
    lines: list = []
    if kind == "python":
        changes, after, lines = move_python(pin, wanted, cutoff, refresh)
    elif kind == "rules":
        changes, after = move_rules(wanted, cutoff)
    else:
        changes, after = move_release_file(pin, wanted, cutoff)
    write_all(changes)
    say(f"moved {pin}: {before} -> {after}")
    for rel in changes:
        say(f"  wrote {rel}")
    if kind == "python":
        say(f"  compiled with: {' '.join(uv_command(f'{REQUIREMENTS}/{pin}.in', f'{REQUIREMENTS}/{pin}.txt', cutoff, refresh))}")
        say(f"  lines of {pin}.txt that changed: {len(lines)}")
        for line in lines:
            say(f"  {line}")
    # gitleaks runs in Check for secrets (and the deploy gate), not in
    # Security scan, and the hooks run the maintainer's own copy.
    say(LEFT_TO_DO.format(
        run="Check for secrets" if pin == "gitleaks" else "Security scan"))
    if pin in ("semgrep", "semgrep-rules"):
        say(LEFT_SEMGREP)
    if pin == "gitleaks":
        say(LEFT_GITLEAKS)
    say("- record the move, and the cutoff above, in CHANGELOG.md.")
    return EXIT_OK


def move_args(argv: list) -> tuple | None:
    """move's pin, version (or None) and --refresh names, each name once;
    None when the command line isn't one move takes."""
    positional, refresh = [], []
    i = 0
    while i < len(argv):
        if argv[i] == "--refresh":
            if i + 1 == len(argv) or argv[i + 1].startswith("-"):
                return None
            if norm(argv[i + 1]) not in map(norm, refresh):
                refresh.append(argv[i + 1])
            i += 2
        elif argv[i].startswith("-"):
            return None
        else:
            positional.append(argv[i])
            i += 1
    if len(positional) not in (1, 2):
        return None
    return positional[0], (positional[1] if len(positional) == 2 else None), \
        refresh


def main(argv: list) -> int:
    usage = ("usage: scanner-pins.py report\n"
             "       scanner-pins.py move <pin> [<version-or-sha>] "
             "[--refresh <dependency>]...")
    try:
        if argv == ["report"]:
            return report()
        parsed = move_args(argv[1:]) if argv[:1] == ["move"] else None
        if parsed:
            try:
                return move(*parsed)
            except Refused as e:
                say(f"refused: {argv[1]}: {e}; nothing changed")
                return EXIT_REFUSED
            except CouldntLook as e:
                say(f"couldn't: {argv[1]}: {e}; nothing changed")
                return EXIT_COULDNT
            except Exception as e:  # any failure is "couldn't look"
                say(f"couldn't: {argv[1]}: a source or step failed "
                    f"({err_type(e)}); nothing changed")
                return EXIT_COULDNT
        say(usage)
        return EXIT_COULDNT
    except Exception as e:  # any failure is "couldn't look"
        say(f"couldn't look: an unexpected error ({err_type(e)}); "
            "nothing changed")
        return EXIT_COULDNT


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
