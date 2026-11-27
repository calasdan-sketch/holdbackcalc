"""Statutory holidays that extend a time limit expiring on them (AB, MB, ON only).

Each province's interpretation statute says a time limit that would expire on a "holiday"
is extended to the next day that is not a holiday. Saturdays are NOT holidays in any of the
three lists below, so a deadline landing on a Saturday is never extended.

Holiday lists transcribed from the official consolidated text, retrieved 2026-11-07:

ONTARIO - Legislation Act, 2006, S.O. 2006, c. 21, Sched. F (https://www.ontario.ca/laws/statute/06l21)
  s. 89(1) "Time limits that would otherwise expire on a holiday are extended to include the
           next day that is not a holiday."
  s. 88(2) "The following days are holidays: 1. Sunday. 2. New Year's Day. 2.1 Family Day.
           3. Good Friday. 4. Easter Monday. 5. Victoria Day. 6. Canada Day. 7. Labour Day.
           8. Thanksgiving Day. 9. Remembrance Day. 10. Christmas Day. 11. Boxing Day.
           12. Any day fixed as a holiday by proclamation of the Governor General or
           Lieutenant Governor."
  s. 88(3) "When New Year's Day falls on a Sunday, the following Monday is also a holiday."
  s. 88(4) "...when July 1 is a Sunday, Canada Day falls on July 2."
  s. 88(5) "When Christmas Day falls on a Saturday, the following Monday is also a holiday,
           and when it falls on a Sunday, the following Tuesday is also a holiday."

ALBERTA - Interpretation Act, RSA 2000, c. I-8, consolidated to 2025-09-01
  (https://kings-printer.alberta.ca/documents/Acts/I08.pdf)
  s. 22(1) "If in an enactment the time limited for the doing of a thing expires or falls on
           a holiday, the thing may be done on the day next following that is not a holiday."
  s. 28(1)(x) "holiday" includes (i) every Sunday, (ii) New Year's Day, Alberta Family Day,
           Good Friday, Easter Monday, Victoria Day, Canada Day, Labour Day, Remembrance Day
           and Christmas Day, (iii) the birthday or the day fixed by proclamation for the
           celebration of the birthday of the reigning sovereign, (iv) December 26, or when
           that date falls on a Sunday or a Monday, then December 27, (v) any day appointed by
           proclamation ... for a public holiday or for a day of fast or thanksgiving or as a
           day of mourning, and (vi) [local tree-planting days by proclamation].

MANITOBA - The Interpretation Act, C.C.S.M. c. I80, current as of 2026-11-05
  (https://web2.gov.mb.ca/laws/statutes/ccsm/i080.php)
  s. 24(1) "A time limit that would otherwise expire on a holiday is extended to include the
           next day that is not a holiday."
  s. 23(1) "The following days are holidays: 1. Sundays 2. New Year's Day 2.1 The third Monday
           in February, to be known as "Louis Riel Day" 3. Good Friday 4. Victoria Day
           5. July 1 6. Labour Day 6.1 Orange Shirt Day (National Day for Truth and
           Reconciliation) 7. Thanksgiving Day 8. Remembrance Day 9. Christmas Day 10. The day
           after Christmas Day, known as "Boxing Day" 11. Any day declared a holiday by a
           proclamation of the Governor General or Lieutenant Governor."
  s. 23(2) "When a holiday other than Sunday or Remembrance Day falls on a Sunday, the next day
           is a holiday. When Christmas Day falls on a Sunday, December 27th is a holiday."

Dates of named days that the lists above don't define, from official federal/provincial text:
  Victoria Day  - "The first Monday immediately preceding May 25" (Holidays Act, R.S.C. 1985,
                  c. H-5, s. 4).
  Canada Day    - July 1, or July 2 when July 1 is a Sunday (Holidays Act s. 2(1)-(2)).
  Remembrance   - November 11 (Holidays Act s. 3).
  Labour Day    - "the first Monday in September" (Interpretation Act, R.S.C. 1985, c. I-21, s. 35(1)).
  Orange Shirt Day - National Day for Truth and Reconciliation, "observed on September 30"
                  (Interpretation Act, R.S.C. 1985, c. I-21, s. 35(1)).
  Alberta Family Day - "the 3rd Monday in February" (Family Day Act, RSA 2000, c. F-4, s. 1).
  Ontario Family Day - "the third Monday in February" (Employment Standards Act, 2000, S.O.
                  2000, c. 41, s. 1(1) "public holiday", para. 1.1).
  Good Friday / Easter Monday - computed from Gregorian (Western) Easter.

NOT ENCODED (so no extension is shown for them - never a later date than we can cite):
  - Thanksgiving Day (ON, MB) and AB's "day of thanksgiving": fixed each year by proclamation,
    not by statute text.
  - AB's sovereign's-birthday day (fixed by proclamation) and any other proclaimed day.
"""
from __future__ import annotations

import datetime as dt
from typing import Dict, Set

D = dt.date
SUNDAY = 6

BASIS: Dict[str, str] = {
    "AB": "Interpretation Act (AB) s. 22(1)",
    "MB": "Interpretation Act (MB) s. 24(1)",
    "ON": "Legislation Act, 2006 (ON) s. 89(1)",
}


def _easter(year: int) -> dt.date:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month = (h + ell - 7 * m + 114) // 31
    day = (h + ell - 7 * m + 114) % 31 + 1
    return D(year, month, day)


def _nth_monday(year: int, month: int, n: int) -> dt.date:
    first = D(year, month, 1)
    return first + dt.timedelta(days=(7 - first.weekday()) % 7 + 7 * (n - 1))


def thanksgiving(year: int) -> dt.date:
    """Second Monday of October. Used only to flag a caution; Thanksgiving is NOT encoded as a holiday."""
    return _nth_monday(year, 10, 2)


def _victoria_day(year: int) -> dt.date:
    d = D(year, 5, 24)
    return d - dt.timedelta(days=d.weekday())  # Monday on or before May 24 = before May 25


def _canada_day(year: int) -> dt.date:
    july1 = D(year, 7, 1)
    return july1 + dt.timedelta(days=1) if july1.weekday() == SUNDAY else july1


def holidays(province: str, year: int) -> Set[dt.date]:
    """Named holidays for the year (every Sunday is a holiday too - see is_holiday)."""
    easter = _easter(year)
    good_friday = easter - dt.timedelta(days=2)
    common = {D(year, 1, 1), _nth_monday(year, 2, 3), good_friday, _victoria_day(year),
              _nth_monday(year, 9, 1), D(year, 11, 11), D(year, 12, 25)}
    xmas_wd = D(year, 12, 25).weekday()
    if province == "ON":
        days = common | {easter + dt.timedelta(days=1), _canada_day(year), D(year, 12, 26)}
        if D(year, 1, 1).weekday() == SUNDAY:
            days.add(D(year, 1, 2))                       # s. 88(3)
        if xmas_wd in (5, SUNDAY):
            days.add(D(year, 12, 27))                     # s. 88(5): Sat -> Mon 27, Sun -> Tue 27
        return days
    if province == "AB":
        boxing = D(year, 12, 26)
        if boxing.weekday() in (SUNDAY, 0):
            boxing = D(year, 12, 27)                      # s. 28(1)(x)(iv)
        return common | {easter + dt.timedelta(days=1), _canada_day(year), boxing}
    if province == "MB":
        named = common | {D(year, 7, 1), D(year, 9, 30), D(year, 12, 26)}
        days = set(named)
        for h in named:                                   # s. 23(2)
            if h.weekday() == SUNDAY and h != D(year, 11, 11):
                days.add(D(year, 12, 27) if h == D(year, 12, 25) else h + dt.timedelta(days=1))
        return days
    raise ValueError(f"no holiday rules encoded for {province!r}")


def is_holiday(province: str, d: dt.date) -> bool:
    return d.weekday() == SUNDAY or d in holidays(province, d.year)


def next_business_day(province: str, d: dt.date) -> dt.date:
    """``d`` itself if it is not a holiday, else the next day that is not a holiday.
    Saturdays are not holidays unless they are a listed day (e.g. Boxing Day)."""
    while is_holiday(province, d):
        d += dt.timedelta(days=1)
    return d
