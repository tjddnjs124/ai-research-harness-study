"""Minimal research lifecycle with the gates learned from the three studied sources.

Not Cinna Davis's harness. This encodes the public rules as checks:
- exact-target duplicate gate before claim (solved-conjectures AGENTS.md)
- at most one active claim lease per target; stale lease release after 4 h (issue #111)
- reviewer must differ from author; checks must actually pass, not be queued (AGENTS.md step 3)
- publish only after review + verification + scope; withdrawal keeps history (11/29 audit)
- worker roles named explicitly because all agents may share one account (DOPPLERGEIST #39)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

STALE_AFTER = timedelta(hours=4)

TRANSITIONS = {
    "proposed": {"eligible", "rejected", "prior_resolved"},
    "eligible": {"claimed", "rejected", "prior_resolved"},
    "claimed": {"exploring", "eligible"},
    "exploring": {"candidate", "parked", "rejected", "eligible"},
    "parked": {"claimed", "rejected"},
    "candidate": {"reviewed", "exploring", "rejected", "parked"},
    "reviewed": {"verified", "exploring", "rejected"},
    "verified": {"published", "exploring", "rejected"},
    "published": {"withdrawn"},
    "rejected": set(),
    "prior_resolved": set(),
    "withdrawn": set(),
}
PASSING = {"pass"}


class GateError(Exception):
    """A transition was refused by a lifecycle gate."""


@dataclass
class Lease:
    role: str
    scope: str
    last_activity: datetime


@dataclass
class Target:
    target_id: str
    exact_statement: str
    author_role: str
    state: str = "proposed"
    lease: Lease | None = None
    reviews: list[dict] = field(default_factory=list)
    checks: list[dict] = field(default_factory=list)
    scope_limits: list[str] = field(default_factory=list)
    log: list[tuple[str, str, str]] = field(default_factory=list)


class Registry:
    def __init__(self) -> None:
        self.targets: dict[str, Target] = {}

    # --- eligibility and duplicate gate -------------------------------------------------
    def propose(self, target_id: str, exact_statement: str, author_role: str) -> Target:
        key = exact_statement.strip().lower()
        for t in self.targets.values():
            if t.exact_statement.strip().lower() == key and t.state not in {"rejected", "withdrawn"}:
                raise GateError(f"duplicate exact target: {t.target_id}")
        if target_id in self.targets:
            raise GateError(f"target id already used: {target_id}")
        t = Target(target_id, exact_statement, author_role)
        self.targets[target_id] = t
        return t

    def _move(self, t: Target, new: str, why: str, at: datetime) -> None:
        if new not in TRANSITIONS[t.state]:
            raise GateError(f"{t.target_id}: {t.state} -> {new} not allowed")
        t.log.append((at.isoformat(), f"{t.state}->{new}", why))
        t.state = new
        if not TRANSITIONS[new] or new == "published":
            t.lease = None  # terminal or published work releases its claim

    def mark_eligible(self, tid: str, checked_sources: list[str], at: datetime) -> None:
        if not checked_sources:
            raise GateError("eligibility needs recorded prior-work checks")
        self._move(self.targets[tid], "eligible", "checked: " + ", ".join(checked_sources), at)

    # --- claim lease ------------------------------------------------------------------
    def claim(self, tid: str, role: str, scope: str, at: datetime) -> None:
        t = self.targets[tid]
        if not role or role.lower() in {"agent", "bot", "me"}:
            raise GateError("name the worker role explicitly")
        if t.lease and at - t.lease.last_activity < STALE_AFTER:
            raise GateError(f"active claim by {t.lease.role}")
        t.lease = Lease(role, scope, at)
        self._move(t, "claimed", f"{role}: {scope}", at)

    def touch(self, tid: str, role: str, at: datetime) -> None:
        t = self.targets[tid]
        if not t.lease or t.lease.role != role:
            raise GateError("only the lease holder can renew it")
        t.lease.last_activity = at

    def release_stale(self, at: datetime) -> list[str]:
        released = []
        for t in self.targets.values():
            if t.lease and at - t.lease.last_activity >= STALE_AFTER:
                t.log.append((at.isoformat(), "lease-release", f"stale {t.lease.role}"))
                t.lease = None
                released.append(t.target_id)
        return released

    def release(self, tid: str, role: str, at: datetime) -> None:
        t = self.targets[tid]
        if t.lease and t.lease.role == role:
            t.lease = None
            t.log.append((at.isoformat(), "lease-release", role))

    # --- work states ------------------------------------------------------------------
    def advance(self, tid: str, new: str, why: str, at: datetime) -> None:
        t = self.targets[tid]
        if new in {"reviewed", "verified", "published"}:
            raise GateError(f"use the dedicated gate for {new}")
        if new in {"exploring", "candidate"} and t.lease is None:
            raise GateError("work needs an active claim")
        if new == "rejected" and not why:
            raise GateError("record why")
        if t.lease:
            t.lease.last_activity = at  # recorded work renews the claim
        self._move(t, new, why, at)

    def review(self, tid: str, reviewer_role: str, verdict: str, at: datetime) -> None:
        t = self.targets[tid]
        if reviewer_role == t.author_role:
            raise GateError("reviewer must be independent of the author")
        t.reviews.append({"role": reviewer_role, "verdict": verdict})
        if verdict != "accept":
            self._move(t, "exploring", f"review by {reviewer_role}: {verdict}", at)
            return
        self._move(t, "reviewed", f"review by {reviewer_role}", at)

    def verify(self, tid: str, checks: list[dict], at: datetime) -> None:
        t = self.targets[tid]
        if not checks:
            raise GateError("no checks")
        bad = [c["name"] for c in checks if c["status"] not in PASSING]
        t.checks.extend(checks)
        if bad:
            raise GateError("not passed (unrun/queued/failed is not PASS): " + ", ".join(bad))
        self._move(t, "verified", ", ".join(c["name"] for c in checks), at)

    def publish(self, tid: str, scope_limits: list[str], at: datetime) -> None:
        t = self.targets[tid]
        if not any(r["verdict"] == "accept" for r in t.reviews):
            raise GateError("no accepting independent review")
        if not scope_limits:
            raise GateError("state the exact scope and its limits")
        t.scope_limits = scope_limits
        self._move(t, "published", "scope: " + "; ".join(scope_limits), at)

    def withdraw(self, tid: str, evidence: str, at: datetime) -> None:
        if not evidence:
            raise GateError("withdrawal needs primary evidence")
        self._move(self.targets[tid], "withdrawn", evidence, at)
