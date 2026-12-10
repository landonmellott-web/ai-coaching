"""Pick today's send list: walk agents in ranked order, re-check their Bright MLS listing LIVE, keep only
listings that are still Active and have NO virtual tour / Matterport / iGuide / 3D tour, with the agent's own email.

Usage: python3 verify_today.py [N=100]   -> writes today_send.csv + TODAY.md
"""
import csv, html, os, re, sys, time, urllib.request, datetime
from concurrent.futures import ThreadPoolExecutor
sys.argv = sys.argv[:2]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import top200 as T  # rebuilds top200 files and gives us the ranked agents, per-agent listings, compose()

TOUR = re.compile(r"matterport|youriguide|iguide|virtual[\s_-]*tour|3d[\s_-]*tour|3-d tour|walkthrough video|tourfactory|showingtime\.com/tour|zillow\.com/view-imx|kuula|cloudpano|ricohtour|immoviewer|vimeo\.com|youtu\.?be", re.I)
STAGED = re.compile(r"virtually staged|virtual staging|digitally staged", re.I)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
    except Exception as e:
        return f"__ERR__ {e}"

def check(row):
    raw = fetch(row["source_url"]); time.sleep(0.4)
    if raw.startswith("__ERR__"): return False, "page gone / error (" + raw[8:60] + ")"
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", raw, flags=re.S)
    tours_sec = re.search(r"Virtual Tours?\s*/\s*Videos</h4>(.*?)</section>", t, re.S)
    if tours_sec and re.search(r"href=", tours_sec.group(1)): return False, "has virtual tour/video link"
    txt = html.unescape(re.sub(r"<[^>]+>", "\n", t)); txt = "\n".join(l.strip() for l in txt.split("\n") if l.strip())
    st = re.search(r"\n(Active Under Contract|Active|Pending|Coming Soon|Sold|Closed|Withdrawn|Expired|Canceled)[^\n]*\nList Date", "\n" + txt)
    if not st: return False, "status not found"
    if st.group(1) != "Active": return False, "status " + st.group(1)
    desc = re.search(r"About This Property\n(.*?)\nListing Agent", txt, re.S)
    d = desc.group(1) if desc else ""
    if TOUR.search(d): return False, "remarks mention a tour"
    if row["segment"] == "STAGING" and STAGED.search(d): return False, "already virtually staged"
    agent_line = re.search(r"Listing Courtesy of (.*?)\n", txt)
    return True, (agent_line.group(1) if agent_line else "")

# candidates: one per agent in rank order; personal email; Bright listing, best-fit segment first, stalest first
cands = []
for a in T.agents:
    if a["email_type"] != "agent" or not a["email"]: continue
    ls = [r for r in T.by[T.akey(a["name"])] if "changevirginia.com/listing/" in r["source_url"]]
    ls.sort(key=lambda r: (r["segment"] != a["segs"], -T.dom(r)))
    if ls: cands.append((a, ls[:3]))

chosen, rejects, i = [], [], 0
def work(item):
    a, ls = item
    for r in ls:
        ok, why = check(r)
        if ok: return a, r, why, []
        rejects_local = (a["name"], r["property_address"], why)
        last = rejects_local
    return a, None, "", [last]

with ThreadPoolExecutor(4) as ex:
    for a, r, line, rej in ex.map(work, cands[: int(N * 1.8)]):
        rejects += rej
        if r is not None and len(chosen) < N: chosen.append((a, r, line))
print("checked", min(len(cands), int(N * 1.8)), "passed", len(chosen), "rejected", len(rejects))

cols = ["batch", "send_order", "segment", "agent", "brokerage", "email", "phone", "property", "price", "days_on_market", "status",
        "live_check", "listing_url", "prior_contact", "email_subject", "email_body", "text_message", "sent", "reply", "notes"]
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M UTC")
with open(os.path.join(HERE, "today_send.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(cols)
    for n, (a, r, line) in enumerate(chosen, 1):
        a = dict(a, top=r, segs=r["segment"])
        subj, body, txt = T.compose(a); body = body.replace("{DEMO}", T.DEMO)
        w.writerow([(n - 1) // 20 + 1, n, r["segment"], a["name"], a["brokerage"], a["email"], a["phone"], r["property_address"], r["list_price"],
                    r["days_on_market"], r["status"], f"Active, no tour link (checked {now})", r["source_url"], T.PRIOR.get(a["email"], ""), subj, body, txt, "", "", ""])
with open(os.path.join(HERE, "today_rejected.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["agent", "property", "reason"]); w.writerows(rejects)
print("wrote today_send.csv", len(chosen))
