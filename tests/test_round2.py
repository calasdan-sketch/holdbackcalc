import datetime as dt
import subprocess
import sys

import pytest

from holdbackcalc.calc import bc_lien, mb_lien, on_annual_holdback, on_holdback_release, on_lien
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
    assert rows[2].extended_to == dt.date(2026, 4, 7)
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
    return [line[4:] for line in open(path, encoding="utf-8", newline="").read().split("\r\n") if line.startswith("UID:")]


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
    uids = [line for line in text.split("\r\n") if line.startswith("UID:")]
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
    import os
    import pathlib
    env = {**os.environ, "PYTHONPATH": str(pathlib.Path(__file__).parent.parent / "src")}
    r = subprocess.run([sys.executable, "-m", "holdbackcalc", "--help"], capture_output=True, env=env)
    assert r.returncode == 0


def test_mb_release_row_takes_extension_and_names_it():
    import io
    import contextlib
    row = mb_lien(dt.date(2026, 10, 27))[1]
    assert row.hard is False and row.extended_to == dt.date(2026, 12, 28)
    assert row.extension_basis and "extended date" in row.basis
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        main(["--json", "mb-lien", "2026-10-27"])
    assert '"extended_to": "2026-12-28"' in buf.getvalue().replace('":"', '": "')


def test_on_and_bc_release_wording():
    assert "extended date" in on_holdback_release(dt.date(2026, 10, 27))[0].basis
    assert "26(8)" in on_holdback_release(dt.date(2026, 10, 27))[1].basis
    assert "not computed" in bc_lien(dt.date(2026, 1, 1))[1].basis


@pytest.mark.parametrize("bad", ["20260102", "2026-W02-1", "2026-1-5"])
def test_anchor_date_must_be_strict(bad):
    with pytest.raises(SystemExit) as e:
        main(["mb-lien", bad])
    assert e.value.code == 2
    assert main(["mb-lien", "2026-01-05"]) in (0, None)


def test_ics_slug_colliding_labels_get_distinct_uids():
    from holdbackcalc.calc import Deadline
    d = dt.date(2026, 1, 5)
    ics = to_ics([Deadline("Pay Now", d, "b", 1), Deadline("pay now!", d, "b", 1)], cmd="x", anchor=d)
    uids = [line for line in ics.split("\r\n") if line.startswith("UID:")]
    assert len(set(uids)) == 2
    assert uids[0] == "UID:holdbackcalc-x-2026-01-05-2026-01-05-pay-now@calas"


def test_help_shows_examples(capsys):
    with pytest.raises(SystemExit):
        main(["--help"])
    assert "examples" in capsys.readouterr().out
