## 2026-12-11

- **Spec 0015: write every date and time the repository records in UTC,
  in ISO 8601** ([#58](https://github.com/austinareafirewise/website/pull/58)).
  Adds spec 0015 (`docs/specs/SPEC-0015-dates-in-utc.md`), approved by
  this merge, for T185 as the maintainer widened it: every date and time
  written into committed text from its build on is in UTC, in ISO 8601
  (a date as its UTC date, a time with `Z`), with nothing already
  written rewritten and short-lived local files left in local time; the
  rules that date CHANGELOG.md's entries and the monthly review of
  lessons by the maintainer's own time zone change to UTC; and a
  tracked script checks the lines each pull request adds to Markdown.
  The website's own dates stay in US Central for now. Spec 0012's R6
  points to spec 0015. Adds T197 to TODO.md, for perhaps letting a
  visitor choose their own time zone and format later, and T200, on how
  the merge lock gives its time; notes the spec on T185's row; and
  records on T155's row that it needs no spec of its own, being built
  against spec 0005's amended R1 after spec 0014's build. Closes none,
  since the spec's build closes T185. Also records three lessons in
  CLAUDE.md about git (an external diff or `diff.noprefix` replacing
  `git diff`'s patch while it still exits 0, a pathspec's case not
  following `core.ignorecase`, and a pathspec read from the folder git
  runs in, which `diff.relative` narrows even with `top`), and adds to
  the lesson on closing Terminal tabs that the setpgid notice also comes
  from foreground commands.
