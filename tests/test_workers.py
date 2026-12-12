import json
import tempfile
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from harness.workers import Ledger, GateError, identity, render
from harness.capacity import compare, fill, simulate, independent

SPEC = json.loads(Path("cases/worker.json").read_text())
SHA = 'b'*40


def claim(path, name):
    try:
        Ledger(path).apply(SPEC, name, "claim")
        return True
    except GateError:
        return False


class WorkerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'work.json'
        self.db = Ledger(self.path)
        self.do("claim")

    def do(self, action, actor="alice", **kw):
        return self.db.apply(SPEC, actor, action, **kw)

    def record(self, **kw):
        args = dict(params={"threshold": 1}, command="python3 -m harness.capacity",
                    commit=SHA, evidence=["evidence/worker-run.json"], prediction="pass",
                    execution="pending", unresolved="queue", next_action="replay")
        return self.do("record", **(args | kw))

    def test_identity(self):
        self.assertEqual(identity(SPEC), identity(SPEC | {"pair": " btc/krw "}))
        for key in ("signal", "execution", "data_snapshot", "pair", "horizon_ms"):
            value = 2000 if key == "horizon_ms" else "new"
            self.assertNotEqual(identity(SPEC), identity(SPEC | {key: value}))

    def test_collision(self):
        with ProcessPoolExecutor(2) as pool:
            f = [pool.submit(claim, self.path.parent/'shared', w) for w in ('W1','W2')]
            self.assertEqual(sum(x.result() for x in f), 1)

    def test_resume(self):
        self.record(prediction="fail", reason="control stronger")
        s = self.record(params={"threshold": 3})
        self.assertEqual(len(s['experiments']), 2)
        self.assertEqual(s['experiments'][0]['reason'], "control stronger")
        self.assertEqual(Ledger(self.path).read(SPEC), s)
        self.assertIn(SHA, render(s))
        with self.assertRaises(GateError):
            self.do("release", "eve")
        self.do("release")
        self.assertEqual(self.do("claim", "eve")["owner"], "eve")

    def test_gate(self):
        self.record()
        with self.assertRaises(GateError):
            self.do("review", "ALICE", run=1, verdict="pass", receipt="audit")
        s = self.do("review", "bob", run=1, verdict="pass", receipt="audit")
        self.assertEqual(s["execution"], "pending")
        self.assertEqual(s["publication"], "pending")
        with self.assertRaises(GateError):
            self.record(execution="pass")
        s = self.record()
        self.assertEqual(s["review"], "pending")
        with self.assertRaises(GateError):
            self.do("review", "bob", run=1, verdict="pass", receipt="stale")

    def test_execution(self):
        with self.assertRaises(GateError):
            self.record(execution="fail")
        with self.assertRaises(GateError):
            self.record(execution="pass", checks={"latency": True})
        with self.assertRaises(GateError):
            self.record(prediction="fail")
        self.assertEqual(fill([(0,10),(3,4)], 1, 3, 4), 1)
        self.assertEqual(fill([(1,7)], 1, 2, 4), 4)

    def test_independent(self):
        for h in (1,2,3):
            self.assertEqual(simulate(17,h), independent(17,h))

    def test_budget(self):
        report = compare(4, 2, 2)
        for row in report["arms"]:
            self.assertLessEqual(row["used_units"], 2)
            self.assertEqual(row["reproduced"], 1)
            self.assertIsNone(row["money_per_pass"])

    def test_residual_blocks_pnl(self):
        self.assertEqual(simulate(17, 1), (195, 9, 116, 135, 87))
        row = compare(1, 2, 2, unit_price=3)["arms"][0]
        self.assertEqual(row["money_per_pass"], 6)
        self.assertIsNone(row["results"][0]["net_ticks"])
        self.assertEqual(row["results"][0]["execution"], "hold")

    def test_lease(self):
        self.do("touch")
        data = json.loads(self.path.read_text())
        data[identity(SPEC)]["touched"] = "2020-01-01T00:00:00+00:00"
        self.path.write_text(json.dumps(data))
        with self.assertRaises(GateError):
            self.record()
        self.assertEqual(self.do("claim", "eve")["owner"], "eve")

    def test_full_checks(self):
        keys = ["latency", "queue", "partial_fill", "fees", "flat_inventory"]
        kwargs = dict(execution="pass", checks=dict.fromkeys(keys, True))
        with self.assertRaises(GateError):
            self.record(**kwargs, net_pnl=0)
        self.assertEqual(self.record(**kwargs, net_pnl=1)["prediction"], "pass")

    def test_managed_comment(self):
        from harness.handoff import sync
        s = self.db.read(SPEC)
        marker = render(s).splitlines()[0]
        comments, writes = [], []

        def api(path, method="GET", body=None):
            if method == "GET":
                return comments if "comments" in path else {"body": marker}
            writes.append(method)
            comments[:] = [dict(body=body, id=2, html_url="url")]
            return comments[0]

        self.assertEqual(sync(s, 1, api), "url")
        sync(s, 1, api)
        new = self.record()
        sync(new, 1, api)
        self.assertEqual(writes, ["POST", "PATCH"])
        with self.assertRaises(GateError):
            sync(s, 1, api)
        comments[0]["body"] = "someone else's note"
        with self.assertRaises(GateError):
            sync(new, 1, api)

    def test_register_run(self):
        from harness.register_run import attach
        state = attach(self.db, "alice", SHA)
        self.assertEqual((state["prediction"], state["execution"], state["review"]),
                         ("pass", "pending", "pending"))
