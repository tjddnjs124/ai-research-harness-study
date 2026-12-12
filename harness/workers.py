"""Single-host persistent hypothesis register for the research harness."""
import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from harness.lifecycle import GateError, STALE_AFTER

FIELDS = ("pair", "signal", "horizon_ms", "execution", "data_snapshot")
CHECKS = {"latency", "queue", "partial_fill", "fees", "flat_inventory"}


def require(ok, reason):
    if not ok:
        raise GateError(reason)


def string(x):
    require(isinstance(x, str) and x.strip(), "missing text")
    return x.strip()


def identity(spec):
    keys = {k: string(spec.get(k)) for k in FIELDS if k != "horizon_ms"}
    keys["pair"] = keys["pair"].upper()
    keys["signal"] = " ".join(keys["signal"].split())
    h = spec.get("horizon_ms")
    require(type(h) is int and h > 0, "invalid horizon")
    keys["horizon_ms"] = h
    return hashlib.sha256(json.dumps(keys, sort_keys=True).encode()).hexdigest()


def transition(s, actor, action, now, d):
    owner = s["owner"]
    if action == "claim":
        expired = owner and now - datetime.fromisoformat(s["touched"]) >= STALE_AFTER
        require(not owner or expired, "already claimed")
        s["owner"] = actor
    elif action == "review":
        runs = s["experiments"]
        require(runs and d.get("run") == len(runs), "stale run")
        require(actor not in {runs[-1]["author"], owner}, "self review")
        require(d.get("verdict") in ("pass", "fail"), "invalid verdict")
        require(s["review"] == "pending", "already reviewed")
        runs[-1]["review"] = dict(reviewer=actor, verdict=d["verdict"],
                                  receipt=string(d.get("receipt")), at=now.isoformat())
        s["review"] = d["verdict"]
        return
    else:
        require(owner == actor, "not owner")
        require(now - datetime.fromisoformat(s["touched"]) < STALE_AFTER, "lease expired")
        if action == "release":
            s["owner"] = None
        elif action == "record":
            record(s, actor, now, d)
        else:
            require(action == "touch", "bad action")
    s["touched"] = now.isoformat()


def record(s, actor, now, d):
    for key in ("command", "commit", "next_action", "unresolved"):
        string(d.get(key))
    require(re.fullmatch("[a-f0-9]{40}", d["commit"]), "full commit required")
    require(isinstance(d.get("params"), dict), "parameters required")
    files = d.get("evidence")
    require(isinstance(files, list) and files, "missing evidence")
    for f in files:
        require(re.fullmatch(r"[a-zA-Z0-9_./-]+", string(f)) and
                not f.startswith("/") and ".." not in f.split("/"), "relative evidence path")
    require(d.get("prediction") in ("pass", "fail"), "missing prediction verdict")
    require(d.get("execution") in ("pass", "fail", "pending"), "missing execution verdict")
    if "fail" in (d["prediction"], d["execution"]):
        string(d.get("reason"))
    if d["execution"] == "pass":
        checks = d.get("checks", {})
        require(isinstance(checks, dict) and all(checks.get(k) is True for k in CHECKS),
                "missing execution checks")
        pnl = d.get("net_pnl")
        require(type(pnl) in (int, float) and 0 < pnl < float("inf"), "positive net PnL required")
    s["experiments"].append(dict(d, author=actor, at=now.isoformat(), review=None))
    s.update(last_commit=d["commit"], evidence=files, next_action=d["next_action"],
             unresolved=d["unresolved"], prediction=d["prediction"], execution=d["execution"],
             review="pending", publication="pending")


class Ledger:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        if self.path.exists():
            return json.loads(self.path.read_text(encoding="utf8"))
        return {}

    def read(self, spec):
        return self.load()[identity(spec)]

    def apply(self, spec, actor, action, **data):
        actor = string(actor).casefold()
        key = identity(spec)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with Path(str(self.path) + ".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            book = self.load()
            now = datetime.now(timezone.utc)
            if key not in book:
                require(action == "claim", "claim first")
                book[key] = dict(id=key, target=string(spec.get("target")), scope=string(spec.get("scope")),
                                 definition={k: spec[k] for k in FIELDS}, owner=None,
                                 data_snapshot=spec["data_snapshot"], last_commit=None, evidence=[],
                                 unresolved=string(spec.get("unresolved")), next_action=string(spec.get("next_action")),
                                 prediction="pending", execution="pending", review="pending",
                                 publication="pending", experiments=[], history=[])
            s = book[key]
            transition(s, actor, action, now, data)
            s["history"].append([now.isoformat(), actor, action, len(s["experiments"])])
            output = json.dumps(book, ensure_ascii=False, indent=2, allow_nan=False)
            with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=self.path.parent,
                                             delete=False) as tmp:
                tmp.write(output)
                tmp.flush()
                os.fsync(tmp.fileno())
            os.replace(tmp.name, self.path)
            return s


def render(s):
    view = {k: v for k, v in s.items() if k not in {"experiments", "history"}}
    view["revision"] = len(s["history"])
    view["run"] = len(s["experiments"])
    if view["run"]:
        view["latest"] = s["experiments"][-1]
    lines = [f'<!-- hypothesis:{s["id"]} -->', '## 연구 인계', '~~~json',
             json.dumps(view, ensure_ascii=False, indent=2), '~~~']
    if s["last_commit"]:
        base = 'https://github.com/tjddnjs124/ai-research-harness-study'
        sha = s["last_commit"]
        lines.append(f'[고정 커밋]({base}/commit/{sha})')
        lines.extend(f'- [{p}]({base}/blob/{sha}/{p})' for p in s["evidence"])
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["claim", "touch", "release", "record", "review", "show", "comment"])
    p.add_argument("--spec", type=Path, default=Path("cases/worker.json"))
    p.add_argument("--ledger", default=".git/research-workers.json")
    p.add_argument("--actor")
    p.add_argument("--input", type=Path)
    a = p.parse_args()
    db = Ledger(a.ledger)
    spec = json.loads(a.spec.read_text())
    if a.action in ("comment", "show"):
        s = db.read(spec)
    else:
        args = json.loads(a.input.read_text()) if a.input else {}
        s = db.apply(spec, a.actor, a.action, **args)
    print(render(s) if a.action == "comment" else json.dumps(s, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
