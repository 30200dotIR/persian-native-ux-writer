"""Regression tests for the incremental translation review ledger."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from review_changes import prepare, assess, fluency_view, messages


class ReviewChangesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)
        self.src = self.write('en.json', {'a': 'Save', 'b': 'Close'})
        self.dst = self.write('fa.json', {'a': 'ذخیره', 'b': 'بستن'})

    def write(self, name, data):
        path = self.dir / name
        path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        return path

    def rating(self, row, **overrides):
        return dict(id=row['id'], fingerprint=row['fingerprint'], reviewer='test',
                    review_kind='self', meaning=True, naturalness=True, ux=True,
                    technical=True, **{}) | overrides

    def incremental(self, source, target):
        return prepare(self.write('next-en.json', source), self.write('next-fa.json', target), self.src, self.dst)

    def test_full_review(self):
        m = prepare(self.src, self.dst)
        self.assertEqual(len(m['rows']), 2)
        self.assertTrue(all('full_review' in r['reasons'] for r in m['rows']))

    def test_unchanged_incremental(self):
        m = prepare(self.src, self.dst, self.src, self.dst)
        self.assertEqual(m['rows'], [])
        self.assertTrue(assess(m, [])['gate_met'])

    def test_stale_source_translation(self):
        m = self.incremental({'a': 'Delete', 'b': 'Close'}, {'a': 'ذخیره', 'b': 'بستن'})
        self.assertEqual(len(m['rows']), 1)
        self.assertIn('possibly_stale_translation', m['rows'][0]['reasons'])

    def test_target_changed(self):
        m = self.incremental({'a': 'Save', 'b': 'Close'}, {'a': 'ذخیره فایل', 'b': 'بستن'})
        self.assertEqual(m['rows'][0]['reasons'], ['target_changed'])

    def test_new_message(self):
        m = self.incremental({'a': 'Save', 'b': 'Close', 'c': 'Retry'}, {'a': 'ذخیره', 'b': 'بستن', 'c': 'تلاش دوباره'})
        self.assertIn('new_message', m['rows'][0]['reasons'])

    def test_deleted_message_reported(self):
        m = self.incremental({'a': 'Save'}, {'a': 'ذخیره'})
        self.assertEqual(m['removed_keys'], [['b']])

    def test_missing_target_blocks(self):
        m = self.incremental({'a': 'Save', 'b': 'Close'}, {'a': 'ذخیره'})
        self.assertIn('missing_target_message', m['rows'][0]['reasons'])
        self.assertFalse(assess(m, [self.rating(r) for r in m['rows']])['gate_met'])

    def test_extra_target_blocks(self):
        m = self.incremental({'a': 'Save', 'b': 'Close'}, {'a': 'ذخیره', 'b': 'بستن', 'x': 'اضافی'})
        self.assertIn('target_without_source', m['rows'][0]['reasons'])
        self.assertFalse(assess(m, [self.rating(r) for r in m['rows']])['gate_met'])

    def test_missing_rating(self):
        m = prepare(self.src, self.dst)
        self.assertFalse(assess(m, [])['gate_met'])

    def test_complete_rating(self):
        m = prepare(self.src, self.dst)
        self.assertTrue(assess(m, [self.rating(r) for r in m['rows']])['gate_met'])

    def test_one_bad_naturalness_blocks(self):
        m = prepare(self.src, self.dst)
        reviews = [self.rating(r) for r in m['rows']]
        reviews[0].update(naturalness=False, note='Awkward wording')
        self.assertFalse(assess(m, reviews)['gate_met'])

    def test_stale_fingerprint_blocks(self):
        before = prepare(self.src, self.dst)
        reviews = [self.rating(r) for r in before['rows']]
        after = prepare(self.src, self.write('next.json', {'a': 'نگه‌داشتن', 'b': 'بستن'}))
        self.assertFalse(assess(after, reviews)['gate_met'])
        self.assertEqual(len(assess(after, reviews)['stale']), 1)

    def test_source_fingerprint_changes(self):
        before = prepare(self.src, self.dst)
        after = prepare(self.write('next.json', {'a': 'Delete', 'b': 'Close'}), self.dst)
        self.assertNotEqual(before['rows'][0]['fingerprint'], after['rows'][0]['fingerprint'])

    def test_duplicates_rejected(self):
        self.src.write_text('{"a":"Save","a":"Delete"}', encoding='utf-8')
        with self.assertRaises(ValueError):
            prepare(self.src, self.dst)

    def test_duplicate_review_rejected(self):
        m = prepare(self.src, self.dst)
        rating = self.rating(m['rows'][0])
        with self.assertRaises(ValueError):
            assess(m, [rating, rating])

    def test_both_baselines_required(self):
        with self.assertRaises(ValueError):
            prepare(self.src, self.dst, self.src)

    def test_fluency_without_english(self):
        m = prepare(self.src, self.dst)
        self.assertEqual(set(fluency_view(m)[0]), {'id', 'key', 'fingerprint', 'persian'})

    def test_typed_array_paths(self):
        self.assertEqual(dict(messages({'a': ['x']})), {('a', 0): 'x'})
        self.assertEqual(dict(messages({'a': {'0': 'x'}})), {('a', '0'): 'x'})

    def test_metadata_ignored(self):
        self.assertEqual(dict(messages({'a': 'Save', '@a': {'description': 'Do not review'}})), {('a',): 'Save'})

    def test_string_integrity_check_blocks(self):
        src = self.write('en2.json', {'a': 'Hello {name}'})
        dst = self.write('fa2.json', {'a': 'سلام'})
        m = prepare(src, dst)
        self.assertFalse(assess(m, [self.rating(r) for r in m['rows']])['gate_met'])

    def test_reject_without_reason(self):
        m = prepare(self.src, self.dst)
        with self.assertRaises(ValueError):
            assess(m, [self.rating(m['rows'][0], naturalness=False)])

    def test_not_boolean(self):
        m = prepare(self.src, self.dst)
        with self.assertRaises(ValueError):
            assess(m, [self.rating(m['rows'][0], naturalness=1)])

    def test_metadata_change_needs_review(self):
        src = self.write('before.arb', {'a': 'Save', '@a': {'description': 'Save a file'}})
        changed = self.write('after.arb', {'a': 'Save', '@a': {'description': 'Goalkeeper save'}})
        target = self.write('fa.arb', {'a': 'ذخیره'})
        manifest = prepare(changed, target, src, target)
        self.assertIn('message_metadata_changed', manifest['rows'][0]['reasons'])
        self.assertNotEqual(prepare(src, target)['rows'][0]['fingerprint'], manifest['rows'][0]['fingerprint'])

    def test_minimum_review_kind(self):
        manifest = prepare(self.src, self.dst)
        ratings = [self.rating(row) for row in manifest['rows']]
        self.assertFalse(assess(manifest, ratings, 'human')['gate_met'])
        self.assertTrue(assess(manifest, [r | {'review_kind': 'human'} for r in ratings], 'human')['gate_met'])

    def test_invalid_review_kind(self):
        with self.assertRaises(ValueError):
            assess(prepare(self.src, self.dst), [], 'invalid')

    def test_read_only(self):
        original = self.dst.read_bytes()
        prepare(self.src, self.dst)
        self.assertEqual(self.dst.read_bytes(), original)

    def test_deterministic(self):
        self.assertEqual(prepare(self.src, self.dst), prepare(self.src, self.dst))


if __name__ == '__main__':
    unittest.main()
