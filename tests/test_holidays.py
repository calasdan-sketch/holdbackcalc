"""H1: holiday 'may extend to' column. Expected sets hand-transcribed from the Acts (see holidays.py)."""
import datetime as dt
import json

from holdbackcalc.cli import main
from holdbackcalc.holidays import holidays, next_business_day

D = dt.date


def test_2026_holiday_snapshots():
    # Easter 2026 = Apr 5; 3rd Mon Feb = Feb 16; Victoria Day = May 18 (May 25 is a Monday);
    # Labour Day = Sep 7.
    on_ab = {D(2026, 1, 1), D(2026, 2, 16), D(2026, 4, 3), D(2026, 4, 6), D(2026, 5, 18),
             D(2026, 7, 1), D(2026, 9, 7), D(2026, 11, 11), D(2026, 12, 25), D(2026, 12, 26)}
    assert holidays("ON", 2026) == on_ab
    assert holidays("AB", 2026) == on_ab
    assert holidays("MB", 2026) == {D(2026, 1, 1), D(2026, 2, 16), D(2026, 4, 3), D(2026, 5, 18),
                                    D(2026, 7, 1), D(2026, 9, 7), D(2026, 9, 30), D(2026, 11, 11),
                                    D(2026, 12, 25), D(2026, 12, 26)}


def test_christmas_on_sunday_2022_substitutions():
    assert D(2022, 12, 27) in holidays("ON", 2022)       # s. 88(5): following Tuesday
    ab = holidays("AB", 2022)                             # s. 28(1)(x)(iv): Dec 26 is a Monday
    assert D(2022, 12, 27) in ab and D(2022, 12, 26) not in ab
    assert D(2022, 12, 27) in holidays("MB", 2022)       # s. 23(2)


def test_saturday_never_extends():
    assert next_business_day("ON", D(2026, 6, 6)) == D(2026, 6, 6)
    assert next_business_day("MB", D(2026, 6, 6)) == D(2026, 6, 6)
    assert next_business_day("AB", D(2026, 6, 6)) == D(2026, 6, 6)


def test_mb_invoice_christmas_extends_to_monday(capsys):
    assert main(["--json", "mb-invoice", "2026-11-27"]) == 0
    rows = json.loads(capsys.readouterr().out)["schedule"]
    pay = next(r for r in rows if r["label"] == "payment due (owner → contractor)")
    assert pay["date"] == "2026-12-25"                  # raw statutory date unchanged
    assert pay["extended_to"] == "2026-12-28"           # Dec 26 Boxing Day, Dec 27 Sunday
    notice = next(r for r in rows if r["label"] == "notice of non-payment by (owner)")
    assert notice["extended_to"] is None                # Dec 11 is a Friday


def test_text_column_and_footer(capsys):
    assert main(["mb-invoice", "2026-11-27"]) == 0
    out = capsys.readouterr().out
    assert "may extend to 2026-12-28 (Interpretation Act (MB) s. 24(1))" in out
    assert "Extension applies to statutory time limits; contract deadlines may not extend." in out


def test_saturday_deadline_gets_no_extension(capsys):
    assert main(["--json", "on-invoice", "2026-05-30"]) == 0   # +7 = Sat 2026-06-06
    assert json.loads(capsys.readouterr().out)["schedule"][0]["extended_to"] is None
    assert main(["--json", "mb-sub-payment", "2026-05-30"]) == 0
    assert json.loads(capsys.readouterr().out)["schedule"][0]["extended_to"] is None


def test_sunday_deadline_extends_in_alberta(capsys):
    assert main(["--json", "ab-sub-payment", "2026-05-31"]) == 0  # +7 = Sun 2026-06-07
    assert json.loads(capsys.readouterr().out)["schedule"][0]["extended_to"] == "2026-06-08"


def test_ics_keeps_raw_date_and_notes_extension():
    from holdbackcalc.calc import mb_invoice
    from holdbackcalc.ics import to_ics
    text = to_ics(mb_invoice(D(2026, 11, 27))).replace("\r\n ", "")
    assert "DTSTART;VALUE=DATE:20261225" in text
    assert "may extend to 2026-12-28 under Interpretation Act (MB) s. 24(1)" in text
