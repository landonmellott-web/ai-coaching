"""Forex and crypto agents: trend following on daily bars, priced in US dollars, unleveraged.

Positions are held by notional (dollars committed at entry). A forex position can be long or short;
crypto is long only. Each agent trades only while its backtest over the last 2 years made money.
Simulated only: nothing here reaches a broker or exchange.
"""
import datetime as dt, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from market import bars, atr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATS = os.path.join(ROOT, "state", "fxcrypto_stats.json")

FX = {"EURUSD=X": "EUR/USD", "GBPUSD=X": "GBP/USD", "AUDUSD=X": "AUD/USD", "NZDUSD=X": "NZD/USD",
      "JPY=X": "USD/JPY", "CAD=X": "USD/CAD", "CHF=X": "USD/CHF"}
USD_BASE = {"JPY=X", "CAD=X", "CHF=X"}         # quoted as foreign currency per dollar
CRYPTO = {"BTC-USD": "Bitcoin", "ETH-USD": "Ether", "SOL-USD": "Solana", "XRP-USD": "XRP", "BNB-USD": "BNB",
          "ADA-USD": "Cardano", "DOGE-USD": "Dogecoin", "AVAX-USD": "Avalanche", "LINK-USD": "Chainlink"}
SLIP = {"fx": 0.0002, "crypto": 0.001}         # 2 basis points on currencies, 10 on crypto, against us on every fill
ENTRY_DAYS, EXIT_DAYS, SMA_DAYS, STOP_ATR = 20, 10, 100, 2.0
MIN_TRADES = 30

AGENTS = {
    "forex": {"name": "Forex agent", "platform": "Paper account D", "cash": 750.0, "kind": "fx", "universe": FX,
              "about": "Trend following on 7 major currency pairs, long or short: enters on a 20-day closing high or low on the right side of the 100-day average, stop 2 ATR away, exits on a 10-day reversal.",
              "max_positions": 2, "max_position": 0.5, "shorts": True, "time_stop": None},
    "crypto": {"name": "Crypto agent", "platform": "Paper account E", "cash": 750.0, "kind": "crypto", "universe": CRYPTO,
               "about": "Trend following on 9 large cryptocurrencies, long only: buys a 20-day closing high above the 100-day average, stop 2 ATR away, exits on a 10-day low.",
               "max_positions": 3, "max_position": 0.35, "shorts": False, "time_stop": None},
}


def name(sym):
    return FX.get(sym) or CRYPTO.get(sym) or sym


def completed(sym, rng="1y"):
    """Daily bars without the current UTC day, which is still trading."""
    b = bars(sym, rng)
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    return [x for x in b if x["date"] < today]


def ret(sym, entry, price, side):
    """Dollar return per dollar of notional."""
    r = (1 - entry / price) if sym in USD_BASE else (price / entry - 1)
    return side * r


def value(sym, p, price):
    return p["notional"] * (1 + ret(sym, p["entry"], price, p["side"]))


def signal(b, shorts):
    """Entry signal at the last bar: (side, stop) or None."""
    if len(b) < SMA_DAYS + 5: return None
    c = [x["close"] for x in b]
    a = atr(b)
    sma = sum(c[-SMA_DAYS:]) / SMA_DAYS
    hi, lo = max(c[-ENTRY_DAYS - 1:-1]), min(c[-ENTRY_DAYS - 1:-1])
    if c[-1] > hi and c[-1] > sma:
        return 1, c[-1] - STOP_ATR * a
    if shorts and c[-1] < lo and c[-1] < sma:
        return -1, c[-1] + STOP_ATR * a
    return None


def exit_signal(b, side):
    c = [x["close"] for x in b]
    if len(c) < EXIT_DAYS + 1: return False
    return c[-1] < min(c[-EXIT_DAYS - 1:-1]) if side > 0 else c[-1] > max(c[-EXIT_DAYS - 1:-1])


# ---------- backtest ----------

def backtest_symbol(sym, b, kind, shorts):
    out, i = [], SMA_DAYS + 20
    slip = SLIP[kind]
    while i < len(b) - 1:
        sig = signal(b[: i + 1], shorts)
        if not sig:
            i += 1; continue
        side, stop = sig
        entry = b[i + 1]["open"] * (1 + side * slip)
        risk = abs(entry - stop)
        if risk <= 0 or (side > 0 and entry <= stop) or (side < 0 and entry >= stop):
            i += 1; continue
        j, exit_px = i + 1, None
        while j < len(b):
            x = b[j]
            if side > 0 and x["low"] <= stop: exit_px = min(x["open"], stop); break
            if side < 0 and x["high"] >= stop: exit_px = max(x["open"], stop); break
            if j > i + 1 and exit_signal(b[: j + 1], side) and j + 1 < len(b):
                exit_px = b[j + 1]["open"]; j += 1; break
            j += 1
        if exit_px is None:
            break
        exit_px *= (1 - side * slip)
        out.append({"date": b[i]["date"], "symbol": sym, "side": side, "r": round(side * (exit_px - entry) / risk, 3),
                    "ret": ret(sym, entry, exit_px, side)})
        i = j + 1
    return out


def _stats(rs):
    if not rs: return {"n": 0}
    s = sorted(rs)
    return {"n": len(rs), "win_rate": round(100 * sum(1 for r in rs if r > 0) / len(rs), 1), "avg_r": round(sum(rs) / len(rs), 3),
            "worst_r": round(s[0], 2), "best_r": round(s[-1], 2), "p5_r": round(s[int(len(s) * 0.05)], 2)}


def run_backtest():
    out = {}
    for key, a in AGENTS.items():
        syms = list(a["universe"])
        with ThreadPoolExecutor(6) as ex:
            data = dict(zip(syms, ex.map(lambda s: completed(s, "5y"), syms)))
        trades = [t for s in syms if len(data[s]) > 300 for t in backtest_symbol(s, data[s], a["kind"], a["shorts"])]
        last = max(b[-1]["date"] for b in data.values() if b)
        since = (dt.date.fromisoformat(last) - dt.timedelta(days=730)).isoformat()
        recent = [t for t in trades if t["date"] >= since]
        out[key] = {"period": f"{min(b[0]['date'] for b in data.values() if b)} to {last}", "since": since,
                    "all": _stats([t["r"] for t in trades]), "recent_2y": _stats([t["r"] for t in recent]),
                    "recent_2y_long": _stats([t["r"] for t in recent if t["side"] > 0]),
                    "recent_2y_short": _stats([t["r"] for t in recent if t["side"] < 0]),
                    "by_symbol": {s: _stats([t["r"] for t in recent if t["symbol"] == s]) for s in syms}}
    json.dump(out, open(STATS, "w"), indent=1)
    return out


def load_stats(max_age_days=7):
    if not os.path.exists(STATS) or time.time() - os.path.getmtime(STATS) > max_age_days * 86400:
        return run_backtest()
    return json.load(open(STATS))


def gate(stats, key):
    r = stats[key]["recent_2y"]
    ok = r["n"] >= MIN_TRADES and r["avg_r"] > 0
    return {"ok": ok, "label": "last 2 years", "stats": r,
            "detail": f"{r['n']} backtest trades in the last 2 years: {r.get('win_rate')}% won, average {r.get('avg_r', 0):+.3f}R per trade"
                      + ("" if ok else " — not profitable, so this agent is not trading")}


# ---------- daily step ----------

def step(L, log, news_flags, risk_pct, total_equity_fn):
    """Process fills and exits for the forex and crypto accounts, then look for new trades. Returns (prices, checks, gates)."""
    stats = load_stats()
    prices, checks, gates = {}, [], {}
    for key, a in AGENTS.items():
        acct = L["accounts"][key]
        syms = list(a["universe"])
        with ThreadPoolExecutor(6) as ex:
            data = dict(zip(syms, ex.map(completed, syms)))
        data = {s: b for s, b in data.items() if b}
        prices.update({s: b[-1]["close"] for s, b in data.items()})
        last = max(b[-1]["date"] for b in data.values())
        dates = sorted({x["date"] for b in data.values() for x in b if acct.get("last_bar") and x["date"] > acct["last_bar"]})
        for d in dates:
            _process_day(L, log, key, acct, data, d)
        acct["last_bar"] = last

        g = gate(stats, key)
        gates[key] = g
        if not g["ok"] or acct.get("halted"):
            continue
        eq = sum(value(s, p, prices.get(s, p["entry"])) for s, p in acct["positions"].items()) + acct["cash"]
        held = set(acct["positions"]) | {o["symbol"] for o in acct["orders"]}
        slots = a["max_positions"] - len(held)
        budget = acct["cash"] - sum(o["notional"] for o in acct["orders"])
        for sym in syms:
            if slots <= 0 or sym in held or sym not in data:
                continue
            sig = signal(data[sym], a["shorts"])
            if not sig:
                continue
            side, stop = sig
            entry = data[sym][-1]["close"]
            dist = abs(entry - stop) / entry                         # fraction of notional lost at the stop
            notional = round(min(eq * risk_pct / dist, eq * a["max_position"], budget), 2)
            risk = round(notional * dist, 2)
            st = g["stats"]
            sym_rec = stats[key]["by_symbol"].get(sym, {"n": 0})
            items = [
                ("Setup track record", g["ok"], g["detail"]),
                ("Size", notional >= 25, f"${notional:,.2f} {'long' if side > 0 else 'short'}, risking ${risk:,.2f} to the stop" if notional >= 25 else "less than $25 of room left"),
                ("This market's own record", sym_rec["n"] < 3 or sym_rec.get("avg_r", 0) > -0.5,
                 f"{sym_rec['n']} trades in {name(sym)} in the last 2 years" + (f", average {sym_rec['avg_r']:+.2f}R" if sym_rec["n"] else "")),
                ("Total risk if every stop hits", True, "checked across all agents below"),
                ("News", sym not in news_flags, news_flags.get(sym, "no red-flag headlines in the last 3 days")),
            ]
            open_risk = sum(p["risk_usd"] for ac in L["accounts"].values() for p in ac["positions"].values())
            tot = total_equity_fn()
            items[3] = ("Total risk if every stop hits", open_risk + risk <= 0.06 * tot,
                        f"${open_risk + risk:,.2f} of ${tot:,.2f} combined equity; the limit is 6%")
            failed = [n for n, ok, _ in items if not ok]
            rec = {"id": f"{key}-{sym}", "agent": a["name"], "symbol": name(sym), "setup": "trend " + ("long" if side > 0 else "short"),
                   "decision": "Approved" if not failed else "Blocked", "blocked_by": ", ".join(failed),
                   "shares": None, "entry": round(entry, 5), "stop": round(stop, 5), "target": None,
                   "if_target": None, "if_stop": -risk, "if_bad_gap": round(st.get("p5_r", -1.1) * risk, 2),
                   "if_worst": round(st.get("worst_r", -2) * risk, 2), "expected": round(st.get("avg_r", 0) * risk, 2),
                   "track_record": f"{st.get('win_rate')}% win, {st.get('avg_r', 0):+.3f}R avg ({st.get('n')} trades, last 2 years)",
                   "checks_passed": f"{len(items) - len(failed)} of {len(items)}",
                   "checks": [{"name": n, "result": "Pass" if ok else "Fail", "detail": d} for n, ok, d in items]}
            checks.append(rec)
            if failed:
                log(L, f"{a['name']}: BLOCKED {name(sym)} by pre-trade checks — {rec['blocked_by']}")
                continue
            acct["orders"].append({"symbol": sym, "side": side, "notional": notional, "stop": round(stop, 6), "target": None,
                                   "setup": rec["setup"], "placed": last, "limit_ref": entry, "shares": notional,
                                   "why": f"closed at a 20-day {'high' if side > 0 else 'low'} on the {'upper' if side > 0 else 'lower'} side of its 100-day average"})
            budget -= notional; slots -= 1
            log(L, f"{a['name']}: ORDER {'buy' if side > 0 else 'sell short'} ${notional:,.2f} of {name(sym)} at the next open (signal {entry:.5g}, stop {stop:.5g}) — passed all pre-trade checks")
    return prices, checks, gates


def _process_day(L, log, key, acct, data, date):
    a = AGENTS[key]; slip = SLIP[a["kind"]]
    for o in list(acct["orders"]):
        b = next((x for x in data.get(o["symbol"], []) if x["date"] == date), None)
        if not b: continue
        acct["orders"].remove(o)
        side = o["side"]
        fill = b["open"] * (1 + side * slip)
        if (side > 0 and fill <= o["stop"]) or (side < 0 and fill >= o["stop"]):
            log(L, f"{a['name']}: cancelled {name(o['symbol'])}, it opened past the stop"); continue
        notional = min(o["notional"], acct["cash"])
        acct["cash"] -= notional
        acct["positions"][o["symbol"]] = {"side": side, "notional": round(notional, 2), "entry": fill, "stop": o["stop"], "target": None,
                                          "date_in": date, "setup": o["setup"], "days": 0, "shares": round(notional / fill, 6),
                                          "risk_usd": round(notional * abs(fill - o["stop"]) / fill, 2)}
        log(L, f"{a['name']}: {'BOUGHT' if side > 0 else 'SOLD SHORT'} ${notional:,.2f} of {name(o['symbol'])} at {fill:.5g} (stop {o['stop']:.5g})")
    for sym, p in list(acct["positions"].items()):
        hist = [x for x in data.get(sym, []) if x["date"] <= date]
        if not hist or hist[-1]["date"] != date: continue
        b = hist[-1]
        if p["date_in"] != date: p["days"] += 1
        side = p["side"]
        if (side > 0 and b["low"] <= p["stop"]) or (side < 0 and b["high"] >= p["stop"]):
            px = min(b["open"], p["stop"]) if side > 0 else max(b["open"], p["stop"])
            _close(L, log, key, acct, sym, px, date, "stop")
        elif p["date_in"] != date and exit_signal(hist, side):
            _close(L, log, key, acct, sym, b["close"], date, f"{EXIT_DAYS}-day reversal")


def _close(L, log, key, acct, sym, px, date, reason):
    a = AGENTS[key]
    p = acct["positions"].pop(sym)
    px = px * (1 - p["side"] * SLIP[a["kind"]])
    val = value(sym, p, px)
    acct["cash"] += val
    pnl = round(val - p["notional"], 2)
    acct["trades"].append({**p, "symbol": name(sym), "date_out": date, "exit": round(px, 6), "pnl": pnl,
                           "r": round(pnl / (p["risk_usd"] or 1), 2), "reason": reason})
    log(L, f"{a['name']}: CLOSED {name(sym)} at {px:.5g} ({reason}), P/L ${pnl:+.2f}")


if __name__ == "__main__":
    s = run_backtest()
    for k, v in s.items():
        print(k, v["period"]); print("  all", v["all"]); print("  last 2y", v["recent_2y"])
        print("  last 2y long", v["recent_2y_long"]); print("  last 2y short", v["recent_2y_short"])
