import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import replay
import catalogue


class Audit(unittest.TestCase):
    def setUp(self):
        self.events, self.papers, self.slugs = map(replay.rows, ["events", "manuscripts", "catalogue"])

    def report(self):
        return replay.summarize(self.events, self.papers, self.slugs)

    def test_counts(self):
        r = self.report()
        self.assertEqual(r["six_hours"], [171, 151])
        self.assertEqual(r["hourly_issue_pr"][0], [54, 32])
        self.assertEqual(r["merged_pr_seconds"], [[1386, 746], [1389, 2897]])
        self.assertEqual(len(r["changes"]), 5)
        self.assertEqual([sum(x.values()) for x in r["catalogue"].values()], [202, 206, 282])

    def test_duplicate(self):
        self.events.append(self.events[0])
        self.assertRaisesRegex(ValueError, "duplicate event", self.report)

    def test_missing(self):
        self.events.pop()
        self.assertRaisesRegex(ValueError, "coverage", self.report)

    def test_bad_time(self):
        self.events[0]["created_at"] = "2026-12-11T17:00:00Z"
        self.assertRaisesRegex(ValueError, "time window", self.report)

    def test_naive_time(self):
        self.assertRaises(ValueError, replay.parse, "2026-12-11T20:00:18")

    def test_wrong_pr(self):
        self.papers[0]["pr"] = "1360"
        self.assertRaisesRegex(ValueError, "PR join", self.report)

    def test_missing_merge(self):
        next(x for x in self.papers if x["merged_at"])["merge_sha"] = ""
        self.assertRaisesRegex(ValueError, "merge evidence", self.report)

    def test_duplicate_slug(self):
        self.slugs.append(self.slugs[0])
        self.assertRaisesRegex(ValueError, "duplicate slug", self.report)

    def test_bad_blob(self):
        self.assertRaisesRegex(ValueError, "blob mismatch", catalogue.parse, __file__, catalogue.BLOBS[0])

    def test_overlap(self):
        paths, integration = (json.loads((ROOT / "evidence" / (n + ".json")).read_text())
                              for n in ("paths", "integration"))
        r = replay.overlap(paths, integration, self.papers)
        self.assertEqual((r["matches"], r["unique"], r["integration_paths"]), (102, 120, 537))
        self.assertEqual(sum(v == 19 for v in r["shared"].values()), 6)
        paths["1386"].pop()
        self.assertRaisesRegex(ValueError, "file count", replay.overlap, paths, integration, self.papers)

    def test_blob_sample(self):
        samples = replay.rows("blob-sample")
        self.assertEqual([x["pr"] for x in samples if x["source_blob"] == x["integration_blob"]], ["1519"])

    def test_merges_in_window(self):
        merged = [x for x in replay.rows("closed") if x["merged_at"]]
        self.assertEqual(len(merged), 5)
        self.assertEqual(sum((replay.parse(x["merged_at"]) - replay.ZERO).total_seconds() < 21600
                             for x in merged), 4)
