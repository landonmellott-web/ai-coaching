#!/usr/bin/env python3
"""Stock Desk technical scanner.

Pulls daily price history (Yahoo Finance public chart endpoint, no API key)
and flags setups that often show up *before* big moves:

  - Unusual volume   : today's volume vs its 20-day average (RVOL)
  - Breakout         : close above the prior 20-day high
  - Squeeze          : Bollinger Band width in the bottom 10% of the last 120 days
  - Oversold bounce  : RSI(14) under 35 and turning up
  - Near 52w low     : within 10% of the 52-week low (value hunt / falling knife)
  - Trend            : position vs 20/50/200-day moving averages

None of these predict the future. They tell you where to look.

Usage:
  python3 stock-desk/scanner/scan.py                 # scans stock-desk/watchlist.md
  python3 stock-desk/scanner/scan.py NVDA PLTR SOFI  # scans given tickers
  python3 stock-desk/scanner/scan.py --demo          # synthetic data, no network
  python3 stock-desk/scanner/scan.py --json          # machine-readable output
"""
from __future__ import annotations

import json
import math
import re
import sys
import urllib.request
from dataclasses import dataclass, asdict, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WATCHLIST = ROOT / "watchlist.md"
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=1y&interval=1d"


# ---------- data ----------

def fetch(ticker: str) -> dict:
    req = urllib.request.Request(YAHOO.format(t=ticker), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    res = data["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    rows = [
        (c, h, l, v)
        for c, h, l, v in zip(q["close"], q["high"], q["low"], q["volume"])
        if None not in (c, h, l, v)
    ]
    return {
        "close": [r[0] for r in rows],
        "high": [r[1] for r in rows],
        "low": [r[2] for r in rows],
        "volume": [r[3] for r in rows],
    }


def demo_series(seed: int, kind: str) -> dict:
    """Deterministic fake data so the scanner can be tested offline."""
    import random

    rnd = random.Random(seed)
    price, vol = 20.0, 1_000_000
    close, high, low, volume = [], [], [], []
    for i in range(252):
        drift = 0.0
        noise = 0.02
        if kind == "breakout" and i > 230:
            noise = 0.004 if i < 250 else noise
            drift = 0.06 if i == 251 else 0.0
        if kind == "downtrend":
            drift = -0.004
        if kind == "squeeze" and i > 190:
            noise = max(0.002, 0.02 * (1 - (i - 190) / 55))
        price *= 1 + drift + rnd.gauss(0, noise)
        v = vol * rnd.uniform(0.7, 1.3)
        if kind == "breakout" and i == 251:
            v *= 4
        close.append(price)
        high.append(price * 1.01)
        low.append(price * 0.99)
        volume.append(v)
    if kind == "downtrend":  # small bounce on the last day
        close[-1] = close[-2] * 1.02
    return {"close": close, "high": high, "low": low, "volume": volume}


# ---------- indicators ----------

def sma(xs, n):
    return sum(xs[-n:]) / n if len(xs) >= n else None


def rsi(closes, n=14):
    if len(closes) < n + 2:
        return None, None
    gains, losses = [], []
    for a, b in zip(closes[:-1], closes[1:]):
        d = b - a
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    ag = sum(gains[:n]) / n
    al = sum(losses[:n]) / n
    series = []
    for g, l in zip(gains[n:], losses[n:]):
        ag = (ag * (n - 1) + g) / n
        al = (al * (n - 1) + l) / n
        series.append(100.0 if al == 0 else 100 - 100 / (1 + ag / al))
    return series[-1], series[-2]


def bb_width(closes, n=20):
    out = []
    for i in range(n, len(closes) + 1):
        w = closes[i - n:i]
        m = sum(w) / n
        sd = math.sqrt(sum((x - m) ** 2 for x in w) / n)
        out.append(4 * sd / m if m else 0)
    return out


@dataclass
class Result:
    ticker: str
    price: float
    chg_1d: float
    chg_1m: float
    rvol: float
    rsi: float | None
    off_high: float
    off_low: float
    trend: str
    signals: list = field(default_factory=list)
    score: int = 0


def analyze(ticker: str, d: dict) -> Result:
    c, h, l, v = d["close"], d["high"], d["low"], d["volume"]
    if len(c) < 60:
        raise ValueError("not enough history")
    price = c[-1]
    avg_vol = sum(v[-21:-1]) / 20
    rvol = v[-1] / avg_vol if avg_vol else 0
    r_now, r_prev = rsi(c)
    hi52, lo52 = max(h[-252:]), min(l[-252:])
    s20, s50, s200 = sma(c, 20), sma(c, 50), sma(c, 200)

    above = [n for n, s in (("20", s20), ("50", s50), ("200", s200)) if s and price > s]
    trend = "uptrend" if len(above) == 3 else "downtrend" if not above else f"mixed (>{'/'.join(above)}d)"

    res = Result(
        ticker=ticker.upper(),
        price=round(price, 2),
        chg_1d=round((c[-1] / c[-2] - 1) * 100, 1),
        chg_1m=round((c[-1] / c[-22] - 1) * 100, 1),
        rvol=round(rvol, 1),
        rsi=round(r_now, 0) if r_now is not None else None,
        off_high=round((price / hi52 - 1) * 100, 1),
        off_low=round((price / lo52 - 1) * 100, 1),
        trend=trend,
    )

    def flag(name, pts):
        res.signals.append(name)
        res.score += pts

    if rvol >= 3:
        flag(f"UNUSUAL VOLUME {rvol:.1f}x", 3)
    elif rvol >= 2:
        flag(f"heavy volume {rvol:.1f}x", 2)
    if price > max(h[-21:-1]):
        flag("20d breakout", 2)
    widths = bb_width(c)
    recent = widths[-120:]
    if len(recent) >= 60 and widths[-1] <= sorted(recent)[len(recent) // 10]:
        flag("squeeze (coiled)", 2)
    if r_now is not None and r_now < 35 and r_now > r_prev:
        flag("oversold + turning up", 1)
    if r_now is not None and r_now > 75:
        flag("overbought (chase risk)", -1)
    if res.off_low <= 10:
        flag("near 52w low", 1)
    if trend == "uptrend":
        res.score += 1
    return res


# ---------- io ----------

def read_watchlist() -> list[str]:
    if not WATCHLIST.exists():
        return []
    tickers = []
    for line in WATCHLIST.read_text().splitlines():
        m = re.match(r"^\s*[-*]\s*\$?([A-Z][A-Z.\-]{0,6})\b", line)
        if m:
            tickers.append(m.group(1))
    return list(dict.fromkeys(tickers))


def table(results: list[Result]) -> str:
    head = "| Ticker | Price | 1d % | 1m % | RVOL | RSI | vs 52w high | vs 52w low | Trend | Signals | Score |"
    sep = "|" + "---|" * 11
    lines = [head, sep]
    for r in results:
        lines.append(
            f"| {r.ticker} | {r.price} | {r.chg_1d:+} | {r.chg_1m:+} | {r.rvol} | {r.rsi} | "
            f"{r.off_high:+}% | {r.off_low:+}% | {r.trend} | {', '.join(r.signals) or '-'} | {r.score} |"
        )
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    demo = "--demo" in argv
    tickers = [a.upper() for a in argv if not a.startswith("--")]

    results, errors = [], []
    if demo:
        for i, kind in enumerate(["breakout", "downtrend", "squeeze", "random"]):
            results.append(analyze(f"DEMO_{kind.upper()}", demo_series(i, kind)))
    else:
        tickers = tickers or read_watchlist()
        if not tickers:
            print("No tickers. Add some to stock-desk/watchlist.md or pass them as arguments.")
            return 1
        for t in tickers:
            try:
                results.append(analyze(t, fetch(t)))
            except Exception as e:  # network blocked, bad ticker, etc.
                errors.append(f"{t}: {e}")

    results.sort(key=lambda r: r.score, reverse=True)
    if as_json:
        print(json.dumps({"results": [asdict(r) for r in results], "errors": errors}, indent=2))
    else:
        if results:
            print(table(results))
        if errors:
            print("\nCould not scan:\n" + "\n".join(f"- {e}" for e in errors))
    return 0 if results else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
