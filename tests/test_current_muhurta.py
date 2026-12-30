"""Current muhurta: real sky positions, the right period, and no invented values."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

pytest.importorskip("swisseph")

from core import panchanga  # noqa: E402
from core.panchanga import SAMARA_TZ, calculate_current_muhurta, get_choghadiya, get_sidereal_longitudes  # noqa: E402

DAY = datetime(2026, 12, 30, tzinfo=SAMARA_TZ)


def test_moon_meets_sun_at_the_2026_august_eclipse():
    moon, sun = get_sidereal_longitudes(datetime(2026, 8, 12, 17, 37, tzinfo=timezone.utc))
    assert abs(moon - sun) < 0.5


def test_longitudes_are_sidereal_not_tropical():
    # At the March equinox the tropical Sun is at 0°, so the sidereal one is 360° minus the ayanamsa.
    _, sun = get_sidereal_longitudes(datetime(2026, 3, 20, 14, 46, tzinfo=timezone.utc))
    assert 24.0 < 360 - sun < 24.5


@pytest.mark.parametrize("hour", [0, 3, 8, 12, 16, 20, 23])
def test_day_periods_do_not_depend_on_the_time_of_request(hour):
    assert get_choghadiya(DAY + timedelta(hours=hour)) == get_choghadiya(DAY)


def test_winter_day_is_shorter_than_night():
    slots = get_choghadiya(DAY + timedelta(hours=12))
    assert [s["period"] for s in slots] == list(range(1, 17))
    assert "08:" <= slots[0]["start"] < "10:"  # Samara sunrise in late December
    assert "16:" <= slots[7]["end"] < "18:"


@pytest.mark.parametrize("minutes", range(0, 48 * 60, 47))
def test_every_moment_has_a_current_period_and_a_score(minutes):
    moment = DAY + timedelta(minutes=minutes)
    result = calculate_current_muhurta(moment)
    current = result["choghadiya_current"]
    now = moment.strftime("%H:%M")
    if current["start"] <= current["end"]:
        assert current["start"] <= now <= current["end"]
    else:  # the period that crosses midnight
        assert now >= current["start"] or now <= current["end"]
    assert 0 <= result["score"] <= 100
    assert result["nakshatra_grade"] == panchanga.NAKSHATRA_GRADES[result["nakshatra"]]


def test_failed_sunrise_raises_instead_of_a_default(monkeypatch):
    def _fail(_):
        raise RuntimeError("no sunrise")

    monkeypatch.setattr(panchanga, "_sunrise_sunset", _fail)
    with pytest.raises(RuntimeError):
        calculate_current_muhurta(DAY)
