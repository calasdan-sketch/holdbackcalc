"""Minimal iCalendar (RFC 5545) export - no third-party dependency, since the whole point of
this tool is to be a tiny, auditable date calculator. Turns a schedule of Deadline objects into
a VCALENDAR you can drop straight into Outlook/Google Calendar/Apple Calendar or a CI reminder
job, matching the promise the README already makes ("a dated schedule you can drop into a
calendar") - which, until now, was only ever delivered as a table or JSON, never an actual
calendar file.

Deliberately conservative: only Deadline rows with a real `date` are emitted as events (a
`hard=False` "reminder" with no date, e.g. "contractor passes down - add to whichever payment
date applies", can't become a calendar event without guessing a date, and this tool's whole
ethos is to never guess). All-day events (DATE, not DATE-TIME) since every deadline here is a
calendar date with no time-of-day component in the source rules.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import re
from typing import Iterable, Optional, Sequence

from .calc import Deadline

_FOLD_OCTETS = 75   # RFC 5545 3.1: lines SHOULD NOT exceed 75 octets (UTF-8 bytes, not characters)


def _escape(text: str) -> str:
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", " ", text)   # no bare CR/VT; \n is escaped below
    return re.sub(r"([\\;,])", r"\\\1", text).replace("\n", "\\n")


def _fold(line: str) -> str:
    """Fold at 75 octets without splitting a multi-byte UTF-8 character ("→", "—" are 3 bytes)."""
    out, cur, size = [], "", 0
    for ch in line:
        n = len(ch.encode("utf-8"))
        if size + n > _FOLD_OCTETS:
            out.append(cur)
            cur, size = " ", 1          # continuation lines start with one space
        cur += ch
        size += n
    out.append(cur)
    return "\r\n".join(out)


def _slug(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def _uid(cmd: str, anchor: Optional[dt.date], name: str, label: str, date: dt.date, seq: int = 1) -> str:
    """Stable per schedule: same command+anchor(+name) re-imports in place, others never collide.
    No row index, so filtering rows (--due-within) never changes a surviving row's UID."""
    safe = _slug(label)
    tag = f"-{hashlib.sha1(name.encode('utf-8')).hexdigest()[:8]}" if name else ""
    return f"holdbackcalc-{cmd}-{anchor.isoformat() if anchor else 'x'}-{date.isoformat()}-{safe}{f'-{seq}' if seq > 1 else ''}{tag}@calas"


def to_ics(schedule: Iterable[Deadline], calendar_name: str = "holdbackcalc", cmd: str = "",
           anchor: Optional[dt.date] = None, name: str = "",
           alarm_days: Sequence[int] = ()) -> str:
    """A schedule (the list a calc.* function returns) as an RFC 5545 VCALENDAR string.
    Rows with date=None (unverified items, or reminders with no fixed date) are skipped, never
    guessed. ``name`` (optional) prefixes each SUMMARY, joins X-WR-CALNAME and the UID;
    each ``alarm_days`` value adds a VALARM that many days before the event."""
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Calas Automations//holdbackcalc//EN",
        "CALSCALE:GREGORIAN",
        f"X-WR-CALNAME:{_escape(f'[{name}] {calendar_name}' if name else calendar_name)}",
    ]
    seen: dict = {}   # (date, slug) -> times seen; keeps UIDs independent of --due-within filtering
    for d in schedule:
        if d.date is None:
            continue
        key = (d.date, _slug(d.label))
        seq = seen[key] = seen.get(key, 0) + 1
        summary = d.label if d.hard else f"{d.label} (reminder)"
        if name:
            summary = f"[{name}] {summary}"
        # Escape each line separately, THEN join with the RFC 5545 literal "\n" line-break escape -
        # escaping the whole string first (as one call used to do) also escapes that intentional
        # backslash, turning a real line break into a literal "\n" shown in the calendar app.
        notes = [d.basis]
        if d.extended_to:  # the event stays on the raw statutory date
            notes.append(f"Lands on a holiday: may extend to {d.extended_to.isoformat()} under "
                         f"{d.extension_basis} (statutory time limits only).")
        notes.append("Administrative reminder from holdbackcalc - not legal advice.")
        desc = "\\n".join(_escape(n) for n in notes)
        lines += [
            "BEGIN:VEVENT",
            f"UID:{_uid(cmd, anchor, name, d.label, d.date, seq)}",
            f"DTSTAMP:{now}",
            f"DTSTART;VALUE=DATE:{d.date.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{(d.date + dt.timedelta(days=1)).strftime('%Y%m%d')}",
            f"SUMMARY:{_escape(summary)}",
            f"DESCRIPTION:{desc}",
        ]
        for n in sorted(set(alarm_days)):
            lines += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{_escape(summary)}",
                      f"TRIGGER:-P{n}D", "END:VALARM"]
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold(line) for line in lines) + "\r\n"
