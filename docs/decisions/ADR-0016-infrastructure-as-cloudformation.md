---
status: proposed
date: 2026-12-08
decision-makers: the previous maintainer
consulted: none recorded
informed: anyone working on the repository
---

# Describe the site's AWS infrastructure as CloudFormation templates, rather than CDK or Terraform

## Context and Problem Statement

Most of what the site runs on in AWS is described by templates kept in
the repository: `infra/site-stack.yaml` (the Amplify app, the deploy role and
the domain), `infra/cms-stack.yaml` (board content) and
`infra/comms-stack.yaml` (members, email and texts). A few things are
not: the bucket the Lambda deploys upload their code to
(`infra/README.md`), the look of the board's sign-in page, which has no
CloudFormation resource, and the hosted zone and domain registration
(`docs/05-runbook.md`). The first of the templates,
with the guide that deploys it, was added on 2026-09-12 (f92ad5c) so that
the setup "can be repeated by someone who is not a developer and reused
for other sites". This ADR records, after the fact (spec 0001, R19), the
choice of tool those templates are written for. In what form should the
infrastructure be described?

## Decision Drivers

- The intended operator is not technical (f92ad5c's commit message;
  `docs/README.md`: "Written to be followed by someone who is comfortable
  with a computer but is not a developer").
- Nothing to install: the template "uploads through the console"
  (f92ad5c).
- A practice run should cost nothing: deleting the stack removes
  everything it created (f92ad5c; `docs/02-deploy-stack.md`, "A stack is
  a set, not a pile").

## Considered Options

The commit that added the first template names these three.

- CloudFormation templates
- AWS CDK
- Terraform

## Decision Outcome

Chosen option: "CloudFormation templates", "specifically because the
intended operator is non-technical" (f92ad5c). The templates are plain
CloudFormation, with no transform. The site stack is created and updated
through the CloudFormation console (`docs/02-deploy-stack.md`;
`docs/05-runbook.md`); the two later stacks are deployed with the AWS CLI
(ADR 0011).

### Consequences

- Good, because the site stack can be deployed by someone with nothing
  installed but a browser, by uploading the file.
- Good, because the site stack is a set: deleting it removes all of it,
  so a mistake there can be undone by deleting and starting again
  (`docs/02-deploy-stack.md`). The two later stacks resist that on
  purpose: deleting the members stack keeps its five tables, which hold
  members' details, and the content stack can't be deleted until its
  sign-in pool's deletion protection is off and its bucket is empty
  (`docs/05-runbook.md`, "Delete everything").
- Good, because the templates are checked on every push that changes
  them, by cfn-lint in **Security scan** (ADR 0013).
- Bad, because the two stacks with Lambda functions still need the AWS
  CLI to package their code (`docs/08-making-changes.md` §3.2), so not
  every stack can be deployed from the console alone.

### Confirmation

`git ls-files infra/` lists only CloudFormation templates (each starts
`AWSTemplateFormatVersion`), a README and a stylesheet; the repository
holds no CDK app and no Terraform files. A change that brings in CDK,
Terraform or another such tool needs an ADR that supersedes this one.

## Pros and Cons of the Options

### CloudFormation templates

- Good, because a template is uploaded and run by AWS itself, through the
  console, with nothing to install (f92ad5c).
- Bad, because templates are long YAML, written by hand.

### AWS CDK

- Good, because the infrastructure would be written in a programming
  language.
- Bad, because it needs a language toolchain and the CDK installed to
  turn the code into a template, which an operator who isn't technical
  wouldn't have.

### Terraform

- Good, because it works across providers, not only AWS.
- Bad, because it needs Terraform installed, and a place to keep its
  state, before anything can be deployed.

## More Information

The guide that deploys the site stack is `docs/02-deploy-stack.md`; how
the stacks are deployed is ADR 0011, and the site itself is ADR 0010. Look
at this again if the stacks come to be deployed from GitHub Actions
(TODO.md, T120), when installing a tool would no longer fall to a person.
