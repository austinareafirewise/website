# Accessibility check

`.github/workflows/accessibility.yml` runs `check.mjs`, in the pinned
Playwright image, through `run-in-container.sh`. The job runs on every
push, but checks only when the push changes something under `src/` or the
check's own files; with nothing new, its first step logs `skip:` with the
commits compared, before the image is pulled, and the job passes. When it
can't tell, it checks. The whole check also runs once a week on `main`.
docs/08 §4.4 says how to read a skip (spec 0003).

`check.mjs` serves `src/` on 127.0.0.1, blocks every request to another host (so pages
are checked as a visitor with every blocker on sees them), and checks each
page in a real browser.

| Check | Mode | Fails the job? |
| --- | --- | --- |
| axe's WCAG 2.0, 2.1 and 2.2 A and AA rules | normal, dark, a 320-pixel phone, and no JavaScript (the page's scripts removed and its `<noscript>` content shown) | yes |
| Keyboard: Tab reaches every control (a radio group is one stop), focus never sticks or loops before it leaves the page, and focusing a control changes how it looks on screen, compared by screenshot (a control that takes focus off the screen counts as invisible) | desktop and phone widths | yes |
| Reflow: nothing scrolls sideways on a 320-pixel screen (WCAG 1.4.10) | phone | not yet (TODO.md, T73) |
| axe's best-practice rules: heading order, landmarks | normal | not yet (TODO.md, T8, T24, T74) |
| Script errors on a page | normal | no: listed so they're seen |
| What axe couldn't decide (text over a picture or gradient) | normal and the other axe modes | no: listed for a person to look at |

Before any page, each check is run on a known-bad sample page made by the
script, and the job fails if a check misses it. A mode's sample fails only in
that mode (and the script confirms it passes in normal mode), so a mode that
isn't applied is caught too. It also fails if git finds no pages, a page
doesn't load, axe runs no rules, or a page shows nothing in an axe mode (axe
looks only at what is shown, so content hidden by mistake would otherwise
pass unexamined). A check that only reports moves to failing the job in the
pull request that fixes what it finds.

What this doesn't check yet: what the pages fetch when they open (news,
notices, the fire danger sign, the burn ban, resources, the board). That
content isn't in the repository and other hosts are blocked, so those parts
are checked only as they look with nothing loaded (TODO.md, T76). What
automation can't check, and TODO.md T6 keeps: using the site with a real
screen reader, and the admin pages behind sign-in (their sign-in screen is
checked).

It takes about 17 seconds a page, so the job's 15-minute limit allows about
50 pages; raise `timeout-minutes` in the workflow as the site grows.

## Pins

- `package.json` names exact versions, and `package-lock.json` pins every
  package by integrity hash; the workflow installs with `npm ci`, which
  refuses anything else. Dependabot proposes updates monthly, at least seven
  days after a release.
- `.npmrc` sets `min-release-age=7`, so npm won't choose a release less
  than seven days old here, for any package it resolves, dependencies
  included: in Dependabot's version updates (which pass a
  `--min-release-age` of their own from `cooldown`, leaving a higher or
  equal value here in place) and in our own `npm install` or `npm update`
  in this folder, which nothing else held to the wait (spec 0006, R9;
  TODO.md, T133, built with spec 0016, which holds ESLint's packages in
  `.github/eslint/` to the same wait). `npm ci`, which the workflow runs,
  installs the locked versions as before. Dependabot's security updates
  pass `--min-release-age=0` on purpose, so a security fix isn't held to
  the wait; when Dependabot can't read npm's version it passes no flag,
  and the seven days apply to the fix too. A release a security update
  locks while it is under seven days old still installs with `npm ci` and
  `npm install`, but `npm update` here fails (ETARGET) until it is seven
  days old. npm older than 11.10 ignores the setting. npm counts the seven
  days back from the moment it runs, so its wait can differ by up to a
  day from the scanners' cutoff, which starts at 00:00 UTC. Until this
  file was added, the wait reached the packages Dependabot's `cooldown`
  doesn't name only through Dependabot handing that cooldown to npm, which
  it drops, with only a log line, when it can't read npm's version; and
  our own `npm install` here wasn't held to it at all (TODO.md, T133).
- The browser comes from Microsoft's Playwright container image, pinned by
  digest in the workflow. Its version must match Playwright's in
  `package-lock.json`, so a pull request that moves one moves the other.
  Dependabot's monthly update moves `package.json` and `package-lock.json`
  but not the image digest. A Playwright release that needs a different
  browser build than the image holds fails to start it (the job fails
  closed), but one that keeps the same build may pass, so don't wait for a
  failure: whenever Dependabot moves Playwright, move the digest by hand in
  the same pull request. Look up the new image's digest in Microsoft's container
  registry (`mcr.microsoft.com/playwright`, the `v<version>-noble` tag) and
  check it against a second request before pinning it.

## Running it on your own computer

With Node.js installed, run `.github/a11y/run-local.sh`. It installs the
pinned tools, downloads the browser they expect, and runs the check. It
checks only pages git knows about, so `git add` a new page first.

On a Mac the first run may ask whether Node can "find devices on your local
network": the check only listens on this computer (127.0.0.1), so "Don't
Allow" is fine. The browser it downloads is pinned by Playwright's version
only, not by a checksum; the workflow uses the container image, which is
pinned by digest.
