#!/usr/bin/env python3
# AI assistance: An Anthropic model assisted the original calculation; OpenAI GPT-6 assisted the checked output contract.
"""Recompute filing-clustered misattribution contrasts from corrected stored outputs.

Resampling uses the original fixed-seed algorithm and percentile indices. An
interval excluding zero describes this resampling distribution, not invariance
to a new filing population. The observed sample is not a random population draw.

Use --json for the complete result consumed by reproduce.py. Default output is
human-readable. No network or model execution is performed.
"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
RESULTS = HERE / "hard_results.corrected.jsonl"

# (label, condition X, condition Y, what the comparison tests)
PAIRS = [
    ("A vs B", "a", "b", "grid destroyed vs intact"),
    ("B vs C", "c", "b", "grid vs CSV (drop = C - B)"),
    ("C vs D", "c", "d", "CSV vs unaligned pipe"),
    ("C vs E", "c", "e", "CSV vs separators stripped"),
]


def load():
    rows = []
    for line in RESULTS.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        # rows written before the A/B split carry no condition; they are all A
        if not r.get("condition"):
            r["condition"] = "a"
        rows.append(r)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=10000, help="bootstrap resamples")
    ap.add_argument("--seed", type=int, default=20260724)
    ap.add_argument("--json", action="store_true", help="emit one complete structured result")
    a = ap.parse_args()
    if a.n < 40:
        ap.error("--n must be at least 40 for these percentile indices")

    def display(*args):
        if not a.json:
            print(*args)

    result_rows = []

    rows = load()
    fair = {r["ticker"] for r in rows if r["condition"] == "a"}
    models = sorted({r["model"] for r in rows if r["model"] != "qwen3.6:27b-q8_0"})

    # (model, condition, ticker) -> misattribution count, and the set of conditions present
    mis = defaultdict(int)
    have = defaultdict(set)
    for r in rows:
        if r["ticker"] not in fair:
            continue
        key = (r["model"], r["condition"])
        have[key].add(r["ticker"])
        if r["verdict"] == "MISATTRIBUTED":
            mis[(r["model"], r["condition"], r["ticker"])] += 1

    tickers = sorted(fair)
    display(f"cluster bootstrap: {a.n} resamples of {len(tickers)} filings, seed {a.seed}")
    display("A vs B uses A-B; B vs C uses C-B; C vs D uses C-D; C vs E uses C-E.\n")

    for label, cx, cy, note in PAIRS:
        display(f"=== {label}  ({note}) ===")
        display(f"  {'model':18s} {'drop':>6s} {'95% CI':>16s}   survives")
        survived = 0
        eligible = 0
        for m in models:
            if not have.get((m, cx)) or not have.get((m, cy)):
                display(f"  {m:18s} {'--':>6s} {'no data':>16s}")
                continue
            eligible += 1
            per = {t: mis[(m, cx, t)] - mis[(m, cy, t)] for t in tickers}
            obs = sum(per.values())
            rng = random.Random(a.seed)
            draws = []
            n_t = len(tickers)
            for _ in range(a.n):
                draws.append(sum(per[tickers[rng.randrange(n_t)]] for _ in range(n_t)))
            draws.sort()
            lo = draws[int(0.025 * a.n)]
            hi = draws[int(0.975 * a.n) - 1]
            ok = lo > 0 or hi < 0
            survived += ok
            result_rows.append({"pair": label, "model": m, "drop": obs,
                                "ci": [lo, hi], "excludes_zero": ok})
            display(f"  {m:18s} {obs:6d} {f'[{lo}, {hi}]':>16s}   {'yes' if ok else 'no'}")
        display(f"  --> survives clustering on {survived} of {eligible} models\n")

    if a.json:
        print(json.dumps({"schema": "model-dependency-bootstrap/1", "resamples": a.n,
                          "seed": a.seed, "filings": len(tickers), "results": result_rows}))


if __name__ == "__main__":
    main()
