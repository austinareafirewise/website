# shellcheck shell=bash
# What each CI check reads: the one definition that both the check itself
# (security-scan.sh, and for the Accessibility check .github/a11y/) and the
# decision whether a push has anything new for it (scan-needed.sh) use, so
# the two can't drift apart (spec 0003, R3). Sourced, not run; needs bash
# 4.4 and $root set to the top of the checkout.
#
# A check reads a file when it scans it, when it refuses it (a configuration
# file the tool would load by itself), when it searches it for a way of
# silencing the tool, or when what it scans loads it. Its own files (its
# workflow, scripts, configuration, allow-lists, pinned versions) count too.

: "${root:?check-reads.sh needs \$root, the top of the checkout}"
# shellcheck source=.githooks/file-types
. "$root/.githooks/file-types"   # $documents and $media

# The checks with a definition here. A check without one scans every time.
is_known_check() {  # check
    case "$1" in
        actionlint|shellcheck|trufflehog|cfn-lint|checkov|bandit|zizmor|semgrep|exiftool|gitleaks|accessibility) return 0 ;;
        *) return 1 ;;
    esac
}

# File names, matched without regard to case.
actionlint_re='^\.github/workflows/[^/]+\.ya?ml$'
# Not given to actionlint, but loaded by it: a local action a workflow uses,
# whose inputs it checks the workflow's with: against. A workflow can use
# one from any folder (uses: ./path), so every action.yml counts.
actionlint_loads_re='(^|/)action\.ya?ml$'
shellcheck_re='\.(sh|bash)$'
template_re='\.(ya?ml|json|template)$'           # cfn-lint and Checkov
bandit_re='\.py$'
zizmor_re='^\.github/(workflows/[^/]+|actions/[^/]+/action|dependabot)\.ya?ml$'
semgrep_re='\.(js|mjs|cjs|py|sh|bash|html?|ya?ml)$'
# exiftool: every document and media type .githooks/file-types knows, SVG,
# and other picture, sound and video types a phone or camera writes. Not
# fonts, which carry no names or places of the kind looked for, nor CSV, TSV
# or email, which are text that the secrets checks read. Archives are
# refused, as exiftool can't see inside them.
exiftool_extra_re='\.(svg|heic|heif|tiff?|bmp|jfif|dng|cr2|cr3|nef|arw|mov|m4v|3gp|aac|flac)$'
exiftool_skip_re='\.(woff2?|ttf|otf|csv|tsv|eml)$'
archive_re='\.(zip|7z|rar|tar|gz|tgz|xz|bz2)$'

# Configuration files a tool would load by itself, which its check refuses.
actionlint_refused=(.github/actionlint.yaml .github/actionlint.yml)
template_refused=(.cfnlintrc .cfnlintrc.yaml .cfnlintrc.yml .checkov.yaml .checkov.yml)
zizmor_refused=(zizmor.yml .github/zizmor.yml)

# A file whose first line runs a shell, or Python (a CRLF line ending too).
is_shell()  { head -n1 -- "$1" | tr -d '\r' | grep -qE '^#!.*[/ ](ba|da|k)?sh( |$)'; }
is_python() { head -n1 -- "$1" | tr -d '\r' | grep -qE '^#!.*[/ ]python[0-9.]*( |$)'; }
is_script() { is_shell "$1" || is_python "$1"; }

# A CloudFormation template. AWSTemplateFormatVersion is optional, so also
# any file with a top-level Resources section of AWS:: types.
is_template() {
    grep -q AWSTemplateFormatVersion -- "$1" \
        || { grep -qE '^"?Resources"?[[:space:]]*:|"Resources"[[:space:]]*:' -- "$1" && grep -q 'AWS::' -- "$1"; }
}

# Text, decided by content (a NUL byte means binary, as git's own test),
# never by .gitattributes.
is_text_file() { [ "$(LC_ALL=C tr -dc '\000' < "$1" | head -c1 | wc -c)" -eq 0 ]; }

# A `source` or `.` command later on its line: after ; & | ( { ! or a
# keyword such as then or do. Its path isn't read; the line can't be told,
# unless the match is inside single quotes, as in a jq program.
later_source_re='([;&|({!]|(^|[[:space:]])(then|do|else|if|elif|while|until))[[:space:]]*(source|\.)[[:space:]]'

# The files the given shell scripts source, which shellcheck follows
# (--external-sources): each `# shellcheck source=PATH` directive, and each
# line starting with `source` or `.` whose argument is a plain path. Paths
# are relative to the top of the checkout, where the scan runs shellcheck,
# with any leading ./ taken off. Prints one path a line. Returns 1 when what
# a script reads can't be told: a `source` or `.` line with neither, a
# source later on its line, or a path outside the checkout (absolute, or
# with ..). Whether a path printed is a file the commit tracks is for the
# caller to check.
sourced_files() {  # script files (readable copies)...
    local f line prev path quotes rc=0
    for f in "$@"; do
        prev=""
        while IFS= read -r line || [ -n "$line" ]; do
            path=""
            if [[ "$line" =~ ^[[:space:]]*#[[:space:]]*shellcheck[[:space:]].*source=([^[:space:]]+) ]]; then
                path="${BASH_REMATCH[1]}"
                [ "$path" != /dev/null ] || path=""
            elif [[ "$line" =~ ^[[:space:]]*(source|\.)[[:space:]]+([^[:space:];&|]+) ]]; then
                path="${BASH_REMATCH[2]}"
                if [[ "$prev" =~ shellcheck[[:space:]].*source= ]]; then path=""
                elif [[ "$path" == *'$'* || "$path" == *'`'* ]]; then path=""; rc=1; fi
                path="${path//[\"\']/}"
            elif [[ ! "$line" =~ ^[[:space:]]*# && "$line" =~ $later_source_re ]]; then
                # A source later on its line, unless inside single quotes
                # (a jq program's ". as", say): an odd count of ' before it.
                quotes="${line%%"${BASH_REMATCH[0]}"*}"
                quotes="${quotes//[^\']/}"
                [ $(( ${#quotes} % 2 )) -eq 1 ] || rc=1
            fi
            if [ -n "$path" ]; then
                while [[ "$path" == ./* ]]; do path="${path#./}"; done
                # Outside the repository, or above it: not a file it tracks.
                if [[ "$path" == /* || "$path" == ../* || "$path" == */../* ]]; then rc=1
                else printf '%s\n' "$path"; fi
            fi
            prev="$line"
        done < "$f" || rc=1   # a script that can't be read can't be told
    done
    return "$rc"
}

# Every file the given scripts source, at every level: shellcheck follows a
# sourced file's own sources too. Paths are relative to the folder given,
# which holds the files as one commit has them, as are the scripts named.
# Prints each sourced path once. Returns 1 when what is read can't be told:
# sourced_files says so, or a source isn't a file in that folder.
sourced_closure() {  # folder script...
    local top="$1" path rc=0 out
    shift
    local -A seen=()
    local -a todo=() next
    for path in "$@"; do seen[$path]=1; todo+=("$top/$path"); done
    while [ "${#todo[@]}" -gt 0 ]; do
        out="$(sourced_files "${todo[@]}")" || rc=1
        next=()
        while IFS= read -r path; do
            [ -n "$path" ] && [ -z "${seen[$path]:-}" ] || continue
            seen[$path]=1
            printf '%s\n' "$path"
            if [ -f "$top/$path" ] && is_text_file "$top/$path"; then next+=("$top/$path"); else rc=1; fi
        done <<< "$out"
        todo=("${next[@]}")
    done
    return "$rc"
}

# A file of the check's own: its workflow, the scripts it runs, its
# configuration, allow-lists, pinned versions, this file, and the decision.
is_own_file() {  # check path
    local check="$1" path="$2"
    case "$path" in
        .github/scripts/check-reads.sh|.github/scripts/scan-needed.sh) return 0 ;;
    esac
    case "$check" in
        gitleaks)
            [[ "$path" == .github/workflows/secrets-scan.yml || "$path" == .github/scripts/secrets-scan.sh \
                || "$path" == .github/actions/install-gitleaks/* || "$path" == .gitleaks*.toml ]] ;;
        accessibility)
            [[ "$path" == .github/workflows/accessibility.yml || "$path" == .github/a11y/* ]] ;;
        *)
            [[ "$path" == .github/workflows/security-scan.yml || "$path" == .github/scripts/security-scan.sh \
                || "$path" == .github/scripts/install-scanner.sh || "$path" == .github/scan/* \
                || "$path" == .githooks/file-types ]] ;;
    esac
}

# Whether a test by content passes: true when there is no content to read.
by_content() {  # content-file test-function
    [ -z "$1" ] && return 0
    is_text_file "$1" && "$2" "$1"
}

in_list() {  # needle, list...
    local needle="$1" x; shift
    for x in "$@"; do [ "$x" = "$needle" ] && return 0; done
    return 1
}

# Whether the check reads this path. $2 is a readable copy of the file's
# content, or empty when there is none to read (then a test by content
# counts as true, so the answer errs toward scanning). For shellcheck, the
# caller sets $sourced_set (an associative array) to the files scripts
# source.
check_reads() {  # check path [content-file]
    local check="$1" path="$2" content="${3:-}" hit=1
    shopt -s nocasematch
    case "$check" in
        actionlint)
            { [[ "$path" =~ $actionlint_re || "$path" =~ $actionlint_loads_re ]] || in_list "$path" "${actionlint_refused[@]}"; } && hit=0 ;;
        shellcheck)
            { [[ "$path" =~ $shellcheck_re ]] || [ -n "${sourced_set[$path]:-}" ] || by_content "$content" is_shell; } && hit=0 ;;
        cfn-lint|checkov)
            # A template's name with content that isn't text is counted: the
            # scan refuses such a file, so it must not be skipped.
            if in_list "$path" "${template_refused[@]}"; then hit=0
            elif [[ "$path" =~ $template_re ]]; then
                if [ -z "$content" ] || ! is_text_file "$content" || is_template "$content"; then hit=0; fi
            fi ;;
        bandit)
            { [[ "$path" =~ $bandit_re ]] || by_content "$content" is_python; } && hit=0 ;;
        zizmor)
            # Its ignore comment is refused in every text file under .github/.
            { [[ "$path" =~ $zizmor_re ]] || in_list "$path" "${zizmor_refused[@]}" || [[ "$path" == .github/* ]]; } && hit=0 ;;
        semgrep)
            { [[ "$path" =~ $semgrep_re ]] || by_content "$content" is_script; } && hit=0 ;;
        exiftool)
            if [[ "$path" =~ $archive_re ]]; then hit=0
            elif [[ "$path" =~ $documents || "$path" =~ $media || "$path" =~ $exiftool_extra_re ]] \
                && [[ ! "$path" =~ $exiftool_skip_re ]]; then hit=0; fi ;;
        trufflehog|gitleaks)
            hit=0 ;;   # every commit, every file
        accessibility)
            # The pages load the rest of src/: styles, scripts, pictures, lessons.
            [[ "$path" == src/* ]] && hit=0 ;;
        *)
            hit=0 ;;   # no definition: everything counts
    esac
    shopt -u nocasematch
    return "$hit"
}
