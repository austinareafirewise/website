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
# Script tests (scripts/run-tests.py) reads every tracked file, so only the
# decision uses its definition (spec 0014, R10).

: "${root:?check-reads.sh needs \$root, the top of the checkout}"
# shellcheck source=.githooks/file-types
. "$root/.githooks/file-types"   # $documents and $media

# The checks with a definition here. A check without one scans every time.
is_known_check() {  # check
    case "$1" in
        actionlint|shellcheck|trufflehog|cfn-lint|checkov|bandit|zizmor|semgrep|exiftool|eslint|gitleaks|accessibility|script-tests) return 0 ;;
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
# Scripts can source a file of any name, which shellcheck follows, so it
# counts as reading every file except these kinds, which can't be shell
# (spec 0003, R3), unless the file's first line runs a shell. A script
# that sources one of them is an accepted limit (spec 0003, Threat model).
shellcheck_skip_re='\.(md|html?|css|m?js|cjs|py|ps1|json|ya?ml|toml|xml|png|jpe?g|gif|webp|avif|ico|svg|heic|heif|tiff?|bmp|mp3|m4a|wav|ogg|aac|flac|mp4|webm|mov|m4v|3gp|woff2?|ttf|otf|pdf|rtf|docx?|docm|xlsx?|xlsm|xlsb|xltx|pptx?|pptm|odt|ods|odp|pages|numbers|key|csv|tsv|eml|msg|zip|7z|rar|tar|gz|tgz|xz|bz2|txt|in)$|(^|/)\.git(ignore|attributes|keep)$'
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
# ESLint (spec 0016, R2): every tracked file of the kinds its configuration
# lints, the scripts, the pages, the styles, the data and the documents.
eslint_re='\.(js|mjs|cjs|html?|css|json|md)$'
# The ESLint configuration and suppression files it would pick up by
# itself, refused wherever they are (spec 0016, R6): matched by the last
# part of the path, at the top or in any folder below it.
eslint_refused_re='(^|/)(eslint\.config\.[^/]*|\.eslintrc[^/]*|\.eslintignore|eslint-suppressions\.json)$'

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
        eslint)
            # Its own workflow is Lint, not Security scan, though it runs
            # Security scan's scripts (spec 0016, R1 and R2).
            [[ "$path" == .github/workflows/lint.yml || "$path" == .github/scripts/security-scan.sh \
                || "$path" == .github/scripts/install-scanner.sh || "$path" == .github/eslint/* \
                || "$path" == .github/scan/* ]] ;;
        script-tests)
            [[ "$path" == .github/workflows/script-tests.yml || "$path" == scripts/run-tests.py \
                || "$path" == scripts/tests/* ]] ;;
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
# counts as true, so the answer errs toward scanning). The exception is a
# file of a kind that can't be shell, which counts for shellcheck only
# when its content is there to show a shell first line.
check_reads() {  # check path [content-file]
    local check="$1" path="$2" content="${3:-}" hit=1
    shopt -s nocasematch
    case "$check" in
        actionlint)
            { [[ "$path" =~ $actionlint_re || "$path" =~ $actionlint_loads_re ]] || in_list "$path" "${actionlint_refused[@]}"; } && hit=0 ;;
        shellcheck)
            # A script's name is never a skipped kind; said here so the scan's
            # and the decision's names for a script stay one definition.
            if [[ "$path" =~ $shellcheck_re || ! "$path" =~ $shellcheck_skip_re ]]; then hit=0
            elif [ -n "$content" ] && is_text_file "$content" && is_shell "$content"; then hit=0; fi ;;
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
        eslint)
            { [[ "$path" =~ $eslint_re ]] || [[ "$path" =~ $eslint_refused_re ]]; } && hit=0 ;;
        exiftool)
            if [[ "$path" =~ $archive_re ]]; then hit=0
            elif [[ "$path" =~ $documents || "$path" =~ $media || "$path" =~ $exiftool_extra_re ]] \
                && [[ ! "$path" =~ $exiftool_skip_re ]]; then hit=0; fi ;;
        trufflehog|gitleaks)
            hit=0 ;;   # every commit, every file
        script-tests)
            # The scripts' tests read files across the repository (the
            # templates, the workflows, the secrets rules, the scan
            # configuration), so every tracked file counts (spec 0014, R10).
            # Unlike the secrets checks, a commit that changes no file
            # brings nothing new for it.
            hit=0 ;;
        accessibility)
            # The pages load the rest of src/: styles, scripts, pictures, lessons.
            [[ "$path" == src/* ]] && hit=0 ;;
        *)
            hit=0 ;;   # no definition: everything counts
    esac
    shopt -u nocasematch
    return "$hit"
}
