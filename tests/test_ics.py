import datetime as dt

from holdbackcalc.calc import ab_invoice, on_annual_holdback
from holdbackcalc.cli import main
from holdbackcalc.ics import to_ics


def test_to_ics_skips_dateless_rows_and_emits_valid_vevents():
    schedule = ab_invoice(dt.date(2026, 1, 1))
    text = to_ics(schedule)
    assert text.startswith("BEGIN:VCALENDAR\r\n")
    assert text.endswith("END:VCALENDAR\r\n")
    # ab_invoice has 2 dated rows + 1 unverified (date=None) row that must NOT become an event
    assert text.count("BEGIN:VEVENT") == 2
    assert text.count("END:VEVENT") == 2
    assert "DTSTART;VALUE=DATE:20260115" in text      # dispute notice: +14 days
    assert "DTSTART;VALUE=DATE:20260129" in text      # payment due: +28 days
    assert "Administrative reminder from holdbackcalc" in text
    # the basis -> disclaimer line break must be a single, real RFC 5545 "\n" escape, not
    # double-escaped into a literal "\\n" (which calendar apps would render as backslash-n-text
    # instead of an actual line break) - caught a real bug like this while building this test
    assert "\\nAdministrative reminder" in text
    assert "\\\\nAdministrative reminder" not in text


def test_to_ics_marks_soft_reminders_in_the_summary():
    schedule = on_annual_holdback(dt.date(2026, 1, 1), published=dt.date(2026, 1, 15))
    text = to_ics(schedule)
    # "contractor passes down (from payment)" has date=None -> skipped entirely
    assert "contractor passes down" not in text
    # "earliest payment of accrued holdback" is hard=False but DOES have a date -> kept, marked
    assert "earliest payment of accrued holdback (reminder)" in text


def test_to_ics_escapes_and_folds_safely():
    schedule = ab_invoice(dt.date(2026, 1, 1))
    text = to_ics(schedule, calendar_name="a; name, with\\backslash")
    assert "a\\; name\\, with\\\\backslash" in text
    for line in text.split("\r\n"):
        assert len(line.encode("utf-8")) <= 75   # RFC 5545 limit is octets, not characters


def test_fold_counts_utf8_octets_and_never_splits_a_character():
    from holdbackcalc.ics import _fold
    line = "SUMMARY:" + "→" * 40                      # 8 + 120 bytes
    parts = _fold(line).split("\r\n")
    assert len(parts) > 1
    assert all(len(p.encode("utf-8")) <= 75 for p in parts)
    assert all(p.startswith(" ") for p in parts[1:])
    assert parts[0] + "".join(p[1:] for p in parts[1:]) == line


def test_cli_ics_flag_writes_a_real_file(tmp_path):
    out = tmp_path / "sched.ics"
    rc = main(["--ics", str(out), "mb-lien", "2026-01-01"])
    assert rc == 0
    content = out.read_text(encoding="utf-8")
    assert content.startswith("BEGIN:VCALENDAR")
    assert "BEGIN:VEVENT" in content


def test_cli_ics_takes_priority_over_json_if_both_given(tmp_path):
    out = tmp_path / "x.ics"
    rc = main(["--json", "--ics", str(out), "ab-sub-payment", "2026-03-02"])
    assert rc == 0
    assert out.exists()
    assert out.read_text(encoding="utf-8").startswith("BEGIN:VCALENDAR")


def test_readme_calendar_example_runs_verbatim(tmp_path, monkeypatch):
    import re
    import shlex
    from pathlib import Path
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    m = re.search(r"^holdbackcalc (--ics \S+ .+?)\s*(#.*)?$", readme, flags=re.M)
    assert m, "README has no --ics example"
    monkeypatch.chdir(tmp_path)
    assert main(shlex.split(m.group(1))) == 0
    written = shlex.split(m.group(1))[1]
    assert (tmp_path / written).read_text(encoding="utf-8").startswith("BEGIN:VCALENDAR")
