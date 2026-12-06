"""Read-only Persian copy warning scanner; never auto-corrects or sends data."""
from __future__ import annotations
import argparse
import json
import os
from collections import Counter
import re
from pathlib import Path

RULES = {
    'arabic_yeh': r'ي', 'arabic_kaf': r'ك',
    'formal_register': r'می‌باشد|می‌گردد|اقدام فرمایید|مبادرت|شایان ذکر|بدین وسیله|قادر خواهید بود|به استحضار می‌رسان',
    'possible_literal_translation': r'کنار[ \u200c]+کشیدن|تسلیم[ \u200c]+کردن|عقب[‌ ]نشینی|فهرست آرزوها|خارج از خط|شما همه تنظیم شده',
    'possible_missing_halfspace': r'(?<!\w)(?:می|نمی) [آ-ی]+',
    'possible_orthography': r'(?<!\w)(?:ثبت نام|بروز رسانی|به روز رسانی|هم زمان)(?!\w)',
    'possible_bureaucratic_success': r'عملیات (?:با موفقیت )?انجام (?:گردید|پذیرفت)',
    'possible_sentence_calque': r'شما در کنترل هستید|شما همه تنظیم شده[‌ ]اید|بیشترین را از .{1,35} خارج کنید|جایی که ترک کردید بردارید|محکم آویزان شوید|یک نگاه بگیرید|به انتهای طناب خود رسیده[‌ ]اید|مرا پست[‌ ]شده نگه دارید',
    'possible_admin_filler': r'نسبت به .{1,60} اقدام (?:نمایید|فرمایید|کنید)|مورد .{1,45} قرار (?:گرفت|خواهد گرفت)|عملیات .{0,55} با موفقیت انجام پذیرفت',
    'possible_counted_noun_plural': r'(?<![\w\u200c])(?:[0-9۰-۹٠-٩]+|\{(?:count|num|total|days)\})[ \u00a0]+(?:فایل|سفارش|بازی|پیام|کاربر|دقیقه|روز|مورد|نتیجه|صفحه)[‌ ]ها(?:ی)?(?![آ-ی])',
    'possible_placeholder_parenthesis': r'(?:فایل|پیام|سفارش|مورد|بازی|روز|کاربر)\s*\(ها\)',
    'invisible_direction_control': r'[\u202a-\u202e\u2066-\u2069]',
    'replacement_character': r'\ufffd',
}
EXT={'.arb','.json','.dart','.tsx','.jsx','.ts','.js','.vue','.svelte','.html','.md','.po','.xml','.yaml','.yml','.strings','.kt','.swift','.txt','.properties','.resx','.xlf','.php','.cs','.py'}
SKIP={'.git','node_modules','build','.dart_tool','dist','vendor','.claude','.next','coverage','__pycache__','.venv','venv','.gradle','.idea'}
PERSIAN = re.compile(r'[\u0600-\u06ff]')
COMPILED = [(name,re.compile(pattern)) for name,pattern in RULES.items()]

def candidates_for(p):
    if p.is_file():
        yield p;return
    # Prune excluded directory trees before descending; do not follow symlinks.
    for root,dirs,files in os.walk(p,followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not (Path(root)/d).is_symlink())
        for name in sorted(files):
            f=Path(root)/name
            if not f.is_symlink(): yield f

def json_strings(value, prefix=()):
    if isinstance(value, dict):
        for k, v in value.items():
            if not k.startswith('@'):
                yield from json_strings(v, prefix+(k,))
    elif isinstance(value,list):
        for i,v in enumerate(value): yield from json_strings(v,prefix+(str(i),))
    elif isinstance(value,str): yield prefix,value

def scan(paths):
    results=[]; seen=set(); scanned=0; skipped=[]; parsed=0; strings=0
    for raw in paths:
        p=Path(raw)
        if not p.exists():
            skipped.append({'file':str(p),'reason':'path does not exist'});continue
        candidates=candidates_for(p)
        for f in candidates:
            if not f.is_file() or f.suffix.lower() not in EXT or any(x in SKIP for x in f.parts): continue
            resolved=f.resolve()
            if resolved in seen: continue
            seen.add(resolved)
            try: text=f.read_text(encoding='utf-8-sig')
            except (OSError,UnicodeError) as exc:
                skipped.append({'file':str(f),'reason':type(exc).__name__});continue
            scanned+=1
            def check(value, location):
                nonlocal strings
                if not PERSIAN.search(value) and '\ufffd' not in value: return
                strings+=1
                for rule,pattern in COMPILED:
                    if pattern.search(value): results.append({'file':str(f),**location,'rule':rule})
            if f.suffix.lower() in {'.json','.arb'}:
                try:
                    obj=json.loads(text)
                except ValueError:
                    skipped.append({'file':str(f),'reason':'JSON parse failed; falling back to line scan'})
                else:
                    parsed+=1
                    for key,value in json_strings(obj): check(value,{'key':list(key)})
                    continue
            for no,line in enumerate(text.splitlines(),1): check(line,{'line':no})
    return {'files_scanned':scanned,'structured_files_parsed':parsed,'persian_strings_or_lines_checked':strings,'warnings':results,'scan_notes':skipped,'note':'Candidates only; inspect context and language. Arabic text, poetry, quoted content, legitimate bidi controls and non-UI text can trigger warnings. No files modified.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('paths',nargs='+');p.add_argument('--compact',action='store_true');p.add_argument('--max-warnings',type=int,default=None);a=p.parse_args();r=scan(a.paths)
    r['warning_count']=len(r['warnings']);r['warning_counts_by_rule']=dict(Counter(w['rule'] for w in r['warnings']))
    if a.max_warnings is not None:
        r['warnings']=r['warnings'][:max(0,a.max_warnings)];r['omitted_warning_count']=r['warning_count']-len(r['warnings'])
    print(json.dumps(r,ensure_ascii=False,indent=None if a.compact else 2,separators=(',',':') if a.compact else None))
