#!/usr/bin/env python3
"""
make_pack.py — turn one captured tour into a ten-pack of reel EDLs + a caption pack.

Usage: python3 make_pack.py <capture-dir> <pack-dir> [--handle @yourhandle] [--watermark "MELLOTT MARKETING"]

Reads <capture-dir>/manifest.json (from capture_tour.js) and writes:
  <pack-dir>/edls/NN_<concept>.json   one EDL per reel (render with render_short.py)
  <pack-dir>/captions.md              caption + hashtags + audio note per reel

Rules baked in (from Landon's standing rules):
  * Never the word "AI" anywhere. The tours are "3D plan tours" /
    "computer-aided design (CAD) visualization".
  * No invented facts: sq ft / beds / baths only if the tour's own cover states them.
  * Silent output; trending audio is added in the Instagram app at post time.
"""
import json, os, re, sys

args = sys.argv[1:]
if len(args) < 2:
    sys.exit(__doc__)
CAP, PACK = os.path.abspath(args[0]), os.path.abspath(args[1])
def opt(k, d):
    return args[args.index("--" + k) + 1] if "--" + k in args else d
WATERMARK = opt("watermark", "MELLOTT MARKETING")
HANDLE = opt("handle", "")

m = json.load(open(os.path.join(CAP, "manifest.json")))
rooms = m["rooms"]
P = lambda rel: os.path.join(CAP, rel)

# ---------- facts from the tour itself ----------
cover = m.get("cover_text", "")
lines = [l.strip() for l in cover.splitlines() if l.strip()]
name = None
for i, l in enumerate(lines):
    if "TOUR" in l.upper() and i + 1 < len(lines):
        name = lines[i + 1]; break
if not name:
    t = re.sub(r"\s*[·—–|-]?\s*3D\b.*$", "", m.get("title", "This plan"), flags=re.I)
    name = re.split(r"\s+[—–|]\s+", t)[0].replace("·", " ")
    name = re.sub(r"\s+", " ", name).strip() or "This plan"
name = name.strip()
short = re.sub(r"^the\s+", "", name, flags=re.I)
stats = ""
for l in lines:
    if re.search(r"SQ\s*FT", l, re.I):
        stats = re.sub(r"\s+", " ", l).strip(); break
builder = lines[0] if lines and lines[0].isupper() and "TOUR" not in lines[0] else ""

def find(*keys, exclude=()):
    out = []
    for r in rooms:
        hay = (r["id"] + " " + r["name"]).lower()
        if any(k in hay for k in keys) and not any(x in hay for x in exclude):
            out.append(r)
    return out

import subprocess, statistics
def detail(r):
    """How much is going on in a room's opening frame (blank walls score low)."""
    f = os.path.join(CAP, r["clips"].get("push") or r["clips"]["pan"])
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", "0.3", "-i", f, "-frames:v", "1",
                          "-vf", "scale=48:86,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < 100:
        return 0.0
    px = list(raw); w = 48
    edges = [abs(px[i] - px[i + 1]) for i in range(len(px) - 1) if (i + 1) % w] + [abs(px[i] - px[i + w]) for i in range(len(px) - w)]
    return statistics.pstdev(px) * 0.5 + statistics.mean(edges) * 4
scores = {r["id"]: detail(r) for r in rooms}
if len(rooms) > 3:
    cut = sorted(scores.values())[len(rooms) // 4]  # drop roughly the dullest quarter, never the main rooms
    keep_kw = ("kitchen", "living", "great", "front", "exterior", "primary", "master", "owner")
    rooms = [r for r in rooms if scores[r["id"]] > cut * 0.999 or any(k in (r["id"] + r["name"]).lower() for k in keep_kw)
             or scores[r["id"]] > 0.8 * max(scores.values())]
m["detail_scores"] = scores

ext = find("exterior", "front yard", "front", "porch", "curb")
back = find("backyard", "deck", "patio", "rear")
great = find("great", "living", "family")
kitchen = find("kitchen")
dining = find("dining")
primary = find("master", "primary", "owner", "mbath", "suite")
baths = find("bath")
beds = find("bed", exclude=("master", "primary", "owner"))
other = [r for r in rooms if r not in ext + back + great + kitchen + dining + primary]
interior_best = great + kitchen + dining + primary + [r for r in other if r not in beds] + beds
if not interior_best:
    interior_best = rooms[:]

def clip(r, kind):
    return P(r["clips"][kind])

def seg(r, kind="push", dur=1.3, start=None, speed=1.0, label=True, motion="static"):
    """A cut from a captured clip. Captured clips are 4s; we pick a window."""
    total = 4.0
    if start is None:
        start = {"push": 0.3, "pan": 0.0, "ui": 0.0, "walk": 0.4}.get(kind, 0.0)
    start = max(0.0, min(start, total - dur * speed - 0.05))
    s = {"file": clip(r, kind), "in": round(start, 2), "dur": round(dur * speed, 2), "speed": speed, "motion": motion}
    if label:
        s["label"] = r["name"]
        sub = r.get("sub", "")
        if sub and not re.search(r"exterior|interior", sub, re.I):
            s["sublabel"] = sub
    return s

def still(rel, dur, motion="zoom_in", crop=1.0):
    s = {"file": P(rel), "dur": dur, "motion": motion, "photo": True}
    if crop > 1.0:
        s["crop"] = crop
    return s

def dollhouse(dur=2.6, start=1.0, speed=1.0):
    if "dollhouse" not in m["clips"]:
        return None
    return {"file": P(m["clips"]["dollhouse"]), "in": start, "dur": dur * speed, "speed": speed, "motion": "static",
            "crop": float(m.get("dollhouse_crop", 1.7))}

def take(lst, n):
    return [r for r in lst[:n]]

def uniq(seq):
    seen, out = set(), []
    for r in seq:
        if r["id"] not in seen:
            seen.add(r["id"]); out.append(r)
    return out

HAS_PLAN = "plan" in m["clips"]
CONDO = bool(re.search(r"condo|unit|apartment|townho", m.get("title", ""), re.I))
NOUN = "CONDO" if CONDO else "HOUSE"
hero = (ext or great or rooms)[0]
packs = []

MIN_LEN = 14.0
def add(slug, hook, segments, cta, cta2, caption, tags_extra=()):
    segments = [s for s in segments if s]
    # small units (condos) have few rooms: pad with fresh angles so every reel runs >= MIN_LEN
    used = {s["file"] for s in segments}
    kinds = ["pan", "ui", "push"]
    k = 0
    while sum(s["dur"] / s.get("speed", 1.0) for s in segments) < MIN_LEN and k < 60:
        r = interior_best[k % len(interior_best)]; kind = kinds[(k // len(interior_best)) % 3]; k += 1
        if kind in r["clips"] and clip(r, kind) not in used:
            segments.append(seg(r, kind, 1.6)); used.add(clip(r, kind))
    closer = (great or kitchen or ext or interior_best)[0]
    last = segments[-1] if segments else None
    if not (last and last.get("crop")):  # dollhouse endings are already strong
        if last and last.get("file") == clip(closer, "push"):
            segments.pop()
        segments.append(seg(closer, "push", 2.4, start=0.0, label=False))
    packs.append(dict(slug=slug, hook=hook, segments=segments, cta=cta, cta2=cta2,
                      caption=caption, tags=list(tags_extra)))

CTA_DM = "COMMENT \u201cTOUR\u201d"
CTA_DM2 = "AND I\u2019LL SEND YOU THE LINK"

# 1. Full tour teaser
tour = uniq(take(ext, 1) + take(great, 1) + take(kitchen, 1) + take(dining, 1) + take(primary, 2) + take(back, 1) + take(other, 2))
add("full-tour", [f"WALK THROUGH THE", f"{short.upper()}"],
    [seg(hero, "push", 2.2, label=False)] + [seg(r, "pan" if i % 2 else "push", 1.3) for i, r in enumerate(tour[1:9])]
    + [dollhouse(2.4)],
    CTA_DM, CTA_DM2,
    f"Every room of the {name}, walkable before a single board is cut. Which room would you live in? \U0001F3E1")

# 2. "These aren't photos" reveal — the money hook for builders (true for every CAD tour)
add("not-photos", ["THESE AREN\u2019T", "PHOTOS"],
    [seg(hero, "push", 2.4, label=False)] + [seg(r, "push", 1.2) for r in uniq(take(great, 1) + take(kitchen, 1) + take(primary, 1) + take(other, 1))]
    + ([still("plan.png", 2.2, "zoom_out")] if HAS_PLAN else []) + [dollhouse(2.2)],
    "IT\u2019S A 3D PLAN TOUR", "BUILT FROM THE FLOOR PLAN",
    f"No photographer, no camera. The {name} tour is built from the floor plan, and buyers can walk every room on their phone. Comment TOUR to see it.")

# 3. Plan -> walkthrough (product demo, UI visible)
ui_rooms = uniq(take(great, 1) + take(kitchen, 1) + take(primary, 1) + take(other, 1))
add("plan-to-walkthrough", ["YOUR FLOOR PLAN", "\u2192 A WALKTHROUGH"],
    ([still("plan.png", 2.6, "zoom_in")] if HAS_PLAN else [seg(hero, "push", 2.6, label=False)])
    + [dollhouse(2.6)] + [seg(r, "walk" if "walk" in r["clips"] else "ui", 2.2, start=0.4, label=False) for r in ui_rooms] + [seg(r, "push", 1.2) for r in take(interior_best, 2)],
    "BUILDERS \u2014 WANT ONE?", CTA_DM,
    "Flat floor plan in, walkable 3D tour out. Your buyers tap a gold circle and walk room to room, on their phone. Comment TOUR for a demo.")

# 4. Kitchen edit
if kitchen:
    k = kitchen[0]
    add("kitchen", ["THIS KITCHEN", "THOUGH\u2026"],
        [seg(k, "push", 2.6, label=False), seg(k, "pan", 2.0, start=0.0), seg(k, "push", 1.3, start=1.6, label=False)]
        + [seg(r, "push", 1.3) for r in take(dining + great, 2)] + [seg(k, "ui", 2.2, label=False)],
        "WOULD YOU COOK HERE?", "COMMENT BELOW",
        f"The kitchen in the {name}. Island seating, open to the living space. Yes or no? \U0001F447")

# 5. Primary suite
if primary:
    pr = uniq(primary + take(baths, 1))
    add("primary-suite", ["THE PRIMARY SUITE", "IN THE " + short.upper()],
        [seg(pr[0], "push", 2.6, label=False)] + [seg(r, k, 1.6) for r in pr[:3] for k in ("pan",)] + [seg(pr[0], "ui", 2.0, label=False)],
        "FOLLOW FOR MORE", "3D PLAN TOURS",
        f"Primary suite in the {name}. Where does the bed go? \U0001F6CF\uFE0F")

# 6. Dollhouse feature
if dollhouse():
    add("dollhouse", ["THE WHOLE HOUSE.", "IN 3D."],
        [dollhouse(3.0, start=0.0)] + [seg(r, "push", 1.2) for r in take(interior_best, 5)] + [dollhouse(2.4, start=3.4)],
        "BUILDERS \u2014 WANT ONE?", CTA_DM,
        f"The {name} as a 3D floor plan. Spin it, then tap any room to walk inside. Built from the plan sheet, no photographer, no finished house needed.")

# 7. Question edit
add("would-you-build", ["WOULD YOU", "LIVE HERE?" if CONDO else "BUILD THIS?"],
    [seg(hero, "pan", 2.4, label=False)] + [seg(r, "push" if i % 2 == 0 else "pan", 1.15) for i, r in enumerate(take(interior_best, 8))],
    "YES OR NO?", "COMMENT BELOW",
    f"The {name}{' (' + stats.lower() + ')' if stats else ''}. Would you {'live here' if CONDO else 'build it'}? Yes or no \U0001F447")

# 8. Reverse tour (backyard first)
rev = uniq(take(back, 1) + list(reversed(take(interior_best, 6))) + take(ext, 1))
if back:
    add("reverse-tour", ["THE BACKYARD", "SOLD ME"],
        [seg(rev[0], "push", 2.6, label=False)] + [seg(r, "pan", 1.25) for r in rev[1:]],
        "FOLLOW FOR MORE", "3D PLAN TOURS",
        f"Started in the backyard of the {name} and worked backwards. Best room? \U0001F447")

# 9. Room-by-room with labels (every room, fast)
allr = uniq(ext + great + kitchen + dining + primary + other + beds + baths + back)
add("room-by-room", [f"{short.upper()}:", "EVERY ROOM"],
    [seg(hero, "push", 2.4, label=False)] + [seg(r, "push", 1.0) for r in allr[1:16]],
    "SAVE THIS ONE", "FOR YOUR NEXT BUILD",
    f"Every room in the {name}, one by one. Save it for your next build. \U0001F4CC")

# 10. Stats / numbers (only if the tour states them)
if stats:
    add("by-the-numbers", [short.upper(), stats.upper()[:28]],
        [seg(hero, "push", 2.8, label=False)] + [seg(r, "pan", 1.3) for r in take(interior_best, 6)] + [dollhouse(2.2)],
        "WOULD YOU BUILD IT?", CTA_DM,
        f"{name}: {stats.lower()}. Walk the whole thing in 3D before it exists.")
else:
    add("pov", ["POV: YOU\u2019RE TOURING", "A FLOOR PLAN"],
        [seg(r, "ui", 1.6, label=False) for r in take(interior_best, 3)] + [seg(r, "push", 1.2) for r in take(interior_best[3:], 5)],
        "COMMENT \u201cTOUR\u201d", CTA_DM2,
        "POV: you're walking through a floor plan, room by room, on your phone. Comment TOUR to try it.")

# ---------- write ----------
os.makedirs(os.path.join(PACK, "edls"), exist_ok=True); os.makedirs(os.path.join(PACK, "reels"), exist_ok=True)
BASE_TAGS = ["#3dtour", "#floorplan", "#newconstruction", "#homebuilder", "#customhomes", "#hometour",
             "#virtualtour", "#realestatemarketing", "#buildermarketing", "#dreamhome"]
cap_lines = [f"# Caption pack \u2014 {name}", "",
             f"Source tour: {m['url']}", "",
             "Post silent files; add a trending sound in Instagram (cinematic or chill hip-hop, ~90\u2013110 BPM).",
             "Never write \u201cAI\u201d in a caption. Call them 3D plan tours or CAD visualization.", ""]
for i, p in enumerate(packs, 1):
    total = sum(s["dur"] / s.get("speed", 1.0) for s in p["segments"])
    edl = {"segments": p["segments"], "hook": p["hook"], "hook_dur": 2.6, "address": None,
           "cta": p["cta"], "cta2": p["cta2"], "watermark": WATERMARK}
    fn = f"{i:02d}_{p['slug']}.json"
    json.dump(edl, open(os.path.join(PACK, "edls", fn), "w"), indent=1)
    tags = " ".join(BASE_TAGS + [f"#{re.sub(r'[^a-z0-9]', '', short.lower())}plan"])
    cap_lines += [f"## {i:02d} \u00b7 {p['slug']}  (~{total:.0f}s)", "",
                  p["caption"] + (f"\n\nFollow {HANDLE} for more 3D plan tours." if HANDLE else ""), "",
                  tags, ""]
open(os.path.join(PACK, "captions.md"), "w").write("\n".join(cap_lines))
print(f"{len(packs)} EDLs -> {PACK}/edls  (plan: {name}; stats: {stats or 'none on cover'})")
