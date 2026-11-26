#!/usr/bin/env python3
"""Agency pipeline + book-of-business tracker. Standard library only.

  python3 gbp-agency/scripts/pipeline.py stats
  python3 gbp-agency/scripts/pipeline.py list [--stage audited] [--top 20]
  python3 gbp-agency/scripts/pipeline.py move <id> <stage> [--note "sent audit email"]
  python3 gbp-agency/scripts/pipeline.py stale [--days 7]
  python3 gbp-agency/scripts/pipeline.py add-client <prospect_id> --contact "Name" --email x@y.com [--mrr 250]
"""
import argparse
import csv
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROSPECTS = ROOT / "data" / "prospects.csv"
CLIENTS = ROOT / "data" / "clients.csv"
ACTIVITY = ROOT / "data" / "activity.log"

PROSPECT_STAGES = ["prospect", "audited", "contacted", "replied", "call_booked", "won", "lost"]
CLIENT_COLUMNS = ["client_id", "slug", "business", "place_id", "contact_name", "email", "phone",
                  "city", "niche", "plan", "mrr", "currency", "start_date", "billing_status",
                  "stripe_customer_id", "manager_access", "status", "next_report_due", "notes"]
CLIENT_STATUSES = ["onboarding", "active", "paused", "churned"]
GOAL_MRR = 10000


def read(path):
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows, cols):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def log(msg):
    with ACTIVITY.open("a") as f:
        f.write(f"{dt.datetime.now().isoformat(timespec='seconds')} | {msg}\n")


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def cmd_stats(_):
    ps, cs = read(PROSPECTS), read(CLIENTS)
    counts = {s: 0 for s in PROSPECT_STAGES}
    for p in ps:
        counts[p.get("stage", "prospect")] = counts.get(p.get("stage", "prospect"), 0) + 1
    active = [c for c in cs if c["status"] == "active" and c["billing_status"] in ("active", "trialing")]
    mrr = sum(float(c["mrr"] or 0) for c in active)
    print("PIPELINE")
    for s in PROSPECT_STAGES:
        print(f"  {s:<12} {counts.get(s, 0)}")
    reached = lambda i: sum(counts.get(s, 0) for s in PROSPECT_STAGES[i:6])  # excludes lost
    contacted, replied, won = reached(2), reached(3), counts.get("won", 0)
    if contacted:
        print(f"  reply rate   {replied / contacted:.0%}   close rate (of contacted) {won / contacted:.0%}")
    print("\nBOOK OF BUSINESS")
    for s in CLIENT_STATUSES:
        print(f"  {s:<12} {sum(1 for c in cs if c['status'] == s)}")
    print(f"  MRR          ${mrr:,.0f}  ({mrr / GOAL_MRR:.0%} of ${GOAL_MRR:,} goal)")
    print(f"  ARR run-rate ${mrr * 12:,.0f}")
    issues = [c for c in cs if c["status"] == "active" and c["billing_status"] not in ("active", "trialing")]
    if issues:
        print("\n  BILLING ATTENTION: " + ", ".join(f"{c['business']} ({c['billing_status']})" for c in issues))


def cmd_list(a):
    rows = [p for p in read(PROSPECTS) if not a.stage or p["stage"] == a.stage]
    rows.sort(key=lambda r: int(r.get("neglect_score") or 0), reverse=True)
    for r in rows[: a.top]:
        print(f"#{r['id']:<4} [{r['stage']:<11}] {r['neglect_score']:>3}  {r['name']} — {r['address']}\n        gaps: {r['gaps']}")


def cmd_move(a):
    if a.stage not in PROSPECT_STAGES:
        sys.exit(f"stage must be one of {PROSPECT_STAGES}")
    rows = read(PROSPECTS)
    for r in rows:
        if r["id"] == a.id:
            old = r["stage"]
            r["stage"], r["last_activity"] = a.stage, dt.date.today().isoformat()
            if a.note:
                r["notes"] = (r["notes"] + " | " if r["notes"] else "") + f"{r['last_activity']}: {a.note}"
            write(PROSPECTS, rows, list(rows[0].keys()))
            log(f"prospect #{a.id} {r['name']}: {old} → {a.stage}" + (f" ({a.note})" if a.note else ""))
            print(f"#{a.id} {r['name']}: {old} → {a.stage}")
            return
    sys.exit(f"no prospect with id {a.id}")


def cmd_stale(a):
    cutoff = dt.date.today() - dt.timedelta(days=a.days)
    for r in read(PROSPECTS):
        if r["stage"] in ("contacted", "replied", "call_booked") and r.get("last_activity"):
            if dt.date.fromisoformat(r["last_activity"]) <= cutoff:
                print(f"#{r['id']} [{r['stage']}] {r['name']} — last activity {r['last_activity']}")


def cmd_add_client(a):
    ps = read(PROSPECTS)
    p = next((r for r in ps if r["id"] == a.prospect_id), None)
    if not p:
        sys.exit(f"no prospect with id {a.prospect_id}")
    cs = read(CLIENTS)
    if any(c["place_id"] == p["place_id"] for c in cs):
        sys.exit("already a client")
    slug = slugify(p["name"])
    start = dt.date.today()
    nxt = (start.replace(day=1) + dt.timedelta(days=32)).replace(day=5)
    cs.append({
        "client_id": str(len(cs) + 1), "slug": slug, "business": p["name"], "place_id": p["place_id"],
        "contact_name": a.contact, "email": a.email, "phone": p["phone"],
        "city": p["address"], "niche": p["niche"], "plan": "core", "mrr": str(a.mrr),
        "currency": a.currency, "start_date": start.isoformat(), "billing_status": "pending",
        "stripe_customer_id": "", "manager_access": "no", "status": "onboarding",
        "next_report_due": nxt.isoformat(), "notes": "",
    })
    write(CLIENTS, cs, CLIENT_COLUMNS)
    folder = ROOT / "clients" / slug
    (folder / "changesets").mkdir(parents=True, exist_ok=True)
    (folder / "reports").mkdir(exist_ok=True)
    tpl = (ROOT / "clients" / "_template" / "profile.md").read_text()
    (folder / "profile.md").write_text(tpl.replace("{{BUSINESS}}", p["name"]).replace("{{PLACE_ID}}", p["place_id"])
                                       .replace("{{MAPS_URL}}", p["maps_url"]).replace("{{START}}", start.isoformat()))
    (folder / "log.md").write_text(f"# Activity log — {p['name']}\n\n{start} | sales → client-success | Won at ${a.mrr}/mo; onboarding started |\n")
    a.id, a.stage, a.note = a.prospect_id, "won", f"client #{len(cs)}"
    cmd_move(a)
    print(f"Client folder created: gbp-agency/clients/{slug}/  (billing_status=pending, manager_access=no)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stats").set_defaults(fn=cmd_stats)
    l = sub.add_parser("list"); l.add_argument("--stage"); l.add_argument("--top", type=int, default=25); l.set_defaults(fn=cmd_list)
    m = sub.add_parser("move"); m.add_argument("id"); m.add_argument("stage"); m.add_argument("--note"); m.set_defaults(fn=cmd_move)
    s = sub.add_parser("stale"); s.add_argument("--days", type=int, default=7); s.set_defaults(fn=cmd_stale)
    c = sub.add_parser("add-client"); c.add_argument("prospect_id"); c.add_argument("--contact", required=True)
    c.add_argument("--email", required=True); c.add_argument("--mrr", type=float, default=250); c.add_argument("--currency", default="USD")
    c.set_defaults(fn=cmd_add_client)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
