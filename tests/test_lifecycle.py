import json
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from harness.lifecycle import GateError, Registry
from harness.replay import run_case

T0 = datetime.fromisoformat("2026-12-10T09:00:00+09:00")
CASE = Path(__file__).resolve().parents[1] / "cases" / "quant-pilot.json"


def ready(reg, tid="t", author="W1"):
    reg.propose(tid, f"exact {tid}", author)
    reg.mark_eligible(tid, ["src"], T0)
    reg.claim(tid, author, "scope", T0)
    reg.advance(tid, "exploring", "", T0)
    reg.advance(tid, "candidate", "found", T0)


class GateTests(unittest.TestCase):
    def test_duplicate_exact_target_refused_but_rejected_can_be_retried(self):
        reg = Registry()
        reg.propose("a", "Exact Claim", "W1")
        with self.assertRaises(GateError):
            reg.propose("b", " exact claim ", "W2")
        reg.advance("a", "rejected", "why", T0)
        reg.propose("b", "exact claim", "W2")

    def test_eligibility_needs_checked_sources(self):
        reg = Registry()
        reg.propose("a", "x", "W1")
        with self.assertRaises(GateError):
            reg.mark_eligible("a", [], T0)

    def test_one_lease_and_stale_release_after_four_hours(self):
        reg = Registry()
        reg.propose("a", "x", "W1")
        reg.mark_eligible("a", ["s"], T0)
        reg.claim("a", "W1", "s", T0)
        reg.advance("a", "exploring", "", T0)
        with self.assertRaises(GateError):
            reg.claim("a", "W2", "s", T0 + timedelta(hours=3, minutes=59))
        self.assertEqual(reg.release_stale(T0 + timedelta(hours=3, minutes=59)), [])
        self.assertEqual(reg.release_stale(T0 + timedelta(hours=4)), ["a"])
        reg.advance("a", "parked", "stalled", T0 + timedelta(hours=4))
        reg.claim("a", "W2", "fresh scope", T0 + timedelta(hours=5))

    def test_anonymous_role_refused(self):
        reg = Registry()
        reg.propose("a", "x", "W1")
        reg.mark_eligible("a", ["s"], T0)
        with self.assertRaises(GateError):
            reg.claim("a", "agent", "s", T0)

    def test_self_review_refused_and_rejecting_review_reopens(self):
        reg = Registry()
        ready(reg)
        with self.assertRaises(GateError):
            reg.review("t", "W1", "accept", T0)
        reg.review("t", "W4", "gap in OOS split", T0)
        self.assertEqual(reg.targets["t"].state, "exploring")

    def test_queued_or_unrun_check_is_not_pass(self):
        reg = Registry()
        ready(reg)
        reg.review("t", "W4", "accept", T0)
        for status in ("queued", "unrun", "failed", "cancelled"):
            with self.assertRaises(GateError):
                reg.verify("t", [{"name": "oos", "status": status}], T0)
        self.assertEqual(reg.targets["t"].state, "reviewed")

    def test_publish_needs_review_verification_and_scope(self):
        reg = Registry()
        ready(reg)
        with self.assertRaises(GateError):
            reg.publish("t", ["scope"], T0)
        reg.review("t", "W4", "accept", T0)
        with self.assertRaises(GateError):
            reg.publish("t", ["scope"], T0)  # reviewed but not verified
        reg.verify("t", [{"name": "oos", "status": "pass"}], T0)
        with self.assertRaises(GateError):
            reg.publish("t", [], T0)
        reg.publish("t", ["0bp fee assumption"], T0)
        self.assertIsNone(reg.targets["t"].lease)

    def test_withdrawal_needs_evidence_and_keeps_log(self):
        reg = Registry()
        ready(reg)
        reg.review("t", "W4", "accept", T0)
        reg.verify("t", [{"name": "bt", "status": "pass"}], T0)
        reg.publish("t", ["sample A"], T0)
        with self.assertRaises(GateError):
            reg.withdraw("t", "", T0)
        reg.withdraw("t", "sample truncated", T0)
        self.assertEqual(reg.targets["t"].log[-1][1], "published->withdrawn")

    def test_work_needs_claim(self):
        reg = Registry()
        reg.propose("a", "x", "W1")
        reg.mark_eligible("a", ["s"], T0)
        with self.assertRaises(GateError):
            reg.advance("a", "exploring", "", T0)


class QuantCaseTests(unittest.TestCase):
    def test_current_quant_portfolio_replays_to_expected_states(self):
        case = json.loads(CASE.read_text(encoding="utf-8"))
        reg, outcomes = run_case(case)
        self.assertEqual({k: t.state for k, t in reg.targets.items()}, case["expected"])
        stale = [o["released"] for o in outcomes if o["op"] == "release_stale"]
        self.assertEqual(stale, [case["expected_stale_release_2026-12-10T21:00"]])
        refused = [o for o in outcomes if "refused" in o]
        self.assertEqual(len(refused), 5)

    def test_no_candidate_is_published_without_oos(self):
        reg, _ = run_case(json.loads(CASE.read_text(encoding="utf-8")))
        published = [t for t in reg.targets.values() if t.state == "published"]
        self.assertEqual(published, [])


if __name__ == "__main__":
    unittest.main()
