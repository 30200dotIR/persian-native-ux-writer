"""Regression tests for the stricter editorial acceptance and warning rules."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from evaluate import read_cases, blind_cases, summarize
from audit import scan


class StrictGateTests(unittest.TestCase):
    """The strict gate must not hide a weak case behind an average."""

    def setUp(self):
        self.cases = [{'id': 'a', 'domain': 'x'}, {'id': 'b', 'domain': 'y'}]
        self.ratings = [dict(id=i, meaning=2, naturalness=2, ux=2,
                             technical=2, critical_failure=False) for i in ('a', 'b')]

    def test_pass(self):
        self.assertTrue(summarize(self.cases, self.ratings)['strict_native_gate_met'])

    def test_awkward_sentence_blocks_strict_gate(self):
        self.ratings[0]['naturalness'] = 1
        report = summarize(self.cases, self.ratings)
        self.assertTrue(report['release_gate_met'])
        self.assertFalse(report['strict_native_gate_met'])
        self.assertEqual(report['strict_native_failures'], ['a'])

    def test_changed_meaning_blocks_strict_gate(self):
        self.ratings[0]['meaning'] = 1
        self.assertFalse(summarize(self.cases, self.ratings)['strict_native_gate_met'])

    def test_technical_defect_blocks_strict_gate(self):
        self.ratings[0]['technical'] = 1
        self.assertFalse(summarize(self.cases, self.ratings)['strict_native_gate_met'])

    def test_missing_case(self):
        self.assertFalse(summarize(self.cases, self.ratings[:1])['strict_native_gate_met'])

    def test_critical_failure(self):
        self.ratings[0]['critical_failure'] = True
        self.assertFalse(summarize(self.cases, self.ratings)['strict_native_gate_met'])

    def test_unusable_ux(self):
        self.ratings[0]['ux'] = 1
        self.assertFalse(summarize(self.cases, self.ratings)['strict_native_gate_met'])

    def test_new_blind_cases(self):
        cases = read_cases()
        self.assertGreater(len(cases), 180)
        self.assertEqual(len({r['id'] for r in cases}), len(cases))
        for row in blind_cases(cases):
            self.assertEqual(set(row), {'id', 'domain', 'context', 'source'})


class EditorialWarningsTests(unittest.TestCase):
    """Check warnings only; no automatic Persian substitutions."""

    def rules(self, text):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'fa.arb'
            data = json.dumps({'label': text}, ensure_ascii=False)
            path.write_text(data, encoding='utf-8')
            result = scan([path])
            self.assertEqual(path.read_text(encoding='utf-8'), data)
            return {r['rule'] for r in result['warnings']}

    def test_calque(self):
        self.assertIn('possible_sentence_calque', self.rules('شما در کنترل هستید'))

    def test_filler(self):
        self.assertIn('possible_admin_filler', self.rules('نسبت به ثبت درخواست اقدام فرمایید'))

    def test_count_plural(self):
        self.assertIn('possible_counted_noun_plural', self.rules('۳ فایل‌ها'))

    def test_count_placeholder(self):
        self.assertIn('possible_counted_noun_plural', self.rules('{count} پیام‌ها'))

    def test_plural_parenthesis(self):
        self.assertIn('possible_placeholder_parenthesis', self.rules('فایل(ها)'))

    def test_natural_count(self):
        self.assertEqual(self.rules('۳ فایل انتخاب شد.'), set())

    def test_natural_sentence(self):
        self.assertEqual(self.rules('تغییرات ذخیره نشد. دوباره تلاش کنید.'), set())
