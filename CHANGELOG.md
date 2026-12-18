# Changelog

## [0.2.2] - 2026-12-18

### Fixed
- Ontario `on-annual`: the payment window was counted from the last day the notice could be published (anniversary + 14), not from the day it was published, and the row called the printed date "safe". An owner who published early saw a "latest payment" date up to 14 days too late. New `--published YYYY-MM-DD` counts the window from the real publication date (Construction Act s. 26(4), text read at ontario.ca 2026-12-18). Without it, the two window rows are labelled "if the notice is published on <date>", are no longer hard deadlines, and tell you to rerun with `--published`. A publication date after the 14-day deadline is flagged; one before the anniversary exits `2`.
- `on-annual` no longer says it is only for contracts entered into on or after 2026-01-01. It now prints the Act's own rule: a contract entered into earlier is covered from its second anniversary after 2026-01-01 (s. 87.4(4)), and a prescribed owner may fix a different annual date (s. 26(10)-(11)).
- Manitoba `mb-lien`: the date to enter is the day the certificate of substantial performance was given to the owner (s. 43(6), s. 24(1)(a)), not the day the work was substantially performed. Entering the earlier date gave a release date that was too early. The help, the row text and the README now say which date; the day counts are unchanged.
- Manitoba holdback row is now labelled "7.5% holdback retained through (release from the next day)". The old label "earliest 7.5% holdback release" sat on day 60, and the holdback is payable after the 60 days expire (s. 27(3)). The printed date is unchanged; its calendar event ID changes once.
- The Thanksgiving caution now also appears on a release row that follows an extendable lien date (it was missing on the Manitoba holdback row).
- No row calls a date "safe" any more. The Ontario holdback payment row says it is counted from one event only and that a lien with a later clock moves it.
- `--due-within` named nothing when every date in the schedule had already passed and printed "nothing due". It now starts with a line listing the dates that already passed.

### Changed
- `on_annual_holdback(anniversary, published=None)` in the Python API; the row labels carry the "if the notice is published on" suffix when `published` is not given, and calendar event IDs for those rows change with them.

## [0.2.1] - 2026-11-27

### Fixed
- MB `earliest 7.5% holdback release` now shows the holiday-extended date (`extended_to`) of the printed date; the ON release wording names the extension; BC says plainly that its holiday extension is not computed. Calendar duplicate-UID counter now keys on the slugged label (existing UIDs unchanged).
- `holdbackcalc --help` crashed with a `TypeError` (unescaped `%` in the `on-holdback` help). Every subcommand's `-h` is now tested.
- `amount`: the draw is rounded half-up to the cent first, the holdback comes from that rounded draw, and net = draw minus holdback, so text and `--json` always foot; `-0` no longer prints `-0.00`. `holdback_amount()` now returns `(draw, holdback, net)`.
- Clean exit `2` (no traceback) for draws of 1e15 or more, dates that overflow year 9999, an unwritable `--ics` path, and `--ics` with `what-we-dont-encode`.

### Changed
- Calendar (`--ics`) event IDs no longer include a row number, so they stay the same under `--due-within`. The ID format changed: a calendar imported from an earlier version may show duplicates once.
- Ontario `on-lien` "perfect lien by" row now says in its output that it counts from the raw preservation date (earlier date is the safe one). `on-holdback` and `on-annual` rows no longer say "no holiday extension applied" (which contradicted the "may extend to" column); they say the extension shown may apply but paying by the printed date is safe.
- Money arguments are parsed strictly: only `10000`, `10000.50`, `1,234.56` (proper thousands groups) and an optional leading `$` are accepted. `10,5`, `1_000`, `1e3`, `1000,`, `.5`, `5.` now exit `2` (digits are required on both sides of the decimal point).
- Anchor dates must be strictly `YYYY-MM-DD` (`20260102`, `2026-W02-1` exit `2` on every Python version).
- Ontario `on-holdback` owner-payment row (event + 74) now cites Construction Act s. 26(8) para 1 (text read at ontario.ca).
- `pytest` finds `src` without an install (`pythonpath` in pyproject.toml).
- `--name` has whitespace and control characters collapsed to single spaces; a blank `--name` exits `2`. Control characters are also stripped from all calendar text.

### Added
- `python -m holdbackcalc ...` works.
- `--name TEXT` (with `--ics`): prefixes event titles, calendar name and event IDs. Event IDs now include the command and anchor date, so different schedules no longer collide (existing imported events get new IDs once).
- `--alarm-days N` (repeatable, with `--ics`): adds a VALARM N days before each event.
- Caution note when an AB/MB/ON deadline (or its extension) lands on the second Monday of October (may be Thanksgiving; not encoded, date not moved).
- Wording: release rows (MB 7.5%, BC holdback period, ON lien period) say a lien can still be filed on the printed date; ON "perfect lien by" and related rows say they count from raw dates.
- Manitoba applicability banner on `mb-invoice` and `mb-sub-payment`.
- Six more entries in `what-we-dont-encode`.

### Docs
- README: flag position, exit codes, Windows Task Scheduler example, raw-date and weekend caveats, which date to enter, rounding rule. Removed the Manitoba s. 126(2) mail-deeming line (no source cited in the code); now "not encoded - check the Act".

## [0.2.0] - 2026-11-07

Calas Improvement Program, batch 2. Expert-panel pass: the README promises a schedule "you can
drop into a calendar," but there was no actual calendar export - only a table and JSON.

### Added
- Manitoba (The Builders' Liens Act, C.C.S.M. c. B91, prompt payment for contracts entered into on
  or after 2025-04-01): `mb-invoice` (14-day notice of non-payment, 28-day owner payment, 35/42-day
  full pay-down), `mb-sub-payment` (7-day pass-down), `mb-lien` (60-day lien registration, 7.5%
  holdback retained at least 60 days). Day counts checked against the consolidated Act on 2026-11-07.
- `--ics FILE`: writes the schedule as a real RFC 5545 `.ics` file instead of printing it, so it
  drops straight into Outlook/Google Calendar/Apple Calendar or a CI reminder job. Only rows with
  a real, already-computed date become events - a dateless "reminder" row (one this tool
  deliberately never guesses a date for) is skipped entirely rather than invented. Soft
  (`hard=False`) rows that DO have a date are kept but marked "(reminder)" in the event title, so
  a calendar view can't confuse a verified hard deadline with a softer window.
- No new dependency: the `.ics` writer (`holdbackcalc/ics.py`) is pure stdlib, matching this
  project's own small-trusted-surface ethos.

### Fixed
- `.ics` line folding now counts UTF-8 octets (RFC 5545's 75-octet limit) instead of characters, so
  lines with "→"/"—" no longer run over and a multi-byte character is never split.
- Caught and fixed a bug in this same new code before shipping: the DESCRIPTION field's
  basis-to-disclaimer line break was being double-escaped (an intentional RFC 5545 `\n` line-break
  escape was itself being backslash-escaped by the generic field-escaping pass), which would have
  shown calendar apps a literal `\n` instead of an actual line break. Fixed by escaping each line
  of the description separately and joining them with the line-break escape afterward, not before.

### Tests
- `tests/test_ics.py`, 5 new tests (including one that specifically pins the line-break-escaping
  bug above so it can't silently regress). 22/22 tests pass (was 17).
