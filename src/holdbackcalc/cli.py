"""holdbackcalc CLI: anchor date in, dated schedule out."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from decimal import Decimal, InvalidOperation

from . import __version__
from .calc import (
    ab_invoice,
    ab_sub_payment,
    bc_lien,
    HOLDBACK_RATES,
    holdback_amount,
    mb_invoice,
    mb_lien,
    mb_sub_payment,
    on_annual_holdback,
    on_holdback_release,
    on_invoice_deficiency,
    on_lien,
    sk_invoice,
    sk_sub_payment,
)
from .rules import MB_PROMPT_PAYMENT_START, SK_PROMPT_PAYMENT_START, SOURCES, UNVERIFIED

SK_APPLIES = (f"Saskatchewan prompt payment applies to contracts entered into on or after "
              f"{SK_PROMPT_PAYMENT_START} (Builders' Lien Act s. 105.1(3)) and their subcontracts.")
MB_APPLIES = (f"Manitoba prompt payment applies to contracts entered into on or after "
              f"{MB_PROMPT_PAYMENT_START} (The Builders' Liens Act s. 80(1)).")
ON_ANNUAL_APPLIES = ("Ontario annual holdback release: Construction Act s. 26(2)-(5), in force 2026-01-01. "
                     "For a contract entered into before 2026-01-01, the first anniversary it applies to is "
                     "the second one after 2026-01-01 (s. 87.4(4)). A prescribed owner may fix a different "
                     "annual date (s. 26(10)-(11)): enter that date instead of the anniversary.")
APPLIES = {"sk-invoice": SK_APPLIES, "sk-sub-payment": SK_APPLIES,
           "mb-invoice": MB_APPLIES, "mb-sub-payment": MB_APPLIES, "on-annual": ON_ANNUAL_APPLIES}
_MONEY_RE = re.compile(r"^-?(\d+|\d{1,3}(,\d{3})+)(\.\d+)?$")
MAX_DRAW = Decimal("999999999999999.99")


def _date(text: str) -> dt.date:
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            raise ValueError(text)
        return dt.date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected YYYY-MM-DD, got {text!r}")


def _days(text: str) -> int:
    try:
        n = int(text)
    except ValueError:
        n = -1
    if n < 0:
        raise argparse.ArgumentTypeError(f"expected a whole number of days >= 0, got {text!r}")
    return n


def _money(text: str) -> Decimal:
    t = text.strip()
    t = t[1:] if t.startswith("$") else t
    try:
        if not _MONEY_RE.match(t):
            raise InvalidOperation
        value = Decimal(t.replace(",", ""))
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"expected an amount like 10000 or 10000.00, got {text!r}")
    if not value.is_finite():
        raise argparse.ArgumentTypeError(f"expected a finite amount, got {text!r}")
    if abs(value) > MAX_DRAW:
        raise argparse.ArgumentTypeError(f"draw too large (max {MAX_DRAW:,})")
    return value


def _amount(args) -> int:
    try:
        draw, holdback, net = holdback_amount(args.province, args.draw)
    except ValueError as e:
        print(f"holdbackcalc: {e}", file=sys.stderr)
        return 2
    rate, basis = HOLDBACK_RATES[args.province.upper()]
    note = "pre-tax draw; tax is not computed. Administrative arithmetic, not legal advice."
    if args.json:
        print(json.dumps({"province": args.province.upper(), "draw": str(draw),
                          "rate": str(rate), "holdback": str(holdback), "net": str(net),
                          "basis": basis, "note": note}, indent=2))
        return 0
    print(f"draw (pre-tax)   {draw:>14.2f}")
    label = f"holdback {float(rate * 100):g}%"
    print(f"{label:<17}{holdback:>14.2f}   {basis}")
    print(f"net payable      {net:>14.2f}")
    print(f"\n{note[0].upper()}{note[1:]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return _main(argv)
    except OverflowError:  # date arithmetic past year 9999
        print("holdbackcalc: date out of range", file=sys.stderr)
        return 2


def _main(argv: list[str] | None) -> int:
    if hasattr(sys.stdout, "reconfigure"):  # Windows consoles default to cp1252 and choke on "→"
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(
        prog="holdbackcalc",
        description="Prompt-payment/holdback deadlines for AB, BC, MB, ON & SK construction work "
                    "(verified rules only; not legal advice).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="examples (flags go before the command):\n"
               "  holdbackcalc mb-invoice 2026-01-01\n"
               "  holdbackcalc amount MB 10000\n"
               "  holdbackcalc --ics lien.ics on-lien 2026-01-01\n"
               "  holdbackcalc what-we-dont-encode",
    )
    ap.add_argument("--version", action="version", version=f"holdbackcalc {__version__}")
    ap.add_argument("--json", action="store_true", help="machine-readable schedule")
    ap.add_argument("--ics", metavar="FILE", help="write the schedule as an .ics calendar file "
                     "instead of printing it (dateless reminder rows are skipped, never guessed)")
    ap.add_argument("--name", metavar="TEXT", help="with --ics: label prefixed to each event title "
                    "and kept in the event IDs, so schedules for different projects stay apart")
    ap.add_argument("--alarm-days", metavar="N", type=_days, action="append",
                    help="with --ics: add a reminder N days before each event (repeatable); "
                         "needs a calendar app that honours VALARM")
    ap.add_argument("--due-within", metavar="N", type=_days,
                    help="cron mode: keep only deadlines dated from today to today+N days "
                         "(raw statutory dates); exit 1 if any, else 0")
    ap.add_argument("--today", metavar="YYYY-MM-DD", type=_date,
                    help="treat this as today for --due-within (default: the real date)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    abi = sub.add_parser("ab-invoice", help="Alberta: proper invoice received by the payer")
    abi.add_argument("received", type=_date)

    abp = sub.add_parser("ab-sub-payment", help="Alberta: owner's payment received by the contractor")
    abp.add_argument("owner_paid", type=_date)

    onl = sub.add_parser("on-lien", help="Ontario: lien clock from the trigger event")
    onl.add_argument("trigger", type=_date, help="e.g. publication of substantial performance")

    onh = sub.add_parser("on-holdback", help="Ontario: 10%% holdback release schedule from an event")
    onh.add_argument("trigger", type=_date)

    oni = sub.add_parser("on-invoice", help="Ontario: proper-invoice deficiency window (2026 rules)")
    oni.add_argument("received", type=_date)

    ona = sub.add_parser("on-annual", help="Ontario: annual holdback release (rules in force 2026-01-01)")
    ona.add_argument("anniversary", type=_date, help="contract anniversary date, YYYY-MM-DD")
    ona.add_argument("--published", type=_date, metavar="YYYY-MM-DD",
                     help="the day the notice of annual release was published; the payment window "
                          "counts from it. Without it the window assumes the last allowed day.")

    mbi = sub.add_parser("mb-invoice", help="Manitoba: proper invoice given to the owner")
    mbi.add_argument("given", type=_date)

    mbp = sub.add_parser("mb-sub-payment", help="Manitoba: payment received, pass it down")
    mbp.add_argument("received", type=_date)

    mbl = sub.add_parser("mb-lien", help="Manitoba: lien + 7.5%% holdback from the certificate of substantial performance")
    mbl.add_argument("substantial", type=_date,
                     help="the day the certificate of substantial performance was given to the owner "
                          "(or the day of completion or abandonment), YYYY-MM-DD")

    ski = sub.add_parser("sk-invoice", help="Saskatchewan: proper invoice received by the owner")
    ski.add_argument("received", type=_date)

    skp = sub.add_parser("sk-sub-payment", help="Saskatchewan: payment received, pass it down")
    skp.add_argument("received", type=_date)

    bcl = sub.add_parser("bc-lien", help="British Columbia: lien filing + holdback period")
    bcl.add_argument("trigger", type=_date, help="certificate of completion issued, or head contract "
                     "completed/abandoned/terminated")

    amt = sub.add_parser("amount", help="holdback to keep and net payable on a draw (ON, MB, BC)")
    amt.add_argument("province", help="ON, MB or BC (AB and SK are not encoded)")
    amt.add_argument("draw", type=_money, help="the draw amount, before tax")

    sub.add_parser("what-we-dont-encode", help="list the rules deliberately left out as unverified")

    args = ap.parse_args(argv)

    if args.name is not None:
        args.name = re.sub(r"[\s\x00-\x1f\x7f]+", " ", args.name).strip()
        if not args.name:
            print("holdbackcalc: --name must not be blank", file=sys.stderr)
            return 2
    if not args.ics and (args.name or args.alarm_days):
        print("holdbackcalc: --name and --alarm-days only apply with --ics", file=sys.stderr)
        return 2
    if args.ics and args.cmd in ("amount", "what-we-dont-encode"):
        what = "an amount" if args.cmd == "amount" else "a list of rules"
        print(f"holdbackcalc: --ics needs a dated schedule, not {what}", file=sys.stderr)
        return 2

    if args.cmd == "amount":
        return _amount(args)

    if args.cmd == "what-we-dont-encode":
        for line in UNVERIFIED:
            print(f"  - {line}")
        print("\nSources:")
        for name, url in SOURCES.items():
            print(f"  {name}: {url}")
        return 0

    try:
        table = _schedule(args)
    except ValueError as e:
        print(f"holdbackcalc: {e}", file=sys.stderr)
        return 2
    return _report(args, table)


def _schedule(args):
    return {
        "ab-invoice": lambda: ab_invoice(args.received),
        "ab-sub-payment": lambda: ab_sub_payment(args.owner_paid),
        "on-lien": lambda: on_lien(args.trigger),
        "on-holdback": lambda: on_holdback_release(args.trigger),
        "on-invoice": lambda: on_invoice_deficiency(args.received),
        "on-annual": lambda: on_annual_holdback(args.anniversary, args.published),
        "mb-invoice": lambda: mb_invoice(args.given),
        "mb-sub-payment": lambda: mb_sub_payment(args.received),
        "mb-lien": lambda: mb_lien(args.substantial),
        "bc-lien": lambda: bc_lien(args.trigger),
        "sk-invoice": lambda: sk_invoice(args.received),
        "sk-sub-payment": lambda: sk_sub_payment(args.received),
    }[args.cmd]()


def _report(args, table) -> int:
    rc = 0
    if args.due_within is not None:
        today = args.today or dt.date.today()
        last = today + dt.timedelta(days=args.due_within)
        passed = [d for d in table if d.date and d.date < today]
        table = [d for d in table if d.date and today <= d.date <= last]
        rc = 1 if table else 0
        if passed and not (args.ics or args.json):
            print(f"{len(passed)} date(s) in this schedule already passed before {today.isoformat()}: "
                  + "; ".join(f"{d.label} {d.date.isoformat()}" for d in passed) + "\n")
        if not table and not (args.ics or args.json):
            print(f"nothing due from {today.isoformat()} to {last.isoformat()}.")
            print("\nAdministrative reminders, not legal advice — verify anything that matters.")
            return 0

    if args.ics:
        from .ics import to_ics
        anchor = next(v for k, v in vars(args).items()
                      if k not in ("today", "published") and isinstance(v, dt.date))
        text = to_ics(table, calendar_name=f"holdbackcalc {args.cmd}", cmd=args.cmd, anchor=anchor,
                      name=args.name or "", alarm_days=args.alarm_days or ())
        try:
            with open(args.ics, "w", encoding="utf-8", newline="") as f:
                f.write(text)
        except OSError as e:
            print(f"holdbackcalc: cannot write {args.ics}: {e.strerror or e}", file=sys.stderr)
            return 2
        print(f"wrote {args.ics}")
        return rc

    if args.json:
        payload = {"schedule": [d.as_dict() for d in table],
                   "note": "administrative reminders, not legal advice"}
        if args.cmd in APPLIES:
            payload["applies"] = APPLIES[args.cmd]
        print(json.dumps(payload, indent=2))
        return rc

    if args.cmd in APPLIES:
        print(APPLIES[args.cmd] + "\n")
    width = max(len(d.label) for d in table)
    ext = {id(d): f"may extend to {d.extended_to.isoformat()} ({d.extension_basis})"
           for d in table if d.extended_to}
    ext_w = max((len(v) for v in ext.values()), default=0)
    for d in table:
        date_s = d.date.isoformat() if d.date else "—"
        col = f"  {ext.get(id(d), ''):<{ext_w}}" if ext else ""
        print(f"{d.label:<{width}}  {date_s:>10}{col}  {d.basis}")
    if ext:
        print("\nExtension applies to statutory time limits; contract deadlines may not extend.")
    print("\nAdministrative reminders, not legal advice — verify anything that matters.")
    return rc


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
