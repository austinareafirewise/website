#!/usr/bin/env bash
# Run one or more of the security scans on your own computer, as Security
# scan does on GitHub.
#
#     .github/scripts/scan-locally.sh <tool>... [gate|report] [--log <path>]
#
# For each tool in turn, installs the pinned tool with install-scanner.sh,
# checked against its pinned hashes, into a folder outside the repository
# ($AAFA_SCAN_CACHE, default $XDG_CACHE_HOME/aafa-scan, or
# ~/.cache/aafa-scan); for Semgrep, also fetches its rules at the commit the
# workflow pins. Then runs security-scan.sh in the given mode (default
# gate). Run here rather than on GitHub, a Semgrep finding that isn't listed
# in .github/scan/semgrep-allowed.txt is printed with the hash that list
# needs.
#
# Every tool named runs, even after one fails, and each one's name and exit
# status is printed. The last line is the end marker, `WORK COMPLETE:
# scan-locally exit <status>`, written only here, once, at the end of the
# whole run, so a watcher can tell the end from one tool's "exit 0" (spec
# 0014, R11 and R7); the status, and the script's exit status, is the worst
# of the tools' (2 over 1 over 0). With --log, everything printed also goes
# to the log, which must be a new file under the main checkout's
# .claude/state/logs/ or the state root beside it (spec 0013, R4). Don't run
# this script through scripts/run-logged.py: it writes the marker itself.
#
# zizmor needs a GitHub token in GH_TOKEN for the audits that check a pinned
# SHA against its repository (`GH_TOKEN=$(gh auth token)`; contents: read
# is enough); without one it fails. The cache folder is shared by every
# checkout and worktree on the computer: a run from one replaces the tools
# another installed there, so two runs at once from different checkouts
# can get in each other's way (TODO.md, T137).
#
# Works for the tools installed from Python packages (semgrep, checkov,
# cfn-lint, bandit, zizmor), for exiftool, and for eslint, which runs on
# your own Node (any version every package's engines accepts) and prints
# each finding's rule, file, line, column and the hash
# .github/scan/eslint-allowed.txt needs, never a rule's message. The others
# are pinned as Linux x86-64 builds for GitHub's runners and aren't
# installed here: put a copy of your own on PATH and run security-scan.sh;
# named here, such a tool fails with exit 2 and the others still run.
# Needs bash 4.4 or later (on a Mac, Homebrew's), git, curl, jq, sha256sum,
# and for the Python tools Python 3.12 or 3.13 (the workflow uses 3.12; the
# pinned packages have no builds for newer versions).
#
# Until 2026-12-11 it took one tool, printed no marker and wrote no log, and
# sessions ran two scans one after another with a script of their own
# (spec 0014's Problem).
set -euo pipefail

usage="usage: scan-locally.sh <tool>... [gate|report] [--log <path>]"
marker() { printf 'WORK COMPLETE: scan-locally exit %s\n' "$1"; }
# A usage error still ends with the marker, so nothing waits on it for ever.
die_usage() { echo "scan-locally.sh: $1" >&2; marker 2; exit 2; }

tools=()
mode=""
log=""
while [ "$#" -gt 0 ]; do
    case "$1" in
        --log)
            [ "$#" -ge 2 ] || die_usage "--log needs a path"
            [ -z "$log" ] || die_usage "--log given twice"
            log="$2"; shift 2 ;;
        gate|report)
            [ -z "$mode" ] || die_usage "the mode given twice"
            mode="$1"; shift ;;
        -*)
            die_usage "unknown option $1; $usage" ;;
        *)
            [ -z "$mode" ] || die_usage "a tool ($1) after the mode; $usage"
            tools+=("$1"); shift ;;
    esac
done
[ "${#tools[@]}" -ge 1 ] || die_usage "$usage"
mode="${mode:-gate}"
root="$(git rev-parse --show-toplevel)" || die_usage "not in a git checkout"

# The log: a new file under the main checkout's .claude/state/logs/ or the
# state root, links resolved (as scripts/run-logged.py allows).
if [ -n "$log" ]; then
    common="$(git rev-parse --path-format=absolute --git-common-dir)" || die_usage "can't find the main checkout"
    main="$(dirname -- "$common")"
    logdir="$(cd -- "$(dirname -- "$log")" 2>/dev/null && pwd -P)" || die_usage "the log's folder isn't there"
    allowed=""
    for place in "$main/.claude/state/logs" "$(dirname -- "$main")/$(basename -- "$main")-state"; do
        place="$(cd -- "$place" 2>/dev/null && pwd -P)" || continue
        case "$logdir/" in "$place"/*) allowed=yes ;; esac
    done
    [ -n "$allowed" ] || die_usage "the log isn't under the main checkout's .claude/state/logs/ or the state root"
    log="$logdir/$(basename -- "$log")"
    if [ -e "$log" ] || [ -L "$log" ]; then die_usage "the log is there already: give a new one"; fi
    ( set -o noclobber; : > "$log" ) 2>/dev/null || die_usage "can't make the log"
fi
out="${log:-/dev/null}"
# Each line goes to the log and to standard output separately, so a reader
# that goes early (`| head`) stops neither the run nor the log: SIGPIPE is
# ignored, a failed write to standard output is let go, and the log still
# gets every tool's status and the marker (spec 0014, R7 and R11). A failed
# write to the log is "couldn't look" (2).
trap '' PIPE
log_failed=0
say() {
    printf '%s\n' "$*" >> "$out" || log_failed=1
    printf '%s\n' "$*" 2>/dev/null || true
}
# The same for a tool's output, line by line; exits 2 if the log failed.
show() {
    local line bad=0
    while IFS= read -r line || [ -n "$line" ]; do
        printf '%s\n' "$line" >> "$out" || bad=2
        printf '%s\n' "$line" 2>/dev/null || true
    done
    return "$bad"
}

cache="${AAFA_SCAN_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/aafa-scan}"
export SCANNER_BIN="$cache/bin"

# One tool, installed and scanned; run in a subshell, so its exit ends only it.
# The subshell turns errexit back on (`set +e` is in force where it starts),
# so a failed step ends that tool rather than running on with whatever copy
# of it is on PATH; a failed install says so and gives 2.
scan_one() {  # tool
    local tool="$1"
    mkdir -p "$SCANNER_BIN"
    case "$tool" in
      semgrep|checkov|cfn-lint|bandit|zizmor)
        # install-scanner.sh runs python3 from PATH: point it at 3.12 or 3.13.
        local py="" p
        for p in python3.12 python3.13; do py="$(command -v "$p" || true)"; [ -z "$py" ] || break; done
        [ -n "$py" ] || { echo "scan-locally.sh: $tool needs Python 3.12 or 3.13 (python3.12 or python3.13 on PATH)" >&2; exit 2; }
        mkdir -p "$cache/py"
        ln -sf "$py" "$cache/py/python3"
        PATH="$cache/py:$PATH" "$root/.github/scripts/install-scanner.sh" "$tool" ||
            { echo "scan-locally.sh: installing $tool failed: not scanning with another copy" >&2; exit 2; } ;;
      exiftool)
        "$root/.github/scripts/install-scanner.sh" "$tool" ||
            { echo "scan-locally.sh: installing $tool failed: not scanning with another copy" >&2; exit 2; } ;;
      eslint)
        # Your own Node, of any version every package's engines accepts:
        # .github/eslint/.npmrc sets engine-strict, so npm ci refuses any
        # other, and the scan stops, naming what the packages ask for
        # (spec 0016, R3 and F13). The pinned Node in node.env is a Linux
        # build for GitHub's runners. The accessibility check's packages are
        # installed too, so the imports of its script resolve (F4).
        if ! command -v node > /dev/null || ! command -v npm > /dev/null; then
            echo "scan-locally.sh: eslint needs Node and npm on PATH" >&2; exit 2
        fi
        local d npmout
        for d in .github/eslint .github/a11y; do
            npmout="$(cd "$root/$d" && npm ci --ignore-scripts --no-audit --no-fund 2>&1)" || {
                printf '%s\n' "$npmout" | grep -i -E 'EBADENGINE|engine|required|wanted' | head -20 >&2 || true
                echo "scan-locally.sh: npm ci in $d refused or failed with Node $(node --version) (the lines above name what the packages accept): not scanning" >&2
                exit 2
            }
        done ;;
      *)
        echo "scan-locally.sh: $tool is pinned as a Linux x86-64 build for GitHub's runners and isn't installed here; put a copy of your own on PATH and run .github/scripts/security-scan.sh" >&2
        exit 2 ;;
    esac

    if [ "$tool" = semgrep ]; then
        # The rules' commit, from the workflow's checkout of semgrep/semgrep-rules.
        local ref rules
        ref="$(awk '/repository: semgrep\/semgrep-rules/ { found = 1 }
                    found && /ref:/ { print $2; exit }' "$root/.github/workflows/security-scan.yml")"
        [[ "$ref" =~ ^[0-9a-f]{40}$ ]] || { echo "scan-locally.sh: no pinned semgrep-rules commit in the workflow" >&2; exit 1; }
        rules="$cache/semgrep-rules"
        [ -d "$rules/.git" ] || git clone -q --filter=blob:none --no-checkout https://github.com/semgrep/semgrep-rules.git "$rules"
        git -C "$rules" fetch -q origin "$ref"
        git -C "$rules" -c advice.detachedHead=false checkout -q "$ref"
        [ "$(git -C "$rules" rev-parse HEAD)" = "$ref" ] || { echo "scan-locally.sh: semgrep-rules isn't at $ref" >&2; exit 1; }
        export SEMGREP_RULES="$rules"
    fi

    PATH="$SCANNER_BIN:$PATH" env -u GITHUB_ACTIONS bash "$root/.github/scripts/security-scan.sh" "$tool" "$mode"
}

worst=0
summary=""
for tool in "${tools[@]}"; do
    say "== scan-locally: $tool ($mode)"
    # The tool's own status, read from PIPESTATUS straight away; a failure to
    # write the log counts as "couldn't look".
    set +e
    ( set -e; scan_one "$tool" ) 2>&1 | show
    statuses=("${PIPESTATUS[@]}")
    set -e
    status="${statuses[0]}"
    [ "${statuses[1]}" -eq 0 ] || status=2
    case "$status" in 0|1|2) ;; *) status=2 ;; esac
    say "== scan-locally: $tool exit $status"
    summary="${summary:+$summary, }$tool exit $status"
    if [ "$status" -eq 2 ] || { [ "$status" -eq 1 ] && [ "$worst" -eq 0 ]; }; then worst="$status"; fi
done
say "== scan-locally: $summary"
[ "$log_failed" -eq 0 ] || worst=2
say "$(marker "$worst")"
exit "$worst"
