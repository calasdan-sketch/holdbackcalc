"""Expert round 1: help crash, foot-ing amounts, clean errors, ics names/alarms, cautions, banners."""
import datetime as dt
import json
import re

import pytest

from holdbackcalc.calc import on_invoice_deficiency
from holdbackcalc.cli import main
from holdbackcalc.ics import to_ics

CMDS = ["ab-invoice", "ab-sub-payment", "on-lien", "on-holdback", "on-invoice", "on-annual",
        "mb-invoice", "mb-sub-payment", "mb-lien", "sk-invoice", "sk-sub-payment", "bc-lien",
        "amount", "what-we-dont-encode"]


def test_help_exits_0():
    with pytest.raises(SystemExit) as e:
        main(["--help"])
    assert e.value.code == 0


@pytest.mark.parametrize("cmd", CMDS)
def test_subcommand_help_exits_0(cmd):
    with pytest.raises(SystemExit) as e:
        main([cmd, "-h"])
    assert e.value.code == 0


@pytest.mark.parametrize("prov,draw", [("ON", "0.005"), ("ON", "0.015"), ("MB", "10000.005"),
                                       ("ON", "12345.675"), ("ON", "-0")])
def test_amount_foots(capsys, prov, draw):
    assert main(["--json", "amount", prov, draw]) == 0
    d = json.loads(capsys.readouterr().out)
    assert float(d["holdback"]) + float(d["net"]) == pytest.approx(float(d["draw"]))
    assert "-0.00" not in json.dumps(d)
    assert main(["amount", prov, draw]) == 0
    assert "-0.00" not in capsys.readouterr().out


def test_amount_rounds_draw_first(capsys):
    main(["--json", "amount", "ON", "12345.675"])
    d = json.loads(capsys.readouterr().out)
    assert (d["draw"], d["holdback"], d["net"]) == ("12345.68", "1234.57", "11111.11")


@pytest.mark.parametrize("argv,msg", [
    (["amount", "ON", "1" + "0" * 30], "too large"),
    (["amount", "ON", "1" + "0" * 400], "too large"),
])
def test_huge_amount_exit_2(capsys, argv, msg):
    with pytest.raises(SystemExit) as e:
        main(argv)
    assert e.value.code == 2
    assert msg in capsys.readouterr().err


@pytest.mark.parametrize("argv", [["on-lien", "9999-12-01"], ["ab-invoice", "9999-12-31"]])
def test_date_overflow_exit_2(capsys, argv):
    assert main(argv) == 2
    assert "date out of range" in capsys.readouterr().err


def test_ics_unwritable_exit_2(capsys, tmp_path):
    target = tmp_path / "missing" / "x.ics"
    assert main(["--ics", str(target), "on-lien", "2026-01-01"]) == 2
    assert "cannot write" in capsys.readouterr().err


def test_ics_with_what_we_dont_encode_exit_2(capsys, tmp_path):
    assert main(["--ics", str(tmp_path / "x.ics"), "what-we-dont-encode"]) == 2
    assert "--ics" in capsys.readouterr().err


def _unfold(text):
    return text.replace(chr(13)+chr(10)+" ", "")


def _uids(text):
    return set(re.findall(r"^UID:(.*)$", _unfold(text), re.M))


def test_uids_by_anchor_and_name():
    from holdbackcalc.calc import on_lien
    a1, a2 = dt.date(2026, 1, 1), dt.date(2026, 1, 2)
    def t(a, **k):
        return to_ics(on_lien(a), cmd="on-lien", anchor=a, **k)
    assert _uids(t(a1)).isdisjoint(_uids(t(a2)))
    assert _uids(t(a1)) == _uids(t(a1))
    assert _uids(t(a1, name="A")).isdisjoint(_uids(t(a1, name="B")))
    assert "SUMMARY:[A\\, b] preserve lien by" in _unfold(t(a1, name="A, b"))


def test_name_and_alarms_cli(tmp_path):
    f = tmp_path / "x.ics"
    assert main(["--ics", str(f), "--name", "Job 7", "--alarm-days", "7", "--alarm-days", "1",
                 "on-lien", "2026-01-01"]) == 0
    text = f.read_text(encoding="utf-8")
    assert "SUMMARY:[Job 7] preserve lien by" in text
    assert "TRIGGER:-P7D" in text and "TRIGGER:-P1D" in text


def test_no_alarm_by_default(tmp_path):
    f = tmp_path / "x.ics"
    main(["--ics", str(f), "on-lien", "2026-01-01"])
    assert "VALARM" not in f.read_text(encoding="utf-8")


def test_alarm_errors(capsys, tmp_path):
    assert main(["--alarm-days", "3", "on-lien", "2026-01-01"]) == 2
    assert "--ics" in capsys.readouterr().err
    with pytest.raises(SystemExit) as e:
        main(["--ics", str(tmp_path / "x.ics"), "--alarm-days", "-1", "on-lien", "2026-01-01"])
    assert e.value.code == 2


def test_thanksgiving_caution():
    row = on_invoice_deficiency(dt.date(2026, 10, 5))[0]   # +7 = 2026-10-12, 2nd Monday
    assert row.date == dt.date(2026, 10, 12) and "Thanksgiving" in row.basis
    assert row.extended_to is None
    assert "Thanksgiving" not in on_invoice_deficiency(dt.date(2026, 6, 1))[0].basis


def test_mb_banner(capsys):
    assert main(["mb-invoice", "2026-01-01"]) == 0
    assert "2025-04-01" in capsys.readouterr().out
    assert main(["--json", "mb-sub-payment", "2026-01-01"]) == 0
    assert "2025-04-01" in json.loads(capsys.readouterr().out)["applies"]
    assert main(["--json", "mb-lien", "2026-01-01"]) == 0
    assert "applies" not in json.loads(capsys.readouterr().out)


def test_unverified_lines(capsys):
    assert main(["what-we-dont-encode"]) == 0
    out = capsys.readouterr().out
    for frag in ["ON: prompt-payment offsets", "BC: claim of lien lapse", "MB: registered-lien lapse",
                 "AB: lien registration periods", "deemed service/receipt", "ON sub-trade"]:
        assert frag in out
