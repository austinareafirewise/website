---
status: proposed
date: 2026-12-08
decision-makers: the maintainer
consulted: none recorded
informed: anyone working on the repository
---

# Load nothing a page needs from anyone else's servers

## Context and Problem Statement

Visitors to a wildfire-safety site include people who block a lot: ad and
tracker blockers, NoScript, Firefox's tracking protection. Anything a page
loads from another domain can tell that domain who visited, and is what
those blockers act on. On 2026-10-31 the maintainer set eleven principles
the site is run by (CLAUDE.md, "How the website is run"; pull request #5);
the fifth is this one. This ADR records it after the fact (spec 0001,
R19). Where should the files and services a page needs come from?

## Decision Drivers

- No trackers, no tracking headers, no tracking requests (principles 4, 6
  and 7), and nothing from `googleapis.com` or `gstatic.com` (principle 8).
- A site that works, and asks nothing, of a visitor running several
  blockers at once (principle 11).
- Fewer things to patch: the board's picture cropper is "written in plain
  JavaScript rather than pulled from a CDN, so the admin page has no
  dependency to patch" (`docs/06-cms-design.md`).

## Considered Options

The record shows one alternative, weighed for the principles as a whole
rather than for this one alone; it doesn't say whether others were.

- Load everything from our own site, with no exceptions
- The same, with an exception for our own API on AWS's domain

## Decision Outcome

Chosen option: "Load everything from our own site, with no exceptions":
fonts and everything else the pages need come from our own site, so Privacy
Badger finds nothing to block (CLAUDE.md, principle 5). The first draft of
the principles let uBlock Origin unblock "our own API", which is served
from an AWS domain (principle 8, as first committed in pull request #5);
the maintainer dropped that exception in the review of #5, and CLAUDE.md's
table records the API as a gap instead (rows 5 and 11).

Where the site falls short of this today is recorded in CLAUDE.md's table
("Where the site stands", rows 5, 8 and 11), not here; as CLAUDE.md says,
the principle still stands and each gap is work to do.

### Consequences

- Good, because a page sends nothing to another site, so blockers have
  nothing to strip and visitors' browsing isn't shared.
- Good, because what the pages load is ours to pin, check and change.
- Bad, because what others would host (fonts, libraries, sign-in pages,
  the API's address) has to be hosted, served and kept up to date by us.
- Bad, because the site doesn't meet it yet, and closing each gap is a
  change of its own.

### Confirmation

CLAUDE.md's "Where the site stands" table, re-checked when a change could
affect it. No CI check detects a request to another domain: the accessibility
check blocks every such request so that it sees a page as a visitor with
every blocker on would (principle 11), but it doesn't report one
(`.github/a11y/check.mjs`). A change that adds a
request to another domain is a finding against principle 5 in review.

## Pros and Cons of the Options

### Load everything from our own site, with no exceptions

- Good, because the rule is simple, and every request to another domain is
  visibly a gap.
- Bad, because some services are only offered on their provider's domain,
  and moving them onto ours takes work.

### The same, with an exception for our own API on AWS's domain

- Good, because the site would meet the principle sooner.
- Bad, because the exception is exactly what blockers and NoScript act on:
  they see the API's domain as another site (CLAUDE.md, row 11).

## More Information

Set in pull request #5 (2026-10-31), whose follow-ups included serving the
fonts from our own site and putting the API on our own domain; TODO.md
tracks them. ADR 0009 applies the same preference to the tools our checks
use: pinned tools in our own Actions rather than hosted services. Look at
this again only if a page can't work without a service that can't be
served from our own domain.
