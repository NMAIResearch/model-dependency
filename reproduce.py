#!/usr/bin/env python3
"""Verify selected stored-output calculations against a fixed revision reference.

Run python3 reproduce.py with Python's standard library only. This command does
not execute models or verify source truth, complete run provenance, all paper
claims, prose or the manuscript's current bytes. README.md enumerates coverage.

The COF correction is a documented exception to direct XBRL sign labelling.
The bootstrap reference contains every original model-pair result and uses the
unchanged resampling algorithm. Empty successful child output is a failure.

Original implementation: Anthropic-assisted. Revision: OpenAI GPT-6-assisted.
No OpenAI model was tested in the benchmark. Provider interests are disclosed
in the correction note; independent review and author acceptance are separate.
"""
import hashlib
import json
import math
import statistics
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAILURES = []
INPUT_SHA256 = {'hard_results.corrected.jsonl': 'a390279e801df96f624cf3843664307c62c2d94f49613f2310abebec77ee5067', 'rescored.json': '8e4a6517f355074b8e2aed9883f9a35e6c43dd87e6cf41ddc41302a7a3a0657c', 'bootstrap_expected.json': '736a0208e249dc3306d1c05ff88e84bf365a3a1b7abfe677c0ffe2ed19213db9'}


def check(label, got, want, tol=0):
    ok = abs(got - want) <= tol if isinstance(want, (int, float)) else got == want
    if not ok:
        FAILURES.append(f"{label}: reference says {want}, data says {got}")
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
    print("PAPER 4.1  Membership-only check on stored first-substrate labels")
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
    print("PAPER 5  Tested entropy operating points")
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
    print("  These values describe the tested entropy operating points on the first substrate.")
    print("  They do not establish that a transferable threshold is impossible.")

    print()
    print("  Aggregate catch rate at the 95th-percentile operating point:")
    for label, scope, kind, want in (("per model, nearest rank", "per", "rank", 9),
                                     ("per model, interpolated", "per", "interp", 16),
                                     ("one pooled threshold  ", "pooled", "rank", 21)):
        caught, total = aggregate(rows, scope, kind)
        print(f"    {label} : {caught:3d} of {total}  ({caught/total*100:2.0f}%)"
              f"   [{check(f'5 aggregate {label.strip()}', caught, want)}]")
    print("  The aggregate changes with the calibration and percentile convention.")


# --------------------------------------------------------------- hardened run

def load_hard():
    rows = []
    for line in (HERE / "hard_results.corrected.jsonl").read_text().splitlines():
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
    print("PAPER 6.2  Negative-answer subset")
    print("=" * 78)
    neg = [r for r in rows if r.get("negative") and r["ticker"] in fair]
    se = sum(1 for r in neg if r["verdict"] == "SIGN_ERROR")
    cases = {(r["ticker"], r["year"], r["field"]) for r in neg}
    filings = {r["ticker"] for r in neg}
    # Repeated model calls are not independent questions or filings.
    print(f"  distinct negative QUESTIONS : {len(cases):4d}"
          f"        [{check('4.2 n questions', len(cases), 13)}]")
    print(f"  distinct FILINGS they span  : {len(filings):4d}"
          f"        [{check('4.2 n filings', len(filings), 9)}]")
    print(f"  model CALLS (not the base)  : {len(neg):4d}"
          f"        [{check('4.2 n calls', len(neg), 598)}]")
    print(f"  sign errors                 : {se:4d}  ({se/len(neg)*100:.0f}% of calls)"
          f"   [{check('4.2 sign errors', se, 45)}]")
    print("  by condition (the rendering trade-off, NOT claimed as an effect: 9 clusters):")
    for c in "abcde":
        cn = [r for r in neg if r["condition"] == c]
        s = sum(1 for r in cn if r["verdict"] == "SIGN_ERROR")
        expected_calls, expected_errors = {"a": (117, 9), "b": (130, 1), "c": (117, 4),
                                           "d": (117, 16), "e": (117, 15)}[c]
        check(f"negative {c} calls", len(cn), expected_calls)
        check(f"negative {c} sign errors", s, expected_errors)
        print(f"    {c}: {s:3d} of {len(cn):4d} calls ({s/len(cn)*100:5.1f}%)")
    top = Counter(r["ticker"] for r in neg if r["verdict"] == "SIGN_ERROR").most_common(1)[0]
    print(f"  concentration: {top[0]} alone accounts for {top[1]} of {se}"
          f"   [{check('4.2 top filing', top[1], 12)}]")

    print()
    print("=" * 78)
    print("PAPER 7  Two model-specific misattribution counts")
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
    print("PAPER 7.1  Paired quantisation counts")
    print("=" * 78)
    for m in ("qwen3.6:27b", "qwen3.6:27b-q8_0"):
        tot = n(m, "b")
        cor = sum(1 for r in rows if r["model"] == m and r["condition"] == "b"
                  and r["ticker"] in fair and r["verdict"] == "CORRECT")
        check(f"quantisation {m} paired denominator", tot, 472)
        check(f"quantisation {m} correct", cor, 472)
        print(f"  {m:20s} condition B  acc {cor}/{tot} ({cor/tot*100:.1f}%)  "
              f"misattributions {mis(m,'b')}   [{check(f'4.5 {m}', mis(m,'b'), 0)}]")
    print("  Both builds have 472/472 correct stored answers after the COF label correction.")
    print("  This condition supplies no observed error difference between the two builds.")

    print()
    print("=" * 78)
    print("PAPER 11  Condition-B inside/outside counts")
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
    print("  These inside/outside rates apply to condition B and the stored company sets.")


def strict_equal(got, expected):
    """Compare the complete result contract, including JSON types and key sets."""
    if type(got) is not type(expected):
        return False
    if isinstance(expected, dict):
        return got.keys() == expected.keys() and all(
            strict_equal(got[key], value) for key, value in expected.items())
    if isinstance(expected, list):
        return len(got) == len(expected) and all(
            strict_equal(a, b) for a, b in zip(got, expected))
    return got == expected


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def reject_nonfinite(value):
    raise ValueError("non-finite JSON value: " + value)


def bootstrap():
    print("\nClustered contrasts: every model-pair result, fixed seed and resample count")
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-W", "error::ResourceWarning",
             str(HERE / "cluster_bootstrap.py"), "--json", "--n", "10000", "--seed", "20260724"],
            capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as error:
        FAILURES.append(f"bootstrap execution failed: {type(error).__name__}")
        return
    if result.returncode != 0:
        FAILURES.append(f"bootstrap exited non-zero ({result.returncode})")
        if result.stderr:
            print(result.stderr, file=sys.stderr, end="")
        return
    if result.stderr.strip():
        FAILURES.append("bootstrap emitted unexpected stderr")
        print(result.stderr, file=sys.stderr, end="")
        return
    try:
        got = json.loads(result.stdout, parse_constant=reject_nonfinite, object_pairs_hook=unique_object)
        expected = json.loads((HERE / "bootstrap_expected.json").read_text())
    except (ValueError, OSError) as error:
        FAILURES.append(f"bootstrap result missing or invalid: {type(error).__name__}")
        return
    if not strict_equal(got, expected):
        FAILURES.append("bootstrap result differs from complete fixed reference (keys, types or values)")
        return
    print(f"  Verified {len(got['results'])} model-pair results, including drops and interval endpoints.")


def input_identity():
    """Bind the calculated data and complete expected bootstrap reference."""
    expected = INPUT_SHA256
    for name, digest in expected.items():
        try:
            got = hashlib.sha256((HERE / name).read_bytes()).hexdigest()
        except OSError as error:
            FAILURES.append(f"input unavailable: {name}: {type(error).__name__}")
            continue
        if got != digest:
            FAILURES.append(f"input identity mismatch: {name}")
    return not FAILURES


def main():
    FAILURES.clear()
    if input_identity():
        first_substrate()
        hardened()
        bootstrap()
    print()
    print("=" * 78)
    if FAILURES:
        print(f"RESULT: {len(FAILURES)} VERIFICATION FAILURE(S)")
        for f in FAILURES:
            print(f"  FAIL  {f}")
        print("=" * 78)
        return 1
    print("RESULT: PASS. Selected stored-output checks match the revision reference; paper claims are not certified.")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
