# Changelog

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
