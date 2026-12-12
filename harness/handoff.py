"""Render locally by default. Explicit --sync updates only a managed first comment."""
import argparse
import json
from pathlib import Path
import subprocess

from harness.workers import Ledger, render, require

REPO = "tjddnjs124/ai-research-harness-study"


def gh(path, method="GET", body=None):
    command = ["gh", "api", "--method", method, f"repos/{REPO}/{path}"]
    if body is not None:
        command.extend(["--input", "-"])
    out = subprocess.run(command, input=json.dumps({"body": body}) if body else None,
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def sync(state, issue, api=gh):
    require(type(issue) is int and issue > 0, "invalid issue")
    body = render(state)
    marker = body.splitlines()[0]
    path = f"issues/{issue}"
    target = api(path)
    require("pull_request" not in target and marker in (target.get("body") or ""),
            "issue is not bound to this hypothesis")
    comments = api(path + "/comments?per_page=1")
    if not comments:
        result = api(path + "/comments", "POST", body)
    else:
        first = comments[0]
        require(first["body"].startswith(marker + "\n"), "unmanaged first comment")
        if first["body"] == body:
            return first["html_url"]
        previous = json.loads(first["body"].split("~~~json\n")[1].split("\n~~~")[0])
        require(previous["run"] <= len(state["experiments"]), "newer experiment on GitHub")
        require(previous.get("revision", 0) < len(state["history"]), "stale handoff")
        result = api(f'issues/comments/{first["id"]}', "PATCH", body)
    saved = api(path + "/comments?per_page=1")[0]
    require(saved["id"] == result["id"] and saved["body"] == body, "read-back mismatch")
    return saved["html_url"]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--spec", type=Path, default=Path("cases/worker.json"))
    p.add_argument("--ledger", default=".git/research-workers.json")
    p.add_argument("--sync", type=int)
    args = p.parse_args()
    state = Ledger(args.ledger).read(json.loads(args.spec.read_text()))
    print(render(state) if args.sync is None else sync(state, args.sync))
