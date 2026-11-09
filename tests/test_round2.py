import datetime as dt
import subprocess
import sys

import pytest

from holdbackcalc.calc import on_annual_holdback, on_holdback_release, on_lien
from holdbackcalc.cli import main
from holdbackcalc.ics import to_ics

BAD = ["10,5", "1,5", "10,00", "1,2,3,4", "1000,", "1_000", "1e3", "abc"]


def test_on_lien_perfect_row_states_raw_date_basis():
    row = on_lien(dt.date(2026, 3, 1))[1]
    assert "raw preservation date" in row.basis


def test_on_rows_do_not_claim_no_holiday_extension():
    hold = on_holdback_release(dt.date(2026, 11, 18))[1]
    assert hold.extended_to == dt.date(2027, 2, 1)
    assert "no holiday extension applied" not in hold.basis
    # 2026-01-01 + 14 + 74 = 2026-03-30 (Mon); pick an anniversary whose +88 is a Sunday
    ann = dt.date(2026, 1, 1)
    while (ann + dt.timedelta(days=14 + 74)).weekday() != 6:
        ann += dt.timedelta(days=1)
    rows = on_annual_holdback(ann)
    assert all("no holiday extension applied" not in r.basis for r in rows)


@pytest.mark.parametrize("bad", BAD)
def test_money_rejects_malformed(bad):
    with pytest.raises(SystemExit) as e:
        main(["amount", "MB", bad])
    assert e.value.code == 2


@pytest.mark.parametrize("ok", ["10000", "10000.00", "1,234.56", "1,000", "$1,000"])
def test_money_accepts_wellformed(ok, capsys):
    assert main(["amount", "MB", ok]) == 0


def _uids(path):
    return [l[4:] for l in open(path, encoding="utf-8", newline="").read().split("\r\n") if l.startswith("UID:")]


def test_uids_stable_across_due_within(tmp_path):
    a, b = tmp_path / "a.ics", tmp_path / "b.ics"
    args = ["--due-within", "30", "--ics"]
    main(["--today", "2026-10-01", *args, str(a), "ab-invoice", "2026-10-01"])
    main(["--today", "2026-10-20", *args, str(b), "ab-invoice", "2026-10-01"])
    ua, ub = _uids(a), _uids(b)
    assert ua and ub and set(ua) & set(ub)
    assert len(set(ua)) == len(ua)


def test_uids_unique_for_duplicate_label_and_date():
    from holdbackcalc.calc import Deadline
    d = Deadline("x", dt.date(2026, 1, 1), "b", 1)
    text = to_ics([d, d], cmd="c")
    uids = [l for l in text.split("\r\n") if l.startswith("UID:")]
    assert len(set(uids)) == 2


def test_name_control_chars_cannot_inject_events():
    sched = on_lien(dt.date(2026, 3, 1))
    text = to_ics(sched, name="x\r\nBEGIN:VEVENT")
    assert text.replace("\r\n", "").count("\r") == 0
    assert text.split("\r\n").count("BEGIN:VEVENT") == len(sched)


def test_blank_name_rejected_and_normal_name_ok(tmp_path, capsys):
    f = str(tmp_path / "f.ics")
    assert main(["--ics", f, "--name", "   ", "mb-invoice", "2026-01-01"]) == 2
    assert "must not be blank" in capsys.readouterr().err
    assert main(["--ics", f, "--name", "Job\n 1", "mb-invoice", "2026-01-01"]) == 0
    assert "[Job 1]" in open(f, encoding="utf-8").read()


def test_python_dash_m():
    r = subprocess.run([sys.executable, "-m", "holdbackcalc", "--help"], capture_output=True)
    assert r.returncode == 0
