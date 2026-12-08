---
status: proposed
date: 2026-12-08
decision-makers: the previous maintainer
consulted: none recorded
informed: anyone working on the repository
---

# Deploy the Lambdas and their CloudFormation stacks by hand, from a maintainer's computer

## Context and Problem Statement

Besides the static pages, the site has two CloudFormation stacks of its own
with Lambda functions: `aafa-cms` (board content, the burn ban watch, fire
danger and the link check) and `aafa-comms` (members, email and texts),
built from `infra/cms-stack.yaml`, `infra/comms-stack.yaml` and the code in
`lambda/`; and the site stack itself, `infra/site-stack.yaml`. A merge into
`main` publishes only `src/` (ADR 0010). This ADR records, after the fact
(spec 0001, R19), how the rest reaches AWS. How should a change to a Lambda
or a stack be deployed?

## Decision Drivers

- The site stack: the commit that added its template (f92ad5c,
  2026-09-12) chose CloudFormation for an operator who is not technical,
  with "nothing to install" because "it uploads through the console"
  (ADR 0016).
- The two Lambda stacks (`aafa-cms`, `aafa-comms`): no reason was recorded
  for deploying them by hand; they were simply never automated (the
  maintainer, 2026-12-08).
- The templates should stay the truth about what exists in AWS: "Prefer
  updating the stack over changing anything by hand in the console"
  (`docs/08-making-changes.md` §3.2; `infra/README.md`).

## Considered Options

The record shows the option chosen. For the two Lambda stacks, deploying
from GitHub Actions wasn't weighed and turned down: as the maintainer said
on 2026-12-08, those deploys were simply never automated. For the site
stack, the record gives a console that needs nothing installed as the
reason (f92ad5c); it doesn't say a workflow was weighed either.

- Deploy each stack by hand, from a maintainer's computer

## Decision Outcome

Chosen option: "Deploy each stack by hand, from a
maintainer's computer". A change under `lambda/` or `infra/` is deployed
by someone with the Alliance's AWS profile: the site stack through the
CloudFormation console (`docs/02-deploy-stack.md`; `docs/05-runbook.md`),
and the other two with the AWS CLI, from the repository's root:
`aws cloudformation package` uploads each Lambda's code and rewrites its
reference, and `aws cloudformation deploy` applies the template
(`docs/08-making-changes.md` §3.2; `infra/README.md`). A push that touches
only `lambda/`, `infra/` or `docs/` deploys nothing. The site stack is
deployed through the console so that an operator who is not a developer
has nothing to install (f92ad5c; ADR 0016). The two Lambda stacks are
deployed by hand because deploying them was never automated, not by a
choice against a workflow (the maintainer, 2026-12-08). A workflow that
deploys them
would need a role beyond the site's deploy role, which can do six
Amplify actions on one app and nothing else (`infra/site-stack.yaml`);
doing that is TODO.md, T120.

### Consequences

- Good, because no workflow holds credentials that can change the
  Lambdas, the stacks, IAM or anything beyond the one Amplify app.
- Good, because each stack is still described by a template in the
  repository, reviewed in a pull request like any other change.
- Bad, because a merged change to `lambda/` or `infra/` is not live until
  someone deploys it, and the repository can say one thing while AWS runs
  another (`docs/08-making-changes.md` lists "API change had no effect"
  among its common problems).
- Bad, because deploying needs a person with AWS access, and the AWS CLI
  set up for the two stacks deployed with it.

### Confirmation

`.github/workflows/deploy.yml` runs only on changes under `src/` and holds
no role that can deploy a stack; `docs/08-making-changes.md` §3.2 gives the
deploy steps. A workflow that deploys a stack needs an ADR that supersedes
this one.

## Pros and Cons of the Options

### Deploy each stack by hand, from a maintainer's computer

- Good, because the only credentials that can change the stacks are a
  maintainer's own.
- Bad, because deploying depends on a person remembering to, after the
  merge.

## More Information

The two stacks were first committed on 2026-09-12 (the board content
stack, e4419b8) and 2026-09-13 (the members stack, 36f9b63). The deploy
steps live in `docs/08-making-changes.md` §3.2 and `infra/README.md`;
moving them into a script is TODO.md, T55, and deploying them from GitHub
Actions is T120. Look at this again if deploys by
hand start to fall behind merges, or when the Alliance's AWS access is
shared more widely.
