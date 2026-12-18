"""Ontario annual holdback: the payment window counts from the day the notice was published
(Construction Act s. 26(4)), not from the last day it could have been."""
import datetime as dt

import pytest

from holdbackcalc.calc import on_annual_holdback
from holdbackcalc.cli import main

D = dt.date


def test_window_counts_from_the_real_publication_date():
    rows = on_annual_holdback(D(2026, 6, 1), published=D(2026, 6, 3))
    assert rows[0].date == D(2026, 6, 15)            # notice deadline stays anniversary + 14
    assert rows[1].date == D(2026, 8, 2)             # published + 60
    assert rows[2].date == D(2026, 8, 16)            # published + 74
    assert rows[2].hard and not rows[1].hard
    assert "s. 26(4)" in rows[2].basis


def test_early_publication_gives_an_earlier_deadline_than_the_last_day_case():
    early = on_annual_holdback(D(2026, 6, 1), published=D(2026, 6, 1))[2].date
    assumed = on_annual_holdback(D(2026, 6, 1))[2].date
    assert early == assumed - dt.timedelta(days=14)


def test_without_a_publication_date_the_rows_say_what_they_assume():
    rows = on_annual_holdback(D(2026, 6, 1))
    assert rows[2].date == D(2026, 8, 28)            # (anniversary + 14) + 74
    assert not rows[2].hard                          # an assumption, not a deadline
    for r in rows[1:3]:
        assert "if the notice is published on 2026-06-15" in r.label
        assert "--published" in r.basis


def test_no_row_calls_a_date_safe():
    for rows in (on_annual_holdback(D(2026, 6, 1)), on_annual_holdback(D(2026, 6, 1), D(2026, 6, 3))):
        assert all("safe" not in r.basis for r in rows)


def test_late_publication_is_flagged_but_still_computed():
    rows = on_annual_holdback(D(2026, 6, 1), published=D(2026, 6, 20))
    assert "after this deadline" in rows[0].basis
    assert rows[2].date == D(2026, 9, 2)


def test_publication_before_the_anniversary_is_refused():
    with pytest.raises(ValueError):
        on_annual_holdback(D(2026, 6, 1), published=D(2026, 5, 31))
    assert main(["on-annual", "2026-06-01", "--published", "2026-05-31"]) == 2


def test_cli_published_flag_and_banner(capsys):
    assert main(["on-annual", "2026-06-01", "--published", "2026-06-03"]) == 0
    out = capsys.readouterr().out
    assert "2026-08-16" in out and "2026-08-28" not in out
    assert "s. 87.4(4)" in out
