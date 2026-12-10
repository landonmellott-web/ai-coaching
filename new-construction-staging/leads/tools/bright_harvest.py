import json, re, html, time, os, sys, datetime, urllib.request
BASE = "https://changevirginia.com"
OUT = "/tmp/claude-0/s/150946098387/scratchpad/bright"
LEADS = "/tmp/claude-0/s/150946098387/scratchpad/leads/bright.json"
TODAY = datetime.date(2026, 12, 10)
CITIES = """York|Red Lion|Dallastown|Dover|Hanover|Spring Grove|Shrewsbury|Stewartstown|Delta|Wrightsville|Mount Wolf|Manchester|Etters|Lewisberry|Glen Rock|New Freedom|Seven Valleys|Felton|Windsor|Wellsville|York Haven|Thomasville|Abbottstown|Gettysburg|New Oxford|Littlestown|East Berlin|Biglerville|Fairfield|McSherrystown|Lancaster|Lititz|Manheim|Elizabethtown|Mount Joy|Ephrata|Akron|Denver|Strasburg|Quarryville|Millersville|Columbia|Willow Street|New Holland|Leola|Landisville|Mountville|Lebanon|Myerstown|Annville|Palmyra|Newmanstown|Schaefferstown|Harrisburg|Hershey|Hummelstown|Middletown|Mechanicsburg|Camp Hill|Carlisle|Enola|Dillsburg|Shippensburg|Boiling Springs|New Cumberland|Linglestown|Duncannon|Chambersburg|Greencastle|Waynesboro|Mercersburg|Fayetteville|Reading|Wyomissing|Sinking Spring|Birdsboro|Douglassville|Kutztown|Fleetwood|Leesport|Mohnton|Robesonia|Oley|Temple|West Chester|Downingtown|Coatesville|Oxford|Kennett Square|Phoenixville|Malvern|Honey Brook|Parkesburg|Cochranville|Glenmoore|Chester Springs|Collegeville|Royersford|Pottstown|Gilbertsville|Schwenksville|Doylestown|Perkasie|Quakertown|Newtown|Bel Air|Fallston|Forest Hill|Jarrettsville|Street|Aberdeen|Havre de Grace|Joppa|Darlington|Pylesville|Whiteford|Hampstead|Parkton|White Hall|Monkton|Sparks|Reisterstown|Westminster|Manchester|Taneytown|Eldersburg|Sykesville|Mount Airy|Finksburg|Union Bridge|New Windsor|Woodbine|Elkton|Rising Sun|North East|Conowingo|Frederick|Thurmont|Emmitsburg|Walkersville|Myersville|Urbana|New Market|Ijamsville|Middletown|Boonsboro|Hagerstown|Smithsburg|Williamsport|Clear Spring|Ellicott City|Clarksville|Glenwood|Annapolis|Davidsonville|Crownsville|Severna Park|Huntingtown|Prince Frederick|La Plata|Leonardtown|Stevensville|Easton|Centreville|Chestertown|Lewes|Rehoboth Beach|Milton|Millsboro|Georgetown|Selbyville|Ocean View|Bridgeville|Seaford|Harbeson|Dover|Smyrna|Camden|Magnolia|Milford|Middletown|Townsend|Bear|Newark|Hockessin|Martinsburg|Inwood|Hedgesville|Charles Town|Ranson|Harpers Ferry|Shepherdstown|Bunker Hill|Falling Waters|Winchester|Stephens City|Front Royal|Berryville|Strasburg""".split("|")
STATES = {"PA", "MD", "DE", "WV", "VA"}
BIG = re.compile(r"richmond american|d\.?\s?r\.?\s?horton|\bshea\b|lennar|hovnanian|toll brothers|brookfield|ryan homes|\bnvr\b|drb|maronda|drees|stanley martin|van metre|del webb|m/i homes|pulte|centex|lgi homes|nvhomes|dan ryan|ashton woods|smith douglas|forestar", re.I)
VA_SKIP = {"Leesburg"}  # NoVA already covered by another researcher

def post(body):
    req = urllib.request.Request(BASE + "/new-construction-search/api/", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=40))

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")

# phase 1: search
mpath = os.path.join(OUT, "markers.json")
markers = json.load(open(mpath)) if os.path.exists(mpath) else {}
done_c = set(json.load(open(os.path.join(OUT, "cities_done.json")))) if os.path.exists(os.path.join(OUT, "cities_done.json")) else set()
for c in dict.fromkeys(CITIES):
    if c in done_c: continue
    page = 1
    while True:
        try: d = post({"build": "", "city": c, "postal_code": "", "min_price": "", "max_price": "", "min_beds": "", "min_baths": "", "sort": "", "page": page})
        except Exception as e: print("ERR search", c, e, flush=True); break
        for m in d.get("markers", []):
            if m.get("state") in STATES and m.get("status") == "Active": markers[m["listing_key"]] = m
        if page >= (d.get("pages") or 1): break
        page += 1; time.sleep(0.5)
    done_c.add(c); time.sleep(0.5)
    json.dump(markers, open(mpath, "w")); json.dump(sorted(done_c), open(os.path.join(OUT, "cities_done.json"), "w"))
    print("city", c, "total", len(markers), flush=True)

# phase 2: listing pages
os.makedirs(os.path.join(OUT, "d"), exist_ok=True)
def _dom(m):
    try: return (TODAY - datetime.date.fromisoformat(m["list_date"])).days
    except Exception: return 0
keys = [k for k, m in markers.items() if not BIG.search(m.get("builder") or "") and m.get("state") in ("PA","MD","DE","WV") and _dom(m) >= 30]
keys.sort(key=lambda k: -_dom(markers[k]))
print("to fetch", len(keys), flush=True)
from concurrent.futures import ThreadPoolExecutor
def _fetch(k):
    f = os.path.join(OUT, "d", k + ".html")
    if os.path.exists(f): return
    try: open(f, "w").write(get(f"{BASE}/listing/{k}/")); time.sleep(0.5)
    except Exception as e: print("ERR page", k, e, flush=True)
with ThreadPoolExecutor(6) as ex:
    for i, _ in enumerate(ex.map(_fetch, keys)):
        if i % 100 == 0: print("fetched", i, flush=True)
recs = []
for i, k in enumerate(keys):
    m = markers[k]; f = os.path.join(OUT, "d", k + ".html")
    if not os.path.exists(f): continue
    raw = open(f).read()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", raw, flags=re.S); t = re.sub(r"<[^>]+>", "\n", t); t = html.unescape(t)
    t = "\n".join(l.strip() for l in t.split("\n") if l.strip())
    g = lambda p: (re.search(p, t, re.S).group(1).strip() if re.search(p, t, re.S) else "")
    line = g(r"Listing Courtesy of (.*?)\n")
    if not line: continue
    ph = re.search(r"(\d{3}-\d{3}-\d{4})", line); em = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", line)
    head = line[:ph.start()].strip() if ph else line
    # "name. Brokerage" — split at the last ". " that precedes a capitalized brokerage word
    parts = re.split(r"\.\s+", head, maxsplit=1)
    name, broker = (parts[0], parts[1]) if len(parts) == 2 else (head, "")
    if len(name.split()[-1]) == 1 and len(parts) == 2:  # middle initial like "Daniel A. Boris"
        p2 = re.split(r"\.\s+", parts[1], maxsplit=1)
        if len(p2) == 2: name, broker = name + ". " + p2[0], p2[1]
    name = " ".join(w.capitalize() if w.islower() else w for w in name.split())
    if BIG.search(broker): continue
    desc = g(r"About This Property\n(.*?)\nListing Agent").lower()
    photos = len(set(re.findall(r"bright/images/[0-9/]+/([0-9]+)_", raw)))
    if m.get("construction_completed"):
        st = "completed-unfurnished"
        if re.search(r"virtually staged|staged|model home|furnished model", desc): st = "completed-staged-or-model"
    elif re.search(r"to[ -]be[ -]built|\btbb\b|pre-construction|to be constructed|proposed|not yet (built|started)", desc): st = "to-be-built"
    else: st = "under-construction"
    if st == "completed-staged-or-model": continue
    dom = (TODAY - datetime.date.fromisoformat(m["list_date"])).days if m.get("list_date") else ""
    rem = [s.strip() for s in re.split(r"(?<=[.!])\s+", desc) if re.search(r"render|photos?|similar|artist|example|to[ -]be[ -]built|tbb|complete|move-in|ready", s)]
    recs.append(dict(agent_name=name, brokerage=broker, email=em.group() if em else "", phone=ph.group(1) if ph else "",
        property_address=f"{m['street'].title()}, {m['city'].title()}, {m['state']} {m['zip']}",
        property_type=f"{m.get('beds')}bd/{m.get('baths')}ba {int(m['sqft']):,} sqft {m.get('subtype','')}" if m.get("sqft") else f"{m.get('beds')}bd/{m.get('baths')}ba",
        builder=m.get("builder") or "", status=st, list_price=f"${int(m['price']):,}" if m.get("price") else "",
        days_on_market=str(dom), dom_source="computed from Bright MLS list date (changevirginia.com IDX)", list_date=m.get("list_date", ""),
        photo_evidence=f"{photos} MLS photos" + ((". Remarks: " + " ".join(rem)[:250]) if rem else "") + ("; photos not visually checked" if st == "completed-unfurnished" else ""),
        source_url=f"{BASE}/listing/{k}/", region=f"{m['city'].title()}, {m['state']}"))
    if i % 50 == 0:
        json.dump(recs, open(LEADS, "w"), indent=0); print("parsed", i, len(recs), flush=True)
json.dump(recs, open(LEADS, "w"), indent=0)
print("DONE", len(recs), flush=True)
