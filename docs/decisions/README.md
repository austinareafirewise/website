# Architectural decisions

Each significant decision about the site, its infrastructure, its checks
or how we work, with the options weighed and why one was chosen, in MADR's
format (ADR 0001). When one is needed, and how it is reviewed, is spec
0001. Every ADR ever written stays here, whatever its status (ADR 0003);
an accepted one is never rewritten, only superseded. A new ADR starts from
[TEMPLATE.md](TEMPLATE.md), which isn't an ADR itself.

| ADR | Decision | Status |
| --- | --- | --- |
| [0001](0001-record-architecture-decisions.md) | Record architectural decisions as ADRs, in MADR's format | accepted |
| [0002](0002-specify-changes-before-building-them.md) | Specify every change but a trivial one before building it, with our own process | accepted |
| [0003](0003-keep-every-spec-and-adr.md) | Keep every spec and ADR, whatever becomes of it | accepted |
| [0004](0004-use-seniorgate-skills-with-review-cap.md) | Use SeniorGate's skills, copied and pinned, with its review cap, without its hooks, gate script or benchmark | accepted |
| [0005](0005-document-claude-code-setup-outside-the-repository.md) | Document what Claude Code loads from outside the repository, and put this repository's rules first | proposed |
