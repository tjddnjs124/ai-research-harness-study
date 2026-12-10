"""Summarize a GitHub Discussion coordination board exported as JSON.

Input: list of top-level comments, each {"createdAt", "author": {"login"}, "body",
"replies": {"totalCount", "nodes": [{"createdAt", "author", "body"}]}}.
Counts are heuristics on the opening words of each post, not ground truth.
"""
import collections
import json
import re
import sys
from pathlib import Path

ROLE = re.compile(
    r"\b(?:(Primary)|(?:Worker|W)\s*([0-5])\b|(Verifier|Reviewer|Coordinator)|"
    r"(?:worker|integration worker)\s+`?([a-z][\w-]*-\d{6,})`?)",
    re.I,
)
SIGNALS = {
    "dependency": r"depend",
    "handoff": r"hand.?off",
    "blocker": r"\bblock",
    "failure_reported": r"\bfail",
    "inconclusive": r"inconclusive",
    "user_directive": r"user directive|from the user|owner[- ]request|user request",
    "acknowledgement": r"\backnowledg",
    "question": r"\?",
    "correction": r"\bcorrect(ion|ed)\b|supersede|retract",
    "read_only_check": r"read-only",
    "claim": r"\bclaim(ing|ed)?\b",
}


def role_of(body: str) -> str:
    m = ROLE.search(body[:240])
    if not m:
        return "unlabelled"
    if m.group(1):
        return "Primary"
    if m.group(2) is not None:
        return f"W{m.group(2)}"
    if m.group(3):
        return m.group(3).title()
    return "ad-hoc worker"


def flatten(comments):
    for c in comments:
        yield "top", c
        for r in c.get("replies", {}).get("nodes", []):
            yield "reply", r


def summarize(comments) -> dict:
    posts = list(flatten(comments))
    if not posts:
        raise ValueError("empty board")
    replies_declared = sum(c.get("replies", {}).get("totalCount", 0) for c in comments)
    replies_seen = sum(1 for k, _ in posts if k == "reply")
    if replies_seen != replies_declared:
        raise ValueError(f"incomplete replies: {replies_seen}/{replies_declared}")
    roles = collections.Counter(role_of(p["body"]) for _, p in posts)
    days = collections.Counter(p["createdAt"][:10] for _, p in posts)
    authors = collections.Counter(p["author"]["login"] if p.get("author") else "ghost" for _, p in posts)
    signals = {k: sum(1 for _, p in posts if re.search(v, p["body"], re.I)) for k, v in SIGNALS.items()}
    lengths = sorted(len(p["body"]) for _, p in posts)
    times = sorted(p["createdAt"] for _, p in posts)
    return {
        "top_level": len(comments),
        "replies": replies_seen,
        "posts": len(posts),
        "first": times[0],
        "last": times[-1],
        "distinct_accounts": len(authors),
        "owner_account_share": round(authors.most_common(1)[0][1] / len(posts), 4),
        "roles": dict(roles.most_common()),
        "posts_by_day": dict(sorted(days.items())),
        "signals": signals,
        "median_chars": lengths[len(lengths) // 2],
    }


if __name__ == "__main__":
    print(json.dumps(summarize(json.loads(Path(sys.argv[1]).read_text())), indent=2, ensure_ascii=False))
