"""Analyze permitted local app-description CSV exports; never fetch or modify source data."""
import argparse,csv,re,json,hashlib
from collections import Counter,defaultdict
from pathlib import Path

def normalize(text):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', text.translate(str.maketrans('يك','یک')))).strip()

def analyze(paths):
    apps={}; hashes=set(); rejected=Counter()
    for path in paths:
        with open(path,encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if not {'app_id','domain','source_url','description'} <= set(reader.fieldnames or []):
                raise ValueError(f'{path}: required columns missing')
            for row in reader:
                aid=row['app_id'].strip().casefold(); txt=normalize(row['description']); url=row['source_url'].strip()
                if not aid or not url or len(re.findall(r'[آ-ی]',txt))<80:
                    rejected['missing_or_short_persian_description']+=1; continue
                if aid in apps: rejected['duplicate_app_id']+=1; continue
                digest=hashlib.sha256(txt.encode()).hexdigest()
                if digest in hashes: rejected['duplicate_description']+=1; continue
                hashes.add(digest); apps[aid]=(row['domain'].strip() or 'unknown',txt,url)
    counts=Counter(); phrases=defaultdict(Counter)
    for domain,txt,url in apps.values():
        counts[domain]+=1
        found=set()
        for sentence in re.split(r'[.!؟؛،\n]+',txt):
            words=re.findall(r'[آ-ی\u200c]+',sentence)
            for n in (1,2,3):
                found.update(' '.join(words[i:i+n]) for i in range(len(words)-n+1))
        phrases[domain].update(found)
    return {'distinct_usable_app_records':len(apps),'target_met':len(apps)>=500,'domain_counts':dict(counts),'rejected':dict(rejected),'candidates_by_domain':{d:[{'phrase':s,'app_count':n} for s,n in c.most_common(1000)] for d,c in phrases.items()},'warning':'Automated candidates, not approved translations or proof of manual review.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('csv',nargs='+');p.add_argument('--output',required=True);a=p.parse_args()
    result=analyze(a.csv);out=Path(a.output)
    with out.open('x',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
    print('Distinct usable app records:',result['distinct_usable_app_records'])
if __name__=='__main__': main()
