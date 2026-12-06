"""Prepare and check a local, change-aware Persian translation review ledger.

The tool compares JSON/ARB resource pairs, identifies source and target drift,
and validates explicit per-message review decisions. It never writes translations,
contacts a model, or claims to judge Persian naturalness automatically.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from verify_locale import compare, load

DIMENSIONS = ('meaning', 'naturalness', 'ux', 'technical')
SCHEMA_VERSION = 2
REVIEW_RANK = {'self': 0, 'model': 1, 'human': 2}


def digest(value):
    """Return a stable digest of canonical JSON, preserving value types."""
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(',', ':'), allow_nan=False).encode('utf-8')
    return hashlib.sha256(payload).hexdigest()


def messages(value, prefix=()):
    """Yield user-facing strings with typed path components (array indexes are ints)."""
    if isinstance(value, dict):
        for key, child in value.items():
            if not key.startswith('@'):
                yield from messages(child, prefix + (key,))
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from messages(child, prefix + (i,))
    elif isinstance(value, str):
        yield prefix, value


def resource(path):
    """Reject duplicate keys rather than silently accepting ambiguous text."""
    data, duplicates = load(path)
    if duplicates:
        raise ValueError(f'{path}: duplicate keys: {duplicates!r}')
    return data


def metadata(data, key):
    """Return message metadata for a top-level ARB entry, if present."""
    return data.get('@' + key[0]) if len(key) == 1 and isinstance(key[0], str) else None


def prepare(source, target, previous_source=None, previous_target=None):
    """Create a deterministic review manifest for a full or incremental audit."""
    if (previous_source is None) != (previous_target is None):
        raise ValueError('provide both previous resources, or neither')
    src_data, dst_data = resource(source), resource(target)
    src, dst = dict(messages(src_data)), dict(messages(dst_data))
    incremental = previous_source is not None
    old_src_data = resource(previous_source) if incremental else {}
    old_dst_data = resource(previous_target) if incremental else {}
    old_src = dict(messages(old_src_data))
    old_dst = dict(messages(old_dst_data))
    rows = []
    for key in sorted(src.keys() | dst.keys(), key=lambda k: json.dumps(k, ensure_ascii=False)):
        current = [src.get(key), dst.get(key)]
        old = [old_src.get(key), old_dst.get(key)]
        context = [metadata(src_data, key), metadata(dst_data, key)]
        old_context = [metadata(old_src_data, key), metadata(old_dst_data, key)]
        reasons = []
        if not incremental:
            reasons.append('full_review')
        else:
            if key not in old_src and key not in old_dst:
                reasons.append('new_message')
            if current[0] != old[0]:
                reasons.append('source_changed')
            if current[1] != old[1]:
                reasons.append('target_changed')
            if context != old_context:
                reasons.append('message_metadata_changed')
            if current[0] != old[0] and current[1] == old[1] and key in old_src and key in old_dst:
                reasons.append('possibly_stale_translation')
        if key not in src:
            reasons.append('target_without_source')
        if key not in dst:
            reasons.append('missing_target_message')
        if not reasons:
            continue
        fingerprint = digest({'path': list(key), 'source': current[0], 'target': current[1], 'metadata': context})
        rows.append({'id': digest(list(key)), 'key': list(key), 'fingerprint': fingerprint,
                     'reasons': reasons, 'source': current[0], 'persian': current[1],
                     'previous_source': old[0], 'previous_persian': old[1],
                     'source_metadata': context[0], 'target_metadata': context[1]})
    removed = sorted(old_src.keys() | old_dst.keys(), key=lambda k: json.dumps(k, ensure_ascii=False))
    removed = [list(k) for k in removed if k not in src and k not in dst]
    structural = compare(source, target)['issues']
    manifest = {'schema': SCHEMA_VERSION, 'mode': 'incremental' if incremental else 'full',
                'source_digest': digest(src_data), 'target_digest': digest(dst_data),
                'source_strings': len(src), 'target_strings': len(dst),
                'rows': rows, 'removed_keys': removed, 'structural_issues': structural}
    manifest['manifest_id'] = digest(manifest)
    return manifest


def fluency_view(manifest):
    """Export only the current Persian text and stable identifiers for a fluency pass."""
    return [{'id': row['id'], 'key': row['key'], 'fingerprint': row['fingerprint'],
             'persian': row['persian']} for row in manifest['rows']]


def assess(manifest, ratings, minimum_review_kind="self"):
    """Require exact fingerprints, complete decisions, and no structural warnings.

    This is a gate on recorded judgments, not proof of their accuracy or origin.
    """
    if minimum_review_kind not in REVIEW_RANK:
        raise ValueError('invalid minimum review kind')
    if not isinstance(ratings, list):
        raise ValueError('ratings must be a list of review records')
    expected = {r['id']: r for r in manifest['rows']}
    seen = set()
    stale = []
    rejected = []
    insufficient = []
    for rating in ratings:
        if not isinstance(rating, dict):
            raise ValueError('each rating must be an object')
        identifier = rating.get('id')
        if not isinstance(identifier, str) or identifier not in expected or identifier in seen:
            raise ValueError(f'unknown or duplicate ID: {identifier!r}')
        seen.add(identifier)
        if rating.get('fingerprint') != expected[identifier]['fingerprint']:
            stale.append(identifier)
        if not isinstance(rating.get('reviewer'), str) or not rating['reviewer'].strip():
            raise ValueError(f'{identifier}: reviewer label required')
        if rating.get('review_kind') not in {'self', 'model', 'human'}:
            raise ValueError(f'{identifier}: review_kind must be self, model or human')
        if REVIEW_RANK[rating['review_kind']] < REVIEW_RANK[minimum_review_kind]:
            insufficient.append(identifier)
        if any(type(rating.get(d)) is not bool for d in DIMENSIONS):
            raise ValueError(f'{identifier}: all four review decisions must be booleans')
        if not all(rating[d] for d in DIMENSIONS):
            if not isinstance(rating.get('note'), str) or not rating['note'].strip():
                raise ValueError(f'{identifier}: explain every rejected review record')
            rejected.append(identifier)
    missing = sorted(set(expected) - seen)
    return {'manifest_id': manifest['manifest_id'], 'review_required': len(expected),
            'reviewed': len(seen), 'missing': missing, 'stale': sorted(stale),
            'rejected': sorted(rejected), 'insufficient_review_kind': sorted(insufficient),
            'minimum_review_kind': minimum_review_kind, 'structural_issues': manifest['structural_issues'],
            'removed_keys': manifest['removed_keys'],
            'gate_met': not (missing or stale or rejected or insufficient or manifest['structural_issues']),
            'note': 'Checks recorded judgments only. Removed keys, actual UI behavior, framework parsing, reviewer independence and language quality still require verification.'}


def summarize(manifest):
    """Report review scope without emitting message text or review decisions."""
    reasons = Counter(reason for row in manifest['rows'] for reason in row['reasons'])
    kinds = Counter(issue['kind'] for issue in manifest['structural_issues'])
    return {
        'manifest_id': manifest['manifest_id'],
        'mode': manifest['mode'],
        'source_strings': manifest['source_strings'],
        'target_strings': manifest['target_strings'],
        'review_required': len(manifest['rows']),
        'reasons': dict(sorted(reasons.items())),
        'removed_key_count': len(manifest['removed_keys']),
        'structural_issue_count': len(manifest['structural_issues']),
        'structural_issue_kinds': dict(sorted(kinds.items())),
        'note': 'Scope only; not a passed review. Inspect required rows, removed keys and structural issues in the full manifest.',
    }


def main():
    """Run the read-only CLI with JSON output and useful exit codes."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--previous-source', type=Path)
    parser.add_argument('--previous-target', type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--fluency-only', action='store_true')
    modes.add_argument('--ratings', type=Path)
    modes.add_argument('--summary', action='store_true', help='Counts only; does not establish approval')
    parser.add_argument('--compact', action='store_true', help='Emit JSON without formatting whitespace')
    parser.add_argument('--minimum-review-kind', choices=tuple(REVIEW_RANK), default='self')
    args = parser.parse_args()
    try:
        manifest = prepare(args.source, args.target, args.previous_source, args.previous_target)
        result = (assess(manifest, json.loads(args.ratings.read_text(encoding='utf-8-sig')), args.minimum_review_kind)
                  if args.ratings else fluency_view(manifest) if args.fluency_only else summarize(manifest) if args.summary else manifest)
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, f'Review input invalid: {exc}\n')
    print(json.dumps(result, ensure_ascii=False, indent=None if args.compact else 2,
                     separators=(',', ':') if args.compact else None))
    return 1 if args.ratings and not result['gate_met'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
