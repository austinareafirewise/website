---
status: accepted
date: 2026-12-08
decision-makers: the previous maintainer
consulted: none recorded
informed: anyone working on the repository
---

# Serve the site as static files, with no build step, from AWS Amplify Hosting, published by a workflow's upload

## Context and Problem Statement

The Alliance's website is guidance pages, a few forms and board-published
news, kept by volunteers. It was built in September 2026 by the previous
maintainer, with a CloudFormation template (`infra/site-stack.yaml`) and a
step-by-step guide (`docs/README.md` and its steps) meant to be reusable by
other organizations. This ADR records that decision after the fact, as
spec 0001's R19 asks, from what the repository records. How should the
pages be built and served, and how should a change reach them?

## Decision Drivers

- A static website, served from S3, by the easiest and fastest path that
  also left room for Lambda jobs the site was known to need on a
  schedule. This is the reason the maintainer recalls being given by the
  previous maintainer (2026-12-08); the repository doesn't record this
  reason for choosing Amplify.
- One pattern to remember: the repository's first commit (7da1690,
  2026-09-11) says its structure and deploy path deliberately mirror
  another site the previous maintainer ran, "so there is one pattern to
  remember rather than two", and `.github/workflows/deploy.yml` still
  says it is modeled on that site's deploy workflow. This is the earliest
  recorded reason for the deploy path.
- Volunteers who aren't developers edit the site and inherit it
  (`docs/README.md`: "Written to be followed by someone who is comfortable
  with a computer but is not a developer").
- No passwords or access keys stored anywhere, and permission flowing one
  way: GitHub can publish to AWS, and AWS has no access to GitHub
  (`docs/README.md`; `infra/site-stack.yaml`).
- Low cost for a volunteer organization: under $25 a year for the site
  itself, nearly all of it the domain and its hosted zone
  (`docs/README.md`).
- Pages that can be previewed by opening the file, with no tooling
  (`README.md`, "Previewing locally").

## Considered Options

The record names these choices within the decision. Neither it nor the
reason the maintainer recalls names another host weighed against Amplify.

- Static files served as written, with no build step
- A build step that templates the shared parts of each page
- Amplify connected to GitHub, building the site itself
- A workflow that uploads the finished files to Amplify

## Decision Outcome

Amplify Hosting was chosen as the easiest and fastest way to serve a
static site from S3 while leaving room for scheduled Lambda jobs, as the
maintainer recalls the previous maintainer's reason (Decision Drivers).
Chosen options: "Static files served as written, with no build step", and
"A workflow that uploads the finished files to Amplify". Everything under
`src/` is served exactly as written (`README.md`), and Amplify's own builds
are off, because there is nothing to build (`EnableAutoBuild: false` in
`infra/site-stack.yaml`). On a merge into `main` that touches `src/`,
`.github/workflows/deploy.yml` checks the files, takes short-lived
credentials from GitHub through OIDC, zips `src/` and uploads it to the
Amplify app, as a deployment. The deploy path was first chosen to match
another site the previous maintainer ran (Decision Drivers). The
template's comments, added the next day (f92ad5c, 2026-09-12), give a
further reason for the upload: connecting Amplify to GitHub "needs a GitHub token stored in AWS
and gives Amplify write access to the repository", while an upload keeps
the permission flowing one way. The README gives the reason for having no
build step: the shared header and footer are repeated in each page rather
than templated, which "is deliberate for a no-build static site".

### Consequences

- Good, because a page can be previewed by double-clicking it, and what is
  in `src/` is what visitors get.
- Good, because no AWS key exists in the repository or in GitHub's secrets,
  and the deploy role can do six Amplify actions on one app and nothing
  else (`infra/site-stack.yaml`; `infra/README.md`, "Deploy path").
- Good, because the site costs little to run (`docs/README.md`).
- Bad, because a change to the header or footer is a change to every page
  (`README.md`).
- Bad, because board-published news is rendered by JavaScript from a JSON
  file, which search engines index less reliably than HTML; the content
  design accepts that as "an acceptable trade for having no build step and
  no deploy per article" (`docs/06-cms-design.md`), and CLAUDE.md's
  principle 2 records it as a gap.
- Bad, because Amplify answers a missing page with a redirect to the 404
  page rather than a 404 status (`infra/README.md`, "Custom rules on the
  app").

### Confirmation

`infra/site-stack.yaml` creates the Amplify app with no `Repository`
property and builds off; `.github/workflows/deploy.yml` is how `src/`
reaches the site (`infra/README.md` keeps an upload from a workstation for
when GitHub Actions is unavailable); `src/` holds no build configuration. A
change that adds a build step, or connects Amplify to the repository,
needs an ADR that supersedes this one.

## Pros and Cons of the Options

### Static files served as written, with no build step

- Good, because nothing stands between the file and the page: no tool to
  install, update or patch.
- Bad, because shared parts are repeated in every page.

### A build step that templates the shared parts of each page

- Good, because a shared part would be written once.
- Bad, because previewing and publishing would need the build, and it
  would be one more thing to install and keep up to date.

### Amplify connected to GitHub, building the site itself

- Good, because Amplify would publish on its own, with no workflow.
- Bad, because it needs a GitHub token stored in AWS and gives Amplify
  write access to the repository (`infra/site-stack.yaml`).

### A workflow that uploads the finished files to Amplify

- Good, because permission flows one way, and the workflow can check the
  files (for secrets and personal data) before it gets AWS credentials.
- Bad, because the deploy workflow and its OIDC role are ours to keep
  working.

## More Information

The site was first built in commits of 2026-09-11 and 2026-09-12 and moved
to the Alliance's own AWS account and domain on 2026-09-12. The guide is
`docs/README.md` and its steps; the hosting details are `infra/README.md`.
Why the site's infrastructure is written as CloudFormation templates is
ADR 0016. How a change reaches `src/` is ADR 0013 (the checks) and ADR 0014 (pull
requests and squash merges); how the Lambdas are deployed is ADR 0011.
Look at this again if the site needs pages built from data, or if Amplify
Hosting stops suiting the cost or the principles in CLAUDE.md.
