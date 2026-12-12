# Architectural decisions

Each significant decision about the site, its infrastructure, its checks
or how we work, with the options weighed and why one was chosen, in MADR's
format (ADR 0001). When one is needed, and how it is reviewed, is spec
0001, with spec 0008 for the search of other specs and ADRs made before
its first review round. Every ADR ever written stays here, whatever its status (ADR 0003);
an accepted one is never rewritten, only superseded. A new ADR starts from
[TEMPLATE.md](TEMPLATE.md), which isn't an ADR itself.

| ADR | Decision | Status |
| --- | --- | --- |
| [0001](ADR-0001-record-architecture-decisions.md) | Record architectural decisions as ADRs, in MADR's format | accepted |
| [0002](ADR-0002-specify-changes-before-building-them.md) | Specify every change but a trivial one before building it, with our own process | accepted |
| [0003](ADR-0003-keep-every-spec-and-adr.md) | Keep every spec and ADR, whatever becomes of it | accepted |
| [0004](ADR-0004-use-seniorgate-skills-with-review-cap.md) | Use SeniorGate's skills, copied and pinned, with its review cap, without its hooks, gate script or benchmark | accepted |
| [0005](ADR-0005-record-and-copy-what-claude-code-uses.md) | Record what Claude Code uses in our work, keep pinned reference copies, and switch nothing off | accepted |
| [0006](ADR-0006-scan-only-what-changed.md) | No CI check scans when there is nothing new for it to scan | accepted |
| [0007](ADR-0007-do-the-work-in-forked-agents.md) | Do the work in forked agents, with the main session watching | accepted |
| [0008](ADR-0008-clear-todo-items-together.md) | Clear TODO.md items together, as many to a pull request as share its files or rules | accepted |
| [0009](ADR-0009-no-hosted-code-quality-services.md) | Use pinned tools in our own Actions, not hosted code-quality or coverage services | accepted |
| [0010](ADR-0010-static-site-on-amplify.md) | Serve the site as static files, with no build step, from AWS Amplify Hosting, published by a workflow's upload | accepted |
| [0011](ADR-0011-lambdas-deployed-by-hand.md) | Deploy the Lambdas and their CloudFormation stacks by hand, from a maintainer's computer | accepted |
| [0012](ADR-0012-nothing-loaded-from-others-servers.md) | Load nothing a page needs from anyone else's servers | accepted |
| [0013](ADR-0013-checks-every-push-must-pass.md) | Check every push in GitHub Actions, failing closed, and require the checks to pass before a merge | accepted |
| [0014](ADR-0014-squash-merges-through-pull-requests.md) | Every change reaches `main` through a pull request, merged by squashing, once the maintainer approves | accepted |
| [0015](ADR-0015-independent-review-rounds.md) | Review each pull request in rounds by fresh, independent reviewers, until a round finds nothing material | accepted |
| [0016](ADR-0016-infrastructure-as-cloudformation.md) | Describe the site's AWS infrastructure as CloudFormation templates, rather than CDK or Terraform | accepted |
| [0017](ADR-0017-scanner-pins-by-report-and-script.md) | Keep the scanners' pins current with a scheduled report and a script that moves them, not Dependabot | accepted |
| [0018](ADR-0018-keep-scanners-own-dependency-pins.md) | Keep each scanner's own dependency pins, and dismiss with a recorded reason the alerts our scans don't reach | accepted |
| [0019](ADR-0019-check-specs-as-their-builder.md) | Check each draft spec once, as its builder would, before its first review round | accepted |
| [0020](ADR-0020-fork-pull-requests-brought-in-by-a-maintainer.md) | A maintainer brings a fork's pull request into the repository, where every check runs | accepted |
| [0021](ADR-0021-take-on-related-items-even-if-split-out.md) | Take on every related TODO.md item a pull request can, even one that may have to be split back out | accepted |
| [0022](ADR-0022-general-lessons-in-claude-md-repository-lessons-imported.md) | Keep general lessons and rules in CLAUDE.md, and this repository's own in a file CLAUDE.md imports | accepted |
| [0023](ADR-0023-several-pull-requests-at-once-in-worktrees.md) | Work on several pull requests at once, each in a worktree and session of its own | accepted |
| [0024](ADR-0024-track-every-script-keep-only-data-local.md) | Track every script the work runs, and keep only data and one computer's settings local | accepted |
| [0025](ADR-0025-lint-with-eslint-in-our-own-actions.md) | Lint the JavaScript with ESLint and well-maintained plugins, pinned and run in our own Actions, and leave GitHub's CodeQL and Code Quality off for now | proposed |
