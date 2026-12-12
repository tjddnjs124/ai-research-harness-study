"""Attach the synthetic 1s result to the sample claim. No publication or human review."""
import argparse
import json
from pathlib import Path

from harness.capacity import SPEC, independent
from harness.workers import Ledger, identity, require, render

REPORT = "evidence/worker-run.json"


def attach(db, actor, commit):
    spec = json.loads(SPEC.read_text())
    report = json.loads(Path(REPORT).read_text())
    key = identity(spec)
    require(report["synthetic"] and report["seed"] == 17, "unexpected input")
    rows = [r for a in report["arms"] for r in a["results"] if r["id"] == key]
    require(len(rows) == 2, "missing paired result")
    check = list(independent(17, 1))
    for r in rows:
        require(r["reproduced"] and r["check"] == check and r["seconds"] == 1 and
                [r["signal_sum"], r["control_sum"], r["residual_units"], r["partial_entries"]]
                == [check[0], check[1], check[3], check[4]], "replay mismatch")
        require(r["net_ticks"] is None and r["execution"] == "hold", "fixture expected inventory")
    return db.apply(spec, actor, "record", params={"seed": 17, "arrival_ms": 100,
                    "queue": 2, "order_units": 3}, command="python3 -m harness.capacity",
                    commit=commit, evidence=[REPORT, "evidence/worker-trials.json", "docs/workers.md"],
                    prediction="pass" if check[0] > check[1] else "fail", execution="pending",
                    reason="합성 입력만 검증. 미청산 잔량으로 순손익 판정 보류",
                    unresolved=f"독립 에피소드별 잔량 합계 {check[3]}단위. 실데이터 재현 미실시",
                    next_action="동결한 수신 시각 데이터로 대조군 재검증 및 잔량 처리 검토")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ledger", default=".git/research-workers.json")
    p.add_argument("--actor", required=True)
    p.add_argument("--commit", required=True)
    a = p.parse_args()
    print(render(attach(Ledger(a.ledger), a.actor, a.commit)))
