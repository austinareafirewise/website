#!/usr/bin/env bash
# Run the accessibility check in Microsoft's Playwright image, as the
# workflow does once it has decided there is something to check.
#
#     PLAYWRIGHT_IMAGE=<image@sha256:digest> .github/a11y/run-in-container.sh
#
# The image is started here, from a step, rather than declared as the job's
# container: GitHub pulls a job's container before any step runs, so a check
# with nothing new would still wait for it (spec 0003, R5). The checkout is
# mounted at /work; inside, the pinned tools are installed (npm ci: exactly
# the locked versions, each checked against its integrity hash, no install
# scripts) and check.mjs checks every page.
set -euo pipefail

if [ "${1:-}" = --inside ]; then
    # In the image the checkout belongs to another user, so git refuses it
    # ("dubious ownership") unless it is marked safe. check.mjs lists the
    # pages with git ls-files.
    git config --global --add safe.directory /work
    cd /work/.github/a11y
    npm ci --ignore-scripts --no-audit --no-fund
    exec node check.mjs
fi

: "${PLAYWRIGHT_IMAGE:?set PLAYWRIGHT_IMAGE to the pinned image, with its digest}"
case "$PLAYWRIGHT_IMAGE" in
    *@sha256:*) ;;
    *) echo "run-in-container.sh: PLAYWRIGHT_IMAGE must be pinned by digest (@sha256:...)" >&2; exit 2 ;;
esac
root="$(git rev-parse --show-toplevel)"
exec docker run --rm --volume "$root:/work" --workdir /work "$PLAYWRIGHT_IMAGE" \
    /work/.github/a11y/run-in-container.sh --inside
