"""Print the ArtifactData batch that points every dashboard dataset at a newly uploaded dashboard.json.

    python3 dashboard_writes.py /_blob/<new id> summary=3 accounts=3 ...   (dataset=version pairs from a `list` of datasets)
"""
import json, sys, datetime
url, pins = sys.argv[1], dict(a.split("=") for a in sys.argv[2:])
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
print(json.dumps([{"op": "update", "collection": "datasets", "doc_id": k, "if_version": int(v),
                   "data": {"source": {"url": url}, "updated": {"at": now, "by": "Paper trading engine run (Claude)"}}}
                  for k, v in pins.items()]))
