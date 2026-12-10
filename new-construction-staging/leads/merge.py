"""Merge regional lead JSON files into leads.csv + agents.csv with priority and a personalized opener.

Usage: python3 merge.py <dir-with-json-files>
"""
import csv, glob, json, os, re, sys
from datetime import date

SRC = sys.argv[1]
OUT = os.path.dirname(os.path.abspath(__file__))
TODAY = date(2026, 12, 10)

def norm(s): return re.sub(r"[^a-z0-9]", "", (s or "").lower())

def akey(name):
    # first + last name token, ignoring middle initials, suffixes and co-listers ("A & B", "A / B")
    n = re.split(r"\s*(?:&|/|\band\b|,|\()\s*", (name or "").lower())[0]
    t = [w for w in re.findall(r"[a-z']+", n) if len(w) > 1 and w not in ("jr", "sr", "ii", "iii", "iv")]
    return (t[0] + t[-1]) if t else norm(name)

def addrkey(a):
    t = re.findall(r"[a-z0-9]+", (a or "").lower())
    return "".join(t[:2])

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
        agent = re.sub(r"\s+", " ", re.sub(r"\d[\d,]*|\s*\(IDX[^)]*\)", "", get(r, "agent_name"))).strip()
        if agent.isupper() or agent.islower():
            agent = " ".join(w if (len(w) <= 3 and w.rstrip(".").upper() in ("II", "III", "IV", "JR", "SR")) else w.capitalize() for w in agent.split())
        addr = get(r, "property_address", "listing_address_or_community")
        if not agent or not addr or re.search(r"not named|unknown|^n/?a$", agent.lower()): continue
        key = (akey(agent), addrkey(addr))
        if key in seen:
            # same listing from another source: fill in missing contact info
            for x in rows:
                if (akey(x["agent_name"]), addrkey(x["property_address"])) == key:
                    if not x["phone"] and get(r, "phone"): x["phone"] = get(r, "phone")
                    if (not x["email"] or "office" in x["email"].lower()) and get(r, "email") and "office" not in get(r, "email").lower(): x["email"] = get(r, "email")
                    break
            continue
        seen.add(key)
        ev = get(r, "photo_evidence", "evidence")
        blob = (ev + " " + get(r, "property_type") + " " + get(r, "notes", "remarks")).lower()
        if re.search(r"manufactured|mobile home|modular home park|land lease", blob): continue
        status = get(r, "status")
        bad = re.search(r"\b(pending|under contract|sold|off[- ]market|closed|withdrawn|expired)\b", (ev + " " + status).lower())
        rows.append({
            "agent_name": agent, "brokerage": get(r, "brokerage"), "email": get(r, "email"), "phone": get(r, "phone"),
            "property_address": addr, "property_type": get(r, "property_type"), "builder": get(r, "builder"),
            "status": status, "list_price": get(r, "list_price", "price"), "days_on_market": dom_of(r),
            "dom_source": get(r, "dom_source"), "photo_evidence": ev, "region": get(r, "region"),
            "source_url": get(r, "source_url"), "flag_inactive": "yes" if bad else "",
        })

# contact enrichment (enrich_*.json): fill missing / office-only email + phone
enr = {}
for f in glob.glob(os.path.join(SRC, "enrich_*.json")):
    try:
        for e in json.load(open(f)):
            if isinstance(e, dict) and e.get("agent_name"): enr[akey(e["agent_name"])] = e
    except Exception as ex: print("skip", f, ex)
for r in rows:
    e = enr.get(akey(r["agent_name"]))
    r["office_phone"] = ""
    if not e: continue
    em = (e.get("email") or "").strip()
    if em and (not r["email"] or "office" in r["email"].lower()): r["email"] = em
    if (e.get("phone") or "").strip() and not r["phone"]: r["phone"] = e["phone"].strip()
    r["office_phone"] = (e.get("office_phone") or "").strip()

# share best contact across all of an agent's listings
best = {}
for r in rows:
    b = best.setdefault(akey(r["agent_name"]), {"phone": "", "email": ""})
    if r["phone"] and not b["phone"]: b["phone"] = r["phone"]
    if r["email"] and (not b["email"] or ("office" in b["email"].lower() and "office" not in r["email"].lower())): b["email"] = r["email"]
for r in rows:
    b = best[akey(r["agent_name"])]
    if not r["phone"]: r["phone"] = b["phone"]
    if not r["email"] or ("office" in r["email"].lower() and b["email"] and "office" not in b["email"].lower()): r["email"] = b["email"]

# clean email: keep the address, record whether it's an office inbox
for r in rows:
    raw = r["email"]; m = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", raw)
    r["email_type"] = "office" if (re.search(r"office|team|sales@|info@", raw.lower())) else ("agent" if m else "")
    r["email"] = m.group() if m else ""

# agent listing counts
cnt = {}
for r in rows: cnt[akey(r["agent_name"])] = cnt.get(akey(r["agent_name"]), 0) + 1

def segment(r):
    s = r["status"].lower()
    if re.search(r"\bmodel\b|#[a-z]{3,}|\bplan\b|\btbd\b|\blot\b", r["property_address"].lower()): return "TOUR"
    return "STAGING" if ("unfurnished" in s or "completed" in s) else "TOUR"

def opener(r):
    a = r["property_address"].split(",")[0]
    price = f" at {r['list_price']}" if r["list_price"] else ""
    dom = r["days_on_market"]
    stale = dom and dom >= 30
    if r["segment"] == "STAGING":
        base = f"I saw {a}{price} is finished, but the photos show empty rooms"
        if stale: base += f". It's been on the market {'over a year' if dom >= 365 else f'about {dom} days'}, and furnished 4K photos of every room might be the push it needs to finally sell"
        else: base += ", and furnished 4K photos of every room let buyers see how livable it is"
    else:
        what = "is under construction" if "under" in r["status"].lower() else "is a to-be-built listing"
        base = f"I saw {a}{price} {what}, and buyers only get the elevation and a floor plan right now"
        if stale: base += f". It's been on the market {'over a year' if dom >= 365 else f'about {dom} days'}, and a furnished 3D walkthrough might be the push it needs to finally sell"
        else: base += ", so they can't actually walk through it yet"
    return base + "."

for r in rows:
    n = cnt[akey(r["agent_name"])]
    r["agent_nc_listings_in_list"] = n
    contact = r["email"] or r["phone"] or r.get("office_phone")
    dom = r["days_on_market"] or 0
    if r["flag_inactive"] or not contact: p = "C"
    elif dom >= 30 or n >= 3: p = "A"
    else: p = "B"
    r["priority"] = p
    r["segment"] = segment(r)
    r["offer"] = "$150 4K staging, every room" if r["segment"]=="STAGING" else "Furnished 3D walkthrough tour, ~$1,000, 50% deposit, back next week"
    r["opener"] = opener(r)
    r["status_outreach"] = ""; r["last_touch"] = ""; r["notes"] = ""

rows.sort(key=lambda r: (r["priority"], -(r["agent_nc_listings_in_list"]), -(r["days_on_market"] or 0)))
cols = ["priority","segment","offer","agent_name","brokerage","email","email_type","phone","office_phone","property_address","property_type","list_price","days_on_market","dom_source",
        "status","builder","photo_evidence","agent_nc_listings_in_list","region","opener","source_url","flag_inactive","status_outreach","last_touch","notes"]
with open(os.path.join(OUT, "leads.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, "") for c in cols}) for r in rows]

# one row per agent (for the call/email sheet)
agents = {}
for r in rows:
    k = akey(r["agent_name"])
    a = agents.setdefault(k, {"agent_name": r["agent_name"], "brokerage": r["brokerage"], "email": "", "phone": "", "office_phone": r.get("office_phone",""), "segments": set(), "opener": r["opener"], "listings": [], "best_priority": r["priority"], "region": r["region"]})
    a["email"] = a["email"] or r["email"]; a["phone"] = a["phone"] or r["phone"]
    a["listings"].append(f"{r['property_address']} ({r['list_price'] or 'price n/a'}, {r['days_on_market'] if r['days_on_market'] is not None else '?'} DOM)")
    a["best_priority"] = min(a["best_priority"], r["priority"]); a["segments"].add(r["segment"])
with open(os.path.join(OUT, "agents.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["priority","segments","agent_name","brokerage","email","phone","office_phone","region","n_listings","opener_for_top_listing","listings","status_outreach","last_touch","notes"])
    for a in sorted(agents.values(), key=lambda a: (a["best_priority"], -len(a["listings"]))):
        w.writerow([a["best_priority"], "+".join(sorted(a["segments"])), a["agent_name"], a["brokerage"], a["email"], a["phone"], a["office_phone"], a["region"], len(a["listings"]), a["opener"], " | ".join(a["listings"]), "", "", ""])

from collections import Counter
print("listings:", len(rows), "agents:", len(agents))
print("priority:", Counter(r["priority"] for r in rows))
print("with email:", sum(1 for a in agents.values() if a["email"]), "with phone:", sum(1 for a in agents.values() if a["phone"]))
print("regions:", Counter(r["region"] for r in rows).most_common())
