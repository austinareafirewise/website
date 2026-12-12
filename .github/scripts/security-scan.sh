#!/usr/bin/env bash
# Run one security scanner over the repository, failing closed.
#
#     .github/scripts/security-scan.sh <tool> <gate|report>
#
# For every tool, in this order:
#   1. Refuse the ways the tool offers to silence a finding in the files it
#      reads (inline comments, config files it would pick up on its own).
#      Exceptions live in one visible place: this script and .github/scan/.
#   2. List what it is to read (the tracked files, or for TruffleHog and
#      exiftool every commit in the history), and fail if that is empty.
#   3. Run it on a sample made here that it must catch, and fail if it
#      doesn't: a scanner that can't find anything is a scanner that passes.
#   4. Run it on the repository. A tool error, or proof that it read nothing,
#      fails the job.
#
# Then, by mode:
#   gate    any finding fails the job; each is printed as rule, file and line,
#           never the matched text (Actions logs are public). Run outside
#           GitHub Actions, Semgrep's findings also carry the hash that
#           .github/scan/semgrep-allowed.txt lists them by.
#   report  findings are counted, and only the count is printed. For tools
#           whose existing findings are still being triaged: TODO.md says
#           which, and each moves to gate in a pull request whose spec
#           or scope names it (CLAUDE.md, "Tracking work").
#
# Expects the tool on PATH (install-scanner.sh) and, for Semgrep, the pinned
# rules checked out at $SEMGREP_RULES. ESLint is run from
# .github/eslint/node_modules, which install-scanner.sh eslint fills, with
# Node on PATH.
set -euo pipefail
# mapfile -d needs bash 4.4 (macOS's own bash is 3.2).
if [ "${BASH_VERSINFO[0]}" -lt 4 ] || { [ "${BASH_VERSINFO[0]}" -eq 4 ] && [ "${BASH_VERSINFO[1]}" -lt 4 ]; }; then
    echo "security-scan.sh needs bash 4.4 or later (this is $BASH_VERSION)" >&2; exit 2
fi

tool="${1:?usage: security-scan.sh <tool> <gate|report>}"
mode="${2:?usage: security-scan.sh <tool> <gate|report>}"
case "$mode" in gate|report) ;; *) echo "mode must be gate or report" >&2; exit 2 ;; esac

cd "$(git rev-parse --show-toplevel)"
root="$PWD"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT          # the tools' raw output can hold what they matched
findings="$work/findings.tsv"      # rule <TAB> file:line (eslint: file:line:column), one per finding

# Scripts parse git's output: force color off whatever the user's config says.
export GIT_CONFIG_COUNT=2
export GIT_CONFIG_KEY_0=color.ui GIT_CONFIG_VALUE_0=never
export GIT_CONFIG_KEY_1=color.diff GIT_CONFIG_VALUE_1=never

fail() { echo "::error title=$tool::$*"; exit 1; }

# Every tracked file, NUL-separated, names unquoted.
tracked() { git -c core.quotePath=false ls-files -z; }

# Fail if any of the given files contains the pattern.
refuse() {  # description, extended regex, file...
    local what="$1" re="$2"; shift 2
    local hits rc=0
    [ "$#" -gt 0 ] || return 0
    hits=$(grep -l -E -e "$re" -- "$@") || rc=$?
    # grep: 0 found, 1 not found, anything else an error.
    [ "$rc" -le 1 ] || fail "couldn't search for $what (grep exit $rc)"
    [ -z "$hits" ] || fail "$what found (not allowed; exceptions go in .github/scan/): $(tr '\n' ' ' <<<"$hits")"
}

refuse_file() {  # path...: config files the tool would pick up by itself
    local f
    for f in "$@"; do [ ! -e "$f" ] || fail "$f found: the tool would read it on its own"; done
}

# A shellcheck directive line that disables a check, whether disable= comes
# first or after other directives on the line, such as a source= one.
shellcheck_disable='#[[:space:]]*shellcheck[[:space:]]([^#]*[[:space:]])?disable='

# What each tool reads (its file names and tests, the configuration files
# it refuses, the kinds shellcheck skips), shared with scan-needed.sh,
# which decides whether a push has anything new for it (spec 0003, R3).
# shellcheck source=.github/scripts/check-reads.sh
. "$root/.github/scripts/check-reads.sh"

# Every tracked file, and which of them are text. Decided by content (a NUL
# byte means binary, as git's own test), never by .gitattributes, which
# could otherwise mark a script "binary" and take it out of every scan.
mapfile -d '' all_files < <(tracked)
declare -A is_text=()
for f in "${all_files[@]}"; do
    [ -f "$f" ] || continue
    is_text_file "$f" && is_text[$f]=1
done

# Tracked files whose names match the regex (any case), or that pass the
# optional test. Each must be text: a script or template that isn't can't
# be read, so it is refused rather than skipped.
pick() {  # regex [test-function]
    local re="$1" test="${2:-}" f hit
    picked=()
    for f in "${all_files[@]}"; do
        hit=0
        shopt -s nocasematch; [[ "$f" =~ $re ]] && hit=1; shopt -u nocasematch
        if [ "$hit" -eq 0 ] && [ -n "$test" ] && [ -n "${is_text[$f]:-}" ] && "$test" "$f"; then hit=1; fi
        [ "$hit" -eq 1 ] || continue
        [ -n "${is_text[$f]:-}" ] || fail "$f isn't text, so $tool can't read it"
        picked+=("$f")
    done
}

need() { [ "$#" -gt 0 ] || fail "nothing to scan: no files of the kind this tool reads"; }

count() { if [ -s "$findings" ]; then wc -l < "$findings" | tr -d ' '; else echo 0; fi; }

# Run the tool on its sample; it must report at least one finding there.
expect_caught() {  # description, then the scan command and its arguments
    local what="$1"; shift
    : > "$findings"
    "$@"
    [ "$(count)" -gt 0 ] || fail "did not catch its known sample ($what): it isn't working"
    echo "ok   catches its known sample ($what): $(count) finding(s)"
    : > "$findings"
}

# A random string of the given length from the given characters. tr reads a
# fixed amount, so nothing is cut off mid-pipe.
random() {
    local s
    s=$(LC_ALL=C tr -dc "$1" < <(head -c 8192 /dev/urandom))
    [ "${#s}" -ge "$2" ] || fail "couldn't make a random sample"
    printf '%s' "${s:0:$2}"
}

#--------------------------------------------------------------------------
# One function per tool: scan the given targets, append findings, and fail
# on anything that isn't a clean run or a finding.

actionlint_scan() {  # workflow files...
    local rc=0
    : > "$work/actionlint.yaml"     # an empty config: no repository settings
    actionlint -no-color -config-file "$work/actionlint.yaml" \
        -shellcheck "$(command -v shellcheck)" -format '{{json .}}' \
        "$@" > "$work/out" 2> "$work/err" || rc=$?
    # 0 clean, 1 findings; anything else is actionlint failing.
    [ "$rc" -le 1 ] || fail "actionlint failed (exit $rc): $(cat "$work/err")"
    jq -e 'type == "array"' "$work/out" > /dev/null 2>&1 || fail "actionlint gave no JSON report"
    jq -r '.[] | [.kind, (.filepath + ":" + (.line|tostring))] | @tsv' "$work/out" >> "$findings"
    [ "$rc" -eq 0 ] || [ -s "$findings" ] || fail "actionlint exited 1 but reported nothing it could parse"
}

shellcheck_scan() {  # shell scripts...
    local rc=0
    shellcheck --norc --external-sources --format=gcc "$@" > "$work/out" 2> "$work/err" || rc=$?
    [ "$rc" -le 1 ] || fail "shellcheck failed (exit $rc): $(cat "$work/err")"
    # file:line:col: severity: message [SCnnnn]
    sed -nE 's/^(.+):([0-9]+):[0-9]+: [a-z]+: .*\[(SC[0-9]+)\]$/\3\t\1:\2/p' "$work/out" >> "$findings"
    [ "$rc" -eq 0 ] || [ -s "$findings" ] || fail "shellcheck exited 1 but reported nothing it could parse"
}

# TruffleHog's git mode reads each commit's diff, so text that exists only in
# how a merge's conflict was resolved is never shown to it. Reading the files
# themselves as they stand in HEAD covers that.
trufflehog_files_scan() {  # directory holding HEAD's files
    local rc=0 bytes detector file line raw text
    trufflehog filesystem "$1" --json --no-verification --no-update \
        --no-ignore-tag --fail --fail-on-scan-errors \
        > "$work/out" 2> "$work/err" || rc=$?
    [ "$rc" -eq 0 ] || [ "$rc" -eq 183 ] || fail "trufflehog failed on the files (exit $rc): $(tail -5 "$work/err")"
    bytes=$(grep -oE '"bytes": ?[0-9]+' "$work/err" | grep -oE '[0-9]+$' | tail -1 || true)
    [ "${bytes:-0}" -gt 0 ] || fail "trufflehog read none of the files (no bytes scanned reported)"
    jq -e -s 'all(.[]; type == "object")' "$work/out" > /dev/null 2>&1 \
        || fail "trufflehog's output isn't the JSON results it should be"
    jq -r '[.DetectorName, .SourceMetadata.Data.Filesystem.file, (.SourceMetadata.Data.Filesystem.line|tostring), .Raw]
           | @tsv' "$work/out" > "$work/results.tsv" || fail "couldn't read trufflehog's results"
    local kept=0 dropped=0
    while IFS=$'\t' read -r detector file line raw; do
        file=${file#"$1"/}
        if [ "$detector" = SentryToken ] && [[ "$file" =~ ^\.github/scan/requirements/[a-z-]+\.txt$ ]]; then
            text=$(sed -n "${line}p" "$1/$file")
            if [[ "$text" =~ ^\ {4}--hash=sha256:[0-9a-f]{64}(\ \\)?$ ]] && [[ "$text" == *"$raw"* ]]; then
                dropped=$((dropped + 1)); continue
            fi
        fi
        printf '%s\t%s:%s in HEAD\n' "$detector" "$file" "$line" >> "$findings"
        kept=$((kept + 1))
    done < "$work/results.tsv"
    [ "$rc" -ne 183 ] || [ $((kept + dropped)) -gt 0 ] || fail "trufflehog reported findings, but none could be read"
}

trufflehog_scan() {  # git repository
    local rc=0 bytes
    trufflehog git "file://$1" --json --no-verification --no-update \
        --no-ignore-tag --fail --fail-on-scan-errors \
        > "$work/out" 2> "$work/err" || rc=$?
    # 0 clean, 183 findings (--fail); anything else is trufflehog failing.
    [ "$rc" -eq 0 ] || [ "$rc" -eq 183 ] || fail "trufflehog failed (exit $rc): $(tail -5 "$work/err")"
    bytes=$(grep -oE '"bytes": ?[0-9]+' "$work/err" | grep -oE '[0-9]+$' | tail -1 || true)
    [ "${bytes:-0}" -gt 0 ] || fail "trufflehog read nothing (no bytes scanned reported)"
    # The one exception: the hash-locked requirements name a package
    # "policy-sentry", and TruffleHog's Sentry detector then reads the
    # SHA-256 hashes near it as tokens. A Sentry result in one of those files
    # is dropped only if, in that commit, its line is a hash line and holds
    # what was matched. The matched text is compared here, never printed.
    local detector file line commit raw text kept=0 dropped=0
    jq -e -s 'all(.[]; type == "object")' "$work/out" > /dev/null 2>&1 \
        || fail "trufflehog's output isn't the JSON results it should be"
    jq -r '[.DetectorName, .SourceMetadata.Data.Git.file, (.SourceMetadata.Data.Git.line|tostring),
            .SourceMetadata.Data.Git.commit, .Raw] | @tsv' "$work/out" > "$work/results.tsv" \
        || fail "couldn't read trufflehog's results"
    while IFS=$'\t' read -r detector file line commit raw; do
        if [ "$detector" = SentryToken ] && [[ "$file" =~ ^\.github/scan/requirements/[a-z-]+\.txt$ ]]; then
            text=$(git -C "$1" show "$commit:$file" 2>/dev/null | sed -n "${line}p")
            if [[ "$text" =~ ^\ {4}--hash=sha256:[0-9a-f]{64}(\ \\)?$ ]] && [[ "$text" == *"$raw"* ]]; then
                dropped=$((dropped + 1)); continue
            fi
        fi
        printf '%s\t%s:%s in %s\n' "$detector" "$file" "$line" "${commit:0:12}" >> "$findings"
        kept=$((kept + 1))
    done < "$work/results.tsv"
    # "Found something" must come with something found.
    [ "$rc" -ne 183 ] || [ $((kept + dropped)) -gt 0 ] || fail "trufflehog reported findings, but none could be read"
}

cfn_lint_scan() {  # templates...
    local rc=0
    # W3002: a local path as Code or similar, which only `aws cloudformation
    # package` resolves. That is how these templates are deployed
    # (infra/README.md), so it is expected, not a fault.
    cfn-lint --format parseable --ignore-checks W3002 -- "$@" \
        > "$work/out" 2> "$work/err" || rc=$?
    # Exit codes are a bitmask of 2 (error), 4 (warning) and 8 (info); any
    # other bit, or output it can't parse, is cfn-lint failing.
    [ $(( rc & ~14 )) -eq 0 ] || fail "cfn-lint failed (exit $rc): $(cat "$work/err")"
    # file:line:col:endline:endcol:rule:message
    sed -nE 's/^(.+):([0-9]+):[0-9]+:[0-9]+:[0-9]+:([A-Z][0-9]+):.*$/\3\t\1:\2/p' "$work/out" >> "$findings"
    [ "$rc" -eq 0 ] || [ -s "$findings" ] || fail "cfn-lint exited $rc but reported nothing it could parse"
}

checkov_scan() {  # templates...
    local args=() f
    for f in "$@"; do args+=(-f "$f"); done
    # A change to these flags means checking again the reasons the scan's
    # README gives for dismissing alerts on Checkov's dependencies
    # (.github/scan/README.md, "Dependabot alerts on the scanners'
    # dependencies").
    checkov --framework cloudformation --quiet --compact --skip-download \
        --output json "${args[@]}" > "$work/out" 2> "$work/err" || true
    jq -e . "$work/out" > /dev/null 2>&1 || fail "checkov failed (no JSON report): $(tail -5 "$work/err")"
    # One report, or a list of them; every template must have been parsed.
    jq -e '[if type == "array" then .[] else . end | .summary]
           | (map(.parsing_errors) | add) == 0 and (map(.passed + .failed) | add) > 0' \
        "$work/out" > /dev/null || fail "checkov parsed nothing, or failed to parse a template"
    # A skipped check means a suppression somewhere, whatever form it took.
    jq -e '[if type == "array" then .[] else . end | .summary.skipped] | add == 0' \
        "$work/out" > /dev/null || fail "checkov skipped checks: a suppression is in a template"
    jq -r 'if type == "array" then .[] else . end | .results.failed_checks[]
           | [.check_id, (.file_path + ":" + (.file_line_range[0]|tostring))] | @tsv' \
        "$work/out" >> "$findings"
}

bandit_scan() {  # python files...
    # Medium and High severity only. Low findings (importing subprocess, a
    # fixed command run by name) aren't faults in the local helper scripts
    # here; report them by dropping --severity-level when reviewing by hand.
    # -x '': none of Bandit's default excludes (.tox, __pycache__ and so on),
    # which it applies even to files it is given by name.
    bandit --format json --quiet --ignore-nosec --severity-level medium -x '' \
        -- "$@" > "$work/out" 2> "$work/err" || true
    jq -e . "$work/out" > /dev/null 2>&1 || fail "bandit failed (no JSON report): $(cat "$work/err")"
    jq -e '(.errors | length) == 0 and .metrics._totals.loc > 0' "$work/out" > /dev/null \
        || fail "bandit read nothing, or couldn't read a file: $(jq -c '.errors' "$work/out")"
    # Every file it was given must have been read.
    # (Bandit writes a relative path with ./ in front.)
    jq -r '.metrics | keys[] | select(. != "_totals") | sub("^\\./"; "")' "$work/out" | sort > "$work/read"
    printf '%s\n' "$@" | sort > "$work/wanted"
    [ -z "$(comm -23 "$work/wanted" "$work/read")" ] \
        || fail "bandit skipped $(comm -23 "$work/wanted" "$work/read" | wc -l | tr -d ' ') file(s) it was given"
    jq -r '.results[] | [.test_id, (.filename + ":" + (.line_number|tostring))] | @tsv' \
        "$work/out" >> "$findings"
}

zizmor_scan() {  # workflow and action files...
    local rc=0
    # Online, so the audits that check each pinned SHA against its repository
    # run too (a SHA from a fork, a SHA that doesn't match its # vX comment).
    [ -n "${GH_TOKEN:-}" ] || fail "GH_TOKEN isn't set: zizmor's online audits need it"
    # --strict-collection: a file it can't parse is an error, not a warning
    # it would otherwise skip the file with.
    zizmor --strict-collection --config "$root/.github/scan/zizmor.yml" --format json \
        -- "$@" > "$work/out" 2> "$work/err" || rc=$?
    # 0 clean; 10-14 findings, by highest severity; anything else is failing.
    [ "$rc" -eq 0 ] || { [ "$rc" -ge 10 ] && [ "$rc" -le 14 ]; } \
        || fail "zizmor failed (exit $rc): $(tail -5 "$work/err")"
    jq -e 'type == "array"' "$work/out" > /dev/null 2>&1 || fail "zizmor gave no JSON report"
    jq -r '.[] | . as $f | .locations[0] |
           [$f.ident, ((.symbolic.key.Local.verbatim_path // .symbolic.key.Local.given_path // "")
                       + ":" + ((.concrete.location.start_point.row + 1)|tostring))] | @tsv' \
        "$work/out" >> "$findings"
    ! grep -q $'\t:' "$findings" || fail "zizmor reported a finding without a file name"
}

semgrep_scan() {  # files...
    local rc=0 r configs=()
    for r in javascript python bash yaml/github-actions html generic/secrets; do
        [ -d "$SEMGREP_RULES/$r" ] || fail "Semgrep rules folder $r missing from $SEMGREP_RULES"
        configs+=(--config "$SEMGREP_RULES/$r")
    done
    # A change to these flags or rules folders means checking again the
    # reasons the scan's README gives for dismissing alerts on Semgrep's
    # dependencies (.github/scan/README.md, "Dependabot alerts on the
    # scanners' dependencies").
    semgrep scan --metrics=off --disable-version-check --disable-nosem \
        --json --quiet "${configs[@]}" -- "$@" > "$work/out" 2> "$work/err" || rc=$?
    [ "$rc" -eq 0 ] || fail "semgrep failed (exit $rc): $(tail -5 "$work/err")"
    # Every target must have been read: none skipped by an ignore file.
    jq -r '.paths.scanned[]' "$work/out" | sort > "$work/scanned"
    printf '%s\n' "$@" | sort > "$work/wanted"
    if ! comm -23 "$work/wanted" "$work/scanned" | { ! read -r; }; then
        fail "semgrep skipped $(comm -23 "$work/wanted" "$work/scanned" | wc -l | tr -d ' ') file(s) it was given"
    fi
    jq -r '.results[] | [(.check_id | split(".") | last), (.path + ":" + (.start.line|tostring))] | @tsv' \
        "$work/out" >> "$findings"
}

# Semgrep's exceptions, after the run over the repository: each finding the
# maintainer has judged harmless, and each file Semgrep is known not to
# parse, listed in .github/scan/semgrep-allowed.txt with a reason. A finding
# is matched by rule, file and the SHA-256 of the lines it covers (each with
# white space at either end trimmed, joined by newlines), so a listed finding
# survives the code around it moving, while a change inside it, or anything
# new in the same file, still counts. An unparsed file is matched by file and
# Semgrep's error type, and a time-out is never excused. An entry that no
# longer matches is stale, and counts too. Outside GitHub Actions, each
# finding not listed is printed with its hash, ready to list; the public log
# names only rule, file and line.
semgrep_allowed() {
    local list="$root/.github/scan/semgrep-allowed.txt" raw n=0 key
    local -a f
    local -A allow=() unparsable=() used=() excused=() at=()
    [ -s "$list" ] || fail "missing or empty .github/scan/semgrep-allowed.txt"
    while IFS= read -r raw || [ -n "$raw" ]; do
        n=$((n + 1))
        [[ "$raw" != *$'\r' ]] || fail "semgrep-allowed.txt line $n: a CRLF line ending; save the file with LF endings"
        case "$raw" in ''|'#'*) continue ;; esac
        [[ "$raw" != *$'\t' ]] || fail "semgrep-allowed.txt line $n: a tab after the last field"
        mapfile -t -d $'\t' f < <(printf '%s' "$raw")
        case "${f[0]}" in
            finding)
                [ "${#f[@]}" -eq 5 ] && [ -n "${f[1]}" ] && [ -n "${f[2]}" ] && [[ "${f[3]}" =~ ^[0-9a-f]{64}$ ]] && [ -n "${f[4]}" ] ||
                    fail "semgrep-allowed.txt line $n: want finding, rule, file, SHA-256 and reason, separated by single tabs"
                key="${f[1]}"$'\t'"${f[2]}"$'\t'"${f[3]}"
                [ -z "${allow[$key]:-}" ] || fail "semgrep-allowed.txt line $n: the same finding is listed twice"
                allow["$key"]=1; at["$key"]=$n ;;
            unparsed)
                [ "${#f[@]}" -eq 4 ] && [ -n "${f[1]}" ] && [ -n "${f[2]}" ] && [ -n "${f[3]}" ] ||
                    fail "semgrep-allowed.txt line $n: want unparsed, file, Semgrep's error type and reason, separated by single tabs"
                [ "${f[2]}" != Timeout ] || fail "semgrep-allowed.txt line $n: a time-out can't be listed"
                key="${f[1]}"$'\t'"${f[2]}"
                [ -z "${unparsable[$key]:-}" ] || fail "semgrep-allowed.txt line $n: the same file is listed twice"
                unparsable["$key"]=1; at["unparsed"$'\t'"$key"]=$n ;;
            *) fail "semgrep-allowed.txt line $n: unknown kind '${f[0]}'" ;;
        esac
    done < "$list"
    local rule file start end hash
    : > "$findings"
    # Read from files, not process substitutions, so a jq failure stops here.
    jq -r '.results[] | [(.check_id | split(".") | last), .path, (.start.line|tostring), (.end.line|tostring)] | @tsv' \
        "$work/out" > "$work/results.tsv" || fail "couldn't read Semgrep's results"
    jq -r '[.errors[] | select(.path) | [.path, (.type | if type == "array" then .[0] else . end)] | @tsv] | unique[]' \
        "$work/out" > "$work/errors.tsv" || fail "couldn't read Semgrep's errors"
    while IFS=$'\t' read -r rule file start end; do
        [ -f "$file" ] || fail "semgrep reported a finding in $file, which isn't a file here"
        hash=$(sed -n "${start},${end}p" < "$file" |
               LC_ALL=C awk '{ sub(/^[[:space:]]+/, ""); sub(/[[:space:]]+$/, ""); print }' |
               { lines=$(cat); printf '%s' "$lines"; } | sha256sum | cut -d' ' -f1)
        key="$rule"$'\t'"$file"$'\t'"$hash"
        if [ -n "${allow[$key]:-}" ]; then used["$key"]=1; excused["$rule"$'\t'"$file:$start"]=1
        elif [ -n "${GITHUB_ACTIONS:-}" ]; then printf '%s\t%s:%s\n' "$rule" "$file" "$start" >> "$findings"
        else printf '%s\t%s:%s\t%s\n' "$rule" "$file" "$start" "$hash" >> "$findings"; fi
    done < "$work/results.tsv"
    local type
    semgrep_unparsed=0 semgrep_timeouts=0
    while IFS=$'\t' read -r file type; do
        if [ "$type" = Timeout ]; then
            semgrep_timeouts=$((semgrep_timeouts + 1)); echo "timed out: $file"
        elif [ -n "${unparsable[$file$'\t'$type]:-}" ]; then used["unparsed"$'\t'"$file"$'\t'"$type"]=1
        else semgrep_unparsed=$((semgrep_unparsed + 1)); echo "not parsed: $file ($type)"; fi
    done < "$work/errors.tsv"
    echo "${#excused[@]} finding(s) matched an exception; ${#used[@]} of $(( ${#allow[@]} + ${#unparsable[@]} )) exception(s) in use"
    semgrep_stale=0
    for key in "${!allow[@]}"; do
        [ -n "${used[$key]:-}" ] && continue
        semgrep_stale=$((semgrep_stale + 1)); echo "stale exception, semgrep-allowed.txt line ${at[$key]}: ${key%$'\t'*}"
    done
    for key in "${!unparsable[@]}"; do
        [ -n "${used["unparsed"$'\t'"$key"]:-}" ] && continue
        semgrep_stale=$((semgrep_stale + 1)); echo "stale exception, semgrep-allowed.txt line ${at["unparsed"$'\t'"$key"]}: ${key%$'\t'*} no longer gives ${key#*$'\t'}"
    done
}

# ESLint (spec 0016). Its configuration is named; its JSON report is read
# here and never printed or kept, since it holds each file's whole text
# (`source`) and each rule's message: only rule, file and line leave it.
eslint_config=.github/eslint/eslint.config.mjs
eslint_results="$work/eslint-results.tsv"   # rule, file, line, end line, column

# Why ESLint stopped, from its standard error: a rule that throws in its own
# code puts the error, the file and the rule at the top and ten or so stack
# frames after them, so those lines are picked rather than the end (some
# crashes, inside ESLint's linter, give the error alone); failing them, the
# first lines that aren't a stack frame. The checkout's path is masked (it can spell out
# the user's name), and anything else that looks like an absolute path too.
eslint_crash_cause() {
    local lines
    lines=$(grep -E '^([A-Za-z]*Error|Occurred while linting|Rule:|No files matching)' "$work/err" | head -5) || true
    [ -n "$lines" ] || lines=$(grep -v -E '^[[:space:]]*(at |$)|^Oops!|^ESLint: ' "$work/err" | head -3) || true
    printf '%s' "$lines" | sed -e "s|$root/||g" -e "s|$root|<checkout>|g" |
        sed -E "s#(^|[[:space:](\"'])/[^[:space:]:\"')]+#\\1<path>#g" | tr '\n' ' '
}

eslint_scan() {  # files, relative to the top of the checkout...
    local rc=0 bin="$root/.github/eslint/node_modules/.bin/eslint" f
    [ -x "$bin" ] || fail "ESLint isn't installed in .github/eslint/node_modules (install-scanner.sh eslint)"
    local -a given=()
    for f in "$@"; do given+=("$root/$f"); done
    # --config names the one configuration; no --no-inline-config (the
    # configuration's noInlineConfig makes each directive comment a message
    # with no rule, failed below) and none of the suppression options.
    "$bin" --config "$root/$eslint_config" --format json "${given[@]}" \
        > "$work/out" 2> "$work/err" || rc=$?
    # 0 clean, 1 findings; 2 (or anything else) is ESLint failing.
    [ "$rc" -le 1 ] || fail "eslint failed (exit $rc): $(eslint_crash_cause)"
    jq -e 'type == "array" and all(.[]; type == "object" and (.filePath | type == "string"))' \
        "$work/out" > /dev/null 2>&1 || fail "eslint gave no JSON report"
    # Every file given reported, and none it wasn't given.
    jq -r '.[].filePath' "$work/out" | sort > "$work/reported" || fail "couldn't read eslint's report"
    printf '%s\n' "${given[@]}" | sort > "$work/wanted"
    if ! comm -23 "$work/wanted" "$work/reported" | { ! read -r; }; then
        fail "couldn't look: eslint left out of its report $(comm -23 "$work/wanted" "$work/reported" | sed "s|^$root/||" | tr '\n' ' ')"
    fi
    if ! comm -13 "$work/wanted" "$work/reported" | { ! read -r; }; then
        fail "couldn't look: eslint reported on $(comm -13 "$work/wanted" "$work/reported" | wc -l | tr -d ' ') file(s) it wasn't given"
    fi
    # A fatal message is a file it couldn't parse; a message with no rule is
    # a file it ignored or no part of the configuration covers, or a
    # directive comment noInlineConfig ignored; a suppressed message is a
    # suppression. Each means a file wasn't read as asked. The value of
    # `fatal` is read, not whether the key is there: most messages have none.
    jq -r --arg root "$root/" '
        .[] | (.filePath | ltrimstr($root)) as $f
        | ( (.messages[] | select(.fatal == true) | "\($f): a fatal message (a file ESLint could not parse)"),
            (.messages[] | select(.fatal != true and .ruleId == null) | "\($f): a message with no rule (a file ESLint ignored or no configuration covers, or a directive comment)"),
            (select((.suppressedMessages // []) | length > 0) | "\($f): suppressed messages (a suppression)") )' \
        "$work/out" > "$work/problems" || fail "couldn't read eslint's report"
    [ ! -s "$work/problems" ] || fail "couldn't look: $(head -1 "$work/problems")"
    # Every message with a rule is a finding, at severity 2 or 1: a rule left
    # at warn by mistake still counts (F10). A finding at one point has no
    # endLine: its line alone (F14). A finding about the whole file may have
    # no column: 0.
    jq -r --arg root "$root/" '
        .[] | (.filePath | ltrimstr($root)) as $f | .messages[] | select(.ruleId != null)
        | [.ruleId, $f, (.line|tostring), ((.endLine // .line)|tostring), ((.column // 0)|tostring)] | @tsv' \
        "$work/out" >> "$eslint_results" || fail "couldn't read eslint's findings"
    [ "$rc" -eq 0 ] || [ -s "$eslint_results" ] || fail "eslint exited 1 but reported nothing it could parse"
}

# ESLint's exceptions, in semgrep_allowed's form: each finding judged harmless
# listed in .github/scan/eslint-allowed.txt by rule, file and the SHA-256 of
# the lines it covers, with a reason (spec 0016, R7). An entry that matches
# nothing is stale: a problem, which the report prints as a warning and the
# gate fails on. Outside GitHub Actions each finding not listed is printed
# with its hash, ready to list.
eslint_allowed() {
    local list="$root/.github/scan/eslint-allowed.txt" raw n=0 key
    local -a f
    local -A allow=() used=() at=()
    [ -f "$list" ] || fail "missing .github/scan/eslint-allowed.txt (it may be empty, but must exist)"
    while IFS= read -r raw || [ -n "$raw" ]; do
        n=$((n + 1))
        [[ "$raw" != *$'\r' ]] || fail "eslint-allowed.txt line $n: a CRLF line ending; save the file with LF endings"
        case "$raw" in ''|'#'*) continue ;; esac
        [[ "$raw" != *$'\t' ]] || fail "eslint-allowed.txt line $n: a tab after the last field"
        mapfile -t -d $'\t' f < <(printf '%s' "$raw")
        [ "${f[0]}" = finding ] || fail "eslint-allowed.txt line $n: unknown kind '${f[0]}'"
        [ "${#f[@]}" -eq 5 ] && [ -n "${f[1]}" ] && [ -n "${f[2]}" ] && [[ "${f[3]}" =~ ^[0-9a-f]{64}$ ]] && [ -n "${f[4]}" ] ||
            fail "eslint-allowed.txt line $n: want finding, rule, file, SHA-256 and reason, separated by single tabs"
        key="${f[1]}"$'\t'"${f[2]}"$'\t'"${f[3]}"
        [ -z "${allow[$key]:-}" ] || fail "eslint-allowed.txt line $n: the same finding is listed twice"
        allow["$key"]=1; at["$key"]=$n
    done < "$list"
    local rule file start end col hash place matched=0
    local -A seen=()
    : > "$findings"
    while IFS=$'\t' read -r rule file start end col; do
        [ -f "$file" ] || fail "eslint reported a finding in $file, which isn't a file here"
        [[ "$start" =~ ^[0-9]+$ && "$end" =~ ^[0-9]+$ ]] || fail "eslint reported a finding in $file without a line"
        [[ "$col" =~ ^[0-9]+$ ]] || fail "eslint reported a finding in $file without a column"
        # Line 0 is a finding about the whole file (sonarjs/file-header, for
        # one): it is hashed as line 1, since sed has no line 0.
        [ "$start" -ge 1 ] || start=1
        [ "$end" -ge "$start" ] || end=$start
        # One finding for each rule, file, line and column, the same key in
        # GitHub Actions and outside it, so the two count alike (R8); the
        # column keeps a rule's findings on one line apart.
        place="$file:$start:$col"
        [ -z "${seen[$rule$'\t'$place]:-}" ] || continue
        seen["$rule"$'\t'"$place"]=1
        hash=$(sed -n "${start},${end}p" < "$file" |
               LC_ALL=C awk '{ sub(/^[[:space:]]+/, ""); sub(/[[:space:]]+$/, ""); print }' |
               { lines=$(cat); printf '%s' "$lines"; } | sha256sum | cut -d' ' -f1)
        key="$rule"$'\t'"$file"$'\t'"$hash"
        if [ -n "${allow[$key]:-}" ]; then used["$key"]=1; matched=$((matched + 1))
        elif [ -n "${GITHUB_ACTIONS:-}" ]; then printf '%s\t%s\n' "$rule" "$place" >> "$findings"
        else printf '%s\t%s\t%s\n' "$rule" "$place" "$hash" >> "$findings"; fi
    done < "$eslint_results"
    echo "$matched finding(s) matched an exception; ${#used[@]} of ${#allow[@]} exception(s) in use"
    eslint_stale=0
    for key in "${!allow[@]}"; do
        [ -n "${used[$key]:-}" ] && continue
        eslint_stale=$((eslint_stale + 1))
        # The public log names the entry by its line alone (R8).
        if [ -n "${GITHUB_ACTIONS:-}" ]; then echo "stale exception, eslint-allowed.txt line ${at[$key]}"
        else echo "stale exception, eslint-allowed.txt line ${at[$key]}: ${key%$'\t'*}"; fi
    done
}

# What exiftool reads ($documents, $media, $exiftool_extra_re, less
# $exiftool_skip_re; archives refused) is in check-reads.sh.

declare -A label=()                # extracted copy -> "path (blob <id>)"
declare -A origin=()               # extracted copy -> path in the repository

exiftool_scan() {  # files...
    # -GPS* is every tag whose name starts GPS, in any group: EXIF, XMP and
    # QuickTime's (phone video). -*AgentTitle is the creator and publisher
    # names Inkscape writes into an SVG. ExifTool:Error is asked for explicitly,
    # because a tag list otherwise leaves it out and a file it can't read
    # would look clean.
    local tags=(-ExifTool:Error -GPS* -Artist -Author -XPAuthor -XMP-dc:Creator
                -By-line -LastModifiedBy -OwnerName -CameraOwnerName
                -SerialNumber -BodySerialNumber -LensSerialNumber
                -InternalSerialNumber -Company -Manager -Copyright -Rights
                -RegionName -PersonInImage -City -Sub-location -State
                -Country -Location* -*Email* -*AgentTitle)
    # -ee reads what is embedded too (a photo inside a PDF, a video's own
    # tracks). -G3:4:1 gives each tag a key of its own: an embedded
    # document's (Doc1:IFD0:Artist) and a second copy of the same tag
    # (Copy1:PNG:Artist), which JSON would otherwise fold into one, keeping
    # only the last.
    exiftool -json -G3:4:1 -a -ee -q -q "${tags[@]}" -- "$@" > "$work/out" 2> "$work/err" || true
    jq -e 'type == "array"' "$work/out" > /dev/null 2>&1 || fail "exiftool gave no JSON report: $(cat "$work/err")"
    # One entry per file, and none it couldn't read.
    [ "$(jq length "$work/out")" -eq "$#" ] || fail "exiftool read $(jq length "$work/out") of $# files"
    if ! jq -e 'all(.[]; has("ExifTool:Error") | not)' "$work/out" > /dev/null; then
        local bad f
        bad=$(jq -r '.[] | select(has("ExifTool:Error")) | .SourceFile' "$work/out" |
              while IFS= read -r f; do printf '%s; ' "${label[$f]:-$f}"; done)
        fail "exiftool couldn't read: $bad"
    fi
    # Each non-empty tag is a finding, unless allowed by path, tag and the
    # SHA-256 of its value (so the allowed list holds no one's name).
    local file tag value hash
    while IFS=$'\t' read -r file tag value; do
        hash=$(printf '%s' "$value" | sha256sum | cut -d' ' -f1)
        if ! grep -qxF "$(printf '%s\t%s\t%s' "${origin[$file]:-$file}" "$tag" "$hash")" \
                <(grep -v '^#' "$root/.github/scan/exiftool-allowed.txt" | cut -f1-3); then
            printf '%s\t%s\n' "$tag" "${label[$file]:-$file}" >> "$findings"
        fi
    done < <(jq -r '.[] | .SourceFile as $f | to_entries[]
                    | select(.key != "SourceFile" and (.value | tostring | length) > 0)
                    | [$f, .key, (.value | tostring)] | @tsv' "$work/out")
}

#--------------------------------------------------------------------------
# What each tool reads, its sample, and its run over the repository.

semgrep_unparsed=0
semgrep_stale=0
eslint_stale=0
semgrep_timeouts=0
sample="$work/sample"
mkdir -p "$sample"

case "$tool" in
  actionlint)
    refuse_file "${actionlint_refused[@]}"
    pick "$actionlint_re"; targets=("${picked[@]}")
    refuse "a shellcheck disable directive" "$shellcheck_disable" "${targets[@]}"
    need "${targets[@]}"
    cat > "$sample/t.yml" <<'EOF'
on: push
jobs:
  t:
    runs-on: ubuntu-latest
    bogus: 1
    steps:
      - run: echo $1
EOF
    # The unquoted variable is shellcheck's to find: proof actionlint runs it.
    actionlint_scan "$sample/t.yml"
    grep -q $'^shellcheck\t' "$findings" || fail "did not run shellcheck on its known sample's run: block"
    expect_caught "an unknown key, and an unquoted variable" actionlint_scan "$sample/t.yml"
    actionlint_scan "${targets[@]}" ;;

  shellcheck)
    pick "$shellcheck_re" is_shell; targets=("${picked[@]}")
    # Its disable directive is refused in every text file shellcheck reads
    # (check-reads.sh: every file but kinds that can't be shell, unless its
    # first line runs a shell) and in each of its own files.
    texts=()
    for f in "${all_files[@]}"; do
        [ -n "${is_text[$f]:-}" ] || continue
        if check_reads shellcheck "$f" "$f" || is_own_file shellcheck "$f"; then texts+=("$f"); fi
    done
    refuse "a shellcheck disable directive" "$shellcheck_disable" "${texts[@]}"
    need "${targets[@]}"
    cat > "$sample/t.sh" <<'EOF'
#!/bin/sh
echo $1
EOF
    expect_caught "an unquoted variable" shellcheck_scan "$sample/t.sh"
    shellcheck_scan "${targets[@]}" ;;

  trufflehog)
    [ "$(git rev-parse --is-shallow-repository)" = false ] || fail "the checkout is shallow: fetch the full history"
    git -C "$sample" init -q
    printf 'github_token = "ghp_%s"\naws_access_key_id = AKIA%s\naws_secret_access_key = %s\n' \
        "$(random 'A-Za-z0-9' 36)" "$(random 'A-Z2-7' 16)" "$(random 'A-Za-z0-9/+' 40)" > "$sample/config"
    git -C "$sample" add config
    git -C "$sample" -c user.name=sample -c user.email=sample@example.invalid commit -q -m sample
    expect_caught "a GitHub token and an AWS key, made up just now" trufflehog_scan "$sample"
    mkdir -p "$sample/files"
    cp "$sample/config" "$sample/files/config"
    expect_caught "the same token and key, as files" trufflehog_files_scan "$sample/files"
    targets=("the full git history" "the files as they are in HEAD")
    trufflehog_scan "$root"
    # HEAD's files, from git itself (git archive would honour export-ignore).
    head="$work/head"
    mkdir -p "$head"
    while IFS= read -r -d '' entry; do
        meta=${entry%%$'\t'*} path=${entry#*$'\t'}
        read -r _ type oid <<<"$meta"
        [ "$type" = blob ] || continue
        mkdir -p "$head/$(dirname -- "$path")"
        git cat-file blob "$oid" > "$head/$path"
    done < <(git -c core.quotePath=false ls-tree -r -z --full-tree HEAD)
    trufflehog_files_scan "$head" ;;

  cfn-lint|checkov)
    refuse_file "${template_refused[@]}"
    pick "$template_re"; templates=("${picked[@]}")
    targets=()
    for f in "${templates[@]}"; do is_template "$f" && targets+=("$f"); done
    need "${targets[@]}"
    refuse "a cfn-lint or Checkov setting inside a template" 'cfn-lint|checkov|bridgecrew|cortex' "${targets[@]}"
    printf 'AWSTemplateFormatVersion: "2010-09-09"\nResources:\n  Bucket:\n    Type: AWS::S3::Bucket\n    Properties:\n      NoSuchProperty: 1\n' > "$sample/t.yaml"
    if [ "$tool" = cfn-lint ]; then
        expect_caught "a property S3 doesn't have" cfn_lint_scan "$sample/t.yaml"
        cfn_lint_scan "${targets[@]}"
    else
        printf 'AWSTemplateFormatVersion: "2010-09-09"\nResources:\n  Bucket:\n    Type: AWS::S3::Bucket\n' > "$sample/t.yaml"
        expect_caught "an S3 bucket with no protections" checkov_scan "$sample/t.yaml"
        checkov_scan "${targets[@]}"
    fi ;;

  bandit)
    pick "$bandit_re" is_python; targets=("${picked[@]}")
    need "${targets[@]}"
    printf 'import subprocess\nimport sys\nsubprocess.call(sys.argv[1], shell=True)\n' > "$sample/t.py"
    expect_caught "a shell command built from input" bandit_scan "$sample/t.py"
    bandit_scan "${targets[@]}" ;;

  zizmor)
    refuse_file "${zizmor_refused[@]}"
    pick "$zizmor_re"; targets=("${picked[@]}")
    texts=(); for f in "${all_files[@]}"; do [[ "$f" != .github/* ]] || [ -z "${is_text[$f]:-}" ] || texts+=("$f"); done
    refuse "a zizmor ignore comment" '#[[:space:]]*zizmor:[[:space:]]*ignore\[' "${texts[@]}"
    need "${targets[@]}"
    mkdir -p "$sample/.github/workflows"
    cat > "$sample/.github/workflows/t.yml" <<'EOF'
on: issues
permissions: {}
jobs:
  t:
    runs-on: ubuntu-latest
    steps:
      - run: echo "${{ github.event.issue.title }}"
EOF
    expect_caught "an issue title pasted into a shell command" zizmor_scan "$sample/.github/workflows/t.yml"
    # A pin whose comment names the wrong release: only the online audits see
    # it, so this proves they ran (actions/checkout's v7.0.1, called v6.0.0).
    cat > "$sample/.github/workflows/u.yml" <<'EOF'
on: push
permissions: {}
jobs:
  u:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v6.0.0
        with:
          persist-credentials: false
EOF
    zizmor_scan "$sample/.github/workflows/u.yml"
    grep -q $'^ref-version-mismatch\t' "$findings" || fail "zizmor's online audits didn't run on their known sample"
    echo "ok   catches its known sample for the online audits (a pin labelled with the wrong release)"
    : > "$findings"
    zizmor_scan "${targets[@]}" ;;

  semgrep)
    : "${SEMGREP_RULES:?set SEMGREP_RULES to the pinned semgrep-rules checkout}"
    export SEMGREP_SEND_METRICS=off
    pick "$semgrep_re" is_script; targets=("${picked[@]}")
    need "${targets[@]}"
    printf 'const input = location.hash;\neval(input);\n' > "$sample/t.js"
    expect_caught "eval() of text from the address bar" semgrep_scan "$sample/t.js"
    : > "$findings"
    semgrep_scan "${targets[@]}"
    semgrep_allowed ;;

  eslint)
    # Its configuration is named with --config; any other configuration or
    # suppressions file git tracks is refused, wherever it is, and so is an
    # eslintConfig key in a package.json (R6). An install's node_modules,
    # which git ignores, holds such files of its own and isn't looked at.
    for f in "${all_files[@]}"; do
        [ "$f" != "$eslint_config" ] || continue
        if [[ "$f" =~ $eslint_refused_re ]]; then
            fail "$f found: ESLint's configuration is named ($eslint_config) and suppressions aren't allowed; exceptions go in .github/scan/eslint-allowed.txt"
        fi
        if [[ "${f##*/}" == package.json ]]; then
            jq -e 'type == "object"' "$f" > /dev/null 2>&1 || fail "couldn't read $f as JSON"
            ! jq -e 'has("eslintConfig")' "$f" > /dev/null || fail "$f has an eslintConfig key: ESLint's configuration is named, and only there"
        fi
    done
    [ -f "$eslint_config" ] || fail "missing $eslint_config"
    pick "$eslint_re"; targets=("${picked[@]}")
    need "${targets[@]}"
    # eslint-plugin-html reads HTML comments of its own (eslint-disable,
    # eslint-enable, eslint-disable-next-script) and drops the inline
    # scripts they cover before ESLint sees them, outside noInlineConfig, so
    # a page that names one is refused (R6). The words alone are matched,
    # so a comment over several lines is caught too.
    pages=()
    for f in "${targets[@]}"; do
        if [[ "${f,,}" =~ \.html?$ ]]; then pages+=("$f"); fi
    done
    refuse "an eslint-plugin-html directive comment (it hides a page's script from ESLint)" \
        'eslint-(disable|enable)' "${pages[@]}"
    # The known-bad samples, inside the checkout (ESLint ignores a file
    # outside the folder it runs from) and outside every node_modules, in a
    # folder .gitignore names, to which the configuration gives each
    # sample's environment; removed however the scan ends. The script runs
    # from the top of the checkout, so the folder is named by its relative
    # path, as the configuration's patterns name it.
    [ -z "$(git ls-files -- .github/eslint/known-bad)" ] || fail ".github/eslint/known-bad holds tracked files: it is the scan's own scratch folder"
    trap 'rm -rf -- "$work" .github/eslint/known-bad' EXIT
    trap 'exit 1' INT TERM HUP
    rm -rf -- .github/eslint/known-bad
    mkdir -p .github/eslint/known-bad
    kb=.github/eslint/known-bad
    printf 'eval("1");\n' > "$kb/browser.js"
    printf 'debugger;\n' > "$kb/node.mjs"
    printf '<!DOCTYPE html>\n<html lang="en">\n<head><title>t</title></head>\n<body>\n<img src="t.png">\n<script>\ndebugger;\n</script>\n</body>\n</html>\n' > "$kb/page.html"
    printf 'a {\n  colr: red;\n}\n' > "$kb/style.css"
    printf '{\n  "a": 1,\n  "a": 2\n}\n' > "$kb/data.json"
    printf '# Title\n\n### Skipped a level\n' > "$kb/doc.md"
    # Each sample, and the rule it must be caught by: the page for a fault
    # in its inline script and one in its HTML (F11).
    samples=("$kb/browser.js" no-eval
             "$kb/node.mjs" no-debugger
             "$kb/page.html" no-debugger
             "$kb/page.html" @html-eslint/require-img-alt
             "$kb/style.css" css/no-invalid-properties
             "$kb/data.json" json/no-duplicate-keys
             "$kb/doc.md" markdown/heading-increment)
    : > "$eslint_results"
    eslint_scan "$kb/browser.js" "$kb/node.mjs" "$kb/page.html" "$kb/style.css" "$kb/data.json" "$kb/doc.md"
    cut -f1-2 "$eslint_results" > "$work/caught"
    for ((i = 0; i < ${#samples[@]}; i += 2)); do
        grep -q -F -x -e "${samples[i+1]}"$'\t'"${samples[i]}" "$work/caught" ||
            fail "did not catch its known sample ${samples[i]} with ${samples[i+1]}: it isn't working"
    done
    echo "ok   catches its known samples (a script, a module, a page's script and HTML, a style, data, a document), each with its rule"
    rm -rf -- .github/eslint/known-bad
    : > "$eslint_results"
    eslint_scan "${targets[@]}"
    echo "eslint linted ${#targets[@]} file(s)"
    eslint_allowed ;;

  exiftool)
    # Every version of every such file in the history, not just today's: the
    # history is as public as the tree, and a picture replaced by a cleaned
    # copy is still in it. Each distinct file once, by its blob id.
    [ "$(git rev-parse --is-shallow-repository)" = false ] || fail "the checkout is shallow: fetch the full history"
    mapfile -t commits < <(git rev-list HEAD)
    need "${commits[@]}"
    declare -A seen=()
    targets=()
    for c in "${commits[@]}"; do
        git -c core.quotePath=false ls-tree -r -z --full-tree "$c" > "$work/tree" \
            || fail "couldn't list the files in commit ${c:0:12}"
        while IFS= read -r -d '' entry; do
            meta=${entry%%$'\t'*} path=${entry#*$'\t'}
            read -r _ type oid <<<"$meta"
            [ "$type" = blob ] && [ -z "${seen[$oid]:-}" ] || continue
            shopt -s nocasematch
            m=0
            { [[ "$path" =~ $documents ]] || [[ "$path" =~ $media ]] || [[ "$path" =~ $exiftool_extra_re ]]; } && m=1
            [[ ! "$path" =~ $exiftool_skip_re ]] || m=0
            [[ ! "$path" =~ $archive_re ]] || { shopt -u nocasematch; fail "$path (in ${c:0:12}) is an archive, which exiftool can't look inside"; }
            shopt -u nocasematch
            [ "$m" -eq 1 ] || continue
            seen[$oid]=1
            mkdir -p "$work/blobs/$oid"
            copy="$work/blobs/$oid/${path##*/}"
            git cat-file blob "$oid" > "$copy"
            label[$copy]="$path (blob ${oid:0:12})" origin[$copy]="$path"
            targets+=("$copy")
        done < "$work/tree"
    done
    need "${targets[@]}"
    # The smallest valid PNG, then a location and a name written into it.
    python3 -I - "$sample/t.png" <<'PY'
import struct, sys, zlib
def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(b"\x00\x00")) + chunk(b"IEND", b"")
open(sys.argv[1], "wb").write(png)
PY
    exiftool -q -overwrite_original -GPSLatitude=30.27 -GPSLatitudeRef=N \
        -GPSLongitude=97.74 -GPSLongitudeRef=W -Artist="Sample Person" "$sample/t.png"
    expect_caught "a picture with a location and a name in it" exiftool_scan "$sample/t.png"
    # The same kind of photo as a JPEG inside a PDF: proof embedded pictures
    # are read. The JPEG starts as the smallest valid one (1x1 grey, 159
    # bytes), and exiftool writes the location and name into it.
    python3 -I - "$sample/p.jpg" <<'PY'
import base64, sys
open(sys.argv[1], "wb").write(base64.b64decode(
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABALDA4MChAODQ4SERATGCgaGBYWGDEjJR0oOjM9PDkz"
    "ODdASFxOQERXRTc4UG1RV19iZ2hnPk1xeXBkeFxlZ2P/wAALCAABAAEBAREA/8QAFAABAAAAAAAA"
    "AAAAAAAAAAAAAf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AH//Z"))
PY
    exiftool -q -overwrite_original -GPSLatitude=30.27 -GPSLatitudeRef=N \
        -Artist="Sample Person" "$sample/p.jpg"
    python3 -I - "$sample/p.jpg" "$sample/t.pdf" <<'PY'
import sys
jpg = open(sys.argv[1], "rb").read()
objs = [b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1 1] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /XObject /Subtype /Image /Width 1 /Height 1 /ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /DCTDecode /Length %d >>\nstream\n" % len(jpg) + jpg + b"\nendstream",
        b"<< /Length 18 >>\nstream\nq 1 0 0 1 0 0 cm /Im0 Do Q\nendstream"]
out, offsets = b"%PDF-1.4\n", []
for i, obj in enumerate(objs, 1):
    offsets.append(len(out))
    out += b"%d 0 obj\n" % i + obj + b"\nendobj\n"
xref = len(out)
out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offsets)
out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
open(sys.argv[2], "wb").write(out)
PY
    expect_caught "a PDF with that kind of photo inside it" exiftool_scan "$sample/t.pdf"
    # A name in the first of two copies of the same field, the second empty:
    # proof every copy is read, not just the last.
    python3 -I - "$sample/d.png" <<'PY'
import struct, sys, zlib
def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
       + chunk(b"tEXt", b"Artist\x00Sample Person") + chunk(b"tEXt", b"Artist\x00")
       + chunk(b"IDAT", zlib.compress(b"\x00\x00")) + chunk(b"IEND", b""))
open(sys.argv[1], "wb").write(png)
PY
    expect_caught "a picture whose first copy of a field holds a name" exiftool_scan "$sample/d.png"
    exiftool_scan "${targets[@]}" ;;

  *)
    echo "security-scan.sh: unknown tool '$tool'" >&2; exit 2 ;;
esac

[ ! -s "$findings" ] || sort -u -o "$findings" "$findings"
n=$(count)
echo "$tool read ${#targets[@]} target(s); $n finding(s)"
# Everything wrong is printed before the job fails, so one run shows it all.
problems=()
if [ "$tool" = semgrep ] && [ "$semgrep_unparsed" -gt 0 ]; then
    # A file it couldn't parse is a file it didn't read.
    problems+=("$semgrep_unparsed file(s) couldn't be parsed and aren't listed in .github/scan/semgrep-allowed.txt")
fi
if [ "$tool" = semgrep ] && [ "$semgrep_timeouts" -gt 0 ]; then
    # A file it gave up on is a file it didn't read; run it again.
    problems+=("Semgrep timed out on $semgrep_timeouts file(s)")
fi
if [ "$tool" = semgrep ] && [ "$semgrep_stale" -gt 0 ]; then
    # An exception that matches nothing would hide whatever comes to match it.
    # A file Semgrep timed out on drops out of its report, so its entries
    # look stale too: then the advice is to run again, not to remove them.
    if [ "$semgrep_timeouts" -gt 0 ]; then
        problems+=("$semgrep_stale exception(s) in .github/scan/semgrep-allowed.txt didn't match, but Semgrep timed out, so run it again before removing any entry")
    else
        problems+=("$semgrep_stale exception(s) in .github/scan/semgrep-allowed.txt no longer match; remove them")
    fi
fi

if [ "$tool" = eslint ] && [ "$eslint_stale" -gt 0 ]; then
    # An exception that matches nothing would hide whatever comes to match it.
    problems+=("$eslint_stale exception(s) in .github/scan/eslint-allowed.txt no longer match; remove them")
fi

if [ "$mode" = gate ]; then
    [ "$n" -eq 0 ] || { sort -u "$findings"; problems+=("$n finding(s)"); }
    if [ "${#problems[@]}" -gt 0 ]; then msg=$(printf '%s; ' "${problems[@]}"); fail "${msg%; }"; fi
    echo "PASS: $tool found nothing"
else
    for p in "${problems[@]}"; do echo "::warning title=$tool::$p"; done
    [ "$n" -eq 0 ] || echo "::warning title=$tool::$n finding(s), report-only until they are triaged (TODO.md)"
    echo "REPORT: $tool, $n finding(s); details are not printed here"
fi
