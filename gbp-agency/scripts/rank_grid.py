#!/usr/bin/env python3
"""Local rank grid + competitor watch (Google Places API New). Standard library only.

Simulates searches from a grid of points around a business and records where it
ranks for a keyword at each point — the "you're #2 at your shop but invisible
2 miles north" picture. Also tallies which competitors win the grid.

  python3 gbp-agency/scripts/rank_grid.py <place_id> "roofer" [--size 5] [--spacing-mi 1.0] [--slug smith-roofing]

Outputs:
  gbp-agency/grids/<slug>/<date>-<keyword>.md    grid table + competitor table
  gbp-agency/grids/<slug>/<date>-<keyword>.html  color heatmap (attach to audits & reports)
  gbp-agency/data/rank_history.csv               one row per run (trend over months)

Cost: size² Text Search requests per run (5×5 = 25). Ranks are an approximation of
Maps results from the API, not a screenshot of Google Maps — say so in reports.
"""
import argparse
import csv
import datetime as dt
import html
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = os.environ.get("PLACES_BASE", "https://places.googleapis.com/v1")
HISTORY = ROOT / "data" / "rank_history.csv"
SEARCH_FIELDS = "places.id,places.displayName,places.rating,places.userRatingCount"
MILES_TO_M = 1609.34


def call(url, key, fields, body=None):
    req = urllib.request.Request(url, method="POST" if body else "GET",
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json",
                                          "X-Goog-Api-Key": key, "X-Goog-FieldMask": fields})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Places API error {e.code}: {e.read().decode()[:400]}")


def grid_points(lat, lng, size, spacing_mi):
    half = (size - 1) / 2
    dlat = spacing_mi * MILES_TO_M / 111_320
    dlng = dlat / max(math.cos(math.radians(lat)), 0.01)
    return [[(lat + (half - r) * dlat, lng + (c - half) * dlng) for c in range(size)] for r in range(size)]


def color(rank):
    if rank is None: return "#c0392b"
    if rank <= 3: return "#1a7f5a"
    if rank <= 10: return "#d4a017"
    return "#e67e22"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("place_id"); ap.add_argument("keyword")
    ap.add_argument("--size", type=int, default=5, help="grid is size×size (odd number, 3–9)")
    ap.add_argument("--spacing-mi", type=float, default=1.0)
    ap.add_argument("--slug")
    a = ap.parse_args()
    if a.size % 2 == 0 or not 3 <= a.size <= 9:
        sys.exit("--size must be an odd number from 3 to 9")
    key = os.environ.get("GOOGLE_PLACES_API_KEY") or sys.exit("Set GOOGLE_PLACES_API_KEY")

    biz = call(f"{BASE}/places/{a.place_id}", key, "id,displayName,location,rating,userRatingCount")
    name = biz["displayName"]["text"]
    lat, lng = biz["location"]["latitude"], biz["location"]["longitude"]
    slug = a.slug or re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:50]

    pts = grid_points(lat, lng, a.size, a.spacing_mi)
    ranks, winners, info = [], Counter(), {}
    radius = max(500.0, a.spacing_mi * MILES_TO_M / 2)
    for row in pts:
        rrow = []
        for (plat, plng) in row:
            data = call(f"{BASE}/places:searchText", key, SEARCH_FIELDS, {
                "textQuery": a.keyword, "pageSize": 20,
                "locationBias": {"circle": {"center": {"latitude": plat, "longitude": plng}, "radius": radius}}})
            ids = [p["id"] for p in data.get("places", [])]
            for i, p in enumerate(data.get("places", [])[:3]):
                if p["id"] != a.place_id:
                    winners[p["id"]] += 1
                    info[p["id"]] = p
            rrow.append(ids.index(a.place_id) + 1 if a.place_id in ids else None)
        ranks.append(rrow)

    flat = [r for row in ranks for r in row]
    found = [r for r in flat if r]
    avg = sum(r if r else 21 for r in flat) / len(flat)
    top3 = sum(1 for r in found if r <= 3) / len(flat)
    today = dt.date.today().isoformat()
    kw = re.sub(r"[^a-z0-9]+", "-", a.keyword.lower()).strip("-")
    out = ROOT / "grids" / slug
    out.mkdir(parents=True, exist_ok=True)

    cell = lambda r: str(r) if r else "20+"
    md = [f"# Rank grid — {name} — \"{a.keyword}\"", "",
          f"Date {today} · {a.size}×{a.size} grid · {a.spacing_mi} mi spacing · center = business location", "",
          f"**Average rank:** {avg:.1f} (20+ counted as 21) · **Top-3 coverage:** {top3:.0%} of grid · "
          f"**Found in top 20:** {len(found)}/{len(flat)} points", "",
          "North is up. Each cell = rank when searching from that point.", "",
          "| " + " | ".join([""] * (a.size + 1)) + " |", "|" + "---|" * (a.size + 1)]
    for i, row in enumerate(ranks):
        md.append(f"| {'N' if i == 0 else ('S' if i == a.size - 1 else '')} | " + " | ".join(cell(r) for r in row) + " |")
    md += ["", "## Who wins the grid (times in top 3)", "", "| Competitor | Top-3 cells | Rating | Reviews |", "|---|---|---|---|"]
    for pid, n in winners.most_common(5):
        p = info[pid]
        md.append(f"| {p['displayName']['text']} | {n}/{len(flat)} | {p.get('rating', '–')} | {p.get('userRatingCount', 0)} |")
    md += ["", f"_{name}: rating {biz.get('rating', '–')}, {biz.get('userRatingCount', 0)} reviews._",
           "", "_Ranks approximate Google Maps results using the Places API; live Maps results vary by device and searcher._"]
    (out / f"{today}-{kw}.md").write_text("\n".join(md) + "\n")

    cells = "".join(f'<div style="background:{color(r)}">{cell(r)}</div>' for row in ranks for r in row)
    (out / f"{today}-{kw}.html").write_text(f"""<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Rank grid</title>
<style>body{{font:16px system-ui;background:#fbfaf7;color:#14181f;padding:24px 16px;max-width:560px;margin:auto}}
.g{{display:grid;grid-template-columns:repeat({a.size},1fr);gap:6px;margin:18px 0}}
.g div{{aspect-ratio:1;border-radius:50%;display:grid;place-items:center;color:#fff;font-weight:800}}
small{{color:#5b6472}}</style>
<h2>{html.escape(name)}</h2><p>“{html.escape(a.keyword)}” · {today} · {a.spacing_mi} mi spacing · north is up</p>
<div class="g">{cells}</div>
<p><b>Average rank {avg:.1f}</b> · top-3 in {top3:.0%} of the area</p>
<small>Green 1–3 · Gold 4–10 · Orange 11–20 · Red not in top 20. Approximation of Maps results.</small>""")

    new = not HISTORY.exists()
    with HISTORY.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "slug", "place_id", "keyword", "grid", "spacing_mi", "avg_rank", "top3_pct", "found", "points", "rating", "reviews"])
        w.writerow([today, slug, a.place_id, a.keyword, a.size, a.spacing_mi, f"{avg:.2f}", f"{top3:.2f}",
                    len(found), len(flat), biz.get("rating", ""), biz.get("userRatingCount", "")])
    print("\n".join(md))
    print(f"\nSaved {out.relative_to(ROOT.parent)}/{today}-{kw}.md and .html; appended to rank_history.csv")


if __name__ == "__main__":
    main()
