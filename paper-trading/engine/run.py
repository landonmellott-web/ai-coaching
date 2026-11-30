"""Daily paper trading run: fill queued orders, manage stops and targets, find new setups, write the dashboard.

Every account is simulated. Nothing here connects to a brokerage or places a real order.

    python3 run.py            # normal daily run (after the US close)
    python3 run.py --reset    # start every account over at its starting cash
"""
import json, os, sys, time, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from market import bars, analyze, next_earnings, atr, sma
from universe import SECTOR_ETFS, STOCKS, SECTOR_OF
from preflight import load_stats, setup_gate, sector_gate, review
import fxcrypto as FXC
import moonshot as MOON
from news import watch as watch_news

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "state", "ledger.json")
DASHBOARD = os.path.join(ROOT, "state", "dashboard.json")
JOURNAL = os.path.join(ROOT, "journal.csv")
ET = ZoneInfo("America/New_York")
SLIPPAGE = 0.03          # dollars per share, against us on every fill
EARNINGS_DAYS = 14       # no new entries this close to a report

# The stock agents. Each one is its own paper account with its own slice of the desk's starting money.
DESK_START = 50.0        # the desk starts with $50 (Landon's choice); shares are fractional, as most brokers allow
AGENTS = {
    "pullback": {"name": "Pullback agent", "platform": "Paper account A", "cash": 0.30 * DESK_START,
                 "about": "Setup A from the plan: buys a dip to the 20-day average in a stock that is trending up.",
                 "max_positions": 3, "time_stop": 10},
    "breakout": {"name": "Breakout agent", "platform": "Paper account B", "cash": 0.20 * DESK_START,
                 "about": "Setup B from the plan: buys a close above a 3-week tight range on heavy volume.",
                 "max_positions": 3, "time_stop": 15},
    "sector": {"name": "Sector ETF agent", "platform": "Paper account C", "cash": 0.20 * DESK_START,
               "about": "Holds the 3 strongest sector ETFs that are above a rising 50-day average; rechecks every Monday.",
               "max_positions": 3, "time_stop": None},
}
RISK = 0.02              # 2% of the account per trade (Landon's choice)
RISK_WEAK_MARKET = 0.01  # halved while SPY is below its 50-day average, as the plan says
MAX_POSITION = 0.35      # largest single position, share of account equity
WEEKLY_LOSS_LIMIT = 0.06
DRAWDOWN_LIMIT = 0.15
ALL = {**AGENTS, **FXC.AGENTS}   # all five agents, for names and starting cash


def now_et():
    return dt.datetime.now(ET)


def load_ledger(reset=False):
    if os.path.exists(LEDGER) and not reset:
        return json.load(open(LEDGER))
    return {"created": now_et().isoformat(timespec="minutes"), "last_bar": None,
            "accounts": {k: {"cash": a["cash"], "start": a["cash"], "positions": {}, "orders": [],
                             "trades": [], "equity": [], "peak": a["cash"], "halted": None}
                         for k, a in ALL.items()},
            "log": []}


def completed_bars(symbol):
    """A year of daily bars, without today's bar while the session is still open."""
    b = bars(symbol)
    n = now_et()
    if b and b[-1]["date"] == n.strftime("%Y-%m-%d") and (n.hour, n.minute) < (16, 15):
        b = b[:-1]
    return b


def bar_on(b, date):
    return next((x for x in b if x["date"] == date), None)


def pos_value(s, p, price):
    return FXC.value(s, p, price) if "notional" in p else p["shares"] * price


def equity(acct, prices):
    return acct["cash"] + sum(pos_value(s, p, prices.get(s, p["entry"])) for s, p in acct["positions"].items())


def log(L, msg):
    L["log"].append({"time": now_et().isoformat(timespec="minutes"), "msg": msg})
    print(msg)


def close_position(L, key, acct, sym, price, date, reason):
    p = acct["positions"].pop(sym)
    price = round(price - SLIPPAGE, 2)
    acct["cash"] += p["shares"] * price
    pnl = round((price - p["entry"]) * p["shares"], 2)
    risk = p["risk_usd"] or 1
    acct["trades"].append({**p, "symbol": sym, "date_out": date, "exit": price, "pnl": pnl,
                           "r": round(pnl / risk, 2), "reason": reason})
    log(L, f"{AGENTS[key]['name']}: SOLD {p['shares']} {sym} at ${price} ({reason}), P/L ${pnl:+.2f}")


def process_day(L, key, acct, data, date):
    """Fill orders queued before `date` at that day's open, then check stops, targets and time stops."""
    for o in list(acct["orders"]):
        b = bar_on(data.get(o["symbol"], []), date)
        if not b:
            continue
        acct["orders"].remove(o)
        fill = round(b["open"] + SLIPPAGE, 2)
        if (o["stop"] and fill <= o["stop"]) or (o["target"] and fill >= o["target"]):
            log(L, f"{AGENTS[key]['name']}: cancelled {o['symbol']}, it opened at ${b['open']:.2f}, past the stop or target")
            continue
        shares = round(min(o["shares"], acct["cash"] / fill), 4)
        if shares * fill < 1:
            log(L, f"{AGENTS[key]['name']}: cancelled {o['symbol']}, not enough cash")
            continue
        acct["cash"] -= shares * fill
        acct["positions"][o["symbol"]] = {"shares": shares, "entry": fill, "stop": o["stop"], "target": o["target"],
                                          "date_in": date, "setup": o["setup"], "risk_usd": round(shares * (fill - o["stop"]), 2),
                                          "days": 0, "earnings": o.get("earnings")}
        log(L, f"{AGENTS[key]['name']}: BOUGHT {shares} {o['symbol']} at ${fill} (stop ${o['stop']}, target {o['target'] and '$' + str(o['target'])})")

    for sym, p in list(acct["positions"].items()):
        b = bar_on(data.get(sym, []), date)
        if not b:
            continue
        if p["date_in"] != date:
            p["days"] += 1
        if p["stop"] and b["low"] <= p["stop"]:            # a stop is assumed to hit first if both are touched the same day
            close_position(L, key, acct, sym, min(b["open"], p["stop"]), date, "stop")
        elif p["target"] and b["high"] >= p["target"]:
            close_position(L, key, acct, sym, max(b["open"], p["target"]), date, "target")
        elif AGENTS[key]["time_stop"] and p["days"] >= AGENTS[key]["time_stop"]:
            close_position(L, key, acct, sym, b["close"], date, f"time stop, {p['days']} days")
        elif p.get("earnings") and p["earnings"] not in ("unknown",) and p["earnings"] <= next_trading_day(date):
            close_position(L, key, acct, sym, b["close"], date, f"earnings on {p['earnings']}")
        elif key == "sector" and p["setup"] != "benchmark":
            closes = [x["close"] for x in data[sym] if x["date"] <= date]
            if closes[-1] < sma(closes, 50):
                close_position(L, key, acct, sym, b["close"], date, "closed below its 50-day average")
        elif key == "breakout" and b["close"] >= p["entry"] + (p["entry"] - p["stop"]) and p["stop"] < p["entry"]:
            p["stop"] = p["entry"]
            log(L, f"{AGENTS[key]['name']}: {sym} reached 1R, stop moved up to the entry price ${p['entry']}")


def next_trading_day(date):
    d = dt.date.fromisoformat(date) + dt.timedelta(days=1)
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d.isoformat()


def breakout_signal(sym, b):
    if len(b) < 70: return None
    base, last = b[-16:-1], b[-1]
    top, bottom = max(x["high"] for x in base), min(x["low"] for x in base)
    vol50 = sum(x["volume"] for x in b[-51:-1]) / 50
    closes = [x["close"] for x in b]
    if (top - bottom) / bottom > 0.12 or last["close"] <= top or last["volume"] < 1.5 * vol50:
        return None
    if closes[-1] < sma(closes, 50):
        return None
    return {"stop": round(min(last["low"], top) * 0.995, 2), "why": f"closed ${last['close']:.2f} above a 3-week range topping at ${top:.2f}, volume {last['volume'] / vol50:.1f}x average"}


def run(reset=False):
    L = load_ledger(reset)
    syms = ["SPY"] + list(SECTOR_ETFS) + [s for v in STOCKS.values() for s in v]
    with ThreadPoolExecutor(8) as ex:
        data = dict(zip(syms, ex.map(completed_bars, syms)))
    data = {s: b for s, b in data.items() if b}
    spy = data["SPY"]
    last = spy[-1]["date"]
    dates = [x["date"] for x in spy if L["last_bar"] is None or x["date"] > L["last_bar"]]
    if L["last_bar"] is None:
        dates = [last]                       # first run: nothing to fill yet, only signals at the latest close
    else:
        for d in dates:
            for key in AGENTS:
                process_day(L, key, L["accounts"][key], data, d)
    L["last_bar"] = last
    prices = {s: b[-1]["close"] for s, b in data.items()}

    # Market and sector backdrop
    an = {s: analyze(s, b) for s, b in data.items()}
    an = {s: a for s, a in an.items() if a}
    spy_a = an["SPY"]
    weak = spy_a["close"] < spy_a["sma50"]
    risk_pct = RISK_WEAK_MARKET if weak else RISK
    strong_sectors = {SECTOR_ETFS[e] for e in SECTOR_ETFS if e in an and an[e]["close"] > an[e]["sma50"]}

    # Watchlist: uptrending stocks in sectors that are above their own 50-day average
    cands = [a for s, a in an.items() if s in SECTOR_OF and a["uptrend"] and SECTOR_OF[s] in strong_sectors]
    cands.sort(key=lambda a: -(a["ret_3m"] or 0))
    watch = cands[:25]
    with ThreadPoolExecutor(6) as ex:
        earn = dict(zip([a["symbol"] for a in watch], ex.map(next_earnings, [a["symbol"] for a in watch])))
    cutoff = (dt.date.fromisoformat(last) + dt.timedelta(days=EARNINGS_DAYS)).isoformat()
    def earnings_ok(s):
        e = earn.get(s) if s in earn else next_earnings(s)
        earn[s] = e
        return e in (None,) or (e != "unknown" and e > cutoff)
    for a in watch:
        a["earnings"] = earn.get(a["symbol"])
        a["earnings_ok"] = earnings_ok(a["symbol"])
        a["sector"] = SECTOR_OF[a["symbol"]]

    # News watcher: headlines for everything held, ordered or on the watchlist, plus every currency pair and coin
    targets = {a["symbol"]: (a["symbol"], None) for a in watch}
    for ac in L["accounts"].values():
        for s in list(ac["positions"]) + [o["symbol"] for o in ac["orders"]]:
            targets.setdefault(s, (FXC.name(s), FXC.CRYPTO.get(s) or (FXC.FX.get(s) or s)))
    targets.update({s: (n, n) for s, n in FXC.CRYPTO.items()})
    targets.update({s: (n, n) for s, n in FXC.FX.items()})
    news_rows, news_flags, news_failed = watch_news(targets)
    held_all = {s: ALL[k]["name"] for k, ac in L["accounts"].items() for s in ac["positions"]}
    for r in news_rows:
        r["held_by"] = held_all.get(r["symbol"], "")
    L["news"] = {"rows": news_rows[:150], "flags": news_flags, "failed": news_failed}
    for s, f in news_flags.items():
        if s in held_all:
            log(L, f"News watcher: ALERT on {FXC.name(s)}, held by {held_all[s]} — {f}")
    if news_failed:
        log(L, f"News watcher: could not fetch headlines for {', '.join(news_failed)}")

    # Pre-trade checks: a setup trades only while its recent backtest is profitable in this kind of market
    stats = load_stats(log=lambda m: log(L, m))
    gates = {"pullback": setup_gate(stats, "pullback", weak), "breakout": setup_gate(stats, "breakout", weak),
             "sector": sector_gate(stats)}
    L["gates"] = gates
    L["checks"] = []

    # Each agent looks for new trades at the latest close; orders fill at the next session's open
    week_start = (dt.date.fromisoformat(last) - dt.timedelta(days=dt.date.fromisoformat(last).weekday())).isoformat()
    for key, acct in L["accounts"].items():
        eq = equity(acct, prices)
        acct["peak"] = max(acct["peak"], eq)
        week_pnl = sum(t["pnl"] for t in acct["trades"] if t["date_out"] >= week_start)
        if eq <= acct["peak"] * (1 - DRAWDOWN_LIMIT):
            acct["halted"] = f"down {100 * (1 - eq / acct['peak']):.1f}% from its high: stopped for a rules review"
        elif week_pnl <= -WEEKLY_LOSS_LIMIT * acct["start"]:
            acct["halted"] = f"weekly loss limit hit (${week_pnl:.2f}): no new trades until next week"
        elif acct["halted"] and acct["halted"].startswith("weekly"):
            acct["halted"] = None
        if acct["halted"] or key not in AGENTS:
            continue
        held = set(acct["positions"]) | {o["symbol"] for o in acct["orders"]}
        slots = AGENTS[key]["max_positions"] - len(held)
        budget = acct["cash"] - sum(o["shares"] * o["limit_ref"] for o in acct["orders"])
        picks = []
        if key == "pullback":
            for a in watch:
                if a["setup_a"] and a["earnings_ok"] and a["symbol"] not in held:
                    picks.append((a["symbol"], round(a["pullback_low5"] * 0.995, 2), "pullback", f"pulled back to the 20-day average (${a['sma20']}) in an uptrend and closed above the prior day's high"))
        elif key == "breakout":
            for s in [s for s in SECTOR_OF if s in data and SECTOR_OF[s] in strong_sectors]:
                sig = breakout_signal(s, data[s])
                if sig and s not in held and earnings_ok(s):
                    picks.append((s, sig["stop"], "breakout", sig["why"]))
        elif key == "sector" and not gates["sector"]["ok"]:
            for s in list(acct["positions"]):
                if s != "SPY":
                    close_position(L, key, acct, s, prices[s], last, "rotation failed its backtest gate; switching to the SPY benchmark")
            acct["orders"] = [o for o in acct["orders"] if o["symbol"] == "SPY"]
            if "SPY" not in acct["positions"] and not acct["orders"]:
                shares = round(acct["cash"] * 0.98 / prices["SPY"], 4)
                if shares * prices["SPY"] >= 1:
                    acct["orders"].append({"symbol": "SPY", "shares": shares, "stop": 0.0, "target": None, "setup": "benchmark",
                                           "placed": last, "limit_ref": prices["SPY"], "why": "benchmark: buy and hold SPY, the bar the other agents have to beat", "earnings": None})
                    log(L, f"{AGENTS[key]['name']}: ORDER buy {shares} SPY at the next open as the buy-and-hold benchmark ({gates['sector']['detail']})")
            continue
        elif key == "sector":
            ranked = [e for e in SECTOR_ETFS if e in an and an[e]["close"] > an[e]["sma50"] and an[e]["uptrend"]]
            ranked.sort(key=lambda e: -(an[e]["ret_3m"] or 0))
            top3 = ranked[:3]
            if dt.date.fromisoformat(last).weekday() == 0 or not acct["positions"] or reset or L.get("first_signals_pending", True):
                for s in list(acct["positions"]):
                    if s not in top3:
                        close_position(L, key, acct, s, prices[s], last, "dropped out of the top 3 sectors")
                held = set(acct["positions"]) | {o["symbol"] for o in acct["orders"]}
                slots = AGENTS[key]["max_positions"] - len(held)
                budget = acct["cash"] - sum(o["shares"] * o["limit_ref"] for o in acct["orders"])
                for e in top3:
                    if e not in held:
                        picks.append((e, round(prices[e] - 2 * atr(data[e]), 2), "sector ETF", f"#{top3.index(e) + 1} sector by 3-month return ({an[e]['ret_3m']}%), above a rising 50-day average"))
        for sym, stop, setup, why in picks:
            if slots <= 0:
                break
            entry = prices[sym]
            per_share = entry - stop
            if per_share <= 0:
                continue
            shares = round(min(eq * risk_pct / per_share, eq * MAX_POSITION / entry, budget / entry), 4)
            target = None if setup == "sector ETF" else round(entry + 2 * per_share, 2)
            book = [(s, a) for a in L["accounts"].values() for s in list(a["positions"]) + [o["symbol"] for o in a["orders"]]]
            total_eq = sum(equity(a, prices) for a in L["accounts"].values())
            rep_ = review(agent=AGENTS[key]["name"], key=key, sym=sym, setup=setup, entry=entry, stop=stop, target=target,
                          shares=shares, gate=gates[key], stats=stats, data=data, book=[s for s, _ in book],
                          earnings=earn.get(sym) if sym in earn else next_earnings(sym), cutoff=cutoff,
                          total_equity=total_eq, open_risk=sum(p["risk_usd"] for a in L["accounts"].values() for p in a["positions"].values()),
                          atr_now=atr(data[sym]), why=why, news=news_flags.get(sym))
            L["checks"].append(rep_)
            if rep_["decision"] != "Approved":
                log(L, f"{AGENTS[key]['name']}: BLOCKED {sym} by pre-trade checks — {rep_['blocked_by']}")
                continue
            acct["orders"].append({"symbol": sym, "shares": shares, "stop": stop, "target": target, "setup": setup,
                                   "placed": last, "limit_ref": entry, "why": why, "earnings": earn.get(sym)})
            budget -= shares * entry
            slots -= 1
            log(L, f"{AGENTS[key]['name']}: ORDER buy {shares} {sym} at the next open (signal close ${entry:.2f}, stop ${stop}, target {target and '$' + str(target)}) — passed all pre-trade checks")
    L["first_signals_pending"] = False

    # Forex and crypto agents: their own bars (crypto trades 7 days a week), fills, exits and checks
    fx_prices, fx_checks, fx_gates = FXC.step(L, log, news_flags, RISK, lambda: sum(equity(a, prices) for a in L["accounts"].values()))
    prices.update(fx_prices)
    L["checks"] += fx_checks
    L["gates"].update(fx_gates)

    # Moonshot test: the all-in leveraged chase of $50 -> $50,000, on paper and kept apart from the desk
    MOON.step(L, log)

    for key, acct in L["accounts"].items():
        eq = round(equity(acct, prices), 2)
        if not acct["equity"] or acct["equity"][-1]["date"] != last:
            acct["equity"].append({"date": last, "equity": eq})
        else:
            acct["equity"][-1]["equity"] = eq
    L["log"] = L["log"][-200:]
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    json.dump(L, open(LEDGER, "w"), indent=1)
    write_journal(L)
    write_dashboard(L, an, watch, prices, spy_a, weak, risk_pct, strong_sectors)


def write_journal(L):
    rows = ["date_in,ticker,setup,entry,stop,target,shares,risk_usd,date_out,exit,pnl_usd,r_multiple,followed_rules,notes"]
    for key, acct in L["accounts"].items():
        for t in acct["trades"]:
            rows.append(f"{t['date_in']},{t['symbol']},{t['setup']},{t['entry']},{t['stop']},{t['target'] or ''},{t['shares']},{t['risk_usd']},{t['date_out']},{t['exit']},{t['pnl']},{t['r']},Y,{ALL[key]['name']} - {t['reason']}")
        for s, p in acct["positions"].items():
            rows.append(f"{p['date_in']},{s},{p['setup']},{p['entry']},{p['stop']},{p['target'] or ''},{p['shares']},{p['risk_usd']},,,,,Y,{ALL[key]['name']} - open")
    open(JOURNAL, "w").write("\n".join(rows) + "\n")


def _status(key, gate):
    if not gate or gate["ok"]:
        return "Trading"
    return "Benchmark: holding SPY" if key == "sector" else "Gate closed: in cash"


def _fmt_px(v):
    return None if v is None else (round(v, 2) if v >= 20 else round(v, 5))


def write_dashboard(L, an, watch, prices, spy_a, weak, risk_pct, strong):
    """One JSON file of flat tables, one per dashboard section."""
    accounts, positions, orders, trades, curve = [], [], [], [], []
    for key, acct in L["accounts"].items():
        name = ALL[key]["name"]
        eq = round(equity(acct, prices), 2)
        closed = acct["trades"]
        wins = [t for t in closed if t["pnl"] > 0]
        unreal = 0.0
        for s, p in acct["positions"].items():
            px = prices.get(s, p["entry"])
            val = pos_value(s, p, px)
            cost = p["notional"] if "notional" in p else p["shares"] * p["entry"]
            pnl = round(val - cost, 2)
            unreal += pnl
            positions.append({"agent": name, "symbol": FXC.name(s), "setup": p["setup"], "shares": round(p["shares"], 6), "entry": _fmt_px(p["entry"]),
                              "price": _fmt_px(px), "value": round(val, 2), "stop": _fmt_px(p["stop"]), "target": p["target"],
                              "pnl": pnl, "pnl_pct": round(100 * pnl / cost, 2) if cost else 0, "date_in": p["date_in"], "days": p["days"]})
        for o in acct["orders"]:
            cost = o["notional"] if "notional" in o else o["limit_ref"] * o["shares"]
            orders.append({"agent": name, "symbol": FXC.name(o["symbol"]), "setup": o["setup"],
                           "shares": None if "notional" in o else o["shares"],
                           "signal_close": _fmt_px(o["limit_ref"]), "cost": round(cost, 2),
                           "stop": _fmt_px(o["stop"]), "target": o["target"], "placed": o["placed"], "why": o["why"]})
        for n, tr in enumerate(closed):
            trades.append({"id": f"{key}-{n + 1}", "agent": name, "symbol": tr["symbol"], "setup": tr["setup"], "shares": tr["shares"],
                           "date_in": tr["date_in"], "entry": tr["entry"], "date_out": tr["date_out"], "exit": tr["exit"],
                           "pnl": tr["pnl"], "r": tr["r"], "reason": tr["reason"]})
        for e in acct["equity"]:
            curve.append({"date": e["date"], "agent": name, "equity": e["equity"]})
        accounts.append({"id": key, "agent": name, "platform": ALL[key]["platform"], "strategy": ALL[key]["about"],
                         "start": acct["start"], "cash": round(acct["cash"], 2), "equity": eq,
                         "pnl": round(eq - acct["start"], 2), "return_pct": round(100 * (eq / acct["start"] - 1), 2),
                         "unrealized": round(unreal, 2), "open_positions": len(acct["positions"]), "pending_orders": len(acct["orders"]),
                         "closed_trades": len(closed), "win_rate": round(100 * len(wins) / len(closed), 1) if closed else None,
                         "avg_r": round(sum(t["r"] for t in closed) / len(closed), 2) if closed else None,
                         "status": acct["halted"] or _status(key, L.get("gates", {}).get(key)),
                         "gate": (L.get("gates", {}).get(key) or {}).get("detail", "")})
    start = sum(a["start"] for a in accounts)
    eq = round(sum(a["equity"] for a in accounts), 2)
    by_date = {}
    for c in curve:
        by_date[c["date"]] = round(by_date.get(c["date"], 0) + c["equity"], 2)
    curve += [{"date": d, "agent": "All accounts", "equity": v} for d, v in sorted(by_date.items())]
    m = L.get("moonshot") or {}
    curve += [{"date": h["date"], "agent": f"Moonshot test ({MOON.LEVERAGE}x)", "equity": h["equity"]} for h in m.get("history", [])]
    started = m.get("started") or L["last_bar"]
    goal_date = (dt.date.fromisoformat(started) + dt.timedelta(days=MOON.DAYS - 1)).isoformat()
    days_left = min(MOON.DAYS, max(0, (dt.date.fromisoformat(goal_date) - now_et().date()).days))
    summary = [{"as_of_close": L["last_bar"], "updated": now_et().strftime("%Y-%m-%d %H:%M ET"), "start": start, "equity": eq,
                "pnl": round(eq - start, 2), "return_pct": round(100 * (eq / start - 1), 2),
                "open_positions": len(positions), "pending_orders": len(orders), "closed_trades": len(trades),
                "spy": round(spy_a["close"], 2), "spy_sma50": spy_a["sma50"], "spy_sma200": spy_a["sma200"],
                "spy_vs_50d_pct": round(100 * (spy_a["close"] / spy_a["sma50"] - 1), 2),
                "market": "Weak: SPY below its 50-day average" if weak else "Healthy: SPY above its 50-day average",
                "risk_pct": round(risk_pct * 100, 1),
                "goal": MOON.GOAL, "goal_start": started, "goal_date": goal_date, "goal_days_left": days_left,
                "goal_progress_pct": round(100 * eq / MOON.GOAL, 3),
                "goal_needed_per_day_pct": round(100 * ((MOON.GOAL / eq) ** (1 / days_left) - 1), 0) if days_left and eq > 0 else None}]
    moon = [{"agent": f"Moonshot test ({MOON.LEVERAGE}x)", "start": m.get("start", MOON.START), "equity": m.get("equity", MOON.START),
             "pnl": round(m.get("equity", MOON.START) - m.get("start", MOON.START), 2),
             "return_pct": round(100 * (m.get("equity", MOON.START) / m.get("start", MOON.START) - 1), 2),
             "status": m.get("status", "Running"), "leverage": MOON.LEVERAGE, "days_run": len(m.get("days", [])),
             "next_pick": m.get("next_pick", ""), "started": started}]
    moon_days = [{k: d[k] for k in ("date", "coin", "move_pct", "result_pct", "equity")} | {"liquidated": "Yes" if d["liquidated"] else "No"}
                 for d in m.get("days", [])][::-1]
    sim = MOON.load_sim()
    moon_sim = [dict(r) for r in sim["results"]]
    sectors = sorted([{"etf": e, "sector": SECTOR_ETFS[e], "ret_1m": an[e]["ret_1m"], "ret_3m": an[e]["ret_3m"],
                       "above_50d": "Yes" if an[e]["close"] > an[e]["sma50"] else "No"} for e in SECTOR_ETFS if e in an],
                     key=lambda x: -(x["ret_3m"] or -99))
    wl = []
    for a in watch:
        status = "Triggered" if a["setup_a"] else ("Forming" if a["setup_a_forming"] else "Extended")
        if not a["earnings_ok"]:
            status = "Earnings soon"
        wl.append({"symbol": a["symbol"], "sector": a["sector"], "close": a["close"], "sma20": a["sma20"], "sma50": a["sma50"],
                   "rsi14": a["rsi14"], "ret_1m": a["ret_1m"], "ret_3m": a["ret_3m"], "earnings": a["earnings"] or "",
                   "status": status})
    checks = [{k: c[k] for k in ("id", "agent", "symbol", "setup", "decision", "blocked_by", "shares", "entry", "stop", "target",
                                  "if_target", "if_stop", "if_bad_gap", "if_worst", "expected", "track_record", "checks_passed")} for c in L.get("checks", [])]
    gates = [{"setup": k, "agent": ALL[k]["name"], "ok": "Open" if g["ok"] else "Closed", "detail": g["detail"]} for k, g in L.get("gates", {}).items()]
    check_rows = [{"id": c["id"], "check": x["name"], "result": x["result"], "detail": x["detail"]} for c in L.get("checks", []) for x in c["checks"]]
    log_rows = [{"time": x["time"].replace("T", " "), "event": x["msg"]} for x in L["log"][-40:][::-1]]
    dash = {"summary": summary, "accounts": accounts, "positions": positions, "orders": orders, "trades": trades[-100:],
            "equity": curve, "sectors": sectors, "watchlist": wl, "log": log_rows,
            "checks": checks, "check_details": check_rows, "gates": gates,
            "moonshot": moon, "moonshot_days": moon_days, "moonshot_sim": moon_sim,
            "news": [{k: r.get(k) for k in ("symbol", "name", "date", "age_days", "publisher", "title", "link", "flag", "held_by")}
                     for r in (L.get("news") or {}).get("rows", [])],
            "meta": [{"label": "Engine", "value": "paper-trading/engine/run.py in landonmellott-web/ai-coaching"},
                     {"label": "Prices", "value": "Yahoo Finance daily bars (completed sessions only)"},
                     {"label": "Earnings dates", "value": "Nasdaq analyst earnings-date endpoint"},
                     {"label": "News", "value": "Yahoo Finance search headlines, scanned for red-flag words; flagged within 3 days blocks new orders"},
                     {"label": "Fills", "value": f"Orders fill at the next session's open: ${SLIPPAGE:.2f}/share slippage on stocks, 0.02% on currencies, 0.1% on crypto; simulated, no broker"}]}
    COLS = {"positions": ["agent", "symbol", "setup", "shares", "entry", "price", "value", "stop", "target", "pnl", "pnl_pct", "date_in", "days"],
            "orders": ["agent", "symbol", "setup", "shares", "signal_close", "cost", "stop", "target", "placed", "why"],
            "trades": ["id", "agent", "symbol", "setup", "shares", "date_in", "entry", "date_out", "exit", "pnl", "r", "reason"],
            "checks": ["id", "agent", "symbol", "setup", "decision", "blocked_by", "shares", "entry", "stop", "target", "if_target", "if_stop", "if_bad_gap", "if_worst", "expected", "track_record", "checks_passed"],
            "check_details": ["id", "check", "result", "detail"],
            "news": ["symbol", "name", "date", "age_days", "publisher", "title", "link", "flag", "held_by"],
            "moonshot_days": ["date", "coin", "move_pct", "result_pct", "equity", "liquidated"]}
    dash["columns"] = {k: COLS.get(k) or (list(v[0]) if v else []) for k, v in dash.items() if isinstance(v, list) and k != "meta"}
    json.dump(dash, open(DASHBOARD, "w"), indent=1)


def cancel(key, sym, reason):
    """Veto an approved order before it fills (used by the daily review)."""
    L = load_ledger()
    acct = L["accounts"][key]
    before = len(acct["orders"])
    acct["orders"] = [o for o in acct["orders"] if o["symbol"] != sym]
    if len(acct["orders"]) == before:
        print(f"no pending {sym} order for {key}"); return
    for c in L.get("checks", []):
        if c["id"] == f"{key}-{sym}":
            c["decision"], c["blocked_by"] = "Blocked", f"Review veto: {reason}"
            c["checks"].append({"name": "Analyst review", "result": "Fail", "detail": reason})
    log(L, f"{ALL[key]['name']}: CANCELLED {sym} after review — {reason}")
    json.dump(L, open(LEDGER, "w"), indent=1)
    print("cancelled; rerun `python3 run.py --redraw` to refresh the dashboard file")


def redraw():
    """Rewrite the dashboard file from the ledger without trading."""
    L = load_ledger()
    syms = ["SPY"] + list(SECTOR_ETFS) + [s for v in STOCKS.values() for s in v]
    with ThreadPoolExecutor(8) as ex:
        data = {s: b for s, b in zip(syms, ex.map(completed_bars, syms)) if b}
    an = {s: a for s, a in ((s, analyze(s, b)) for s, b in data.items()) if a}
    prices = {s: b[-1]["close"] for s, b in data.items()}
    for s in list(FXC.FX) + list(FXC.CRYPTO):
        b = FXC.completed(s)
        if b: prices[s] = b[-1]["close"]
    old = json.load(open(DASHBOARD)) if os.path.exists(DASHBOARD) else {}
    keep = {w["symbol"]: w for w in old.get("watchlist", [])}
    watch = [dict(an[s], earnings=w["earnings"] or None, earnings_ok=w["status"] != "Earnings soon", sector=w["sector"]) for s, w in keep.items() if s in an]
    weak = an["SPY"]["close"] < an["SPY"]["sma50"]
    write_dashboard(L, an, watch, prices, an["SPY"], weak, RISK_WEAK_MARKET if weak else RISK, set())


def close_now(key, sym, reason):
    """Close a holding at its last completed close (used by the daily review after a news alert)."""
    L = load_ledger()
    acct = L["accounts"][key]
    if sym not in acct["positions"]:
        print(f"{key} does not hold {sym}"); return
    if key in FXC.AGENTS:
        b = FXC.completed(sym)
        FXC._close(L, log, key, acct, sym, b[-1]["close"], b[-1]["date"], f"review: {reason}")
    else:
        b = completed_bars(sym)
        close_position(L, key, acct, sym, b[-1]["close"], b[-1]["date"], f"review: {reason}")
    json.dump(L, open(LEDGER, "w"), indent=1)
    write_journal(L)
    print("closed; rerun `python3 run.py --redraw` to refresh the dashboard file")


if __name__ == "__main__":
    if "--close" in sys.argv:
        i = sys.argv.index("--close")
        close_now(sys.argv[i + 1], sys.argv[i + 2], " ".join(sys.argv[i + 3:]) or "closed in review")
    elif "--cancel" in sys.argv:
        i = sys.argv.index("--cancel")
        cancel(sys.argv[i + 1], sys.argv[i + 2], " ".join(sys.argv[i + 3:]) or "vetoed in review")
    elif "--redraw" in sys.argv:
        redraw()
    else:
        run(reset="--reset" in sys.argv)
