## 2026-12-11

- **Spec 0015: say how a lesson gives its dates and times**
  ([#58](https://github.com/austinareafirewise/website/pull/58)).
  Adds spec 0015 (`docs/specs/SPEC-0015-how-lessons-give-dates.md`),
  approved by this merge, for T185: a lesson gives a date as a plain
  ISO 8601 date in the maintainer's own time zone, as CHANGELOG.md's
  dates are, a time of day in ISO 8601 form with its offset, and a date
  that belongs to UTC with "UTC" after it; `docs/this-repository.md`
  names the zone; and its build brings the existing lessons into line,
  checked by a tracked script. Notes the spec on T185's row, and records
  on T155's row that it needs no spec of its own, being built against
  spec 0005's amended R1 after spec 0014's build; closes none, since
  the spec's build closes T185.
