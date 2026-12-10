"""Build TOP200.md + top200.csv: the 200 best agents to email/call today, from leads.csv."""
import csv, os, re
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "leads.csv"))))

def akey(name):
    n = re.split(r"\s*(?:&|/|\band\b|,|\()\s*", (name or "").lower())[0]
    t = [w for w in re.findall(r"[a-z']+", n) if len(w) > 1 and w not in ("jr", "sr", "ii", "iii", "iv")]
    return (t[0] + t[-1]) if t else name.lower()

BIG = re.compile(r"horton|nvr|ryan homes|lennar|hovnanian|toll|richmond american|drb|lgi|brookfield|pulte|del webb|maronda", re.I)
by = defaultdict(list)
for r in rows:
    if r["flag_inactive"]: continue
    by[akey(r["agent_name"])].append(r)

def dom(r):
    try: return int(r["days_on_market"])
    except: return 0

agents = []
for k, ls in by.items():
    phone = " / ".join(dict.fromkeys(re.findall(r"\(?\d{3}\)?[ .-]?\d{3}-\d{4}", " ".join(r["phone"] for r in ls))))[:40]
    office = next((r.get("office_phone", "") for r in ls if r.get("office_phone")), "")
    email = next((r["email"] for r in ls if r["email"] and r.get("email_type") == "agent"), "") or next((r["email"] for r in ls if r["email"]), "")
    etype = "agent" if any(r["email"] == email and r.get("email_type") == "agent" for r in ls) else ("office" if email else "")
    if not (phone or email or office): continue
    seg = "STAGING" if any(r["segment"] == "STAGING" for r in ls) else "TOUR"
    pool = [r for r in ls if r["segment"] == seg]
    top = max(pool, key=dom)
    big = bool(BIG.search(ls[0]["brokerage"] + " " + ls[0]["builder"]))
    segs = sorted({r["segment"] for r in ls})
    # score: direct contact, multiple listings, staleness; national-builder in-house reps last
    score = (3 if phone else 0) + (2 if etype == "agent" else 1 if email else 0) + min(len(ls), 6) + min(dom(top), 365) / 60 - (6 if big else 0)
    agents.append(dict(name=ls[0]["agent_name"], brokerage=ls[0]["brokerage"], phone=phone, office_phone=office, email=email, email_type=etype,
                       n=len(ls), segs=seg, region=ls[0]["region"], top=top, score=score, big=big,
                       others="; ".join(f"{r['property_address']} ({r['list_price']}, {r['days_on_market'] or '?'}d)" for r in ls if r is not top)[:400]))
agents.sort(key=lambda a: -a["score"])
top = agents[:200]

PRIOR = {e: "Emailed before (3D-tour outreach), no reply in Gmail: reference that note, don't pitch cold" for e in
  ["newhomesales@sahomebuilder.com","gclymer@thegcteam.net","sales@aldenmanagement.net","amy.danz@cbrealty.com","aaltman@inchandco.com",
   "csherbocker@inchandco.com","don@cbburkholderhomes.com","mikemuren@gmail.com","onlinesalesconsultant@eddyhomes.com","myteam@adamflinchbaugh.com"]}
SIG = "Landon Mellott\nMellott Marketing · York, PA · 717-430-1030"

def first_names(name):
    parts = re.split(r"\s*(?:&|/|\band\b)\s*", name)
    fs = [p.split()[0].rstrip(".,").capitalize() for p in parts if p.split()]
    fs = [f for f in fs if len(f) > 1] or ["there"]
    return " and ".join(dict.fromkeys(fs[:2]))

def short(addr): return addr.split(",")[0].strip()

def compose(a):
    t = a["top"]; fn = first_names(a["name"]); ad = short(t["property_address"])
    price = f" at {t['list_price']}" if t["list_price"] else ""
    d = dom(t); dtxt = f"It's been on the market {d:,} days" if d else ""
    prior = a["email"] in PRIOR
    lead_in = "I reached out a while back about 3D tours, and wanted to follow up with something more specific. " if prior else ""
    if a["segs"] == "STAGING":
        subj = f"{ad}, furnished"
        body = (f"Hi {fn},\n\n{lead_in}I was looking at your listing at {ad}{price}. "
                + (f"{dtxt}, and the photos show empty rooms. " if dtxt else "The photos show empty rooms. ")
                + "Furnished photos might be the push it needs to finally sell.\n\n"
                "I build furnished 3D tours for homes that don't even exist yet, from nothing but a floor plan. Here's some of that work: mellottmarketing.com\n\n"
                f"Putting furniture into a house that's already built is the easy part. I can do every room at {ad} in photoreal 4K for $150 total, "
                "labeled \"virtually staged\" for the MLS, back to you within two days. Here's a before/after: {DEMO}#staging\n\n"
                "If you want it, just reply and I'll pull the photos from the listing. If not, no worries.\n\n" + SIG)
        text = (f"Hi {fn}, this is Landon Mellott in York. I saw {ad}"
                + (f" has been on the market {d:,} days" if d else "") + " and the photos are all empty rooms. I build 3D tours for homes that aren't built yet, and I can furnish every room of yours in 4K for $150. Want me to send you a before/after?")
    else:
        many = a["n"] >= 3
        subj = f"Walking through {ad}"
        body = (f"Hi {fn},\n\n{lead_in}I saw your listing at {ad}{price}. "
                + (f"{dtxt}, and right now buyers only get the elevation and a floor plan. " if dtxt else "Right now buyers only get the elevation and a floor plan. ")
                + "A walkthrough they can actually click through might be the push it needs to finally sell.\n\n"
                "I build furnished 3D walkthrough tours from the floor plan. It's literally the Matterport of unfinished homes: buyers walk room to room through a house that isn't built yet. Nothing gets filmed or scanned; I build it straight from the plan. "
                "Here's my work: mellottmarketing.com\n\n"
                f"If you can send me the floor plan for {ad} and a time that works for a quick 15 minutes, I'll have it walkable by Tuesday so you can see it on your own listing."
                + (f" And since you have {a['n']} new-construction listings, I'm happy to talk about doing several." if many else "")
                + " If the builder handles the marketing, I'm happy to work with them directly."
                + "\n\nIf it's not a fit, just tell me.\n\n" + SIG)
        text = (f"Hi {fn}, Landon Mellott in York. Your listing at {ad}"
                + (f" has been on the market {d:,} days" if d else "") + ". I build furnished 3D walkthroughs from the floor plan, basically the Matterport of unfinished homes. Could I send you an example and get 15 minutes this week?")
    return subj, body, text

DEMO = "https://claude.ai/artifact/LzitkVKu81dmd1Kiy12cag"

cols = ["rank","segment","agent","brokerage","phone","office_phone","email","email_type","n_listings","property","price","days_on_market","status","opener","other_listings","region","source_url","prior_contact","email_subject","email_body","text_message","contacted","reply","notes"]
with open(os.path.join(HERE, "top200.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(cols)
    for i, a in enumerate(top, 1):
        t = a["top"]
        subj, body, txt = compose(a)
        body = body.replace("{DEMO}", DEMO)
        w.writerow([i, a["segs"], a["name"], a["brokerage"], a["phone"], a["office_phone"], a["email"], a["email_type"], a["n"], t["property_address"], t["list_price"], t["days_on_market"], t["status"], t["opener"], a["others"], a["region"], t["source_url"], PRIOR.get(a["email"], ""), subj, body, txt, "", "", ""])

def sec(title, seg):
    out = [f"## {title}\n", "| # | Agent | Brokerage | Phone | Email | Property | Price | DOM | Listings |", "|---|---|---|---|---|---|---|---|---|"]
    for i, a in enumerate(top, 1):
        if a["segs"] != seg: continue
        t = a["top"]
        ph = a["phone"] or (f"office {a['office_phone']}" if a["office_phone"] else "")
        em = a["email"] + (" (office)" if a["email_type"] == "office" else "")
        out.append(f"| {i} | {a['name']}{' (emailed before)' if a['email'] in PRIOR else ''} | {a['brokerage']} | {ph} | {em} | {t['property_address']} | {t['list_price']} | {t['days_on_market']} | {a['n']} |".replace("\n", " "))
    return "\n".join(out) + "\n"

n_ph = sum(1 for a in top if a["phone"]); n_em = sum(1 for a in top if a["email_type"] == "agent"); n_st = sum(1 for a in top if a["segs"] == "STAGING")
md = f"""# Top 200 agents to email or call

Built from {len(rows)} new-construction listings and {len(agents)} reachable agents (PA, MD, DE, VA, WV). Ranked by: direct phone, personal email, number of new-construction listings, and how long their listing has sat.

- **{n_ph}** have a direct/cell phone; **{n_em}** have a personal email (the rest have an office inbox or office line, so ask for the agent by name).
- **{n_st}** have at least one finished-but-empty home (**STAGING, $150**); the rest are to-be-built / under construction (**TOURS, ~$1,000, 50% deposit, ready by Tuesday**).
- **10 agents were emailed before** in the 3D-tour waves and never replied (marked "emailed before"). Mention that note when you reach out, and don't pitch them as strangers. Nobody on this list has replied to you before.
- Full details, the ready-made opening line for each agent, and tracking columns are in `top200.csv`. Every listing is in `leads.csv`.
- Days on market = Dec 10, 2026 minus the MLS list date (realtor.com blocks automated reads; spot-check on realtor.com before you call).
- "Finished, empty" is judged from listing text — glance at the photos before sending the $150 staging pitch.

{sec("STAGING — finished new builds, empty photos ($150, every room in 4K)", "STAGING")}
{sec("TOURS — to-be-built / under construction (furnished 3D walkthrough, ~$1,000, 50% deposit, ready by Tuesday)", "TOUR")}
"""
open(os.path.join(HERE, "TOP200.md"), "w").write(md)
print("agents reachable", len(agents), "top", len(top), "phone", n_ph, "agent email", n_em, "staging", n_st)
