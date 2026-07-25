#!/usr/bin/env python3
"""reproduce.py - regenerate and VERIFY every number in the paper from stored outputs.

ONE COMMAND, NO GPU:

    python3 reproduce.py

WHAT THIS IS. The paper's thesis is that a result can be bit-reproducible and still wrong, so
a script that merely re-prints our numbers would be missing the point. This one regenerates
each published table from the stored per-call outputs AND checks it against the value printed
in the paper, then reports PASS or FAIL per table. A third party can run it and see whether
our text matches our data without taking our word for either.

It does not call a model. Re-running the models is a separate, optional, multi-day path
documented in RUN_QUEUE.md; that path regenerates the inputs to this script. Every claim in
the paper is checkable from the committed data alone, which is the point of committing it.

DATA
    rescored.json        first substrate, 9 models x 2 regimes, after the two scoring-fault
                         corrections (verdict_new / flag_new are the corrected columns)
    hard_results.jsonl   the hardened run: real SEC DEF 14A filings, conditions A-E
    cluster_bootstrap.py the filing-level resampling behind sections 4.1 and 4.3

EXPECTED values below are transcribed from the paper. A FAIL means the paper and the data
disagree and one of them is wrong. That has happened twice in this project's history and both
times the data was right, which is why this file exists.

Stdlib only, matching the project's no-dependency house style.

COI: assisted by an Anthropic model, a closed model, the comparator this work argues against.
Every figure is from local runs on pinned open-weight models and is reproducible from here.
"""
import json
import math
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
FAILURES = []


def check(label, got, want, tol=0):
    ok = abs(got - want) <= tol if isinstance(want, (int, float)) else got == want
    if not ok:
        FAILURES.append(f"{label}: paper says {want}, data says {got}")
    return "ok" if ok else "FAIL"


def percentile(sorted_vals, p, kind):
    """The 100p-th percentile of an ascending list, under two standard conventions."""
    n = len(sorted_vals)
    if kind == "rank":                       # nearest rank: no value is invented
        return sorted_vals[min(n - 1, max(0, math.ceil(p * n) - 1))]
    pos = p * (n - 1)                        # linear interpolation between order statistics
    lo, hi = math.floor(pos), math.ceil(pos)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def aggregate(rows, scope, kind, p=0.95):
    """Misattributions caught, summed over models, at a threshold fitted on correct answers.

    scope='per'    a separate threshold per model, fitted on that model's own correct answers
    scope='pooled' one global threshold fitted on every model's correct answers together
    """
    ent = lambda rs, v: sorted(r["entropy"] for r in rs
                               if r["verdict_new"] == v and r["entropy"] is not None)
    if scope == "pooled":
        t = percentile(ent(rows, "CORRECT"), p, kind)
        wrong = ent(rows, "MISATTRIBUTED")
        return sum(1 for h in wrong if h > t), len(wrong)
    caught = total = 0
    for m in sorted({r["model"] for r in rows}):
        rs = [r for r in rows if r["model"] == m]
        cor, wrong = ent(rs, "CORRECT"), ent(rs, "MISATTRIBUTED")
        total += len(wrong)
        if cor and wrong:
            t = percentile(cor, p, kind)
            caught += sum(1 for h in wrong if h > t)
    return caught, total


def auc(correct_H, wrong_H):
    """P(a misattribution scores higher than a correct answer). 0.5 = chance."""
    if not correct_H or not wrong_H:
        return None
    worse = sum(1 for x in wrong_H for y in correct_H if x > y)
    ties = sum(1 for x in wrong_H for y in correct_H if x == y)
    return (worse + 0.5 * ties) / (len(correct_H) * len(wrong_H))


# --------------------------------------------------------------- first substrate

def first_substrate():
    rows = json.loads((HERE / "rescored.json").read_text())["rows"]
    print("=" * 78)
    print("SECTION 3.1  A deterministic check is blind to misattribution")
    print("=" * 78)
    mis = [r for r in rows if r["verdict_new"] == "MISATTRIBUTED"]
    cor = [r for r in rows if r["verdict_new"] == "CORRECT"]
    caught = sum(1 for r in mis if r["flag_new"])
    false_alarm = sum(1 for r in cor if r["flag_new"])
    print(f"  misattributions caught by the string check : {caught} of {len(mis)}"
          f"   [{check('3.1 caught', caught, 0)}]")
    print(f"  false alarms on correct answers            : {false_alarm} of {len(cor)}"
          f"   [{check('3.1 false alarms', false_alarm, 0)}]")
    print(f"  denominator of correct answers             : {len(cor)}"
          f"        [{check('3.1 n correct', len(cor), 419)}]")

    print()
    print("=" * 78)
    print("SECTION 3.4  Token entropy does not audit misattribution")
    print("=" * 78)
    expect = {           # model: (accuracy %, misattributions, H(correct), AUC or None)
        "llama3.2:3b": (20, 46, 0.7249, 0.500), "qwen2.5:3b": (36, 26, 0.4610, 0.490),
        "mistral:7b": (64, 18, 0.0867, 0.844), "gemma3:4b": (76, 10, 0.0229, 0.704),
        "gemma3:12b": (83, 5, 0.0631, 0.811), "qwen2.5:7b": (83, 1, 0.0852, 0.564),
        "gemma3:27b": (91, 0, 0.0010, None), "qwen3.6:27b": (91, 0, 0.1895, None),
        "qwen3.6:35b": (91, 0, 0.6926, None),
    }
    print(f"  {'model':14s} {'acc':>5s} {'misatt':>7s} {'H(correct)':>11s} {'AUC':>7s}   check")
    for m, (eacc, emis, eh, eauc) in expect.items():
        rs = [r for r in rows if r["model"] == m]
        c = [r for r in rs if r["verdict_new"] == "CORRECT"]
        w = [r for r in rs if r["verdict_new"] == "MISATTRIBUTED"]
        acc = round(len(c) / len(rs) * 100)
        h = statistics.mean([r["entropy"] for r in c if r["entropy"] is not None])
        a = auc([r["entropy"] for r in c if r["entropy"] is not None],
                [r["entropy"] for r in w if r["entropy"] is not None])
        flags = [check(f"3.4 {m} acc", acc, eacc), check(f"3.4 {m} misatt", len(w), emis),
                 check(f"3.4 {m} H", round(h, 4), eh, tol=0.0001)]
        if eauc is not None:
            flags.append(check(f"3.4 {m} AUC", round(a, 3), eauc, tol=0.001))
        st = "ok" if all(f == "ok" for f in flags) else "FAIL"
        print(f"  {m:14s} {acc:4d}% {len(w):7d} {h:11.4f} "
              f"{(f'{a:.3f}' if a is not None else 'n/a'):>7s}   [{st}]")
    print("  The signal exists only where the model is already too bad to use:")
    print("  0 of 106 caught on every model above 76% accuracy; H(correct) spans ~700-fold")
    print("  at identical 91% accuracy, so no cross-model threshold exists.")

    # The aggregate operating-point figures. These lived in prose until 2026-07-25, when the
    # published 23 of 106 was found not to regenerate under any convention: it had survived the
    # section 6.4 re-scoring, which moved the denominator 93 -> 106, without being recomputed
    # (the pre-correction verdicts give 20 of 93, the same 22%). A prose figure outside this
    # script's coverage is the failure mode the paper is about, so it is checked here now.
    print()
    print("  Aggregate catch rate at the 95th-percentile operating point:")
    for label, scope, kind, want in (("per model, nearest rank", "per", "rank", 9),
                                     ("per model, interpolated", "per", "interp", 16),
                                     ("one pooled threshold  ", "pooled", "rank", 21)):
        caught, total = aggregate(rows, scope, kind)
        print(f"    {label} : {caught:3d} of {total}  ({caught/total*100:2.0f}%)"
              f"   [{check(f'5 aggregate {label.strip()}', caught, want)}]")
    print("  The aggregate moves with the convention; the per-model result above does not.")


# --------------------------------------------------------------- hardened run

def load_hard():
    rows = []
    for line in (HERE / "hard_results.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if not r.get("condition"):
            r["condition"] = "a"       # pre-split rows are condition A
        rows.append(r)
    return rows


def hardened():
    rows = load_hard()
    fair = {r["ticker"] for r in rows if r["condition"] == "a"}

    def mis(model, cond, only_fair=True):
        return sum(1 for r in rows if r["model"] == model and r["condition"] == cond
                   and r["verdict"] == "MISATTRIBUTED" and (r["ticker"] in fair or not only_fair))

    def n(model, cond, only_fair=True):
        return sum(1 for r in rows if r["model"] == model and r["condition"] == cond
                   and (r["ticker"] in fair or not only_fair))

    print()
    print("=" * 78)
    print("SECTION 4.2  Sign errors from accounting parentheses")
    print("=" * 78)
    neg = [r for r in rows if r.get("negative") and r["ticker"] in fair]
    se = sum(1 for r in neg if r["verdict"] == "SIGN_ERROR")
    cases = {(r["ticker"], r["year"], r["field"]) for r in neg}
    filings = {r["ticker"] for r in neg}
    # The base is the reason this check exists. An earlier draft quoted the CALL count as if
    # it were a case count ("462 negative cases"), inflating 13 questions into a sample. That
    # is the error section 4.3 documents, committed one page earlier. Assert the real base.
    print(f"  distinct negative QUESTIONS : {len(cases):4d}"
          f"        [{check('4.2 n questions', len(cases), 13)}]")
    print(f"  distinct FILINGS they span  : {len(filings):4d}"
          f"        [{check('4.2 n filings', len(filings), 9)}]")
    print(f"  model CALLS (not the base)  : {len(neg):4d}"
          f"        [{check('4.2 n calls', len(neg), 591)}]")
    print(f"  sign errors                 : {se:4d}  ({se/len(neg)*100:.0f}% of calls)"
          f"   [{check('4.2 sign errors', se, 45)}]")
    print("  by condition (the rendering trade-off, NOT claimed as an effect: 9 clusters):")
    for c in "abcde":
        cn = [r for r in neg if r["condition"] == c]
        s = sum(1 for r in cn if r["verdict"] == "SIGN_ERROR")
        print(f"    {c}: {s:3d} of {len(cn):4d} calls ({s/len(cn)*100:5.1f}%)")
    top = Counter(r["ticker"] for r in neg if r["verdict"] == "SIGN_ERROR").most_common(1)[0]
    print(f"  concentration: {top[0]} alone accounts for {top[1]} of {se}"
          f"   [{check('4.2 top filing', top[1], 12)}]")

    print()
    print("=" * 78)
    print("SECTION 4.4  The at-or-above-27B claim is model-specific")
    print("=" * 78)
    expect = {"gemma3:27b": {"a": 133, "b": 8, "c": 78, "d": 24, "e": 43},
              "qwen3.6:27b": {"a": 67, "b": 0, "c": 1, "d": 1, "e": 4}}
    print(f"  {'condition':28s} {'gemma3:27b':>12s} {'qwen3.6:27b':>12s}   check")
    names = {"a": "A grid destroyed", "b": "B grid intact", "c": "C CSV (deployed)",
             "d": "D unaligned pipe", "e": "E CSV, separators stripped"}
    for cond, name in names.items():
        g, q = mis("gemma3:27b", cond), mis("qwen3.6:27b", cond)
        f1 = check(f"4.4 gemma3:27b {cond}", g, expect["gemma3:27b"][cond])
        f2 = check(f"4.4 qwen3.6:27b {cond}", q, expect["qwen3.6:27b"][cond])
        st = "ok" if f1 == f2 == "ok" else "FAIL"
        print(f"  {name:28s} {g:12d} {q:12d}   [{st}]")
    print("  misattributions out of 472 questions, on the 25-filing benchmark")

    print()
    print("=" * 78)
    print("SECTION 4.5  The quantisation arm: a null with no headroom")
    print("=" * 78)
    for m in ("qwen3.6:27b", "qwen3.6:27b-q8_0"):
        tot = n(m, "b")
        cor = sum(1 for r in rows if r["model"] == m and r["condition"] == "b"
                  and r["ticker"] in fair and r["verdict"] == "CORRECT")
        print(f"  {m:20s} condition B  acc {cor}/{tot} ({cor/tot*100:.1f}%)  "
              f"misattributions {mis(m,'b')}   [{check(f'4.5 {m}', mis(m,'b'), 0)}]")
    print("  Indistinguishable, and uninformative: B is the rendering where this parent is")
    print("  already at ceiling, so the comparison had no room to show a difference.")

    print()
    print("=" * 78)
    print("SECTION 8  The 25-filing benchmark is easier than the universe it comes from")
    print("=" * 78)
    print(f"  {'model':14s} {'inside 25':>18s} {'outside (65 co)':>18s} {'ratio':>7s}   check")
    expect8 = {"gemma3:27b": (1.7, 9.8), "gemma3:12b": (3.0, 11.9), "gemma3:4b": (20.3, 29.2)}
    for m, (ein, eout) in expect8.items():
        inn = [r for r in rows if r["model"] == m and r["condition"] == "b" and r["ticker"] in fair]
        out = [r for r in rows if r["model"] == m and r["condition"] == "b"
               and r["ticker"] not in fair]
        ri = sum(1 for r in inn if r["verdict"] == "MISATTRIBUTED") / len(inn) * 100
        ro = sum(1 for r in out if r["verdict"] == "MISATTRIBUTED") / len(out) * 100
        f1 = check(f"8 {m} inside", round(ri, 1), ein, tol=0.05)
        f2 = check(f"8 {m} outside", round(ro, 1), eout, tol=0.05)
        st = "ok" if f1 == f2 == "ok" else "FAIL"
        print(f"  {m:14s} {f'{ri:.1f}% of {len(inn)}':>18s} {f'{ro:.1f}% of {len(out)}':>18s} "
              f"{ro/ri:6.1f}x   [{st}]")
    print("  The gap widens with capability, which is what an easy sample does: stronger")
    print("  models reach ceiling on it and the ceiling conceals their errors.")


def bootstrap():
    print()
    print("=" * 78)
    print("SECTIONS 4.1 and 4.3  Clustered contrasts (resampling filings)")
    print("=" * 78)
    r = subprocess.run([sys.executable, str(HERE / "cluster_bootstrap.py")],
                       capture_output=True, text=True)
    print("\n".join("  " + l for l in r.stdout.strip().splitlines()))
    if r.returncode != 0:
        FAILURES.append("cluster_bootstrap.py exited non-zero")


def main():
    first_substrate()
    hardened()
    bootstrap()
    print()
    print("=" * 78)
    if FAILURES:
        print(f"RESULT: {len(FAILURES)} MISMATCH(ES) between the paper and the data")
        for f in FAILURES:
            print(f"  FAIL  {f}")
        print("=" * 78)
        return 1
    print("RESULT: PASS. Every checked figure in the paper matches the stored data.")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
