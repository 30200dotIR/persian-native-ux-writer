"""Read-only ranked terminology lookup with bounded batch output."""
from __future__ import annotations
import argparse
import csv
import json
import re
import unicodedata
from pathlib import Path

TABLE = Path(__file__).resolve().parents[1] / 'references/termbase.csv'
TRANSLATION = str.maketrans('يك٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', 'یک01234567890123456789')

def norm(value):
    """Normalize common Persian variants for matching, never for output."""
    value = unicodedata.normalize('NFKC', value).translate(TRANSLATION).replace('\u200c', ' ')
    return ' '.join(re.sub(r'[^\w\s]', ' ', value.casefold()).split())

def load_rows(path=TABLE):
    """Read and normalize the termbase once per invocation."""
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return [(r, norm(r['concept']), norm(r['persian']), norm(r['domain'])) for r in csv.DictReader(f)]

def lookup(rows, query, domain=None, limit=30):
    """Rank exact and token matches; prefer the requested domain when specified."""
    q = norm(query); tokens = set(q.split()); found=[]
    domain_key = norm(domain) if domain else None
    if not q: return {'query':query,'domain':domain,'matches':0,'results':[]}
    for r,en,fa,d in rows:
        if domain and d != domain_key: continue
        hay = en + ' ' + fa
        score = 100 if q in (en,fa) else 60 if en.startswith(q+' ') or fa.startswith(q+' ') else 40 if ' '+q+' ' in ' '+hay+' ' else 20 if tokens <= set(hay.split()) else 10 if q in hay else 0
        if score: found.append((score,r))
    found.sort(key=lambda t:(-t[0],t[1]['domain'],t[1]['concept'],t[1]['persian']))
    return {'query':query,'domain':domain,'matches':len(found),'results':[r for _,r in found[:max(0,limit)]]}

def lookup_batch(rows, queries, domain=None, limit=30):
    """Reuse equivalent queries while preserving original labels and order."""
    cache = {}
    results = []
    for item in queries:
        query = item if isinstance(item, str) else item['query']
        selected = domain if isinstance(item, str) else item.get('domain', domain)
        key = (norm(query), norm(selected) if selected else None, limit)
        if key not in cache:
            cache[key] = lookup(rows, query, selected, limit)
        results.append({**cache[key], 'query': query, 'domain': selected})
    return results


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('query',nargs='?',default='');p.add_argument('--domain');p.add_argument('--limit',type=int,default=30);p.add_argument('--domains',action='store_true');p.add_argument('--batch',type=Path);p.add_argument('--json',action='store_true');a=p.parse_args()
    if not 0 <= a.limit <= 1000: p.error('--limit must be 0–1000')
    rows=load_rows()
    if a.domains:
        print('\n'.join(sorted({r['domain'] for r,*_ in rows})));return
    if a.batch:
        try:
            queries=json.loads(a.batch.read_text(encoding='utf-8-sig'))
            if not isinstance(queries,list) or len(queries)>1000: raise ValueError('expected a list of at most 1000 queries')
            if any(not isinstance(q,str) and (not isinstance(q,dict) or not isinstance(q.get('query'),str) or (q.get('domain') is not None and not isinstance(q['domain'],str))) for q in queries): raise ValueError('queries must be strings or objects with query and optional domain')
        except (ValueError,OSError) as exc: p.error(str(exc))
        results=lookup_batch(rows,queries,a.domain,a.limit)
        print(json.dumps(results,ensure_ascii=False,separators=(',',':')));return
    result=lookup(rows,a.query,a.domain,a.limit)
    if a.json: print(json.dumps(result,ensure_ascii=False,separators=(',',':')));return
    for r in result['results']: print(f"{r['domain']}: {r['concept']} → {r['persian']} [{r['evidence']}]")
    print(f"{result['matches']} matches. Recommendations only; use actual screen context.")

if __name__=='__main__':main()
