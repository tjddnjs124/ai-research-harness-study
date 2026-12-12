"""Offline audit. Python 3.10+. Reads public metadata only."""
import csv
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
ZERO = datetime.fromisoformat("2026-12-11T20:00:18+00:00")


def rows(name):
    with (ROOT / "evidence" / (name + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def parse(s):
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("missing timezone")
    return t


def require(ok, message):
    if not ok:
        raise ValueError(message)


def summarize(events, papers, catalogue):
    by_id = {}
    hours = {h: [0, 0] for h in range(-2, 6)}
    for e in events:
        n = int(e["number"])
        require(n not in by_id, "duplicate event")
        by_id[n] = e
        created = parse(e["created_at"])
        h = int((created - ZERO).total_seconds() // 3600)
        require(h in hours, "time window")
        require(e["kind"] in ("issue", "pr"), "kind")
        hours[h][int(e["kind"] == "pr")] += 1
        require(e["state"] == ("closed" if e["closed_at"] else "open"), "state")
        if e["closed_at"]:
            require(parse(e["closed_at"]) >= created, "negative lifetime")
    require(sorted(by_id) == list(range(1342, 1682)), "coverage")
    require(len({p["pr"] for p in papers}) == len(papers) == 19, "paper IDs")
    merged = []
    for p in papers:
        n = int(p["pr"])
        e = by_id[n]
        require(e["kind"] == "pr" and e["created_at"] == p["created_at"], "PR join")
        require(p["state"] == e["state"] and p["base"] == "main", "PR state")
        require(bool(p["merged_at"]) == bool(p["merge_sha"]), "merge evidence")
        if p["merged_at"]:
            require(e["state"] == "closed", "open merge")
            merged.append([n, int((parse(p["merged_at"]) - parse(p["created_at"])).total_seconds())])
    sizes = [int(p["changed_files"]) for p in papers]
    require(len({c["slug"] for c in catalogue}) == len(catalogue), "duplicate slug")
    status = {}
    for field in ("before", "after", "candidate"):
        labels = Counter(c[field] for c in catalogue if c[field])
        require(set(labels) == {"full", "computer", "partial", "none"}, "labels")
        status[field] = dict(labels)
    future = [c for c in catalogue if c["after"] != c["candidate"]]
    require(all(not c["after"] and c["candidate"] == "none" for c in future), "candidate delta")
    return dict(events=len(events), hourly_issue_pr=hours,
                six_hours=[sum(hours[h][j] for h in range(6)) for j in (0, 1)],
                merged_pr_seconds=merged, open_papers=sum(p["state"] == "open" for p in papers),
                files_min_median_max_sum=[min(sizes), median(sizes), max(sizes), sum(sizes)],
                catalogue=status, changes=[c for c in catalogue if c["before"] != c["after"]])


def overlap(paths, integration, papers):
    require(set(paths) == {p["pr"] for p in papers}, "path coverage")
    freq = Counter()
    for p in papers:
        files = paths[p["pr"]]
        require(len(set(files)) == len(files) == int(p["changed_files"]), "file count")
        freq.update(files)
    active = [p["pr"] for p in papers if p["state"] == "open"]
    selected = [x for n in active for x in paths[n] if x.startswith("results/")]
    candidates = set(integration)
    return dict(shared={k:v for k,v in freq.items() if v>1}, unique=len(freq),
                integration_paths=len(candidates), open_result_paths=len(set(selected)),
                matches=len(set(selected) & candidates))


if __name__ == "__main__":
    report = summarize(rows("events"), rows("manuscripts"), rows("catalogue"))
    report["overlap"] = overlap(*(json.loads((ROOT / "evidence" / f"{x}.json").read_text())
                                  for x in ("paths", "integration")), rows("manuscripts"))
    closed = rows("closed")
    ids = {e["number"] for e in rows("events") if e["kind"] == "pr" and e["state"] == "closed"
           and parse(e["created_at"]) >= ZERO}
    require(len(closed) == len(ids) and ids == {e["pr"] for e in closed}, "closed PRs")
    report["closed_merged"] = [int(p["pr"]) for p in closed if p["merged_at"]]
    output = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if "--check" in sys.argv:
        require(output == (ROOT / "evidence/summary.json").read_text(encoding="utf8"), "summary drift")
        print("OK: event coverage, manuscript joins, catalogue and summary")
    else:
        print(output, end="")
