"""scripts/signal_history_check.py: no look-ahead and correct arithmetic."""

from __future__ import annotations

import importlib.util
import random
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def check(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("signal_history_check", ROOT / "scripts/signal_history_check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "W", tmp_path)
    monkeypatch.setattr(module, "WINDOW", 300)
    return module


def _bars(count, step):
    rnd, price, bars = random.Random(1), 1900.0, []
    for i in range(count):
        close = price * (1 + rnd.gauss(0, 0.004))
        bars.append({"t": i * step, "open": price, "high": max(price, close), "low": min(price, close), "close": close})
        price = close
    return bars


def test_signals_do_not_depend_on_future_prices(check):
    source = (ROOT / "trading_engine/signals/xauusd_4h_improved.py").read_bytes()
    strategy = check.load_strategy(source)
    bars = _bars(420, check.STEP)
    signals = check.make_signals(strategy, bars)
    assert {"LONG", "SHORT"} <= set(signals)

    changed = [dict(b) for b in bars]
    for bar in changed[381:]:
        for key in ("open", "high", "low", "close"):
            bar[key] *= 1.3
    assert check.make_signals(strategy, changed)[:381] == signals[:381]


def test_fee_is_charged_on_every_change_of_position(check):
    result = check.trade([1, 1, -1, 0], [0.01, -0.02, 0.03, 0.5], 0.001)
    expected = (1.01 - 0.001) * (1 - 0.02) * (1 - 0.03 - 0.002) * (1 - 0.001)
    assert result["total"] == pytest.approx(expected - 1)


def test_entry_is_after_the_signal_candle_closes(check):
    bars = _bars(303, check.STEP)
    row = check.rows_of(bars, [None] * 299 + ["LONG"] * 4)[0]
    assert row["ret"] == pytest.approx(bars[301]["open"] / bars[300]["open"] - 1)
