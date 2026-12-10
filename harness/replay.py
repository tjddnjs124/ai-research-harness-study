"""Replay a JSON case file through the lifecycle registry and report outcomes."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

from harness.lifecycle import GateError, Registry


def run_case(case: dict) -> tuple[Registry, list[dict]]:
    reg = Registry()
    outcomes = []
    for i, ev in enumerate(case["events"]):
        at = datetime.fromisoformat(ev["at"])
        op, tid, a = ev["op"], ev.get("target"), ev.get("args", {})
        try:
            if op == "propose":
                reg.propose(tid, a["statement"], a["author_role"])
            elif op == "eligible":
                reg.mark_eligible(tid, a["checked"], at)
            elif op == "claim":
                reg.claim(tid, a["role"], a["scope"], at)
            elif op == "touch":
                reg.touch(tid, a["role"], at)
            elif op == "release":
                reg.release(tid, a["role"], at)
            elif op == "release_stale":
                outcomes.append({"i": i, "op": op, "released": reg.release_stale(at)})
                continue
            elif op == "advance":
                reg.advance(tid, a["state"], a.get("why", ""), at)
            elif op == "review":
                reg.review(tid, a["role"], a["verdict"], at)
            elif op == "verify":
                reg.verify(tid, a["checks"], at)
            elif op == "publish":
                reg.publish(tid, a["scope_limits"], at)
            elif op == "withdraw":
                reg.withdraw(tid, a["evidence"], at)
            else:
                raise ValueError(f"unknown op {op}")
            if "expect_error" in ev:
                raise AssertionError(f"event {i} ({op} {tid}) should have been refused")
            outcomes.append({"i": i, "op": op, "target": tid, "ok": True})
        except GateError as e:
            want = ev.get("expect_error")
            if want is None or want not in str(e):
                raise AssertionError(f"event {i} ({op} {tid}) refused unexpectedly: {e}") from e
            outcomes.append({"i": i, "op": op, "target": tid, "refused": str(e)})
    return reg, outcomes


if __name__ == "__main__":
    case = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    reg, outcomes = run_case(case)
    for o in outcomes:
        if "refused" in o or "released" in o:
            print(json.dumps(o, ensure_ascii=False))
    for t in reg.targets.values():
        holder = t.lease.role if t.lease else "-"
        print(f"{t.target_id:32} {t.state:10} lease={holder}")
