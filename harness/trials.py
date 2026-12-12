"""Balanced order synthetic benchmark. Compact timing receipts for repeated trials."""
import json
from statistics import median

from harness.capacity import compare


def trials():
    runs = []
    for i in range(6):
        result = compare(reverse=bool(i % 2))
        for arm in result["arms"]:
            if not all(r["reproduced"] and r["net_ticks"] is None for r in arm.pop("results")):
                raise ValueError("fixture or reproduction mismatch")
        runs.append(result)
    summary = {}
    for n in (1, 3):
        rows = [a for r in runs for a in r["arms"] if a["workers"] == n]
        summary[n] = {key: median(a[key] for a in rows) for key in
                      ("per_second", "wait_median_ms", "wait_p95_ms", "units_per_pass",
                       "duplicate_work_rate", "reproduced")}
    return dict(medians=summary, runs=runs)


if __name__ == "__main__":
    print(json.dumps(trials(), indent=2))
