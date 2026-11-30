"""Daily bars from Yahoo Finance's public chart endpoint, plus indicators. Standard library only."""
import json, urllib.request, time

UA = {"User-Agent": "Mozilla/5.0"}

def bars(symbol, rng="1y"):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={rng}&interval=1d"
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                res = json.load(r)["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            out = []
            for t, o, h, l, c, v in zip(res["timestamp"], q["open"], q["high"], q["low"], q["close"], q["volume"]):
                if None not in (o, h, l, c):
                    out.append({"date": time.strftime("%Y-%m-%d", time.gmtime(t)), "open": o, "high": h, "low": l, "close": c, "volume": v or 0})
            return out
        except Exception:
            time.sleep(1 + i)
    return []

def sma(xs, n):
    return sum(xs[-n:]) / n if len(xs) >= n else None

def rsi(closes, n=14):
    if len(closes) <= n: return None
    gains = losses = 0.0
    for a, b in zip(closes[:n], closes[1:n + 1]):
        d = b - a; gains += max(d, 0); losses += max(-d, 0)
    ag, al = gains / n, losses / n
    for a, b in zip(closes[n:], closes[n + 1:]):
        d = b - a
        ag = (ag * (n - 1) + max(d, 0)) / n
        al = (al * (n - 1) + max(-d, 0)) / n
    return 100.0 if al == 0 else 100 - 100 / (1 + ag / al)

def analyze(symbol, b):
    """Indicators and Setup A (pullback in an uptrend) status from the plan."""
    if len(b) < 60: return None
    c = [x["close"] for x in b]
    s20, s50, s200 = sma(c, 20), sma(c, 50), sma(c, 200)
    s50_prev = sum(c[-60:-10]) / 50
    last, prev = b[-1], b[-2]
    low5 = min(x["low"] for x in b[-5:])
    vol50 = sum(x["volume"] for x in b[-50:]) / 50
    vol_pull = sum(x["volume"] for x in b[-6:-1]) / 5
    uptrend = last["close"] > s50 and s50 > s50_prev
    near20 = low5 <= s20 * 1.02
    light = vol_pull < vol50
    trigger = last["close"] > prev["high"]
    return {
        "symbol": symbol, "date": last["date"], "close": round(last["close"], 2),
        "sma20": round(s20, 2), "sma50": round(s50, 2), "sma200": round(s200, 2) if s200 else None,
        "rsi14": round(rsi(c), 1), "avg_vol50": int(vol50),
        "ret_1m": round((c[-1] / c[-22] - 1) * 100, 1), "ret_3m": round((c[-1] / c[-64] - 1) * 100, 1) if len(c) > 64 else None,
        "pullback_low5": round(low5, 2), "prev_high": round(prev["high"], 2),
        "uptrend": uptrend, "near_20ma": near20, "light_volume": light, "triggered": trigger,
        "setup_a": uptrend and near20 and light and trigger,
        "setup_a_forming": uptrend and near20 and not trigger,
    }

def next_earnings(symbol):
    """Next earnings date (YYYY-MM-DD) from Nasdaq's analyst endpoint; None if none announced, "unknown" on error."""
    import re
    url = f"https://api.nasdaq.com/api/analyst/{symbol.replace('.', '-')}/earnings-date"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
            d = json.load(r)["data"]
        m = re.search(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", (d.get("announcement") or "") + " " + (d.get("reportText") or ""))
        return time.strftime("%Y-%m-%d", time.strptime(" ".join(m.groups()), "%b %d %Y")) if m else None
    except Exception:
        return "unknown"

def atr(b, n=14):
    if len(b) <= n: return None
    trs = [max(x["high"] - x["low"], abs(x["high"] - p["close"]), abs(x["low"] - p["close"])) for p, x in zip(b[:-1], b[1:])]
    return sum(trs[-n:]) / n
