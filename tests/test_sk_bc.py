"""H2 Saskatchewan prompt payment."""
import json

from holdbackcalc.cli import main


def schedule(capsys, *args):
    assert main(["--json", *args]) == 0
    return json.loads(capsys.readouterr().out)


def test_sk_invoice_json(capsys):
    data = schedule(capsys, "sk-invoice", "2026-01-01")
    rows = data["schedule"]
    assert [r["date"] for r in rows] == ["2026-01-15", "2026-01-29", "2026-02-05"]
    assert all(r["basis"].startswith("s. ") for r in rows)
    assert "2022-03-01" in data["applies"]


def test_sk_sub_payment(capsys):
    rows = schedule(capsys, "sk-sub-payment", "2026-03-02")["schedule"]
    assert [r["date"] for r in rows] == ["2026-03-09"]


def test_sk_text_banner(capsys):
    assert main(["sk-invoice", "2026-01-01"]) == 0
    out = capsys.readouterr().out
    assert "contracts entered into on or after 2022-03-01" in out


def test_what_we_dont_encode_lists_sk_gaps(capsys):
    assert main(["what-we-dont-encode"]) == 0
    out = capsys.readouterr().out
    assert "SK: lien" in out and "holdback" in out
    assert "SK: adjudication" in out


# H3 British Columbia lien + holdback period
def test_bc_lien_dates(capsys):
    rows = schedule(capsys, "bc-lien", "2026-01-01")["schedule"]
    assert [r["date"] for r in rows] == ["2026-02-15", "2026-02-25"]
    assert rows[0]["basis"].startswith("s. 20") and rows[1]["basis"].startswith("s. 8")


def test_what_we_dont_encode_lists_bc_prompt_payment(capsys):
    assert main(["what-we-dont-encode"]) == 0
    out = capsys.readouterr().out
    assert "BC: Construction Prompt Payment Act" in out and "not in force" in out
