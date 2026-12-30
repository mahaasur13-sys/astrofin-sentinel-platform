#!/usr/bin/env python3
"""Проверка стратегии сигналов AstroFin на истории PAXG/USDT, свечи 4 часа.

Запуск: python3 scripts/signal_history_check.py. Результат: ~/signal-check/report.txt.

Скачивает только открытые цены, ничего не покупает и не продаёт. Нужен обычный python3.
Код стратегии берётся с GitHub в зафиксированной версии и не меняется.
Правила оценки записаны здесь ДО запуска, чтобы не подгонять вывод под результат.
"""
import csv
import hashlib
import importlib.util
import json
import math
import random
import sys
import time
import urllib.request
from datetime import datetime, timezone
from operator import mul
from pathlib import Path

W = Path.home() / "signal-check"
STRATEGY_URL = ("https://raw.githubusercontent.com/mahaasur13-sys/astrofin-sentinel-platform/"
                "123249d53ec09a06867ace5d0025f9c26a2e0b74/trading_engine/signals/xauusd_4h_improved.py")
STRATEGY_SHA = "15d09b96b052d12d6692ee01634aa014495fa99fe4a5844f08a019db4bb7a44f"
HOSTS = ("https://data-api.binance.vision", "https://api.binance.com")
STEP = 4 * 3600 * 1000
WINDOW = 999          # столько закрытых свечей видит стратегия на сервере
FEE = 0.001           # 0,1% за каждую покупку или продажу
SHUFFLES = 2000
P_LIMIT = 0.025       # 5% пополам: проверяем два правила торговли
TUNED = ("2024-01-01", "2026-08-01")  # на этом отрезке стратегию подбирали

# Сигналы, которые сервер записал сам: время записи, сигнал, цена.
CONTROL = [
    ("2026-10-27 12:00", "NEUTRAL", 4022.54), ("2026-10-29 16:00", "SHORT", 4028.45),
    ("2026-10-30 04:00", "NEUTRAL", 4002.97), ("2026-11-10 16:00", "SHORT", 4033.54),
    ("2026-12-01 04:00", "SHORT", 3634.60), ("2026-12-08 12:00", "SHORT", 3761.55),
    ("2026-12-17 20:00", "LONG", 3696.76), ("2026-12-29 20:00", "NEUTRAL", 3526.55),
]


def ms(text):
    fmt = "%Y-%m-%d %H:%M" if " " in text else "%Y-%m-%d"
    return int(datetime.strptime(text, fmt).replace(tzinfo=timezone.utc).timestamp() * 1000)


def day(t):
    return datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "signal-check/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:  # nosec B310 — only the https URLs above
        return r.read()


def download():
    for host in HOSTS:
        try:
            bars, start = [], ms("2020-01-01")
            while True:
                part = json.loads(get(f"{host}/api/v3/klines?symbol=PAXGUSDT&interval=4h&startTime={start}&limit=1000"))
                now = int(time.time() * 1000)
                bars += [{"t": k[0], "open": float(k[1]), "high": float(k[2]), "low": float(k[3]),
                          "close": float(k[4])} for k in part if k[6] <= now]
                if len(part) < 1000:
                    return bars
                start = part[-1][0] + STEP
                print(f"\r  свечей: {len(bars)}", end="", flush=True)
                time.sleep(0.25)
        except Exception as exc:  # noqa: BLE001 — try the next host whatever went wrong
            print(f"\n  {host} недоступен: {type(exc).__name__}: {exc}")
    sys.exit("СТОП: цены скачать не удалось. Пришлите этот вывод.")


def load_strategy(source):
    path = W / "strategy.py"
    path.write_bytes(source)
    spec = importlib.util.spec_from_file_location("strategy", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["strategy"] = module
    spec.loader.exec_module(module)
    return module.XAUUSD4HSignal(entry_threshold=0.08)


def make_signals(strategy, bars):
    """Сигнал на закрытии каждой свечи. Стратегия видит только уже закрытые свечи."""
    out, begin = [None] * len(bars), time.time()
    for i in range(WINDOW - 1, len(bars)):
        window = bars[i - WINDOW + 1 : i + 1]
        strategy.load_historical = lambda: window
        out[i] = strategy.generate().signal
        if i % 500 == 0:
            print(f"\r  готово {i * 100 // len(bars)}%, прошло {int(time.time() - begin)} с", end="", flush=True)
    print()
    return out


def check_control(bars, signals):
    index, good = {b["t"] + STEP: i for i, b in enumerate(bars)}, 0
    for when, signal, price in CONTROL:
        i = index.get(ms(when))
        ok = i is not None and signals[i] == signal and abs(bars[i]["close"] - price) < 0.005
        good += ok
        if not ok:
            got = "нет свечи" if i is None else f"{signals[i]} {bars[i]['close']}"
            print(f"  расхождение {when}: сервер {signal} {price}, здесь {got}")
    print(f"  совпало {good} из {len(CONTROL)}")
    return good == len(CONTROL)


def rows_of(bars, signals):
    """Вход по цене открытия следующей свечи, результат через 4 часа."""
    value, held, rows = {"LONG": 1, "SHORT": -1, "NEUTRAL": 0}, 0, []
    for i in range(WINDOW - 1, len(bars) - 2):
        now = value[signals[i]]
        held = now or held
        rows.append({"t": bars[i]["t"] + STEP, "signal": signals[i], "price": bars[i]["close"], "A": now, "B": held,
                     "ret": bars[i + 2]["open"] / bars[i + 1]["open"] - 1})
    return rows


def trade(positions, returns, fee):
    equity = peak = 1.0
    worst = prev = 0.0
    log = []
    for p, r in zip(positions, returns):
        g = p * r - fee * abs(p - prev)
        prev = p
        equity *= 1 + g
        peak = max(peak, equity)
        worst = min(worst, equity / peak - 1)
        log.append(g)
    mean = sum(log) / len(log)
    sd = math.sqrt(sum((x - mean) ** 2 for x in log) / len(log))
    return {"total": equity - 1, "dd": worst, "sharpe": mean / sd * math.sqrt(6 * 365) if sd else 0.0}


def hits(positions, returns):
    pairs = [(p, r) for p, r in zip(positions, returns) if p and r]
    n, k = len(pairs), sum(p * r > 0 for p, r in pairs)
    if not n:
        return "нет сигналов"
    z, q = 1.96, k / n
    mid = (q + z * z / 2 / n) / (1 + z * z / n)
    half = z * math.sqrt(q * (1 - q) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return f"{q:6.1%} из {n:5d}  (вероятный диапазон {mid - half:.1%}–{mid + half:.1%})"


def luck(positions, returns, seed=7):
    """Как часто те же сигналы, сдвинутые на случайное время, дают результат не хуже."""
    rnd, n = random.Random(seed), len(returns)
    real, better = sum(map(mul, positions, returns)), 0
    for _ in range(SHUFFLES):
        k = rnd.randrange(n // 20, n - n // 20)
        better += sum(map(mul, positions[k:] + positions[:k], returns)) >= real
    return (better + 1) / (SHUFFLES + 1)


def report(rows, control_ok):
    a, b = ms(TUNED[0]), ms(TUNED[1])
    parts = [
        ("ЧЕСТНАЯ ПРОВЕРКА: периоды, на которых стратегию не подбирали", [r for r in rows if not a <= r["t"] < b]),
        ("  из них до 2024 года", [r for r in rows if r["t"] < a]),
        ("  из них с августа 2026", [r for r in rows if r["t"] >= b]),
        ("ПЕРИОД ПОДБОРА 2024-01 – 2026-07 (доказательством не считается)", [r for r in rows if a <= r["t"] < b]),
    ]
    passed = {}
    for n, (title, part) in enumerate(parts):
        if len(part) < 100:
            print(f"\n{title}: мало данных ({len(part)})")
            continue
        ret = [r["ret"] for r in part]
        print(f"\n{title}\n  {day(part[0]['t'])} … {day(part[-1]['t'])}, свечей {len(part)}")
        print(f"  {'':34}{'без комиссии':>14}{'с комиссией':>14}{'просадка':>10}{'Шарп':>7}")
        for name, pos in (("А: только пока есть сигнал", [r["A"] for r in part]),
                          ("Б: держать до обратного сигнала", [r["B"] for r in part]),
                          ("сравнение: купить и держать", [1] * len(part)),
                          ("сравнение: всегда на падение", [-1] * len(part))):
            free, paid = trade(pos, ret, 0.0), trade(pos, ret, FEE)
            print(f"  {name:34}{free['total']:14.1%}{paid['total']:14.1%}{paid['dd']:10.1%}{paid['sharpe']:7.2f}")
            if n == 0 and name[0] in "АБ":
                p = luck(pos, ret)
                passed[name[0]] = (paid["total"] > 0 and p < P_LIMIT, p, paid["total"])
        print("  угадано направление:")
        for name, want in (("LONG", 1), ("SHORT", -1)):
            print(f"    {name:6}{hits([r['A'] if r['A'] == want else 0 for r in part], ret)}")
        print(f"    {'вместе':6}{hits([r['A'] for r in part], ret)}")
        up = [r for r in ret if r]
        print(f"    для сравнения: цена росла в {sum(r > 0 for r in up) / len(up):.1%} случаев")

    print("\nПО ГОДАМ, с комиссией (* год целиком или частично из периода подбора)")
    for year in sorted({day(r["t"])[:4] for r in rows}):
        part = [r for r in rows if day(r["t"]).startswith(year)]
        if len(part) < 50:
            continue
        ret = [r["ret"] for r in part]
        line = "".join(f"{trade([r[k] for r in part] if k else [1] * len(part), ret, FEE)['total']:12.1%}" for k in ("A", "B", ""))
        print(f"  {year}{'*' if year >= '2024' else ' '}  А, Б, купить и держать:{line}")

    print("\n===== ВЫВОД =====")
    print(f"Условия заданы заранее: прибыль после комиссии и вероятность везения ниже {P_LIMIT:.1%}.")
    for name, (ok, p, total) in passed.items():
        print(f"  Правило {name}: {total:+.1%} после комиссии, вероятность везения {p:.1%} -> {'ПРОЙДЕНО' if ok else 'не пройдено'}")
    if not control_ok:
        print("ВЫВОДА НЕТ: расчёт не совпал с записями сервера. Пришлите весь текст.")
    elif any(ok for ok, _, _ in passed.values()):
        print("ЕСТЬ ПРИЗНАКИ ПОЛЬЗЫ. Это повод проверять дальше, а не торговать.")
    elif any(p < P_LIMIT for _, p, _ in passed.values()):
        print("ТОРГОВАТЬ НЕЛЬЗЯ: сигналы лучше случайных, но прибыль съедает комиссия.")
    else:
        print("ПОЛЬЗА НЕ ПОДТВЕРЖДЕНА: сигналы не отличаются от случайных.")


class Tee:
    def __init__(self, path):
        self.file = open(path, "w", encoding="utf-8")

    def write(self, text):
        sys.__stdout__.write(text)
        self.file.write(text)

    def flush(self):
        sys.__stdout__.flush()
        self.file.flush()


def main():
    W.mkdir(exist_ok=True)
    print("1/4 Скачиваю код стратегии")
    source = get(STRATEGY_URL)
    if hashlib.sha256(source).hexdigest() != STRATEGY_SHA:
        sys.exit("СТОП: код стратегии не совпал с ожидаемым")
    strategy = load_strategy(source)
    print("2/4 Скачиваю цены PAXG/USDT")
    bars = download()
    (W / "prices.json").write_text(json.dumps(bars))
    gaps = sum(y["t"] - x["t"] != STEP for x, y in zip(bars, bars[1:]))
    print(f"\r  свечей {len(bars)}: {day(bars[0]['t'])} … {day(bars[-1]['t'])}, разрывов {gaps}")
    print("3/4 Считаю сигналы на каждой свече (несколько минут)")
    signals = make_signals(strategy, bars)
    sys.stdout = Tee(W / "report.txt")
    print("4/4 Сверяю с записями сервера")
    control_ok = check_control(bars, signals)
    rows = rows_of(bars, signals)
    with open(W / "signals.csv", "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(["time_utc", "signal", "price", "next_4h_return"])
        out.writerows([day(r["t"]), r["signal"], r["price"], round(r["ret"], 6)] for r in rows)
    report(rows, control_ok)
    print(f"\nФайлы: {W}/report.txt и signals.csv. Пришлите текст от «4/4» до конца.")


if __name__ == "__main__":
    main()
