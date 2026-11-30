"""Backtest the agents' setups on 5 years of daily bars, with the same entry, stop, target and time-stop rules
the live engine uses. Writes state/setup_stats.json, which the pre-trade checks read.

    python3 backtest.py
"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from market import bars, analyze
from universe import STOCKS, SECTOR_OF, SECTOR_ETFS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "state", "setup_stats.json")
SLIPPAGE = 0.03


def simulate(b, i, stop, target, time_stop, breakeven_at_1r=False):
    """Enter at bar i+1's open; walk forward. Returns the R multiple, or None if the entry is skipped."""
    if i + 1 >= len(b):
        return None
    entry = b[i + 1]["open"] + SLIPPAGE
    risk = entry - stop
    if risk <= 0 or entry >= target:
        return None
    s = stop
    for k, x in enumerate(b[i + 1:], start=0):
        if x["low"] <= s:
            return (min(x["open"], s) - SLIPPAGE - entry) / risk if k or x["open"] > s else (x["open"] - SLIPPAGE - entry) / risk
        if x["high"] >= target:
            return (max(x["open"], target) - SLIPPAGE - entry) / risk
        if breakeven_at_1r and x["close"] >= entry + risk:
            s = max(s, entry)
        if k >= time_stop:
            return (x["close"] - SLIPPAGE - entry) / risk
    return None


def breakout_at(b, i):
    if i < 70: return None
    base, last = b[i - 15:i], b[i]
    top, bottom = max(x["high"] for x in base), min(x["low"] for x in base)
    vol50 = sum(x["volume"] for x in b[i - 50:i]) / 50
    closes = [x["close"] for x in b[i - 49:i + 1]]
    if (top - bottom) / bottom > 0.12 or last["close"] <= top or last["volume"] < 1.5 * vol50 or closes[-1] < sum(closes) / 50:
        return None
    return round(min(last["low"], top) * 0.995, 2)


def test_symbol(sym, b, spy_ok):
    out = {"pullback": [], "breakout": []}
    busy_until = {"pullback": -1, "breakout": -1}
    for i in range(210, len(b) - 1):
        if not spy_ok.get(b[i]["date"], True):
            continue
        if i > busy_until["pullback"]:
            a = analyze(sym, b[: i + 1])
            if a and a["setup_a"]:
                stop = round(a["pullback_low5"] * 0.995, 2)
                entry = b[i]["close"]
                r = simulate(b, i, stop, entry + 2 * (entry - stop), 10)
                if r is not None:
                    out["pullback"].append({"date": b[i]["date"], "r": round(r, 3)})
                    busy_until["pullback"] = i + 10
        if i > busy_until["breakout"]:
            stop = breakout_at(b, i)
            if stop:
                entry = b[i]["close"]
                r = simulate(b, i, stop, entry + 2 * (entry - stop), 15, breakeven_at_1r=True)
                if r is not None:
                    out["breakout"].append({"date": b[i]["date"], "r": round(r, 3)})
                    busy_until["breakout"] = i + 15
    return out


def stats(rs):
    if not rs:
        return {"n": 0}
    wins = [r for r in rs if r > 0]
    srt = sorted(rs)
    return {"n": len(rs), "win_rate": round(100 * len(wins) / len(rs), 1), "avg_r": round(sum(rs) / len(rs), 3),
            "best_r": round(srt[-1], 2), "worst_r": round(srt[0], 2), "median_r": round(srt[len(srt) // 2], 2),
            "full_stop_pct": round(100 * sum(1 for r in rs if r <= -0.95) / len(rs), 1),
            "gap_through_stop_pct": round(100 * sum(1 for r in rs if r < -1.05) / len(rs), 1),
            "p5_r": round(srt[int(len(srt) * 0.05)], 2), "p95_r": round(srt[int(len(srt) * 0.95)], 2)}


def sector_rotation(etf_bars, spy, since=None):
    """Weekly: hold the top 3 sector ETFs by 3-month return that are above a rising 50-day average."""
    dates = [x["date"] for x in spy]
    idx = {s: {x["date"]: n for n, x in enumerate(b)} for s, b in etf_bars.items()}
    weekly = []
    for n in range(210, len(dates) - 5, 5):
        d, d2 = dates[n], dates[n + 5]
        ranked = []
        for s, b in etf_bars.items():
            i = idx[s].get(d)
            if i is None or i < 70: continue
            c = [x["close"] for x in b[: i + 1]]
            s50, s50p = sum(c[-50:]) / 50, sum(c[-60:-10]) / 50
            if c[-1] > s50 > s50p:
                ranked.append((c[-1] / c[-64] - 1, s))
        picks = [s for _, s in sorted(ranked, reverse=True)[:3]]
        if not picks:
            weekly.append({"date": d, "ret": 0.0, "spy": spy[n + 5]["open"] / spy[n + 1]["open"] - 1}); continue
        rets = []
        for s in picks:
            i, j = idx[s].get(dates[n + 1]), idx[s].get(d2)
            if i is not None and j is not None:
                rets.append(etf_bars[s][j]["open"] / etf_bars[s][i]["open"] - 1)
        weekly.append({"date": d, "ret": sum(rets) / len(rets) if rets else 0.0, "spy": spy[n + 5]["open"] / spy[n + 1]["open"] - 1})
    if since:
        weekly = [w for w in weekly if w["date"] >= since]
    def summary(key):
        eq, peak, mdd = 1.0, 1.0, 0.0
        for w in weekly:
            eq *= 1 + w[key]; peak = max(peak, eq); mdd = min(mdd, eq / peak - 1)
        yrs = len(weekly) / 52
        return {"total_return_pct": round(100 * (eq - 1), 1), "cagr_pct": round(100 * (eq ** (1 / yrs) - 1), 1) if yrs else None,
                "max_drawdown_pct": round(100 * mdd, 1), "weeks": len(weekly),
                "weekly_win_rate": round(100 * sum(1 for w in weekly if w[key] > 0) / len(weekly), 1)}
    return {"strategy": summary("ret"), "spy_buy_and_hold": summary("spy")}


def main():
    syms = ["SPY"] + list(SECTOR_ETFS) + list(SECTOR_OF)
    with ThreadPoolExecutor(8) as ex:
        data = dict(zip(syms, ex.map(lambda s: bars(s, "5y"), syms)))
    data = {s: b for s, b in data.items() if len(b) > 300}
    spy = data["SPY"]
    c = [x["close"] for x in spy]
    spy_ok = {spy[i]["date"]: c[i] > sum(c[i - 49:i + 1]) / 50 for i in range(50, len(spy))}
    all_trades = {"pullback": [], "breakout": []}
    by_symbol = {}
    with ThreadPoolExecutor(4) as ex:
        res = dict(zip([s for s in SECTOR_OF if s in data], ex.map(lambda s: test_symbol(s, data[s], {}), [s for s in SECTOR_OF if s in data])))
    for s, r in res.items():
        by_symbol[s] = {k: stats([t["r"] for t in v]) for k, v in r.items()}
        for k, v in r.items():
            all_trades[k] += [{**t, "symbol": s, "spy_above_50d": spy_ok.get(t["date"], True)} for t in v]
    import datetime as dt
    since = (dt.date.fromisoformat(spy[-1]["date"]) - dt.timedelta(days=730)).isoformat()
    setups = {}
    for k, v in all_trades.items():
        setups[k] = {"all": stats([t["r"] for t in v]),
                     "recent_2y": stats([t["r"] for t in v if t["date"] >= since]),
                     "recent_2y_spy_below_50d": stats([t["r"] for t in v if t["date"] >= since and not t["spy_above_50d"]]),
                     "spy_above_50d": stats([t["r"] for t in v if t["spy_above_50d"]]),
                     "spy_below_50d": stats([t["r"] for t in v if not t["spy_above_50d"]]),
                     "by_sector": {sec: stats([t["r"] for t in v if SECTOR_OF[t["symbol"]] == sec]) for sec in STOCKS}}
    out = {"period": f"{spy[0]['date']} to {spy[-1]['date']}", "symbols": len(res), "setups": setups,
           "recent_since": since,
           "sector_rotation": sector_rotation({s: data[s] for s in SECTOR_ETFS if s in data}, spy),
           "sector_rotation_recent_2y": sector_rotation({s: data[s] for s in SECTOR_ETFS if s in data}, spy, since),
           "by_symbol": by_symbol}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    print("period", out["period"], "symbols", out["symbols"])
    for k, v in setups.items():
        print(k, "all", v["all"]); print("   last 2y", v["recent_2y"]); print("   last 2y, SPY below 50d", v["recent_2y_spy_below_50d"])
    print("sector rotation, last 2y", out["sector_rotation_recent_2y"])


if __name__ == "__main__":
    main()
