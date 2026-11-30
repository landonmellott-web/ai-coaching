"""Pre-trade checks. Every order an agent wants to place is run through these first; it is placed only if all pass.

Two layers, modeled on TradingAgents' analyst-debate-risk flow:
  1. A gate per setup: the setup must have made money in the backtest over the last 2 years,
     in the same kind of market as today (SPY above or below its 50-day average).
  2. A review per order: every outcome priced in dollars (target, stop, a bad gap, the worst case on record),
     plus risk checks on the stop, earnings, overlap, sector concentration, correlation and total risk.
"""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
STATS = os.path.join(os.path.dirname(HERE), "state", "setup_stats.json")
MIN_TRADES = 50               # fewer backtest trades than this is too little evidence either way
MAX_PER_SECTOR = 2            # positions in one sector, across all agents
MAX_CORRELATION = 0.85        # 60-day daily-return correlation with anything already held
MAX_TOTAL_RISK = 0.06         # all open risk, if every stop is hit, as a share of combined equity
MAX_BAD_GAP_LOSS = 0.03       # a worst-5% outcome on this one trade, as a share of combined equity
MIN_STOP_ATR = 1.0            # a stop closer than one day's average range is mostly noise


def load_stats(log=print, max_age_days=7):
    """Backtest results, rerun when older than a week so the 2-year window keeps moving."""
    if not os.path.exists(STATS) or time.time() - os.path.getmtime(STATS) > max_age_days * 86400:
        log("Pre-trade checks: refreshing the 5-year backtest")
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "backtest.py")], check=True, capture_output=True)
    return json.load(open(STATS))


def setup_gate(stats, setup, weak_market):
    s = stats["setups"][setup]
    regime = "recent_2y_spy_below_50d" if weak_market else "recent_2y"
    r = s[regime] if s[regime]["n"] >= MIN_TRADES else s["recent_2y"]
    label = "last 2 years with SPY below its 50-day average" if r is s[regime] and weak_market else "last 2 years"
    ok = r["n"] >= MIN_TRADES and r["avg_r"] > 0
    return {"ok": ok, "label": label, "stats": r,
            "detail": f"{r['n']} backtest trades in the {label}: {r['win_rate']}% won, average {r['avg_r']:+.3f}R per trade"
                      + ("" if ok else " — not profitable, so this setup is not trading")}


def sector_gate(stats):
    s, b = stats["sector_rotation_recent_2y"]["strategy"], stats["sector_rotation_recent_2y"]["spy_buy_and_hold"]
    ok = s["cagr_pct"] > b["cagr_pct"]
    return {"ok": ok, "label": "last 2 years",
            "detail": f"rotation {s['cagr_pct']}%/yr vs SPY buy-and-hold {b['cagr_pct']}%/yr over the last 2 years"
                      + ("" if ok else " — rotation lost to SPY, so this account holds SPY as the benchmark instead")}


def _returns(b, n=60):
    c = [x["close"] for x in b[-(n + 1):]]
    return [y / x - 1 for x, y in zip(c, c[1:])]


def _corr(a, b):
    n = min(len(a), len(b))
    a, b = a[-n:], b[-n:]
    if n < 20: return 0.0
    ma, mb = sum(a) / n, sum(b) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    va, vb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    return cov / (va * vb) ** 0.5 if va and vb else 0.0


def review(agent, key, sym, setup, entry, stop, target, shares, gate, stats, data, book, earnings, cutoff,
           total_equity, open_risk, atr_now, why, news=None):
    from universe import SECTOR_OF, SECTOR_ETFS
    sector = SECTOR_OF.get(sym) or SECTOR_ETFS.get(sym, "Market")
    risk = round(shares * (entry - stop), 2)
    st = gate.get("stats") or {}
    p5, worst, avg = st.get("p5_r", -1.1), st.get("worst_r", -3.0), st.get("avg_r", 0.0)
    checks = []

    def check(name, ok, detail):
        checks.append({"name": name, "result": "Pass" if ok else "Fail", "detail": detail})

    check("Setup track record", gate["ok"], gate["detail"])
    check("Size", shares >= 1, f"{shares} shares at ${entry:.2f} = ${shares * entry:,.2f}, risking ${risk:,.2f} to the stop"
          if shares >= 1 else f"one share at ${entry:.2f} is more than the account's risk or size limits allow")
    if stop:
        dist = entry - stop
        check("Stop vs daily noise", atr_now is None or dist >= MIN_STOP_ATR * atr_now,
              f"stop is ${dist:.2f} away; an average day moves ${atr_now:.2f} (ATR 14)" if atr_now else "no ATR")
    ok_e = earnings is None or (earnings != "unknown" and earnings > cutoff)
    check("Earnings", ok_e, "no report scheduled in the next 2 weeks" if earnings is None else
          (f"reports {earnings}" + ("" if ok_e else ", too soon to hold through") if earnings != "unknown" else "could not confirm the date"))
    check("Not already held", sym not in book, "no agent holds or has ordered it" if sym not in book else "another agent already holds or ordered it")
    same = [s for s in book if (SECTOR_OF.get(s) or SECTOR_ETFS.get(s)) == sector]
    check("Sector concentration", len(same) < MAX_PER_SECTOR,
          f"{len(same)} {sector} position(s) open across all agents; the limit is {MAX_PER_SECTOR}")
    mine = _returns(data[sym])
    cors = sorted(((round(_corr(mine, _returns(data[s])), 2), s) for s in set(book) if s in data and s != sym), reverse=True)
    top = cors[0] if cors else None
    check("Correlation with holdings", not top or top[0] < MAX_CORRELATION,
          f"most correlated holding: {top[1]} at {top[0]} over 60 days" if top else "nothing held yet")
    check("Total risk if every stop hits", open_risk + risk <= MAX_TOTAL_RISK * total_equity,
          f"${open_risk + risk:,.2f} of ${total_equity:,.2f} combined equity ({100 * (open_risk + risk) / total_equity:.1f}%); the limit is {100 * MAX_TOTAL_RISK:.0f}%")
    bad_gap = round(p5 * risk, 2)
    check("A bad gap", -bad_gap <= MAX_BAD_GAP_LOSS * total_equity,
          f"the worst 5% of backtest trades lost {p5}R or more: ${-bad_gap:,.2f} here; the limit is {100 * MAX_BAD_GAP_LOSS:.0f}% of combined equity")

    check("News", not news, news or "no red-flag headlines in the last 3 days")

    failed = [c["name"] for c in checks if c["result"] == "Fail"]
    sid = f"{key}-{sym}"
    return {"id": sid, "agent": agent, "symbol": sym, "setup": setup, "why": why,
            "decision": "Approved" if not failed else "Blocked", "blocked_by": ", ".join(failed),
            "shares": shares, "entry": round(entry, 2), "stop": stop, "target": target,
            "if_target": round(shares * (target - entry), 2) if target else None,
            "if_stop": -risk, "if_bad_gap": bad_gap, "if_worst": round(worst * risk, 2),
            "expected": round(avg * risk, 2),
            "track_record": f"{st.get('win_rate')}% win, {avg:+.3f}R avg ({st.get('n')} trades, {gate['label']})",
            "checks_passed": f"{len(checks) - len(failed)} of {len(checks)}", "checks": checks}
