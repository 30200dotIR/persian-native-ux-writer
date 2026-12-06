"""Validate and search short, attributed product-language observations offline."""
from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

FIELDS = ('product_id', 'publisher_id', 'domain', 'channel', 'source_url',
          'inspected_on', 'concept', 'observed', 'context')
CHANNELS = {'listing', 'store_editorial', 'first_party_ui', 'first_party_help',
            'first_party_description', 'professional_reference'}
DEFAULT = Path(__file__).resolve().parents[1] / 'references' / 'evidence-v10.csv'


def normalize(value: str) -> str:
    """Normalize for matching only; never change the stored observation."""
    value = unicodedata.normalize('NFC', value).translate(str.maketrans('يك', 'یک'))
    value = re.sub(r'[\u064b-\u065f\u0670\u0640]', '', value)
    return ' '.join(value.replace('\u200c', ' ').casefold().split())


def load(paths: list[Path]) -> list[dict[str, str]]:
    """Reject malformed records and collapse repeated observations."""
    records = {}
    for path in paths:
        with path.open(encoding='utf-8-sig', newline='') as handle:
            reader = csv.DictReader(handle)
            if tuple(reader.fieldnames or ()) != FIELDS:
                raise ValueError(f'{path}: expected columns {FIELDS}')
            for row in reader:
                where = f'{path}:{reader.line_num}'
                if None in row or any(v is None for v in row.values()):
                    raise ValueError(f'{where}: malformed CSV row')
                row = {k: v.strip() for k, v in row.items()}
                if any(not row[k] for k in FIELDS if k != 'publisher_id'):
                    raise ValueError(f'{where}: missing required value')
                if row['channel'] not in CHANNELS:
                    raise ValueError(f'{where}: unknown evidence channel')
                if not re.fullmatch(r'(android|web|other):\S+', row['product_id']):
                    raise ValueError(f'{where}: use a stable, namespaced product ID')
                url = urlsplit(row['source_url'])
                if url.scheme != 'https' or not url.hostname or url.username or url.password:
                    raise ValueError(f'{where}: expected a public HTTPS source URL')
                if date.fromisoformat(row['inspected_on']).isoformat() != row['inspected_on']:
                    raise ValueError(f'{where}: expected YYYY-MM-DD inspection date')
                if len(row['observed']) > 160 or not re.search(r'[\u0600-\u06ff]', row['observed']):
                    raise ValueError(f'{where}: expected a short Persian observation')
                key = (row['product_id'], row['channel'], row['source_url'],
                       normalize(row['concept']), normalize(row['observed']))
                if key in records and records[key] != row:
                    raise ValueError(f'{where}: conflicting repeated observation')
                records[key] = row
    return list(records.values())


def report(rows: list[dict[str, str]], query: str = '', channel: str | None = None,
           limit: int = 20) -> dict:
    """Return traceable observations and distinct coverage, not approval scores."""
    if limit < 1:
        raise ValueError('limit must be positive')
    terms = normalize(query).split()
    matches = []
    for row in rows:
        haystack = normalize(' '.join(row[k] for k in ('product_id', 'domain', 'concept', 'observed', 'context')))
        if (channel is None or row['channel'] == channel) and all(t in haystack for t in terms):
            matches.append(row)
    matches.sort(key=lambda r: (r['domain'], r['product_id'], r['channel'], r['source_url'], r['observed']))
    return {
        'matching_observations': len(matches),
        'distinct_products': len({r['product_id'] for r in matches}),
        'distinct_android_listing_products': len({r['product_id'] for r in matches if r['product_id'].startswith('android:') and r['channel'] in {'listing', 'store_editorial'}}),
        'distinct_source_urls': len({r['source_url'] for r in matches}),
        'declared_publishers': len({r['publisher_id'] for r in matches if r['publisher_id']}),
        'observations_without_publisher': sum(not r['publisher_id'] for r in matches),
        'channels': dict(sorted(Counter(r['channel'] for r in matches).items())),
        'truncated': len(matches) > limit,
        'observations': matches[:limit],
        'warning': 'Attributed observations only; not verified UI labels, frequency estimates, independent publishers, or approved translations.',
    }


def main() -> None:
    """Print JSON for use by a localization agent or reviewer."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', nargs='*', type=Path, default=[DEFAULT])
    parser.add_argument('--query', default='')
    parser.add_argument('--channel', choices=sorted(CHANNELS))
    parser.add_argument('--limit', type=int, default=20)
    args = parser.parse_args()
    try:
        print(json.dumps(report(load(args.paths), args.query, args.channel, args.limit), ensure_ascii=False, indent=2))
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f'{exc}\n')


if __name__ == '__main__':
    main()
