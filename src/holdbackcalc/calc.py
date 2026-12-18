"""Deadline arithmetic — pure functions from an anchor date to dated reminders."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_UP, Decimal
from typing import List, Optional, Tuple

from . import holidays as H
from . import rules as R


@dataclass(frozen=True)
class Deadline:
    label: str
    date: Optional[dt.date]
    basis: str                 # the rule that produced it
    days: int                  # offset from the anchor (informational)
    hard: bool = True          # False = window/reminder rather than a hard date
    # Set only when the raw date is a statutory holiday: the next non-holiday day the
    # province's interpretation statute may extend the time limit to. ``date`` never moves.
    extended_to: Optional[dt.date] = None
    extension_basis: str = ""
    # A non-hard row that still depends on a dated, extendable deadline (e.g. a release that
    # follows a lien date) takes that date's holiday extension too.
    follows_extendable: bool = False

    def as_dict(self):
        return {"label": self.label, "date": self.date.isoformat() if self.date else None,
                "basis": self.basis, "days": self.days, "hard": self.hard,
                "extended_to": self.extended_to.isoformat() if self.extended_to else None,
                "extension_basis": self.extension_basis or None}


REL = ("release no earlier than the day after the printed date, or the day after its "
       "extended date if the extension applies")

THANKSGIVING_CAUTION = ("may be Thanksgiving Day (holiday not encoded - confirm; "
                        "may extend to next business day)")


def _extend(province: str, schedule: List[Deadline]) -> List[Deadline]:
    """Mark hard, dated rows that land on a holiday with the date they may extend to, and
    flag (without moving anything) a raw or extended date on the second Monday of October."""
    out = []
    for d in schedule:
        nxt = H.next_business_day(province, d.date) if ((d.hard or d.follows_extendable) and d.date) else d.date
        if nxt != d.date:
            d = replace(d, extended_to=nxt, extension_basis=H.BASIS[province])
        if (d.hard or d.follows_extendable) and d.date and H.thanksgiving(d.date.year) in (d.date, d.extended_to):
            d = replace(d, basis=f"{d.basis} - {THANKSGIVING_CAUTION}")
        out.append(d)
    return out


def _d(anchor: dt.date, days: int) -> dt.date:
    return anchor + dt.timedelta(days=days)


def ab_invoice(received: dt.date) -> List[Deadline]:
    """Alberta: proper invoice received by the payer."""
    return _extend("AB", [
        Deadline("dispute notice by (owner)", _d(received, R.AB_DISPUTE_NOTICE_DAYS),
                 "owner must give notice of dispute within 14 calendar days of receipt", 14),
        Deadline("payment due (owner → contractor)", _d(received, R.AB_INVOICE_PAYMENT_DAYS),
                 "proper invoice payable within 28 calendar days", 28),
        Deadline("unverified: holdback release", None,
                 "NOT ENCODED — Alberta's statutory holdback %/release clock could not be "
                 "verified from official text; see README", 0, hard=False),
    ])


def ab_sub_payment(owner_paid: dt.date) -> List[Deadline]:
    """Alberta: contractor received the owner's payment — clock toward the sub runs."""
    return _extend("AB", [
        Deadline("payment due (contractor → sub)", _d(owner_paid, R.AB_SUB_PAYMENT_DAYS),
                 "contractor pays the subcontractor within 7 calendar days after receiving "
                 "the owner's payment", 7),
    ])


def on_lien(last_supply: dt.date) -> List[Deadline]:
    """Ontario: lien clock from the trigger event (e.g. publication of substantial performance)."""
    preserve = _d(last_supply, R.ON_LIEN_PRESERVE_DAYS)
    return _extend("ON", [
        Deadline("preserve lien by", preserve,
                 f"lien must be preserved within {R.ON_LIEN_PRESERVE_DAYS} days of the trigger event", 60),
        Deadline("perfect lien by (commence action)",
                 _d(preserve, R.ON_LIEN_PERFECT_DAYS),
                 f"{R.ON_LIEN_PERFECT_DAYS} days to commence the action, running from the last "
                 "day the lien could have been preserved; counted from the raw preservation "
                 "date - if preservation was extended, the printed date is the earlier of the two", 150),
    ])


def on_holdback_release(event: dt.date) -> List[Deadline]:
    """Ontario: 10% holdback after the lien period around an event expires."""
    return _extend("ON", [
        Deadline("lien period expires", _d(event, R.ON_LIEN_PRESERVE_DAYS),
                 f"{R.ON_LIEN_PRESERVE_DAYS}-day preservation period; a lien can still be preserved "
                 f"on the printed date - {REL}", 60),
        Deadline("owner must pay contractor (holdback)",
                 _d(event, R.ON_OWNER_PAYMENT_TOTAL_DAYS),
                 "s. 26(8) para 1: owner pays not later than 14 days after the liens have expired; "
                 "lien period (60) + owner has 14 days to pay after expiry — up to 74 days "
                 "from the event with no preserved lien; counted from the raw dates and from this one "
                 "event only - a lien with a later clock (s. 31) or an extended lien period moves it; "
                 "if this lands on a holiday the extension shown may apply", 74),
        Deadline("contractor passes down (if paid on the due date)",
                 _d(_d(event, R.ON_OWNER_PAYMENT_TOTAL_DAYS), R.ON_PASS_DOWN_DAYS),
                 "14 days after receipt to pay downstream parties", 88, hard=False),
    ])


def on_invoice_deficiency(received: dt.date) -> List[Deadline]:
    """Ontario 2026: a proper invoice stays proper unless a deficiency notice lands in 7 days."""
    return _extend("ON", [
        Deadline("deficiency notice window closes", _d(received, R.ON_INVOICE_DEFICIENCY_DAYS),
                 "invoice is deemed proper unless the owner gives written notice of deficiency "
                 "within 7 days", 7),
    ])


def on_annual_holdback(anniversary: dt.date, published: Optional[dt.date] = None) -> List[Deadline]:
    """Ontario annual holdback release (Construction Act s. 26(2)-(5), in force 2026-01-01).

    The payment window counts from the day the notice was published (s. 26(4)). Without
    ``published`` the window rows assume the last allowed day and say so; they are not deadlines.
    """
    notice_by = _d(anniversary, R.ON_ANNUAL_NOTICE_DAYS)
    if published is not None and published < anniversary:
        raise ValueError("the notice is published after the anniversary (s. 26(3)): "
                         "--published must be on or after the anniversary date")
    assumed = published is None
    pub = notice_by if assumed else published
    offset = (pub - anniversary).days
    suffix = f" (if the notice is published on {pub.isoformat()})" if assumed else ""
    counted = (f"counted from {pub.isoformat()}, the last day the notice may be published; an earlier "
               "publication makes this date earlier - rerun with --published DATE" if assumed
               else "counted from the publication date you gave")
    notice_basis = "s. 26(3): notice not later than 14 days after the anniversary"
    if not assumed and published > notice_by:
        notice_basis += " - the publication date you gave is after this deadline"
    return _extend("ON", [
        Deadline("publish annual-release notice by", notice_by, notice_basis, 14),
        Deadline("earliest payment of accrued holdback" + suffix,
                 _d(pub, R.ON_ANNUAL_PAYMENT_MIN_DAYS),
                 f"s. 26(4): at least 60 days after the notice is published; {counted}",
                 offset + R.ON_ANNUAL_PAYMENT_MIN_DAYS, hard=False),
        Deadline("latest payment of accrued holdback" + suffix,
                 _d(pub, R.ON_ANNUAL_PAYMENT_MAX_DAYS),
                 "s. 26(4): not later than 74 days after the notice is published, unless a lien "
                 f"has been preserved or perfected; {counted}; if this lands on a holiday the "
                 "extension shown may apply",
                 offset + R.ON_ANNUAL_PAYMENT_MAX_DAYS, hard=not assumed, follows_extendable=assumed),
        Deadline("contractor passes down (from payment)", None,
                 "s. 26(5): 14 days after receipt — add to whichever payment date applies", 0, hard=False),
    ])


def mb_invoice(given: dt.date) -> List[Deadline]:
    """Manitoba: proper invoice given to the owner (contracts entered on/after 2025-04-01)."""
    return _extend("MB", [
        Deadline("notice of non-payment by (owner)", _d(given, R.MB_NON_PAYMENT_NOTICE_DAYS),
                 "s. 90(2): owner disputing the invoice must give notice within 14 days", 14),
        Deadline("payment due (owner → contractor)", _d(given, R.MB_INVOICE_PAYMENT_DAYS),
                 "s. 90(1): invoiced amount (or undisputed part) payable within 28 days", 28),
        Deadline("subs paid in full if owner short-pays (contractor → sub)",
                 _d(given, R.MB_SUB_FULL_PAYMENT_DAYS),
                 "s. 93(1): 35 days after the proper invoice, unless the contractor gives "
                 "its own notice of non-payment", 35),
        Deadline("sub-subs paid in full if contractor short-pays (sub → sub-sub)",
                 _d(given, R.MB_SUB_SUB_FULL_PAYMENT_DAYS),
                 "s. 98(1): 42 days after the proper invoice, unless the sub gives notice "
                 "of non-payment", 42),
    ])


def mb_sub_payment(received: dt.date) -> List[Deadline]:
    """Manitoba: contractor (or sub) received payment — pass it down."""
    return _extend("MB", [
        Deadline("payment due (contractor → sub, or sub → sub-sub)",
                 _d(received, R.MB_SUB_PAYMENT_DAYS),
                 "s. 92(1)/97(1): pay the amount received within 7 days", 7),
    ])


def mb_lien(substantial: dt.date) -> List[Deadline]:
    """Manitoba: the day the certificate of substantial performance was given to the owner
    (s. 43(6), s. 24(1)(a)), or the day of completion or abandonment."""
    return _extend("MB", [
        Deadline("register lien by", _d(substantial, R.MB_LIEN_REGISTER_DAYS),
                 "s. 43: within 60 days after substantial performance or abandonment; s. 43(6): "
                 "substantial performance here means the date the certificate of substantial "
                 "performance was given to the owner "
                 "(earlier if your own sub-contract/supply ended first)", 60),
        Deadline("7.5% holdback retained through (release from the next day)",
                 _d(substantial, R.MB_HOLDBACK_RETAIN_DAYS),
                 "s. 24(1): holdback retained at least 60 days after the certificate of substantial "
                 "performance is given, or after completion or abandonment; s. 27(3): payable after "
                 "those 60 days expire. A lien can still be registered on "
                 f"the printed date - {REL}", 60, hard=False, follows_extendable=True),
        Deadline("registered lien lapses", None,
                 "s. 49(2): 2 years after registration unless an action is started and a "
                 "pending litigation order registered", 0, hard=False),
    ])


def sk_invoice(received: dt.date) -> List[Deadline]:
    """Saskatchewan: proper invoice received by the owner (contracts on/after 2022-03-01).
    No holiday extension is computed for Saskatchewan."""
    return [
        Deadline("notice of non-payment by (owner)", _d(received, R.SK_NON_PAYMENT_NOTICE_DAYS),
                 "s. 5.4(2): owner disputing the invoice gives notice of non-payment no later "
                 "than 14 days after receiving it", 14),
        Deadline("payment due (owner → contractor)", _d(received, R.SK_INVOICE_PAYMENT_DAYS),
                 "s. 5.4(1): owner pays no later than 28 days after receiving the proper invoice", 28),
        Deadline("subs paid or notice given if owner short-pays (contractor → sub)",
                 _d(received, R.SK_SUB_FULL_PAYMENT_DAYS),
                 "s. 5.5(4)-(5): no later than 35 days after giving the proper invoice, unless "
                 "the contractor gives its own notice of non-payment", 35),
    ]


def sk_sub_payment(received: dt.date) -> List[Deadline]:
    """Saskatchewan: contractor (or sub) received payment - pass it down."""
    return [
        Deadline("payment due (contractor → sub, or sub → sub-sub)",
                 _d(received, R.SK_SUB_PAYMENT_DAYS),
                 "s. 5.5(1)-(2) / 5.6(1)-(2): pay no later than seven days after receiving "
                 "payment", 7),
    ]


def bc_lien(trigger: dt.date) -> List[Deadline]:
    """British Columbia: certificate of completion issued, or the head contract (or improvement)
    completed, abandoned or terminated. No holiday extension is computed for BC."""
    return [
        Deadline("file claim of lien by", _d(trigger, R.BC_LIEN_FILING_DAYS),
                 "s. 20(1)-(2): no later than 45 days after the certificate of completion, or "
                 "completion/abandonment/termination of the head contract", 45),
        Deadline("holdback period ends (10% holdback may then be paid)",
                 _d(trigger, R.BC_HOLDBACK_PERIOD_DAYS),
                 "s. 8(1)-(2), (4): holdback period expires at the end of 55 days after the same "
                 "event; payment after that discharges liens unless a claim is filed. A lien "
                 "can still be filed on the printed date - release no earlier than the "
                 "following day. BC holiday extension is not computed; if the printed date "
                 "or the next day is a holiday, check the extension yourself", 55, hard=False),
    ]


HOLDBACK_RATES = {  # province -> (rate, basis); only rates quoted from the Act text
    "ON": (Decimal(str(R.ON_HOLDBACK_RATE)), "Construction Act (ON) s. 22(1): 10% of the price of "
                                             "services or materials as actually supplied"),
    "MB": (Decimal(str(R.MB_HOLDBACK_RATE)), "Builders' Liens Act (MB) s. 24(1): 7.5% of each payment"),
    "BC": (Decimal(str(R.BC_HOLDBACK_RATE)), "Builders Lien Act (BC) s. 4(1): 10% of the greater of "
                                             "the value supplied and the payment made"),
}
NOT_ENCODED_RATES = {"AB": "Alberta", "SK": "Saskatchewan"}


def holdback_amount(province: str, draw: Decimal) -> Tuple[Decimal, Decimal, Decimal]:
    """(draw, holdback, net payable) on a pre-tax draw. The draw is rounded half-up to the cent
    first, the holdback is computed from that rounded draw (half-up), and net = draw - holdback,
    so the three always foot. Raises ValueError for a province whose rate is not encoded, or a
    negative draw."""
    p = province.upper()
    if p in NOT_ENCODED_RATES:
        raise ValueError(f"{NOT_ENCODED_RATES[p]} holdback % not encoded — see what-we-dont-encode")
    if p not in HOLDBACK_RATES:
        raise ValueError(f"no holdback rate for {province!r} (encoded: {', '.join(HOLDBACK_RATES)})")
    if draw < 0:
        raise ValueError("draw must not be negative")
    cent = Decimal("0.01")
    draw_q = draw.quantize(cent, rounding=ROUND_HALF_UP) + 0   # + 0 turns a "-0.00" into "0.00"
    holdback = (draw_q * HOLDBACK_RATES[p][0]).quantize(cent, rounding=ROUND_HALF_UP)
    return draw_q, holdback, draw_q - holdback
