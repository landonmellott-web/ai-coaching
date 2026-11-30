"""News watcher: pulls recent headlines for every holding, pending order, watchlist stock, currency pair and coin,
and flags red-flag headlines. A flagged instrument fails the News pre-trade check; a flagged holding is raised
as an alert for the daily review, which can close it.
"""
import json, re, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "Mozilla/5.0"}
WINDOW_DAYS = 3
RED_FLAGS = [
    r"\bdowngrade", r"\bcut to (sell|underperform|neutral|hold)", r"\bsued\b", r"\blawsuit (against|filed)", r"class action",
    r"\bprobe\b", r"\binvestigation\b", r"\bsubpoena", r"\bsec (charges|sues|probe)", r"\bfraud", r"\bindict",
    r"(cuts|lowers|slashes|withdraws) (its )?(guidance|outlook|forecast)", r"guidance cut", r"profit warning", r"\bwarns\b",
    r"\brecall", r"bankrupt", r"chapter 11", r"\bdefault", r"\bdelist", r"trading halt", r"\bhalted\b",
    r"\bhack(ed|ers)?\b", r"\bexploit(ed)?\b", r"data breach", r"\bshort seller", r"\bresigns\b",
    r"\b(plunges?|tumbles?|sinks?|craters?|crash(es)?|slumps?|tanks?|falls?|drops?)( as much as| nearly| over)? \d{2,}(\.\d)?%",
    r"\bceo (exits|departs|steps down|ousted)", r"\brestate", r"accounting (irregular|probe|issue)", r"\bdepeg", r"\bliquidat",
]
FLAG_RE = re.compile("|".join(RED_FLAGS), re.I)


def headlines(symbol, query=None, n=8):
    q = urllib.parse.quote(query or symbol)
    url = f"https://query1.finance.yahoo.com/v1/finance/search?q={q}&newsCount={n}&quotesCount=0"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
            items = json.load(r).get("news", [])
    except Exception:
        return None
    out = []
    for it in items:
        title = it.get("title") or ""
        link = it.get("link") or ""
        m = FLAG_RE.search(title)
        out.append({"symbol": symbol, "date": time.strftime("%Y-%m-%d", time.gmtime(it.get("providerPublishTime", 0))),
                    "age_days": round((time.time() - it.get("providerPublishTime", 0)) / 86400, 1),
                    "publisher": it.get("publisher") or "", "title": title,
                    "link": link if link.startswith("https://") else "", "flag": m.group(0).lower() if m else ""})
    return out


def watch(targets):
    """targets: {symbol: (display name, search query)}. Returns (rows, flags, failed)."""
    with ThreadPoolExecutor(8) as ex:
        res = dict(zip(targets, ex.map(lambda s: headlines(s, targets[s][1]), targets)))
    rows, flags, failed = [], {}, []
    for s, items in res.items():
        if items is None:
            failed.append(s); continue
        for it in items:
            it["name"] = targets[s][0]
            rows.append(it)
            if it["flag"] and it["age_days"] <= WINDOW_DAYS and s not in flags:
                flags[s] = f"{it['publisher']}, {it['date']}: \"{it['title']}\" (flagged: {it['flag']})"
    rows.sort(key=lambda r: (r["flag"] == "", r["age_days"]))
    return rows, flags, failed
