"""Export blind evaluation prompts and aggregate independent rubric scores.

This tool does not call Claude, score Persian by itself or transmit any data.
"""
from __future__ import annotations
import argparse,csv,json,random
from pathlib import Path

CASES=Path(__file__).resolve().parents[1]/'references/evaluation-cases.csv'
DIMENSIONS=('meaning','naturalness','ux','technical')

def read_cases():
    """Load the local authored evaluation cases."""
    with CASES.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

def blind_cases(cases, seed=7):
    """Produce shuffled prompts without examples or grading notes."""
    rows=[{k:r[k] for k in ('id','domain','context','source')} for r in cases]
    random.Random(seed).shuffle(rows)
    return rows

def summarize(cases,ratings):
    """Validate complete, independent ratings and calculate rubric results."""
    expected={r['id'] for r in cases};seen=set();domain={r['id']:r['domain'] for r in cases};scores={};critical=[];native_failures=[]
    for r in ratings:
        i=r.get('id')
        if i not in expected or i in seen: raise ValueError(f'unknown or duplicate ID: {i}')
        seen.add(i)
        if any(type(r.get(k)) is not int or not 0<=r[k]<=2 for k in DIMENSIONS): raise ValueError(f'{i}: rubric scores must be integers 0–2')
        if type(r.get('critical_failure')) is not bool: raise ValueError(f'{i}: critical_failure must be true or false')
        if r['critical_failure']: critical.append(i)
        if any(r[k] != 2 for k in DIMENSIONS):
            native_failures.append(i)
        scores[i]=sum(r[k] for k in DIMENSIONS)
    missing=sorted(expected-seen);avg=sum(scores.values())/len(scores) if scores else None
    breakdown={d:round(sum(s for i,s in scores.items() if domain[i]==d)/sum(domain[i]==d for i in scores),2) for d in sorted({domain[i] for i in scores})}
    return {'rated':len(scores),'total':len(expected),'missing':missing,'average_out_of_8':avg,'critical_failures':critical,'by_domain':breakdown,'weak_cases':sorted(i for i,s in scores.items() if s<7),'release_gate_met':not missing and not critical and avg is not None and avg>=7,'strict_native_failures':sorted(native_failures),'strict_native_gate_met':bool(expected) and not missing and not critical and not native_failures,'note':'Aggregates supplied ratings only; does not establish evaluator independence or native-speaker review.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('blind');a.add_argument('--seed',type=int,default=7)
    b=sub.add_parser('score');b.add_argument('ratings',type=Path)
    args=p.parse_args();cases=read_cases()
    try:
        result=blind_cases(cases,args.seed) if args.command=='blind' else summarize(cases,json.loads(args.ratings.read_text(encoding='utf-8-sig')))
    except (ValueError,OSError,TypeError) as exc: p.error(str(exc))
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
