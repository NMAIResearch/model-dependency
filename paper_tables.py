#!/usr/bin/env python3
"""Recalculate the corrected paper's empirical tables from retained stored outputs.

No model, network or source extraction runs. --json prints the numerical record;
the default prints Markdown tables. --check compares with paper_metrics.json.
Input identities prevent accidental drift, not coordinated changes to code and data.
Original experiment: Anthropic-assisted. Correction: OpenAI GPT-6-assisted.
"""
import argparse
import hashlib
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = {'rescored.json': '8e4a6517f355074b8e2aed9883f9a35e6c43dd87e6cf41ddc41302a7a3a0657c', 'hard_results.corrected.jsonl': 'a390279e801df96f624cf3843664307c62c2d94f49613f2310abebec77ee5067', 'hard_results.original.jsonl': 'd62535d55956034b356355b3ed1cf9587922c863b601bac0548d1ddb7c41ae85', 'determinism.json': 'bf7af1b2cb89cff252e4a00b5bf1afa5d48905b8353f196024b8c82a1cd0a63c', 'ladder.json': '109896828351828a16c788ae2bfd16bd4e2424cc77cecc78f6c543b5e054bf3b', 'sweep.json': '595245aa680b0597e16da7fafd72a02ed99afde2da117d4eed4b69b6683513ea', 'hard_pins.json': 'dc81076b5417d9535203c66cd7eac70303e744cec28c8183ac867f24e2da0dce', 'bootstrap_expected.json': '736a0208e249dc3306d1c05ff88e84bf365a3a1b7abfe677c0ffe2ed19213db9'}

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key: ' + key)
        result[key] = value
    return result

def parse(text):
    return json.loads(text, object_pairs_hook=unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def numeric(value):
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError('boolean is not a numeric answer')
    try:
        result = Decimal(str(value).replace(',', '').rstrip('.'))
    except InvalidOperation as error:
        raise ValueError('invalid retained numeric figure') from error
    if not result.is_finite():
        raise ValueError('non-finite figure')
    return result

def auc(correct, errors):
    if not correct or not errors:
        return None
    if not all(math.isfinite(x) for x in correct + errors):
        raise ValueError('non-finite entropy')
    wins = sum(x > y for x in errors for y in correct)
    ties = sum(x == y for x in errors for y in correct)
    return (wins + ties / 2) / (len(correct) * len(errors))

def voting(rows):
    groups = defaultdict(dict)
    for row in rows:
        key = row['model'], row['regime'], row['question']
        condition = row['condition']
        if condition in groups[key]:
            raise ValueError('duplicate presentation')
        groups[key][condition] = row
    strata = defaultdict(Counter)
    exclusions = Counter()
    for (model, regime, question), by_condition in groups.items():
        if set(by_condition) != {'table', 'prose', 'prose_long'}:
            raise ValueError('incomplete presentation set')
        examples = list(by_condition.values())
        truths = {numeric(x['truth']) for x in examples}
        if len(truths) != 1:
            raise ValueError('conflicting truths within a vote')
        truth = truths.pop()
        if truth is None:
            exclusions[regime] += 1
            continue
        figures = [numeric(x['figure']) for x in examples]
        counts = Counter(figures)
        winner, count = counts.most_common(1)[0]
        tally = strata[model, regime]
        tally['groups'] += 1
        tally['calls'] += 3
        tally['individual_correct'] += sum(x == truth for x in figures)
        tally['majority_correct'] += count >= 2 and winner == truth
        tally['no_numeric_majority'] += count < 2 or winner is None
    detail = [dict(model=m, regime=r, **dict(v)) for (m,r),v in sorted(strata.items())]
    aggregate = []
    for regime in sorted({r for m,r in strata}):
        total = Counter()
        for (model,r),values in strata.items():
            if r == regime:
                total.update(values)
        aggregate.append(dict(regime=regime, **dict(total), excluded_groups=exclusions[regime]))
    return dict(method='strict numeric majority of all three retained presentations; missing-target controls excluded from both denominators', strata=detail, aggregate=aggregate)

def exact_paired(a, b):
    """Two-sided exact binomial McNemar calculation on discordant pairs."""
    if len(a) != len(b):
        raise ValueError('unpaired outcomes')
    if any(type(x) is not bool for x in a + b):
        raise ValueError('paired outcomes must be boolean')
    n01 = sum(not x and y for x,y in zip(a,b))
    n10 = sum(x and not y for x,y in zip(a,b))
    n = n01 + n10
    p = min(1.0, 2 * sum(math.comb(n,k) for k in range(min(n01,n10)+1)) / 2**n) if n else 1.0
    return dict(n01=n01,n10=n10,n=n,p=p)

def calculate(inputs):
    water = inputs['rescored.json']['rows']
    ladder = inputs['ladder.json']['results']
    if len(ladder) != len(water) or any(
        any(k not in new or new[k] != value for k, value in old.items())
        for old, new in zip(ladder, water)
    ):
        raise ValueError('supplemental ladder differs from deposited original fields')
    hard = [dict(r,condition=r.get('condition') or 'a') for r in inputs['hard_results.corrected.jsonl']]
    fair = {r['ticker'] for r in hard if r['condition']=='a'}
    model_names = sorted({r['model'] for r in hard if r['model']!='qwen3.6:27b-q8_0'})
    first = []
    for model in sorted({r['model'] for r in water}):
        rows = [r for r in water if r['model']==model]
        correct = [r['entropy'] for r in rows if r['verdict_new']=='CORRECT' and r['entropy'] is not None]
        errors = [r['entropy'] for r in rows if r['verdict_new']=='MISATTRIBUTED' and r['entropy'] is not None]
        first.append(dict(model=model,n=len(rows),correct=sum(r['verdict_new']=='CORRECT' for r in rows),misattributed=len(errors),mean_correct_entropy=statistics.mean(correct),auc=auc(correct,errors)))
    negative = [r for r in hard if r['ticker'] in fair and r.get('negative')]
    negative_table = [dict(condition=c,n=sum(r['condition']==c for r in negative),sign_errors=sum(r['condition']==c and r['verdict']=='SIGN_ERROR' for r in negative)) for c in 'abcde']
    comparisons = []
    for c in 'abcde':
        row = dict(condition=c)
        for m,short in [('gemma3:27b','gemma'),('qwen3.6:27b','qwen')]:
            rs = [r for r in hard if r['model']==m and r['condition']==c and r['ticker'] in fair]
            row[short] = dict(n=len(rs),misattributed=sum(r['verdict']=='MISATTRIBUTED' for r in rs))
        comparisons.append(row)
    quant = []
    for model in ['qwen3.6:27b','qwen3.6:27b-q8_0']:
        rs = [r for r in hard if r['model']==model and r['condition']=='b' and r['ticker'] in fair]
        quant.append(dict(model=model,quantisation=inputs['hard_pins.json'][model]['quantization'],n=len(rs),correct=sum(r['verdict']=='CORRECT' for r in rs),misattributed=sum(r['verdict']=='MISATTRIBUTED' for r in rs)))
    wide = []
    for m in ['gemma3:4b','gemma3:12b','gemma3:27b']:
        row = dict(model=m)
        for name,inside in [('inside',True),('outside',False)]:
            rs = [r for r in hard if r['model']==m and r['condition']=='b' and ((r['ticker'] in fair)==inside)]
            row[name]=dict(n=len(rs),misattributed=sum(r['verdict']=='MISATTRIBUTED' for r in rs))
        wide.append(row)
    pairs = []
    for m in model_names:
        grouped = {}
        for c in ['c','e']:
            d = {}
            for r in hard:
                if r['model']==m and r['condition']==c and r['ticker'] in fair:
                    key = (r['ticker'],r['year'],r['field'])
                    if key in d:raise ValueError('duplicate hard question')
                    d[key]=r
            grouped[c]=d
        if grouped['c'].keys()!=grouped['e'].keys():raise ValueError('unmatched C/E rows')
        keys=sorted(grouped['c']);a=[grouped['c'][k]['verdict']=='MISATTRIBUTED' for k in keys];b=[grouped['e'][k]['verdict']=='MISATTRIBUTED' for k in keys]
        v=exact_paired(a,b);v.update(model=m,questions=len(keys),C_misattributed=sum(a),E_misattributed=sum(b),C_correct=sum(grouped['c'][k]['verdict']=='CORRECT' for k in keys),E_correct=sum(grouped['e'][k]['verdict']=='CORRECT' for k in keys),C_abstained=sum(grouped['c'][k]['verdict']=='ABSTAINED' for k in keys),E_abstained=sum(grouped['e'][k]['verdict']=='ABSTAINED' for k in keys));pairs.append(v)
    running=0.0
    for rank,row in enumerate(sorted(pairs,key=lambda r:r['p'])):
        running=max(running,min(1.0,row['p']*(len(pairs)-rank)));row['holm_p']=running
    d=inputs['determinism.json'];det=dict(reps=d['reps'],runtime=d['pin']['ollama_version'],model=d['pin']['model_tag'],results=d['results'])
    migrations=Counter((r['verdict'],r['verdict_new']) for r in water)
    qrows=[r for r in hard if r['model']=='qwen3.6:27b' and r['condition']=='a' and r['ticker'] in fair]
    qc=[r['entropy'] for r in qrows if r['verdict']=='CORRECT' and r['entropy'] is not None];qe=[r['entropy'] for r in qrows if r['verdict']=='MISATTRIBUTED' and r['entropy'] is not None]
    return dict(first=first,negative=negative_table,comparisons=comparisons,quantisation=quant,wide=wide,voting=voting(inputs['sweep.json']['results']),paired_tests=pairs,determinism=det,migrations=[dict(before=a,after=b,n=n) for (a,b),n in sorted(migrations.items())],old_false_alarms=sum(r['baseline_flagged'] for r in water if r['verdict']=='CORRECT'),new_false_alarms=sum(r['flag_new'] for r in water if r['verdict_new']=='CORRECT'),qwen_A_auc=dict(correct=len(qc),misattributed=len(qe),value=auc(qc,qe)),q8_A_calls=sum(r['model']=='qwen3.6:27b-q8_0' and r['condition']=='a' for r in hard),bootstrap=inputs['bootstrap_expected.json'])

def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,r))+' |' for r in rows])

def tables(m):
    output={}
    output['entropy']=table(['model','accuracy','misattributions','H(correct)','AUC'],[(r['model'],f"{r['correct']/r['n']:.0%} ({r['correct']}/{r['n']})",r['misattributed'],f"{r['mean_correct_entropy']:.4f}",f"{r['auc']:.3f}" if r['auc'] is not None else 'n/a') for r in m['first']])
    output['negative']=table(['Condition','Sign errors','Negative-target calls'],[(r['condition'].upper(),r['sign_errors'],r['n']) for r in m['negative']])
    output['comparison']=table(['Condition','Gemma 27B misattributions / calls','Qwen 27B misattributions / calls'],[(r['condition'].upper(),f"{r['gemma']['misattributed']}/{r['gemma']['n']}",f"{r['qwen']['misattributed']}/{r['qwen']['n']}") for r in m['comparisons']])
    output['quantisation']=table(['Build','Recorded quantisation','Correct / calls','Misattributions'],[(r['model'],r['quantisation'],f"{r['correct']}/{r['n']}",r['misattributed']) for r in m['quantisation']])
    output['voting']=table(['Regime','Individual correct / calls','Majority correct / groups','Excluded missing-target groups'],[(r['regime'],f"{r['individual_correct']}/{r['calls']} ({r['individual_correct']/r['calls']:.1%})",f"{r['majority_correct']}/{r['groups']} ({r['majority_correct']/r['groups']:.1%})",r['excluded_groups']) for r in m['voting']['aggregate']])
    br=m['bootstrap']['results'];rows=[]
    for pair in ['A vs B','B vs C','C vs D','C vs E']:
        rs=[r for r in br if r['pair']==pair];rows.append([pair,f"{min(r['drop'] for r in rs)} to {max(r['drop'] for r in rs)}",f"{sum(r['excludes_zero'] for r in rs)}/{len(rs)}"])
    output['bootstrap']=table(['Contrast, drop direction defined below','Observed misattribution count drop','Intervals excluding zero / models'],rows)
    return output

def load():
    if not INPUTS:
        raise ValueError('missing frozen input identities')
    data={}
    for name,expected in INPUTS.items():
        raw=(HERE/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected:
            raise ValueError('input identity mismatch: '+name)
        text=raw.decode()
        data[name]=[parse(s) for s in text.splitlines() if s.strip()] if name.endswith('.jsonl') else parse(text)
    return data

def main():
    p=argparse.ArgumentParser();p.add_argument('--json',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    try:
        metrics=calculate(load())
        if a.check:
            reference=parse((HERE/'paper_metrics.json').read_text())
            if json.dumps(metrics,sort_keys=True,allow_nan=False)!=json.dumps(reference,sort_keys=True,allow_nan=False):
                raise ValueError('metric reference differs')
            print('PASS: every supplemental metric matches the frozen stored-output reference')
        elif a.json:print(json.dumps(metrics,indent=2,allow_nan=False))
        else:
            for name,text in tables(metrics).items():print('## '+name+'\n\n'+text+'\n')
        return 0
    except (ValueError,KeyError,TypeError,OSError) as error:
        print('Refused: '+str(error),file=sys.stderr);return 1

if __name__=='__main__':
    sys.exit(main())
