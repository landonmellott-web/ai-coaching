"""Merge regional lead JSON files into leads.csv + agents.csv with priority and a personalized opener.

Usage: python3 merge.py <dir-with-json-files>
"""
import csv, glob, json, os, re, sys
from datetime import date

SRC = sys.argv[1]
OUT = os.path.dirname(os.path.abspath(__file__))
TODAY = date(2026, 12, 10)

def norm(s): return re.sub(r"[^a-z0-9]", "", (s or "").lower())

def get(r, *keys):
    for k in keys:
        v = r.get(k)
        if v not in (None, "", []): return str(v).strip()
    return ""

def dom_of(r):
    d = get(r, "days_on_market")
    m = re.search(r"\d+", d)
    if m: return int(m.group())
    ld = get(r, "list_date")
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
        try:
            from datetime import datetime
            return (TODAY - datetime.strptime(ld, fmt).date()).days
        except Exception: pass
    return None

rows, seen = [], set()
for f in sorted(x for x in glob.glob(os.path.join(SRC, "*.json")) if "backup" not in x and "_v1" not in x and "enrich" not in x):
    try: data = json.load(open(f))
    except Exception as e: print("skip", f, e); continue
    if isinstance(data, dict): data = data.get("leads") or data.get("records") or []
    for r in data:
        if not isinstance(r, dict): continue
        agent = get(r, "agent_name")
        addr = get(r, "property_address", "listing_address_or_community")
        if not agent or not addr: continue
        key = (norm(agent), norm(addr)[:40])
        if key in seen: continue
        seen.add(key)
        ev = get(r, "photo_evidence", "evidence")
        status = get(r, "status")
        bad = re.search(r"\b(pending|under contract|sold|off[- ]market|closed|withdrawn|expired)\b", (ev + " " + status).lower())
        rows.append({
            "agent_name": agent, "brokerage": get(r, "brokerage"), "email": get(r, "email"), "phone": get(r, "phone"),
            "property_address": addr, "property_type": get(r, "property_type"), "builder": get(r, "builder"),
            "status": status, "list_price": get(r, "list_price", "price"), "days_on_market": dom_of(r),
            "dom_source": get(r, "dom_source"), "photo_evidence": ev, "region": get(r, "region"),
            "source_url": get(r, "source_url"), "flag_inactive": "yes" if bad else "",
        })

# agent listing counts
cnt = {}
for r in rows: cnt[norm(r["agent_name"])] = cnt.get(norm(r["agent_name"]), 0) + 1

def segment(r):
    s = r["status"].lower()
    return "STAGING" if ("unfurnished" in s or "completed" in s) else "TOUR"

def opener(r):
    a = r["property_address"].split(",")[0]
    price = f" at {r['list_price']}" if r["list_price"] else ""
    dom = r["days_on_market"]
    stale = dom and dom >= 30
    if r["segment"] == "STAGING":
        base = f"I saw {a}{price} is finished, but the photos show empty rooms"
        if stale: base += f". It's been on the market about {dom} days, and furnished 4K photos of every room might be the push it needs to finally sell"
        else: base += ", and furnished 4K photos of every room let buyers see how livable it is"
    else:
        what = "is under construction" if "under" in r["status"].lower() else "is a to-be-built listing"
        base = f"I saw {a}{price} {what}, and buyers only get the elevation and a floor plan right now"
        if stale: base += f". It's been on the market about {dom} days, and a furnished 3D walkthrough might be the push it needs to finally sell"
        else: base += ", so they can't actually walk through it yet"
    return base + "."

for r in rows:
    n = cnt[norm(r["agent_name"])]
    r["agent_nc_listings_in_list"] = n
    contact = r["email"] or r["phone"]
    dom = r["days_on_market"] or 0
    if r["flag_inactive"] or not contact: p = "C"
    elif dom >= 30 or n >= 3: p = "A"
    else: p = "B"
    r["priority"] = p
    r["segment"] = segment(r)
    r["offer"] = "$150 4K staging, every room" if r["segment"]=="STAGING" else "Furnished 3D walkthrough tour, ~$1,000, ready Monday"
    r["opener"] = opener(r)
    r["status_outreach"] = ""; r["last_touch"] = ""; r["notes"] = ""

rows.sort(key=lambda r: (r["priority"], -(r["agent_nc_listings_in_list"]), -(r["days_on_market"] or 0)))
cols = ["priority","segment","offer","agent_name","brokerage","email","phone","property_address","property_type","list_price","days_on_market","dom_source",
        "status","builder","photo_evidence","agent_nc_listings_in_list","region","opener","source_url","flag_inactive","status_outreach","last_touch","notes"]
with open(os.path.join(OUT, "leads.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, "") for c in cols}) for r in rows]

# one row per agent (for the call/email sheet)
agents = {}
for r in rows:
    k = norm(r["agent_name"])
    a = agents.setdefault(k, {"agent_name": r["agent_name"], "brokerage": r["brokerage"], "email": "", "phone": "", "listings": [], "best_priority": r["priority"], "region": r["region"]})
    a["email"] = a["email"] or r["email"]; a["phone"] = a["phone"] or r["phone"]
    a["listings"].append(f"{r['property_address']} ({r['list_price'] or 'price n/a'}, {r['days_on_market'] if r['days_on_market'] is not None else '?'} DOM)")
    a["best_priority"] = min(a["best_priority"], r["priority"])
with open(os.path.join(OUT, "agents.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["priority","agent_name","brokerage","email","phone","region","n_listings","listings"])
    for a in sorted(agents.values(), key=lambda a: (a["best_priority"], -len(a["listings"]))):
        w.writerow([a["best_priority"], a["agent_name"], a["brokerage"], a["email"], a["phone"], a["region"], len(a["listings"]), " | ".join(a["listings"])])

from collections import Counter
print("listings:", len(rows), "agents:", len(agents))
print("priority:", Counter(r["priority"] for r in rows))
print("with email:", sum(1 for a in agents.values() if a["email"]), "with phone:", sum(1 for a in agents.values() if a["phone"]))
print("regions:", Counter(r["region"] for r in rows).most_common())
