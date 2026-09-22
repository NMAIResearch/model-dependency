#!/usr/bin/env python3
# AI assistance: OpenAI GPT-6 assisted this arithmetic reconciliation.
"""Check the corrected pooled entropy AUC from the frozen stored observations.

Pair counting and average ranks must agree, including half credit for ties.
This is arithmetic reconciliation, not a new model run or an uncertainty interval.
"""
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from reproduce import INPUT_SHA256


def paired_auc(correct, wrong):
    """Return exact pairwise AUC; reject an empty class."""
    if not correct or not wrong:
        raise ValueError('AUC requires both classes')
    wins = sum(x > y for x in wrong for y in correct)
    ties = sum(x == y for x in wrong for y in correct)
    return Fraction(2 * wins + ties, 2 * len(correct) * len(wrong)), wins, ties


def ranked_auc(correct, wrong):
    """Calculate AUC from average ranks, preserving half ranks exactly."""
    if not correct or not wrong:
        raise ValueError('AUC requires both classes')
    pooled = sorted([(x, False) for x in correct] + [(x, True) for x in wrong])
    rank_sum = Fraction(0)
    i = 0
    while i < len(pooled):
        j = i + 1
        while j < len(pooled) and pooled[j][0] == pooled[i][0]:
            j += 1
        rank_sum += Fraction(i + 1 + j, 2) * sum(label for _, label in pooled[i:j])
        i = j
    return (rank_sum - Fraction(len(wrong) * (len(wrong) + 1), 2)) / (len(correct) * len(wrong))


def main():
    source = (Path(__file__).resolve().parent / 'rescored.json').read_bytes()
    if hashlib.sha256(source).hexdigest() != INPUT_SHA256['rescored.json']:
        raise ValueError('Frozen input digest mismatch')
    rows = json.loads(source)['rows']
    correct = [r['entropy'] for r in rows if r['verdict_new'] == 'CORRECT']
    wrong = [r['entropy'] for r in rows if r['verdict_new'] == 'MISATTRIBUTED']
    value, wins, ties = paired_auc(correct, wrong)
    rank_value = ranked_auc(correct, wrong)
    if (len(correct), len(wrong), wins, ties) != (419, 106, 32766, 0):
        raise ValueError('Pooled counts differ from the correction reference')
    if value != rank_value or value != Fraction(32766, 44414):
        raise ValueError('Pairwise, rank and correction references disagree')
    print(json.dumps({'correct':len(correct),'misattributed':len(wrong),
                      'pairs':len(correct)*len(wrong),'higher_error_pairs':wins,
                      'ties':ties,'auc':float(value),'rank_agrees':True,
                      'chance_baseline':0.5},sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
