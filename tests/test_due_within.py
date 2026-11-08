"""H6: --due-within N for cron: show only deadlines in [today, today+N]; exit 1 if any."""
import json

from holdbackcalc.cli import main


def test_due_row_shown_and_exit_1(capsys):
    rc = main(["--today", "2026-01-10", "--due-within", "7", "mb-invoice", "2026-01-01"])
    out = capsys.readouterr().out
    assert rc == 1
    assert "2026-01-15" in out
    assert "2026-01-29" not in out and "2026-02-05" not in out


def test_nothing_due_exit_0(capsys):
    assert main(["--today", "2026-01-10", "--due-within", "2", "mb-invoice", "2026-01-01"]) == 0
    assert "nothing due" in capsys.readouterr().out


def test_past_and_dateless_rows_are_not_due(capsys):
    # mb-lien 2026-01-01: two rows on 2026-03-02, one dateless; today is after them
    assert main(["--today", "2026-03-03", "--due-within", "30", "mb-lien", "2026-01-01"]) == 0


def test_json_is_filtered_too(capsys):
    rc = main(["--json", "--today", "2026-01-10", "--due-within", "7", "mb-invoice", "2026-01-01"])
    assert rc == 1
    assert [r["date"] for r in json.loads(capsys.readouterr().out)["schedule"]] == ["2026-01-15"]
