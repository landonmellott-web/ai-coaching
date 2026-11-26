#!/usr/bin/env python3
"""Find local businesses with neglected Google Business Profiles.

Uses the Google Places API (New) Text Search. Standard library only.

Usage:
  export GOOGLE_PLACES_API_KEY=...
  python3 gbp-agency/scripts/find_prospects.py "roofers in Columbus OH" --limit 60 --min-score 40
  python3 gbp-agency/scripts/find_prospects.py "dentists in Leeds UK" --dry-run   # print, don't save
  python3 gbp-agency/scripts/find_prospects.py --fixture sample.json "test"       # score a saved API response

Each result gets a 0-100 "neglect score" (higher = bigger visible gap = better prospect)
and is appended to gbp-agency/data/prospects.csv (deduped on place_id).
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROSPECTS = ROOT / "data" / "prospects.csv"
ENDPOINT = "https://places.googleapis.com/v1/places:searchText"
FIELDS = ",".join([
    "places.id", "places.displayName", "places.formattedAddress",
    "places.nationalPhoneNumber", "places.internationalPhoneNumber",
    "places.websiteUri", "places.rating", "places.userRatingCount",
    "places.regularOpeningHours", "places.photos", "places.businessStatus",
    "places.primaryType", "places.primaryTypeDisplayName", "places.types",
    "places.googleMapsUri", "places.editorialSummary", "nextPageToken",
])

COLUMNS = [
    "id", "place_id", "name", "niche", "query", "address", "phone", "website",
    "rating", "review_count", "photo_count", "has_hours", "primary_type",
    "maps_url", "neglect_score", "gaps", "stage", "source", "found_date",
    "last_activity", "notes",
]

CHAIN_HINTS = re.compile(
    r"\b(inc\.? headquarters|corporate|#\d+|store \d+)\b", re.I)


def score_place(p):
    """Return (score, [gap reasons]). Higher score = more neglected."""
    score, gaps = 0, []
    reviews = p.get("userRatingCount") or 0
    rating = p.get("rating")
    photos = len(p.get("photos") or [])  # API returns at most 10
    if not p.get("websiteUri"):
        score += 20; gaps.append("no website linked")
    if not p.get("regularOpeningHours"):
        score += 15; gaps.append("no business hours")
    if photos < 5:
        score += 15; gaps.append(f"only {photos} photos")
    elif photos < 10:
        score += 7; gaps.append(f"few photos ({photos})")
    if reviews < 20:
        score += 15; gaps.append(f"only {reviews} reviews")
    elif reviews < 50:
        score += 8; gaps.append(f"low review count ({reviews})")
    if rating is not None and rating < 4.0:
        score += 15; gaps.append(f"rating {rating} (reputation work)")
    elif rating is not None and rating < 4.3:
        score += 7; gaps.append(f"rating {rating}")
    if not p.get("editorialSummary"):
        score += 5; gaps.append("no Google summary")
    if not (p.get("nationalPhoneNumber") or p.get("internationalPhoneNumber")):
        score += 10; gaps.append("no phone number")
    # De-prioritize likely already-managed or chain profiles
    if reviews >= 800:
        score -= 25; gaps.append("very high review volume (likely managed)")
    name = (p.get("displayName") or {}).get("text", "")
    if CHAIN_HINTS.search(name):
        score -= 15; gaps.append("possible chain/franchise")
    return max(0, min(100, score)), gaps


def search(query, api_key, limit):
    places, token = [], None
    while len(places) < limit:
        body = {"textQuery": query, "pageSize": min(20, limit - len(places))}
        if token:
            body["pageToken"] = token
        req = urllib.request.Request(
            ENDPOINT, data=json.dumps(body).encode(), method="POST",
            headers={"Content-Type": "application/json",
                     "X-Goog-Api-Key": api_key, "X-Goog-FieldMask": FIELDS})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
        except urllib.error.HTTPError as e:
            sys.exit(f"Places API error {e.code}: {e.read().decode()[:500]}")
        places += data.get("places", [])
        token = data.get("nextPageToken")
        if not token:
            break
        time.sleep(2)  # next page token needs a moment to become valid
    return places[:limit]


def load_existing():
    if not PROSPECTS.exists():
        return []
    with PROSPECTS.open(newline="") as f:
        return list(csv.DictReader(f))


def write_all(rows):
    PROSPECTS.parent.mkdir(parents=True, exist_ok=True)
    with PROSPECTS.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def niche_from_query(q):
    return re.split(r"\s+(in|near)\s+", q, maxsplit=1, flags=re.I)[0].strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", help='e.g. "plumbers in Dayton OH"')
    ap.add_argument("--limit", type=int, default=60, help="max results (API caps at 60)")
    ap.add_argument("--min-score", type=int, default=30, help="only save prospects at or above this score")
    ap.add_argument("--dry-run", action="store_true", help="print results, don't save")
    ap.add_argument("--fixture", help="score places from a saved JSON response instead of calling the API")
    args = ap.parse_args()

    if args.fixture:
        places = json.loads(Path(args.fixture).read_text()).get("places", [])
    else:
        key = os.environ.get("GOOGLE_PLACES_API_KEY")
        if not key:
            sys.exit("Set GOOGLE_PLACES_API_KEY (Google Cloud → enable 'Places API (New)' → create API key).")
        places = search(args.query, key, min(args.limit, 60))

    existing = load_existing()
    seen = {r["place_id"] for r in existing}
    next_id = max([int(r["id"]) for r in existing if r.get("id", "").isdigit()] or [0]) + 1
    today = dt.date.today().isoformat()
    added, results = [], []

    for p in places:
        if p.get("businessStatus") not in (None, "OPERATIONAL"):
            continue
        score, gaps = score_place(p)
        row = {
            "place_id": p.get("id", ""),
            "name": (p.get("displayName") or {}).get("text", ""),
            "niche": niche_from_query(args.query),
            "query": args.query,
            "address": p.get("formattedAddress", ""),
            "phone": p.get("nationalPhoneNumber") or p.get("internationalPhoneNumber") or "",
            "website": p.get("websiteUri", ""),
            "rating": p.get("rating", ""),
            "review_count": p.get("userRatingCount", 0),
            "photo_count": len(p.get("photos") or []),
            "has_hours": "yes" if p.get("regularOpeningHours") else "no",
            "primary_type": (p.get("primaryTypeDisplayName") or {}).get("text", p.get("primaryType", "")),
            "maps_url": p.get("googleMapsUri", ""),
            "neglect_score": score,
            "gaps": "; ".join(gaps),
            "stage": "prospect",
            "source": "fixture" if args.fixture else "places_api",
            "found_date": today,
            "last_activity": today,
            "notes": "",
        }
        results.append(row)
        if score >= args.min_score and row["place_id"] not in seen:
            row["id"] = str(next_id); next_id += 1
            seen.add(row["place_id"])
            added.append(row)

    results.sort(key=lambda r: r["neglect_score"], reverse=True)
    print(f"Found {len(results)} operating businesses for '{args.query}'.")
    print(f"{'score':>5}  {'reviews':>7}  {'rating':>6}  name — gaps")
    for r in results[:15]:
        print(f"{r['neglect_score']:>5}  {r['review_count']:>7}  {str(r['rating']):>6}  {r['name']} — {r['gaps']}")

    if args.dry_run:
        print(f"\n(dry run) {len(added)} would be added at min score {args.min_score}.")
        return
    write_all(existing + added)
    print(f"\nAdded {len(added)} new prospects (score >= {args.min_score}) to {PROSPECTS.relative_to(ROOT.parent)}.")


if __name__ == "__main__":
    main()
