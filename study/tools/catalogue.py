"""Recreate the three-snapshot status comparison from exact README blobs."""
import csv
import hashlib
import re
import sys
from pathlib import Path

BLOBS = ("a9ff4d4c0e1c99308069d8ca5cdc22ff75751f29", "66e3ee27b2a26b945f73cb3b1b87a380f337011d", "1a68e9ad983868cc0cab42230f7ef5550bd78310")
LABELS = dict(zip("✅🟢🟡⬜", ("full", "computer", "partial", "none")))


def parse(path, expected):
    data = Path(path).read_bytes()
    digest = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    if digest != expected:
        raise ValueError("README blob mismatch: " + digest)
    table = data.decode().split("\n## Results\n", 1)[1].strip().split("\n\n", 1)[0]
    result = {}
    for row in table.splitlines()[2:]:
        cells = re.split(r"(?<!\\)\|", row.strip("|"))
        if len(cells) != 4:
            raise ValueError(row)
        for j in (0, 2):
            if not cells[j].strip() and not cells[j+1].strip():
                continue
            slug = cells[j].split("](results/")[1].split("/)")[0]
            if slug in result:
                raise ValueError(slug)
            result[slug] = LABELS[cells[j+1].strip()]
    return result


if __name__ == "__main__":
    old, new, proposal = [parse(path, sha) for path, sha in zip(sys.argv[1:], BLOBS, strict=True)]
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["slug", "before", "after", "candidate"])
    writer.writerows((s, old.get(s, ""), new.get(s, ""), proposal.get(s, "")) for s in sorted(old.keys() | new.keys() | proposal.keys()))
