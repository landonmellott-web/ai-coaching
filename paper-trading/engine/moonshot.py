"""Moonshot test: the all-in, leveraged way someone would chase $50 -> $50,000 in 7 days, run on paper beside the desk
so the odds can be seen instead of argued about. It is an experiment, not a strategy: no gate, no checks.

Rule: every day at the open, put the whole account into the coin with the best 7-day return, at LEVERAGE times,
and close it at that day's close. If a day's low would cost the whole margin, the position is liquidated and the
account is at $0. Fees: 0.1% each way on the leveraged amount.

    python3 moonshot.py     # rerun the 10,000-path simulation
"""
import datetime as dt, json, os, random, sys, time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxcrypto as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIM = os.path.join(ROOT, "state", "moonshot_sim.json")
START, GOAL, DAYS = 50.0, 50000.0, 7
LEVERAGE = 10
FEE = 0.001
LIQUIDATE_AT = 0.9           # an exchange liquidates before the whole margin is gone


def day_return(o, lo, c, lev):
    if (lo / o - 1) * lev <= -LIQUIDATE_AT:
        return -1.0
    return max(-1.0, lev * (c / o - 1) - 2 * FEE * lev)


def history(rng="5y"):
    syms = list(F.CRYPTO)
    with ThreadPoolExecutor(6) as ex:
        data = dict(zip(syms, ex.map(lambda s: F.completed(s, rng), syms)))
    return {s: {x["date"]: x for x in b} for s, b in data.items() if b}, data


def pick(data_idx, data_list, date):
    """The coin with the best 7-day return as of the close before `date`."""
    best = None
    for s, b in data_list.items():
        closes = [x for x in b if x["date"] < date][-8:]
        if len(closes) < 8: continue
        r = closes[-1]["close"] / closes[0]["close"] - 1
        if best is None or r > best[0]:
            best = (r, s)
    return best


def daily_series(lev):
    idx, data = history()
    dates = sorted({d for b in idx.values() for d in b})[10:]
    out = []
    for d in dates:
        p = pick(idx, data, d)
        if not p or d not in idx[p[1]]: continue
        x = idx[p[1]][d]
        out.append((d, day_return(x["open"], x["low"], x["close"], lev)))
    return out


def simulate(paths=10000, seed=7):
    random.seed(seed)
    results = []
    for lev in (1, 3, 10, 25):
        series = daily_series(lev)
        rets = [r for _, r in series]
        def run(seq):
            eq = START
            for r in seq:
                eq *= 1 + r
                if eq <= 0.01: return 0.0
            return eq
        boot = sorted(run(random.choices(rets, k=DAYS)) for _ in range(paths))
        hist = [run(rets[i:i + DAYS]) for i in range(len(rets) - DAYS)]
        n = len(boot)
        results.append({"leverage": f"{lev}x", "paths": n, "historical_windows": len(hist),
                        "p_goal": round(100 * sum(1 for e in boot if e >= GOAL) / n, 3),
                        "p_double": round(100 * sum(1 for e in boot if e >= 2 * START) / n, 1),
                        "p_wiped": round(100 * sum(1 for e in boot if e <= 0.05 * START) / n, 1),
                        "median_end": round(boot[n // 2], 2), "best_end": round(boot[-1], 2),
                        "hist_p_goal": round(100 * sum(1 for e in hist if e >= GOAL) / len(hist), 3),
                        "hist_p_wiped": round(100 * sum(1 for e in hist if e <= 0.05 * START) / len(hist), 1),
                        "hist_best_end": round(max(hist), 2)})
    out = {"made": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"), "period": f"{series[0][0]} to {series[-1][0]}", "results": results}
    json.dump(out, open(SIM, "w"), indent=1)
    return out


def load_sim(max_age_days=7):
    if not os.path.exists(SIM) or time.time() - os.path.getmtime(SIM) > max_age_days * 86400:
        return simulate()
    return json.load(open(SIM))


def step(L, log):
    """Advance the paper moonshot account through every completed crypto day since its last run."""
    m = L.setdefault("moonshot", {"start": START, "equity": START, "status": "Running", "history": [], "days": [], "last_bar": None,
                                  "started": None})
    idx, data = history("3mo")
    last = max(max(b) for b in idx.values())
    if m["last_bar"] is None:
        m["last_bar"] = last
        from zoneinfo import ZoneInfo
        m["started"] = (dt.datetime.now(ZoneInfo("America/New_York")).date() + dt.timedelta(days=1)).isoformat()
        m["history"].append({"date": last, "equity": START})
    dates = sorted({d for b in idx.values() for d in b if d > m["last_bar"]})
    for d in dates:
        if m["status"] != "Running": break
        if d < m["started"]:
            m["last_bar"] = d; continue
        p = pick(idx, data, d)
        if not p or d not in idx[p[1]]: continue
        x = idx[p[1]][d]
        r = day_return(x["open"], x["low"], x["close"], LEVERAGE)
        before = m["equity"]
        m["equity"] = round(max(0.0, before * (1 + r)), 2)
        m["days"].append({"date": d, "coin": F.CRYPTO[p[1]], "open": x["open"], "close": x["close"], "low": x["low"],
                          "move_pct": round(100 * (x["close"] / x["open"] - 1), 2), "result_pct": round(100 * r, 1),
                          "equity": m["equity"], "liquidated": r <= -1.0})
        m["history"].append({"date": d, "equity": m["equity"]})
        log(L, f"Moonshot: {F.CRYPTO[p[1]]} at {LEVERAGE}x, coin moved {100 * (x['close'] / x['open'] - 1):+.1f}%, account ${before:,.2f} -> ${m['equity']:,.2f}"
               + (" — LIQUIDATED" if r <= -1.0 else ""))
        if m["equity"] <= 0.05 * START:
            m["status"] = "Wiped out"
        elif m["equity"] >= GOAL:
            m["status"] = "Reached $50,000"
        if d >= (dt.date.fromisoformat(m["started"]) + dt.timedelta(days=DAYS - 1)).isoformat() and m["status"] == "Running":
            m["status"] = "7 days done"
        m["last_bar"] = d
    m["last_bar"] = max(m["last_bar"], last)
    nxt = pick(idx, data, (dt.date.fromisoformat(last) + dt.timedelta(days=1)).isoformat())
    m["next_pick"] = F.CRYPTO[nxt[1]] + f" (7-day return {100 * nxt[0]:+.1f}%)" if nxt else ""
    return m


if __name__ == "__main__":
    s = simulate()
    print(s["period"])
    for r in s["results"]: print(r)
