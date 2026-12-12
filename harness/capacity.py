"""Frozen synthetic event replay. No live connections or orders."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import multiprocessing
import json
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter_ns

from harness.workers import identity

SPEC = Path(__file__).resolve().parents[1] / "cases/worker.json"


def fixture(seed):
    rng = Random(seed)
    # Disjoint toy episodes. Signal and matched control are known at time zero.
    for _ in range(192):
        side, control = rng.choice([-1, 1]), rng.choice([-1, 1])
        changes = [rng.randint(-2, 2) for _ in range(12)]
        changes[0] += side
        entry = [(ms, rng.randrange(4)) for ms in (0, 100, 200)]
        exit_ = [(ms, rng.randrange(4)) for ms in (0, 100, 200)]
        yield side, control, changes, entry, exit_


def fill(events, latency, ahead, size):
    return min(size, max(0, sum(q for t, q in events if t >= latency) - ahead))


def simulate(seed, h):
    signal = control_sum = net = inventory = partial = 0
    for side, control, changes, entry, exit_ in fixture(seed):
        move = sum(changes[:h])
        signal += side * move
        control_sum += control * move
        bought = fill(entry, 100, 2, 3)
        sold = fill(exit_, 100, 2, bought)
        partial += int(0 < bought < 3)
        inventory += bought - sold
        # Integer toy prices. 1 tick maker improvement per side, 1 tick fee per fill unit.
        net += bought + sold * (1 + side * move) - (bought + sold)
    return signal, control_sum, net, inventory, partial


def independent(seed, h):
    # Separate event-by-event queue and signed cash ledger, same frozen input.
    scores, controls, cash, remaining, partials = [], [], 0, 0, 0
    for side, baseline, increments, first, second in fixture(seed):
        mid = 10000
        for t, delta in enumerate(increments, 1):
            mid += delta
            if t == h:
                break
        scores.append((mid - 10000) * side)
        controls.append((mid - 10000) * baseline)
        position = 0
        for entering, events in ((True, first), (False, second)):
            queue = 2
            for ms, volume in events:
                if ms < 100:
                    continue
                for _ in range(volume):
                    if queue:
                        queue -= 1
                    elif entering and position < 3:
                        position += 1
                        cash -= side * (10000 - side) + 1
                    elif not entering and position:
                        position -= 1
                        cash += side * (mid + side) - 1
            if entering and position in (1, 2):
                partials += 1
        remaining += position
        cash += side * 10000 * position  # carry at reference, never certify unclosed PnL
    return sum(scores), sum(controls), cash, remaining, partials


def discover(h):
    return simulate(17, h), perf_counter_ns()


def reproduce(h):
    start = perf_counter_ns()
    return independent(17, h), start


def arm(workers, requests, budget, unit_price):
    tasks = {}
    duplicates = 0
    spec = json.loads(SPEC.read_text())
    for h in requests:
        key = identity(spec | {"horizon_ms": h * 1000})
        if key in tasks:
            duplicates += 1
        tasks[key] = h
    selected = list(tasks.items())[:budget // 2]
    start = perf_counter_ns()
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(workers, mp_context=context) as pool, ProcessPoolExecutor(1, mp_context=context) as verifier:
        verifier.submit(abs, -1).result()
        futures = {pool.submit(discover, h): (k, h) for k, h in selected}
        reviews = {}
        for f in as_completed(futures):
            key, h = futures[f]
            values, end = f.result()
            reviews[verifier.submit(reproduce, h)] = key, h, values, end
        results = []
        for f in as_completed(reviews):
            key, h, values, end = reviews[f]
            check, begun = f.result()
            sig, ctrl, cash, unclosed, partials = values
            results.append(dict(id=key, seconds=h, reproduced=values == check,
                                wait_ms=round((begun - end) / 1e6, 4),
                                signal_sum=sig, control_sum=ctrl, partial_entries=partials,
                                residual_units=unclosed, net_ticks=None if unclosed else cash,
                                execution="hold" if unclosed else ("pass" if cash > 0 else "fail"),
                                check=list(check)))
    elapsed = (perf_counter_ns() - start) / 1e9
    results.sort(key=lambda r: r["seconds"])
    passed = sum(r["reproduced"] for r in results)
    units = 2 * len(results)
    waits = sorted(r["wait_ms"] for r in results)
    return dict(workers=workers, elapsed_s=elapsed, used_units=units, budget=budget,
                reproduced=passed, per_second=passed / elapsed, units_per_pass=units / passed if passed else None,
                money_per_pass=unit_price * units / passed if passed and unit_price is not None else None,
                requests=len(requests), duplicate_request_rate=duplicates / len(requests),
                duplicate_work_rate=1 - len({r["id"] for r in results}) / len(results),
                wait_median_ms=median(waits), wait_p95_ms=waits[(95 * len(waits) - 1) // 100],
                results=results)


def compare(count=12, workers=3, budget=24, unit_price=None, reverse=False):
    if not (1 <= count <= 12 and 2 <= workers <= 8 and budget >= 2):
        raise ValueError("1..12 horizons, 2..8 workers, budget >=2")
    if unit_price is not None and not (0 <= unit_price < float("inf")):
        raise ValueError("invalid price")
    requests = list(range(1, count+1)) + [1]  # deliberate duplicate
    raw = json.dumps(list(fixture(17)), separators=(",", ":")).encode()
    arms = [arm(n, requests, budget, unit_price) for n in ([workers, 1] if reverse else [1, workers])]
    one, many = sorted(arms, key=lambda a: a["workers"])
    if [r["id"] for r in one["results"]] != [r["id"] for r in many["results"]]:
        raise ValueError("different workloads")
    if any(a["reproduced"] != len(a["results"]) for a in arms):
        decision = "hold_reproduction"
    elif many["wait_median_ms"] > one["wait_median_ms"]:
        decision = "prioritize_verification"
    elif many["per_second"] <= one["per_second"]:
        decision = "hold_throughput"
    else:
        decision = "repeat_before_scaling"
    return dict(synthetic=True, seed=17, sha256=hashlib.sha256(raw).hexdigest(),
                decision=decision, arms=arms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=12)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--budget", type=int, default=24)
    parser.add_argument("--unit-price", type=float)
    parser.add_argument("--reverse", action="store_true")
    print(json.dumps(compare(**vars(parser.parse_args())), indent=2))
