"""Read-only JSON/ARB comparison. Reports candidates; does not rewrite files."""
from __future__ import annotations
import argparse
import json
import re
from collections import Counter
from pathlib import Path
from icu import parse, arguments, compare_messages, ParseError

NAME = r'[A-Za-z_][\w.\-]*'
ARG = re.compile(r'(?<!\{)\{\s*(' + NAME + r')\s*(?=\}|,)')
DOUBLE = re.compile(r'\{\{\s*(' + NAME + r')\s*\}\}')
PERCENT = re.compile(r'%(?:\([^)]+\))?(?:\d+\$)?[sdif]')
DOLLAR = re.compile(r'\$\{\s*(' + NAME + r')\s*\}')
ICU = re.compile(r'\{\s*(' + NAME + r')\s*,\s*(plural|selectordinal|select|number|date|time)\b')
TAG = re.compile(r'</?[A-Za-z][\w:-]*(?:\s+[^<>]*?)?\s*/?>')
URL = re.compile(r'https?://[^\s<>"\]\)]+')

def load(path):
    duplicates = []
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                duplicates.append(key)
            result[key] = value
        return result
    value = json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=pairs)
    if not isinstance(value, dict):
        raise ValueError(f'{path}: expected a JSON object')
    return value, duplicates

def flatten(value, prefix=()):
    if isinstance(value, dict):
        for key, child in value.items():
            if key.startswith('@'):
                continue
            yield from flatten(child, prefix + (key,))
    elif isinstance(value, list):
        yield prefix, value
        for i, child in enumerate(value):
            yield from flatten(child, prefix + (str(i),))
    else:
        yield prefix, value

def signatures(text):
    # Compare identities rather than occurrence counts for named variables:
    # different plural branches and grammar can repeat them legitimately.
    dollars = DOLLAR.findall(text)
    without_dollars = DOLLAR.sub('', text)
    double = DOUBLE.findall(without_dollars)
    plain = DOUBLE.sub('', without_dollars)
    return {
        'named': sorted(set(ARG.findall(plain))),
        'double': sorted(set(double)),
        'dollar': sorted(set(dollars)),
        'percent': sorted(Counter(PERCENT.findall(text)).items()),
        'icu_types': sorted(set(ICU.findall(text))),
        'tags': sorted(Counter(TAG.findall(text)).items()),
        'urls': sorted(Counter(URL.findall(text)).items()),
    }

def compare(source, target):
    a, da = load(source)
    b, db = load(target)
    left, right = dict(flatten(a)), dict(flatten(b))
    issues = []
    def issue(kind, key, **details):
        issues.append({'kind': kind, 'key': list(key) if isinstance(key, tuple) else key, **details})
    for key in da: issue('duplicate_source_key', key)
    for key in db: issue('duplicate_target_key', key)
    for key in sorted(left.keys() - right.keys()): issue('missing_key', key)
    for key in sorted(right.keys() - left.keys()): issue('extra_key', key)
    for key in sorted(left.keys() & right.keys()):
        x, y = left[key], right[key]
        if type(x) is not type(y):
            issue('type_mismatch', key, source_type=type(x).__name__, target_type=type(y).__name__)
        elif isinstance(x, str):
            if x.strip() and not y.strip(): issue('empty_translation', key)
            sx, sy = signatures(x), signatures(y)
            is_icu = bool(ICU.search(x) or ICU.search(y))
            for k in sx:
                if is_icu and k in {'named','double'}: continue
                if sx[k] != sy[k]: issue('different_' + k, key, source=sx[k], target=sy[k])
            if is_icu:
                structures=[]
                for side, message in [('source',x),('target',y)]:
                    try:
                        # Preserve adjacent braces: a branch may consist entirely of an argument.
                        structures.append(parse(DOLLAR.sub('',message)))
                    except ParseError as exc:
                        issue('icu_parse_review',key,side=side,detail=str(exc));structures.append(None)
                if all(v is not None for v in structures):
                    for finding in compare_messages(*structures):
                        issue(finding.pop('kind'),key,**finding)
            # ICU branches are locale-dependent. Warn about absent required fallback only
            # if the source had one and an ICU argument remains in the target.
            if ICU.search(x) and ICU.search(y) and re.search(r'\bother\s*\{', x) and not re.search(r'\bother\s*\{', y):
                issue('possible_missing_icu_other', key)
        elif isinstance(x, list):
            if len(x) != len(y): issue('array_length_mismatch', key)
            # Array contents are compared recursively by index.
        elif x != y:
            issue('non_string_value_changed', key, source=x, target=y)
    for k in a.keys() & b.keys():
        if not k.startswith('@') or k.startswith('@@'):
            continue
        x, y = a[k], b[k]
        if isinstance(x, dict) and isinstance(y, dict):
            xp, yp = x.get('placeholders', {}), y.get('placeholders', {})
            if isinstance(xp, dict) and isinstance(yp, dict):
                if xp.keys() != yp.keys(): issue('arb_placeholder_metadata_names', k)
                for name in xp.keys() & yp.keys():
                    if isinstance(xp[name], dict) and isinstance(yp[name], dict) and xp[name].get('type') != yp[name].get('type'):
                        issue('arb_placeholder_metadata_type', k, placeholder=name)
    return {'source_messages': len(left), 'target_messages': len(right), 'issues': issues,
            'note': 'Structural ICU MessageFormat 1 checks are conservative and advisory; use actual framework parsing, metadata and rendered tests. No files modified.'}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source'); p.add_argument('target'); p.add_argument('--compact',action='store_true')
    args = p.parse_args()
    try:
        report = compare(args.source, args.target)
    except (OSError, ValueError) as exc:
        p.exit(2, f'Invalid resource: {exc}\n')
    print(json.dumps(report, ensure_ascii=False, indent=None if args.compact else 2, separators=(',',':') if args.compact else None))
    return 1 if report['issues'] else 0

if __name__ == '__main__':
    raise SystemExit(main())
