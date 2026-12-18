#!/usr/bin/env python3
"""
make_showcase.py — portfolio reels that mix several captured tours (your latest work).

Usage: python3 make_showcase.py <out-dir> <capture-dir> [<capture-dir> ...] [--feature <slug>]

  --feature <slug>   tour to lead with / build the A-vs-B reel around (default: first)

Each capture-dir is the output of capture_any.js / capture_tour.js (has manifest.json).
Writes <out-dir>/edls/*.json and <out-dir>/captions.md; render with render_short.py.
"""
import json, os, re, sys

args = sys.argv[1:]
if len(args) < 2:
    sys.exit(__doc__)
feature = None
if "--feature" in args:
    i = args.index("--feature"); feature = args[i + 1]; del args[i:i + 2]
OUT, caps = os.path.abspath(args[0]), [os.path.abspath(a) for a in args[1:]]

tours = []
for c in caps:
    m = json.load(open(os.path.join(c, "manifest.json")))
    t = re.sub(r"\s*[·—–|-]?\s*3D\b.*$", "", m.get("title", ""), flags=re.I)
    name = re.sub(r"\s+", " ", re.split(r"\s+[—–|]\s+", t)[0].replace("·", " ")).strip()
    m["_name"], m["_dir"], m["_slug"] = name, c, os.path.basename(c.rstrip("/"))
    if m["rooms"]:
        tours.append(m)
import subprocess, statistics
def detail(m, r):
    f = os.path.join(m["_dir"], r["clips"].get("push") or r["clips"]["pan"])
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", "0.3", "-i", f, "-frames:v", "1",
                          "-vf", "scale=48:86,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < 100: return 0.0
    px = list(raw); w = 48
    edges = [abs(px[i] - px[i + 1]) for i in range(len(px) - 1) if (i + 1) % w] + [abs(px[i] - px[i + w]) for i in range(len(px) - w)]
    return statistics.pstdev(px) * 0.5 + statistics.mean(edges) * 4
KEY = ("kitchen", "living", "great", "front", "exterior", "primary", "master", "owner")
for m in tours:  # drop the dullest quarter of rooms (blank-wall views), never the key rooms
    if len(m["rooms"]) > 3:
        sc = {r["id"]: detail(m, r) for r in m["rooms"]}
        cut = sorted(sc.values())[len(sc) // 4]
        m["rooms"] = [r for r in m["rooms"] if sc[r["id"]] > cut * 0.999 or any(k in (r["id"] + r["name"]).lower() for k in KEY)]
if feature:
    tours.sort(key=lambda m: 0 if feature in m["_slug"] else 1)

def P(m, rel): return os.path.join(m["_dir"], rel)
def room(m, *keys):
    for r in m["rooms"]:
        if any(k in (r["id"] + " " + r["name"]).lower() for k in keys):
            return r
    return None
def best(m):
    return room(m, "kitchen") or room(m, "living", "great") or m["rooms"][0]
def seg(m, r, kind="push", dur=1.3, start=None, label=None, sub=None):
    kind = kind if kind in r["clips"] else "push"
    start = {"push": 0.3, "pan": 0.0, "ui": 0.0, "walk": 0.4}.get(kind, 0.0) if start is None else start
    start = max(0.0, min(start, 4.0 - dur - 0.05))
    s = {"file": P(m, r["clips"][kind]), "in": round(start, 2), "dur": dur, "speed": 1.0, "motion": "static"}
    if label: s["label"] = label
    if sub: s["sublabel"] = sub
    return s

reels = []
def add(slug, hook, segs, cta, cta2, caption, pad_from=None):
    segs = [s for s in segs if s]
    # pad short reels with unused angles from the given tours so each runs >= 14s
    used = {s["file"] for s in segs}
    pool = [(m, r, k) for k in ("ui", "pan", "push") for m in (pad_from or tours) for r in m["rooms"]]
    for m, r, k in pool:
        if sum(x["dur"] for x in segs) >= 14.0:
            break
        if k in r["clips"] and P(m, r["clips"][k]) not in used:
            segs.append(seg(m, r, k, 1.6, label=r["name"] if pad_from else m["_name"])); used.add(P(m, r["clips"][k]))
    # close on the lead tour's best room, slow push-in, under the CTA
    segs.append(seg(lead, room(lead, "living", "great") or best(lead), "push", 2.4, start=0.0))
    reels.append(dict(slug=slug, hook=hook, segments=segs, cta=cta, cta2=cta2, caption=caption))

lead = tours[0]
# 1. Latest tours portfolio: one money shot per tour, labelled with the plan name
add("latest-tours", ["OUR LATEST", "3D TOURS"],
    [seg(lead, best(lead), "push", 2.6)] +
    [seg(m, r, k, 1.5, label=m["_name"])
     for m in tours for r, k in [(best(m), "push"), (room(m, "primary", "owner", "master", "bed") or m["rooms"][-1], "pan")]],
    "COMMENT \u201cTOUR\u201d", "AND I\u2019LL SEND YOU ONE",
    "The latest 3D plan tours we've built for builders. Every room is walkable on a phone, straight from the floor plan. Which one's your favorite? \U0001F447")

# 2. "These aren't photos" across tours
add("not-photos-mix", ["THESE AREN\u2019T", "PHOTOS"],
    [seg(m, r, "push", 1.25) for m in tours for r in m["rooms"][:3]][:16],
    "IT\u2019S A 3D PLAN TOUR", "BUILT FROM THE FLOOR PLAN",
    "No photographer and no camera. These are 3D plan tours built from floor plans, so buyers can walk every room before they buy. Comment TOUR to see one.")

# 3. Product demo: tapping through rooms with the real tour UI
add("how-it-works", ["HOW BUYERS TOUR", "YOUR FLOOR PLAN"],
    [seg(lead, r, "walk", 2.3) for r in lead["rooms"][:4] if "walk" in r["clips"]] +
    [seg(lead, r, "ui", 1.8) for r in lead["rooms"][4:6]] +
    ([{"file": P(lead, lead["clips"]["dollhouse"]), "in": 0.5, "dur": 2.6, "speed": 1.0, "motion": "static",
       "crop": float(lead.get("dollhouse_crop", 1.7))}] if "dollhouse" in lead["clips"] else []),
    "BUILDERS \u2014 WANT ONE?", "COMMENT \u201cTOUR\u201d",
    f"This is how a buyer walks the {lead['_name']}: tap a room, look around and move to the next. It works on any phone, with no app. Builders, comment TOUR for a demo.")

# 4. A vs B (e.g. Parkview Unit A vs Unit F): same room types back to back
pair = [m for m in tours if lead["_name"].split(" Unit")[0] in m["_name"]][:2]
if len(pair) == 2:
    a, b = pair
    fam = re.sub(r"\s+Unit.*$", "", a["_name"])
    la = re.sub(r"^.*(Unit\s*\w+).*$", r"\1", a["_name"]).upper()
    lb = re.sub(r"^.*(Unit\s*\w+).*$", r"\1", b["_name"]).upper()
    segs = []
    for keys in (("living", "great"), ("kitchen",), ("primary bed", "primary_bed", "owner", "master"), ("bath",)):
        ra, rb = room(a, *keys), room(b, *keys)
        if ra and rb:
            segs += [seg(a, ra, "pan", 1.7, label=la, sub=ra["name"]), seg(b, rb, "pan", 1.7, label=lb, sub=rb["name"])]
    add("a-vs-b", [fam.upper(), f"{la} OR {lb}?"], segs,
        f"{la} OR {lb}?", "COMMENT BELOW",
        f"{fam}: {la.title()} or {lb.title()}? Same building, two layouts, and both are walkable in 3D. Pick one \U0001F447")

# 5. Featured tour, full walkthrough with labels (lead tour)
add("featured-" + lead["_slug"], [lead["_name"].upper()[:26], "FULL WALKTHROUGH"],
    [seg(lead, r, "pan" if i % 2 else "push", 1.6, label=r["name"]) for i, r in enumerate(lead["rooms"][:12])],
    "COMMENT \u201cTOUR\u201d", "FOR THE LIVE LINK",
    f"Full walkthrough of {lead['_name']}. Every room, all of it from the plans. Comment TOUR and I'll send you the live tour.",
    pad_from=[lead])

os.makedirs(os.path.join(OUT, "edls"), exist_ok=True); os.makedirs(os.path.join(OUT, "reels"), exist_ok=True)
TAGS = "#3dtour #virtualtour #floorplan #newconstruction #homebuilder #condo #realestatemarketing #buildermarketing #hometour #interiordesign"
cap = ["# Showcase caption pack", "", "Tours: " + ", ".join(m["_name"] for m in tours), "",
       "Post silent files and add a trending sound in Instagram. Never write \u201cAI\u201d in a caption.", ""]
for i, r in enumerate(reels, 1):
    edl = dict(segments=r["segments"], hook=r["hook"], hook_dur=2.6, address=None, cta=r["cta"], cta2=r["cta2"],
               watermark="MELLOTT MARKETING")
    json.dump(edl, open(os.path.join(OUT, "edls", f"S{i:02d}_{r['slug']}.json"), "w"), indent=1)
    tot = sum(s["dur"] / s.get("speed", 1) for s in r["segments"])
    cap += [f"## S{i:02d} \u00b7 {r['slug']}  (~{tot:.0f}s)", "", r["caption"], "", TAGS, ""]
open(os.path.join(OUT, "captions.md"), "w").write("\n".join(cap))
print(f"{len(reels)} showcase EDLs -> {OUT}/edls")
