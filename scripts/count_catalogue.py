"""Count declared Lean statuses in the ranked Results table, not proofs."""
import json
import re
import sys
from pathlib import Path

STATUSES = {"✅": "full", "🟢": "partial_computer", "🟡": "partial", "⬜": "no_lean"}

def count_catalogue(text: str) -> dict:
    lines = text.splitlines()
    start = lines.index("## Results") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    counts = dict.fromkeys(STATUSES.values(), 0)
    paths = set()
    for line in lines[start:end]:
        if not line.startswith("| **"):
            continue
        cells = [field.strip() for field in line.strip("|").split("|")]
        if len(cells) != 4:
            raise ValueError(f"Unexpected ranked table layout: {line}")
        for title, status in zip(cells[::2], cells[1::2]):
            if not title and not status:
                continue
            match = re.search(r"\]\((results/[^)]+)\)", title)
            if not match or status not in STATUSES:
                raise ValueError(f"Invalid row: {title} / {status}")
            path = match.group(1).rstrip("/")
            if path in paths:
                raise ValueError(f"Duplicate result path: {path}")
            paths.add(path)
            counts[STATUSES[status]] += 1
    if not paths:
        raise ValueError("No ranked Results rows")
    return {"counts": counts, "total": len(paths)}

if __name__ == "__main__":
    print(json.dumps(count_catalogue(Path(sys.argv[1]).read_text(encoding="utf-8")), indent=2))
