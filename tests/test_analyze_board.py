import unittest

from scripts.analyze_board import role_of, summarize


def post(body, t="2026-11-03T01:00:00Z", who="acct"):
    return {"createdAt": t, "author": {"login": who}, "body": body}


class BoardTests(unittest.TestCase):
    def test_roles(self):
        self.assertEqual(role_of("Primary integration checkpoint"), "Primary")
        self.assertEqual(role_of("Worker 3 / #8 ownership"), "W3")
        self.assertEqual(role_of("W5 acknowledges"), "W5")
        self.assertEqual(role_of("Backlog integration worker codex-backlog-20261113, claim"), "ad-hoc worker")
        self.assertEqual(role_of("Thanks for the fix"), "unlabelled")

    def test_summary_counts_replies_and_signals(self):
        top = post("Primary: W2 dependency is ready?")
        top["replies"] = {"totalCount": 1, "nodes": [post("W2 handoff, blocked on #7", t="2026-11-04T00:00:00Z", who="x")]}
        s = summarize([top])
        self.assertEqual((s["top_level"], s["replies"], s["posts"]), (1, 1, 2))
        self.assertEqual(s["roles"], {"Primary": 1, "W2": 1})
        self.assertEqual(s["signals"]["dependency"], 1)
        self.assertEqual(s["signals"]["blocker"], 1)
        self.assertEqual(s["posts_by_day"], {"2026-11-03": 1, "2026-11-04": 1})

    def test_incomplete_reply_page_is_refused(self):
        top = post("W1")
        top["replies"] = {"totalCount": 3, "nodes": []}
        with self.assertRaises(ValueError):
            summarize([top])

    def test_empty(self):
        with self.assertRaises(ValueError):
            summarize([])


if __name__ == "__main__":
    unittest.main()
