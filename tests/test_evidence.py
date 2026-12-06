"""Regression tests for attributed evidence, coverage and search."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import evidence


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'data.csv'
        self.row = dict(zip(evidence.FIELDS, ('android:example.app', 'publisher', 'appointments', 'listing', 'https://example.org/app', '2026-12-06', 'Book appointment', 'نوبت‌گیری', 'Patient booking')))

    def write(self, *rows):
        with self.path.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=evidence.FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return evidence.load([self.path])

    def test_duplicates(self):
        self.assertEqual(len(self.write(self.row, self.row)), 1)

    def test_cross_store(self):
        second = dict(self.row, source_url='https://other.example/app', channel='store_editorial')
        result = evidence.report(self.write(self.row, second))
        self.assertEqual(result['distinct_products'], 1)
        self.assertEqual(result['distinct_source_urls'], 2)

    def test_web_not_app(self):
        result = evidence.report(self.write(dict(self.row, product_id='web:example.org', channel='first_party_ui')))
        self.assertEqual(result['distinct_android_listing_products'], 0)

    def test_match_normalized_persian(self):
        self.assertEqual(evidence.report(self.write(self.row), 'نوبت گیری')['matching_observations'], 1)

    def test_channel(self):
        self.assertEqual(evidence.report(self.write(self.row), channel='first_party_ui')['matching_observations'], 0)

    def test_unknown_publisher(self):
        result = evidence.report(self.write(dict(self.row, publisher_id='')))
        self.assertEqual(result['observations_without_publisher'], 1)

    def test_limit_counts_all_matches(self):
        result = evidence.report(self.write(self.row, dict(self.row, product_id='android:another.app')), limit=1)
        self.assertTrue(result['truncated'])
        self.assertEqual(result['distinct_products'], 2)

    def test_invalid_inputs(self):
        for update in ({'source_url': 'http://example.org'}, {'source_url': 'https://user@example.org'}, {'inspected_on': '2026-02-30'}, {'channel': 'review'}, {'observed': 'x' * 170}, {'product_id': 'example.app'}, {'context': ''}):
            with self.subTest(update=update), self.assertRaises(ValueError):
                self.write(dict(self.row, **update))

    def test_conflicting_duplicates(self):
        with self.assertRaises(ValueError):
            self.write(self.row, dict(self.row, context='Different context'))

    def test_limit_validation(self):
        with self.assertRaises(ValueError):
            evidence.report(self.write(self.row), limit=0)


if __name__ == '__main__':
    unittest.main()
