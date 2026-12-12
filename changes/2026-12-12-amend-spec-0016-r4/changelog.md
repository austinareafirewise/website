## 2026-12-11

- **Spec 0016: add a sixth reason to R4 for turning a rule off**
  ([#62](https://github.com/austinareafirewise/website/pull/62)). An
  amendment to spec 0016's R4, as the maintainer decided on 2026-12-12:
  a rule may be turned off when it can't run on a file as R4 sets it
  up, because it stops ESLint there (off only for the files and rules
  seen to fail, each named, with a TODO.md item for each cause to try
  it again when a package it names moves or one of its files changes)
  or because it needs options,
  or a file, the spec doesn't give it (off for every file, T201 to
  decide). In the same amendment, also the maintainer's decisions:
  every `@stylistic` rule is on, not only those its `all` preset turns
  on, each left off with an R4 reason; and a rule marked experimental
  stays off, as a deprecated one does. F15 to F18 and the evidence the
  build of spec 0016 found are added, and T201's row names the eight
  rules that wait on it. Seven lessons about ESLint and its plugins,
  found by the builder checks and review rounds, are recorded in
  CLAUDE.md.
