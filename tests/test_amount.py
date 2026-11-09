"""H4: holdback amount on a draw (ON 10%, MB 7.5%, BC 10%); AB/SK refused."""
import json
from decimal import Decimal

import pytest

from holdbackcalc.calc import holdback_amount
from holdbackcalc.cli import main


def test_mb_amount_text(capsys):
    assert main(["amount", "MB", "10000"]) == 0
    out = capsys.readouterr().out
    assert "750.00" in out and "9250.00" in out
    assert "tax is not computed" in out and "not legal advice" in out


def test_on_bc_json(capsys):
    assert main(["--json", "amount", "on", "1234.55"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert (data["holdback"], data["net"]) == ("123.46", "1111.09")   # 123.455 rounds half-up
    assert "s. 22(1)" in data["basis"]
    assert main(["--json", "amount", "BC", "10000"]) == 0
    assert json.loads(capsys.readouterr().out)["holdback"] == "1000.00"


@pytest.mark.parametrize("prov,name", [("AB", "Alberta"), ("SK", "Saskatchewan")])
def test_unverified_provinces_refused(capsys, prov, name):
    assert main(["amount", prov, "10000"]) == 2
    assert f"{name} holdback % not encoded — see what-we-dont-encode" in capsys.readouterr().err


def test_bad_inputs(capsys):
    assert main(["amount", "QC", "10000"]) == 2
    assert main(["amount", "MB", "-5"]) == 2
    with pytest.raises(SystemExit):
        main(["amount", "MB", "ten"])


def test_half_up_rounding():
    assert holdback_amount("MB", Decimal("0.10")) == (Decimal("0.10"), Decimal("0.01"), Decimal("0.09"))  # 0.0075 -> 0.01
