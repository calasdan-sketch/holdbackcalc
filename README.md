<!-- Image URLs are absolute on purpose: GitHub resolves relative paths, PyPI does not. -->
![holdbackcalc: holdback and prompt-payment deadlines, verified rules only](https://raw.githubusercontent.com/calasdan-sketch/holdbackcalc/main/docs/brand/holdbackcalc-banner.png)

**Prompt-payment and holdback deadlines for Alberta, British Columbia, Manitoba, Ontario and Saskatchewan construction work, verified rules only.** Give it an anchor date (invoice received, payment received, lien trigger event, contract anniversary); it gives back a dated schedule you can drop into a calendar or CI reminder.

```bash
pip install holdbackcalc
```

> **Not legal advice.** An administrative date calculator. Every constant was verified against official sources (October 2026; Saskatchewan, BC, holiday and holdback-amount rules November 2026), and everything we could *not* verify is deliberately **not encoded**: run `holdbackcalc what-we-dont-encode` to see the holes.

If pip's Scripts folder is not on your PATH (common on Windows), `python -m holdbackcalc ...` works the same as `holdbackcalc ...`.

```
$ holdbackcalc mb-invoice 2026-01-01
Manitoba prompt payment applies to contracts entered into on or after 2025-04-01 (The Builders' Liens Act s. 80(1)).

notice of non-payment by (owner)                                2026-01-15  s. 90(2): owner disputing the invoice must give notice within 14 days
payment due (owner → contractor)                                2026-01-29  s. 90(1): invoiced amount (or undisputed part) payable within 28 days
subs paid in full if owner short-pays (contractor → sub)        2026-02-05  s. 93(1): 35 days after the proper invoice, unless the contractor gives its own notice of non-payment
sub-subs paid in full if contractor short-pays (sub → sub-sub)  2026-02-12  s. 98(1): 42 days after the proper invoice, unless the sub gives notice of non-payment

Administrative reminders, not legal advice — verify anything that matters.
```

*Real output from running the command above.*

- **Dated schedules from one date.** Statutory offsets (notice, payment, pass-down, lien, holdback) as calendar days, with a "may extend to" date when a deadline lands on a holiday in AB, MB or ON.
- **Calendar and cron friendly.** `--ics` writes an all-day-event calendar file; `--due-within N` exits `1` when something is due, so a scheduled job can alert you; `--json` is machine-readable.
- **Honest about gaps.** Anything not verified from official text prints as blank, never as a guessed date.

[![CI](https://github.com/calasdan-sketch/holdbackcalc/actions/workflows/ci.yml/badge.svg)](https://github.com/calasdan-sketch/holdbackcalc/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/holdbackcalc)](https://pypi.org/project/holdbackcalc/)
![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-%3E%3D3.9-blue)

## Quickstart

```bash
holdbackcalc what-we-dont-encode   # read the limits first
holdbackcalc --help                # every command, with examples
holdbackcalc mb-invoice 2026-01-01
```

## Limits up front

- Not legal advice; confirm with the Act, your lawyer or your lien-claim adviser.
- Alberta holdback percentage and release, Saskatchewan lien periods and holdback, and BC prompt payment (not yet in force) are not encoded.
- Deemed receipt by mail or courier is not handled; enter the date actually or deemed received.
- Full list: [What it does NOT encode](#what-it-does-not-encode).

## Alberta

```bash
holdbackcalc ab-invoice 2026-01-01        # proper invoice received
holdbackcalc ab-sub-payment 2026-03-02    # owner's payment received by the contractor
```

| Deadline | Rule |
|---|---|
| dispute notice by: **received + 14 days** | owner must give notice of dispute within 14 calendar days |
| payment due (owner → contractor): **received + 28 days** | proper invoice payable within 28 calendar days |
| payment due (contractor → sub): **owner payment + 7 days** | pay the sub within 7 days of receiving the owner's payment |

Deliberately blank: **holdback release** — Alberta's statutory holdback percentage and release clock could not be verified from official text, so no date is invented.

## Manitoba

Prompt payment applies to contracts entered into on or after **April 1, 2025** (The Builders' Liens Act, C.C.S.M. c. B91, s. 80).

```bash
holdbackcalc mb-invoice 2026-01-01        # proper invoice given to the owner
holdbackcalc mb-sub-payment 2026-03-02    # payment received - pass it down within 7 days
holdbackcalc mb-lien 2026-01-01           # day the certificate of substantial performance was given - lien + 7.5% holdback
```

| Deadline | Rule |
|---|---|
| notice of non-payment: **invoice + 14 days** | s. 90(2) |
| owner pays: **invoice + 28 days** | s. 90(1) |
| contractor pays subs in full if owner short-pays: **invoice + 35 days** | s. 93(1) |
| sub pays sub-subs in full if contractor short-pays: **invoice + 42 days** | s. 98(1) |
| pass down a payment received: **receipt + 7 days** | s. 92(1), 97(1) |
| register lien: **60 days after the certificate of substantial performance is given to the owner** | s. 43, s. 43(6) |
| 7.5% holdback retained at least **60 days** after the certificate of substantial performance is given, or after completion or abandonment; payable after those 60 days | s. 24(1), s. 27(3) |
| registered lien lapses **2 years** after registration unless an action is started and a pending litigation order registered (no date printed — depends on your registration date) | s. 49(2) |

## Ontario

```bash
holdbackcalc on-lien 2026-01-01           # from the trigger event (e.g. publication of substantial performance)
holdbackcalc on-holdback 2026-01-01       # 10% holdback schedule from the same event
holdbackcalc on-invoice 2026-06-01        # proper-invoice deficiency window (2026 rules)
holdbackcalc on-annual 2026-06-01 --published 2026-06-03   # annual holdback release, counted from the day the notice was published
```

| Deadline | Rule |
|---|---|
| preserve lien by: **event + 60 days** | 60-day lien preservation period |
| perfect lien by: **preserve deadline + 90 days** | 90 days to commence the action |
| owner must pay holdback: **event + 74 days** | lien period (60) + owner's 14 days to pay after expiry |
| pass downstream: **payment + 14 days** | contractor/sub has 14 days after receipt |
| deficiency notice: **invoice + 7 days** (2026) | otherwise the invoice is deemed proper |
| annual notice: **anniversary + 14 days** (s. 26(3)) | payment window opens 60 days and closes 74 days after the day the notice is **published** (s. 26(4)); give it with `--published` |

## Saskatchewan

Prompt payment applies to contracts entered into on or after **March 1, 2022**, and their subcontracts (The Builders' Lien Act, SS c. B-7.1, s. 105.1(3); the amending Act came into force March 1, 2022). The output prints this as a banner (`applies` in `--json`).

```bash
holdbackcalc sk-invoice 2026-01-01        # proper invoice received by the owner
holdbackcalc sk-sub-payment 2026-03-02    # payment received - pass it down within 7 days
```

| Deadline | Rule |
|---|---|
| owner's notice of non-payment: **invoice + 14 days** | s. 5.4(2) |
| owner pays: **invoice + 28 days** | s. 5.4(1) |
| contractor pays subs, or gives its own notice of non-payment, if the owner short-pays: **invoice + 35 days** | s. 5.5(4)–(5) |
| pass down a payment received (contractor → sub, sub → sub-sub): **receipt + 7 days** | s. 5.5(1)–(2), 5.6(1)–(2) |

Not encoded for Saskatchewan: lien periods, holdback percentage and release, adjudication deadlines, and holiday extensions.

## British Columbia

```bash
holdbackcalc bc-lien 2026-01-01           # certificate of completion issued, or head contract completed/abandoned/terminated
```

| Deadline | Rule |
|---|---|
| file claim of lien: **event + 45 days** | Builders Lien Act, SBC 1997, c. 45, s. 20(1)–(2) |
| 10% holdback period ends: **event + 55 days** (the holdback may be paid after this; printed as a reminder, not a hard deadline) | s. 4(1), s. 8(1)–(2), (4) |

BC's **Construction Prompt Payment Act** (SBC 2025, c. 24) received Royal Assent on November 27, 2025 but is **not in force** (BC Laws, current to November 3, 2026), so no BC prompt-payment deadlines are computed. When it comes into force its amendments to the Builders Lien Act may change the 55-day holdback period; this tool will need updating then.

## Holdback amount on a draw

```bash
holdbackcalc amount MB 10000      # holdback 750.00, net payable 9250.00
```

| Province | Rate | Rule |
|---|---|---|
| Ontario | 10% | Construction Act s. 22(1) |
| Manitoba | 7.5% | The Builders' Liens Act s. 24(1) |
| British Columbia | 10% | Builders Lien Act s. 4(1) |

Amounts may use thousands commas (`1,234.56`) and one leading `$`; anything else (`10,5`, `1_000`, `1e3`, `.5`, `5.`) exits `2`; digits are required on both sides of a decimal point. Enter the draw **before tax**; tax is not computed. Rounding: the draw is rounded half-up to the cent, the holdback is then computed from that rounded draw (half-up), and net = draw minus holdback, so the three always add up. Draws of 1e15 or more are refused (exit `2`). This is the statutory holdback on the amount you enter, nothing more: in BC the holdback is 10% of the greater of the value supplied and the payment made, so enter the larger figure. **Alberta and Saskatchewan are refused** (exit `2`, "holdback % not encoded — see what-we-dont-encode") because we have not yet verified their rates from the official text.

## Usage notes

**Flags go before the command.** `--json`, `--ics`, `--name`, `--alarm-days`, `--due-within` and `--today` must come before the command name (after it, argparse rejects them):

```bash
holdbackcalc --json amount MB 10000
holdbackcalc --json ab-invoice 2026-01-01
```

`--json` gives a machine-readable schedule for automation.

**Which date do I enter?** The date the invoice, payment or notice was actually received (or given, for the Manitoba invoice and the Ontario/BC trigger events): `ab-invoice`/`on-invoice`/`sk-invoice` the date the proper invoice was received; `mb-invoice` the date it was given; `*-sub-payment` and `mb-sub-payment` the date the payment was received; `on-lien`/`on-holdback`/`mb-lien`/`bc-lien` the trigger event date named in each command's `-h`; `on-annual` the contract anniversary. Deemed receipt by mail or courier is not handled in any province: enter the date actually or deemed received.

**Exit codes.**

| Code | Meaning |
|---|---|
| `0` | normal output, or nothing due within the `--due-within` window |
| `1` | something is due within the `--due-within` window |
| `2` | usage or input error (bad date, huge amount, unwritable `--ics` file, refused option) |

Do not let a scheduler treat `1` as a failure: it means "alert".

## Calendar export

`--ics FILE` (before the command) writes the schedule as an `.ics` calendar file instead of printing it. Import it into Outlook, Google Calendar or Apple Calendar:

```bash
holdbackcalc --ics lien.ics on-lien 2026-01-01
```

Optional flags, also before the command:

- `--name TEXT` prefixes each event title with `[TEXT] `, adds it to the calendar name and to each event ID, so two projects with the same dates stay separate. Event IDs also include the command and anchor date, so re-importing the same schedule updates the events in place, and different anchor dates never collide.
- `--alarm-days N` (repeatable, N >= 0) adds a reminder N days before each event, e.g. `--alarm-days 7 --alarm-days 1`. Alarms only work if your calendar app honours them (VALARM); none are added by default.
- `--name` and `--alarm-days` without `--ics` exit `2`.

```bash
holdbackcalc --ics lien.ics --name "Elm St job" --alarm-days 7 on-lien 2026-01-01
```

Each dated row becomes an all-day event whose description gives the rule and the not-legal-advice line. Rows with no date (unverified items, or reminders that depend on a later event) are **skipped**, never given a guessed date. Softer windows that do have a date are marked "(reminder)" in the event title.

## Due-soon alerts (cron)

`--due-within N` keeps only the deadlines dated from today to today + N days and exits `1` if there are any, `0` if not, so a scheduled job can alert you (no server needed). Dates that passed before today are not counted as due: the text output names them in a first line, and the exit code does not count them.

```bash
holdbackcalc --due-within 7 mb-invoice 2026-01-01          # exit 1 if anything is due in the next 7 days
holdbackcalc --today 2026-01-10 --due-within 7 mb-invoice 2026-01-01   # pin "today" (testing)
```

It filters on the raw statutory date, never the holiday extension (the "may extend to" date is informational), so an alert never comes later than the deadline. Rows with no date are never "due". Works with `--json` and `--ics` too.

Windows Task Scheduler equivalent of a daily cron line:

```
schtasks /Create /SC DAILY /ST 08:00 /TN holdbackcalc-due /TR "cmd /c python -m holdbackcalc --due-within 7 mb-invoice 2026-01-01 > %USERPROFILE%\holdback-due.txt"
```

holdbackcalc only prints and sets exit code `1` when something is due. It never emails, notifies or pops up anything, so open the output file yourself or wire the exit code to your own alert. Each task covers one anchor date (one task per invoice or project), and it keeps running after the dates pass until you delete it: `schtasks /Delete /TN holdbackcalc-due`.

## Holidays: "may extend to"

Alberta, Manitoba and Ontario each have a statute saying a time limit that would expire on a holiday is extended to the next day that is not a holiday. When a hard deadline in those provinces lands on a holiday, an extra column shows where it **may** extend to, and the deadline column keeps the raw date:

```
payment due (owner → contractor)  2026-12-25  may extend to 2026-12-28 (Interpretation Act (MB) s. 24(1))  s. 90(1): ...

Extension applies to statutory time limits; contract deadlines may not extend.
```

`--json` adds `extended_to` (null when there is no extension) and `extension_basis`; `--ics` keeps the event on the raw date and adds the "may extend to" line to its description. Plan to the raw date: the extension is a safety margin, not a target.

| Province | Rule | Holidays encoded |
|---|---|---|
| Alberta | Interpretation Act, RSA 2000, c. I-8, s. 22(1); holidays s. 28(1)(x) | Sundays, New Year's Day, Alberta Family Day (3rd Monday in Feb), Good Friday, Easter Monday, Victoria Day, Canada Day, Labour Day, Remembrance Day, Christmas Day, December 26 (December 27 when the 26th is a Sunday or Monday) |
| Manitoba | The Interpretation Act, C.C.S.M. c. I80, s. 24(1); holidays s. 23 | Sundays, New Year's Day, Louis Riel Day (3rd Monday in Feb), Good Friday, Victoria Day, July 1, Labour Day, Orange Shirt Day (Sept 30), Remembrance Day, Christmas Day, Boxing Day, plus the s. 23(2) "falls on a Sunday" next-day rule |
| Ontario | Legislation Act, 2006, s. 89(1); holidays s. 88 | Sundays, New Year's Day, Family Day (3rd Monday in Feb), Good Friday, Easter Monday, Victoria Day, Canada Day, Labour Day, Remembrance Day, Christmas Day, Boxing Day, plus the s. 88(3)–(5) substitutions |

**Saturdays are not holidays** in any of the three lists, so a deadline on a Saturday is not extended. Dates for named days the Acts don't define come from official text: Victoria Day, Canada Day and Remembrance Day from the federal Holidays Act; Labour Day and September 30 from the federal Interpretation Act s. 35(1); Family Day from Alberta's Family Day Act and Ontario's Employment Standards Act, 2000. **Thanksgiving and proclaimed days are not encoded** (their dates are set by proclamation each year), so no extension is shown for them. Saskatchewan and BC deadlines get no holiday handling, and a Saturday or Sunday deadline there is not moved. **Thanksgiving caution:** when an AB/MB/ON deadline (or its "may extend to" date) lands on the second Monday of October, the row's basis text says it may be Thanksgiving Day and to confirm; the date is not moved.

## What it does NOT encode

```
$ holdbackcalc what-we-dont-encode
  - AB: statutory holdback percentage and the post-substantial-performance release clock
  - AB: substantial-performance payment deadline and base-building/partial-performance treatment
  - AB: detailed adjudication filing deadlines
  - ON: any 'first 90 days of contract' short lien period (not found in the current Act)
  - ON: a general 45-day pleadings deadline (not found in the current Act)
  - MB: adjudication referral and determination deadlines
  - MB: lien periods for sub-trades whose own sub-contract ends earlier (s. 43(2)-(5) 'whichever first occurs' — we compute from substantial performance only)
  - SK: lien periods and holdback percentage/release (not yet re-verified from the B-7.1 text)
  - SK: adjudication referral and determination deadlines (Part II.1)
  - SK: contractor's own notice of non-payment deadline (s. 5.5(7): 7 days after the owner's notice - depends on when that notice arrived)
  - BC: Construction Prompt Payment Act, SBC 2025, c. 24 - assented Nov 27, 2025 but not in force (BC Laws, current to Nov 3, 2026); its consequential amendments to the Builders Lien Act may change the 55-day holdback period once in force
  - BC: which trigger date applies to you (certificate of completion vs. completion, abandonment or termination - s. 8 and s. 20) - you choose the date you enter
  - SK/BC: holiday extensions under their Interpretation Acts (deadlines are raw calendar days)
  - AB/MB/ON holidays: Thanksgiving Day and any day fixed by proclamation (dates are not in statute text) - no 'may extend to' is shown for them, only a caution note when a date lands on the second Monday of October
  - AB/MB/ON: extensions for days the filing office is closed (AB s. 22(2), MB s. 24(2), ON s. 89(2))
  - ON: prompt-payment offsets (owner payment, notice of non-payment, pass-down) not encoded - on-invoice gives only the deficiency window
  - BC: claim of lien lapse after filing not encoded
  - MB: registered-lien lapse date not computed (no registration-date input)
  - AB: lien registration periods not encoded
  - All provinces: deemed service/receipt by mail or courier not handled - enter the date actually or deemed received
  - ON sub-trade: own contract completion/abandonment can start the 60-day clock earlier
```

These were checked against official text in October 2026 and **could not be confirmed**. A calculator that guesses a legal deadline is worse than no calculator.

## Sources

- Alberta prompt payment overview: https://www.alberta.ca/prompt-payment-rules-for-construction-industry
- Prompt Payment and Adjudication Regulation, Alta Reg 23/2022: https://open.alberta.ca/publications/2022_023
- Manitoba Builders' Liens Act: https://web2.gov.mb.ca/laws/statutes/ccsm/b091.php
- Ontario Construction Act (consolidated to Jan 1, 2026): https://www.ontario.ca/laws/statute/90c30
- 2026 amendments summary: https://cassels.com/insights/the-construction-act-whats-new-in-the-new-year/
- BC Builders Lien Act (current to November 3, 2026): https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/97045_01
- BC Construction Prompt Payment Act (not in force): https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/25024
- Saskatchewan Builders' Lien Act (consolidated, retrieved November 7, 2026): https://pubsaskdev.blob.core.windows.net/pubsask-prod/445/B7-1.pdf
- Saskatchewan prompt payment in force March 1, 2022: https://www.saskatchewan.ca/government/news-and-media/2022/march/01/legislation-to-protect-contractors-takes-effect-today
- Holidays (retrieved November 7, 2026): Ontario Legislation Act, 2006 https://www.ontario.ca/laws/statute/06l21 · Alberta Interpretation Act https://kings-printer.alberta.ca/documents/Acts/I08.pdf · Alberta Family Day Act https://kings-printer.alberta.ca/documents/Acts/F04.pdf · Manitoba Interpretation Act https://web2.gov.mb.ca/laws/statutes/ccsm/i080.php · Holidays Act (Canada) https://laws-lois.justice.gc.ca/eng/acts/H-5/ · Interpretation Act (Canada) https://laws-lois.justice.gc.ca/eng/acts/I-21/ · Ontario Employment Standards Act, 2000 https://www.ontario.ca/laws/statute/00e41

## Notes

- All offsets are **calendar days** from the anchor date you pass in. The deadline column is always the raw statutory date; it is never moved.
- Manitoba clocks run from when the invoice is **given**. Deemed service by mail is not encoded - check the Act. Pass the date it was actually given.
- Release dates (MB 7.5% holdback "earliest release", BC "holdback period ends", ON "lien period expires") are the last day a lien can still be registered or preserved, so release no earlier than the following day. If the printed MB or ON date falls on a holiday, the row also shows an "extended to" date and release is no earlier than the day after that. BC holiday extension is not computed: check it yourself.
- Ontario "perfect lien by" is counted from the raw preservation date; if preservation was extended, the date shown is the earlier of the two. The ON holdback and annual-holdback payment dates are likewise counted from raw dates; if one lands on a holiday the extension shown may apply. `on-annual` counts its payment window from the `--published` date; without that flag the two window rows assume the last day the notice may be published, say so in their label, and are not deadlines.
- Manitoba `mb-invoice` and `mb-sub-payment` print a banner (`applies` in `--json`) that prompt payment covers contracts entered into on or after April 1, 2025.
- Deadlines that depend on a later event (e.g. pass-down timing) print as reminders with no date unless you supply the trigger.
- Pair with `clearancewatch` for the coverage side of job compliance.

## License

MIT (see [LICENSE](./LICENSE)): use it, ship it, no warranty.

---

Made by Calas Automations (CAL-us). Need help? Call Cara 431-244-9026.
