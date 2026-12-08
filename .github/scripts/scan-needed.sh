#!/usr/bin/env bash
# Decide whether this push has anything new for one CI check (spec 0003).
#
#     .github/scripts/scan-needed.sh <check>
#
# Run as a job's first step after checkout (with the full history), before
# anything is installed. It ends in one of three ways:
#   skip  nothing the check reads changed: prints why, writes skip=true to
#         $GITHUB_OUTPUT and the job summary, and exits 0. Only this answer
#         lets the job's later steps be skipped; they run on any other.
#   scan  something it reads changed, or it can't tell (any doubt, error or
#         run that isn't a push): prints why and exits 0, writing no skip.
#   fail  its own self-test failed: for a sample change of a kind the check
#         reads, it said "skip" or hit an error. Exits 1, writing no skip,
#         so the check scans in full and the job fails.
#
# "New" is what the whole branch changes against main (its merge base with
# origin/main), or on main what the push brings (the commit main pointed at
# before it): any file that differs, or that appears in any commit between,
# merges included. What each check reads is in check-reads.sh.
set -Eeuo pipefail
shopt -s inherit_errexit

check="${1:-}"

# The log, kept on a descriptor of its own: a message written while a
# function's output is redirected (into $work/changed, say) still reaches it.
exec 3>&1
say() { printf '%s: %s\n' "${check:-?}" "$*" >&3; }
summary() { [ -z "${GITHUB_STEP_SUMMARY:-}" ] || printf '%s\n' "$*" >> "$GITHUB_STEP_SUMMARY"; }
scan() {  # reason: scan in full, and say why
    # In a subshell (a pipeline, $(...), the self-test), exiting 0 would
    # only end the subshell, and its caller would carry on as if nothing had
    # failed. Fail it instead, so the failure reaches the top, which scans.
    if [ "$BASHPID" != "$$" ]; then
        printf '%s: %s\n' "${check:-?}" "failed in a subshell: $1" >&2
        exit 1
    fi
    say "scan: $1"
    summary "**${check:-?}** scans: $1"
    exit 0
}
# Anything unexpected is a reason to scan, never to skip: set before the
# first command that can fail. -E carries it into functions and subshells.
trap 'scan "the decision hit an error (line $LINENO), so it scans in full"' ERR

cd "$(git rev-parse --show-toplevel)"
root="$PWD"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

# Scripts parse git's output: force color off whatever the user's config says.
export GIT_CONFIG_COUNT=2
export GIT_CONFIG_KEY_0=color.ui GIT_CONFIG_VALUE_0=never
export GIT_CONFIG_KEY_1=color.diff GIT_CONFIG_VALUE_1=never

[ -n "$check" ] || scan "no check was named"
# shellcheck source=.github/scripts/check-reads.sh
. "$root/.github/scripts/check-reads.sh"
is_known_check "$check" || scan "check-reads.sh has no definition for it"

# The paths that changed between two commits of the repository in the
# current directory: those that differ, and those in any commit between,
# merges included (--remerge-diff: what the merge itself changed). Names
# NUL-separated and unquoted, so an accent or a space can't hide one.
changed_paths() {  # base head
    {
        git -c core.quotePath=false diff --name-only -z --no-renames "$1" "$2"
        git -c core.quotePath=false log --format= --name-only -z --no-renames "$1..$2"
        git -c core.quotePath=false log --format= --name-only -z --no-renames --remerge-diff --merges "$1..$2"
    } | sort -zu
}

# A readable copy of the path as it is in the first commit given that has
# it, or nothing.
content_of() {  # path commit...
    local path="$1" c; shift
    for c in "$@"; do
        if git cat-file -e "$c:$path" 2>/dev/null; then
            mkdir -p "$work/blobs/$c"
            local copy
            copy="$work/blobs/$c/$(printf '%s' "$path" | tr '/' '_')"
            git cat-file blob "$c:$path" > "$copy"
            printf '%s' "$copy"
            return 0
        fi
    done
}

# For shellcheck: the files the shell scripts of each commit source. Each
# commit's files are written out once (from git's own index, which, unlike
# git archive, leaves out nothing), and searched in one pass. Sets
# $sources_unresolved when a source can't be told. Called on its own, never
# in a condition, so that a failure in it stops the decision.
declare -A sourced_set=()
sources_unresolved=""
find_sourced() {  # commit...
    local c dir path scripts
    for c in "$@"; do
        dir="$work/tree-$c"
        mkdir -p "$dir"
        GIT_INDEX_FILE="$work/index-$c" git read-tree "$c"
        GIT_INDEX_FILE="$work/index-$c" git checkout-index -a -f --prefix="$dir/"
        # Names a shell script has, and text files whose content starts a
        # shell somewhere (is_shell then reads only their first line).
        # Written to a file first: a failure inside <(...) would go unseen.
        find "$dir" -type f \( -iname '*.sh' -o -iname '*.bash' \) -print0 > "$work/candidates-$c"
        { grep -rlIE --null '^#!.*[/ ](ba|da|k)?sh( |$)' -- "$dir" || [ "$?" -eq 1 ]; } >> "$work/candidates-$c"
        scripts=()
        while IFS= read -r -d '' path; do
            path="${path#"$dir"/}"
            if [ ! -f "$dir/$path" ] || ! is_text_file "$dir/$path"; then continue; fi
            if [[ "$path" =~ $shellcheck_re ]] || is_shell "$dir/$path"; then scripts+=("$dir/$path"); fi
        done < "$work/candidates-$c"
        [ "${#scripts[@]}" -gt 0 ] || continue
        if ! sourced_files "${scripts[@]}" > "$work/sourced-$c"; then sources_unresolved=1; fi
        while IFS= read -r path; do
            sourced_set[$path]=1
            # A source the commit doesn't track can't be told either.
            [ -f "$dir/$path" ] || sources_unresolved=1
        done < "$work/sourced-$c"
    done
}

set_verdict() {  # verdict why
    verdict="$1"
    why="$2"
}

# The verdict for the commits base..head of the repository in the current
# directory: sets $verdict (scan or skip) and $why.
decide() {  # base head
    local base="$1" head="$2" path copy
    if [ "$(git rev-list --count "$base..$head")" -eq 0 ]; then
        set_verdict skip "no commits between ${base:0:12} and ${head:0:12}"; return
    fi
    # Every file of every commit, and Check for secrets each commit's
    # message: any commit is new to them, even one that changes no file.
    if [ "$check" = gitleaks ] || [ "$check" = trufflehog ]; then
        set_verdict scan "the push brings commits, and $check reads every one"
        return
    fi
    if [ "$check" = shellcheck ]; then
        sourced_set=()
        sources_unresolved=""
        find_sourced "$base" "$head"
        if [ -n "$sources_unresolved" ]; then
            set_verdict scan "a script sources a file that can't be told from the script"
            return
        fi
    fi
    # Written to a file first: a failure inside <(...) would go unseen.
    changed_paths "$base" "$head" > "$work/changed"
    while IFS= read -r -d '' path; do
        if is_own_file "$check" "$path"; then
            set_verdict scan "$path changed (one of the check's own files)"; return
        fi
        copy=$(content_of "$path" "$head" "$base")
        if check_reads "$check" "$path" "$copy"; then
            set_verdict scan "$path changed"; return
        fi
    done < "$work/changed"
    set_verdict skip "nothing it reads changed between ${base:0:12} and ${head:0:12}"
}

# Self-test: a sample change of a kind the check reads must say "scan".
self_test() {
    local repo="$work/self-test" sample
    case "$check" in
        actionlint|zizmor) sample=.github/workflows/sample.yml ;;
        shellcheck) sample=sample.sh ;;
        cfn-lint|checkov) sample=infra/sample.yaml ;;
        bandit) sample=sample.py ;;
        semgrep) sample=sample.js ;;
        exiftool) sample=sample.png ;;
        accessibility) sample=src/sample.css ;;
        *) sample=sample.txt ;;
    esac
    git init -q "$repo"
    (
        cd "$repo"
        git -c user.name=sample -c user.email=sample@example.invalid commit -q --allow-empty -m base
        mkdir -p "$(dirname "$sample")"
        printf 'AWSTemplateFormatVersion: "2010-09-09"\n' > "$sample"
        git add -- "$sample"
        git -c user.name=sample -c user.email=sample@example.invalid commit -q -m sample
        decide HEAD~1 HEAD
        [ "$verdict" = scan ]
    ) || { echo "::error title=$check::the decision didn't say scan for a sample change it must scan ($sample): it isn't working"; exit 1; }
    say "ok   the decision scans its known sample ($sample)"
}

self_test

# Which commits to compare.
event="${GITHUB_EVENT_NAME:-}"
[ "$event" = push ] || scan "a ${event:-local} run, not a push, so it scans in full"
[ "$(git rev-parse --is-shallow-repository)" = false ] || scan "the checkout is shallow, so the base can't be found"
head=$(git rev-parse --verify -q 'HEAD^{commit}') || scan "HEAD can't be read"
case "${GITHUB_REF:-}" in
    refs/heads/main)
        [ -n "${GITHUB_EVENT_PATH:-}" ] && [ -r "$GITHUB_EVENT_PATH" ] || scan "the push's event can't be read"
        base=$(jq -r '.before // empty' "$GITHUB_EVENT_PATH") || scan "the push's event can't be read"
        [[ "$base" =~ ^[0-9a-f]{40}$ ]] && [[ ! "$base" =~ ^0+$ ]] || scan "the push names no earlier commit"
        git cat-file -e "$base^{commit}" 2>/dev/null || scan "the commit before the push (${base:0:12}) isn't in the checkout"
        git merge-base --is-ancestor "$base" "$head" || scan "main was rewritten: ${base:0:12} isn't an ancestor of ${head:0:12}" ;;
    refs/heads/*)
        main=$(git rev-parse --verify -q 'refs/remotes/origin/main^{commit}') || scan "origin/main isn't in the checkout"
        base=$(git merge-base "$main" "$head") || scan "the branch has no merge base with main" ;;
    *)
        scan "not a branch (${GITHUB_REF:-no ref})" ;;
esac

decide "$base" "$head"
[ "$verdict" = skip ] || scan "$why"
say "skip: $why"
summary "**$check** skipped: $why."
[ -z "${GITHUB_OUTPUT:-}" ] || echo "skip=true" >> "$GITHUB_OUTPUT"
