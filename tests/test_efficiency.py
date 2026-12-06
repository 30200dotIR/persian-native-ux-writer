"""Regression checks for lean activation, lookup reuse and review output."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import lookup
import review_changes


class EfficiencyTests(unittest.TestCase):
    def test_core_budget(self):
        skill = (ROOT / 'SKILL.md').read_bytes()
        self.assertLessEqual(len(skill), 5200)
        description = next(line for line in skill.decode().splitlines() if line.startswith('description:'))
        self.assertLessEqual(len(description), 512)

    def test_core_links_exist(self):
        for target in re.findall(r'\]\((references/[^)]+)\)', (ROOT / 'SKILL.md').read_text(encoding='utf-8')):
            self.assertTrue((ROOT / target).is_file(), target)

    def test_snippet_budget(self):
        self.assertLessEqual((ROOT / 'CLAUDE.md.snippet').stat().st_size, 300)

    def test_duplicate_batch_uses_one_lookup(self):
        rows = lookup.load_rows()
        with patch.object(lookup, 'lookup', wraps=lookup.lookup) as call:
            results = lookup.lookup_batch(rows, ['Cancel', 'cancel', ' Cancel '], limit=2)
        self.assertEqual(call.call_count, 1)
        self.assertEqual([r['query'] for r in results], ['Cancel', 'cancel', ' Cancel '])
        self.assertEqual(results[0]['results'], results[2]['results'])

    def test_batch_keeps_domain_separate(self):
        rows = lookup.load_rows()
        with patch.object(lookup, 'lookup', wraps=lookup.lookup) as call:
            result = lookup.lookup_batch(rows, [{'query': 'Cancel', 'domain': 'football'}, 'Cancel'])
        self.assertEqual(call.call_count, 2)
        self.assertEqual(result[0]['domain'], 'football')
        self.assertIsNone(result[1]['domain'])

    def test_summary_is_scope_not_approval(self):
        manifest = {
            'manifest_id': 'example', 'mode': 'incremental',
            'source_strings': 2, 'target_strings': 1,
            'rows': [{'reasons': ['source_changed', 'possibly_stale_translation'],
                      'source': 'PRIVATE SOURCE', 'persian': 'متن خصوصی'}],
            'removed_keys': [['private_key']],
            'structural_issues': [{'kind': 'missing_key', 'key': ['private_key']}],
        }
        summary = review_changes.summarize(manifest)
        self.assertEqual(summary['review_required'], 1)
        self.assertEqual(summary['reasons']['possibly_stale_translation'], 1)
        self.assertEqual(summary['structural_issue_count'], 1)
        self.assertEqual(summary['removed_key_count'], 1)
        self.assertNotIn('gate_met', summary)
        self.assertNotIn('PRIVATE SOURCE', json.dumps(summary))
        self.assertNotIn('private_key', json.dumps(summary))

    def test_cli_summary_compact(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / 'en.json', Path(tmp) / 'fa.json'
            src.write_text('{"a":"Save","b":"Close"}', encoding='utf-8')
            dst.write_text('{"a":"ذخیره"}', encoding='utf-8')
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/review_changes.py'),
                                     str(src), str(dst), '--summary', '--compact'],
                                    capture_output=True, text=True, encoding='utf-8', check=True)
            data = json.loads(result.stdout)
            self.assertEqual(data['review_required'], 2)
            self.assertEqual(data['structural_issue_count'], 1)
            self.assertEqual(len(result.stdout.splitlines()), 1)
            self.assertNotIn('rows', data)

    def test_cli_summary_conflicts_with_review_modes(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/review_changes.py'),
                                 'en.json', 'fa.json', '--summary', '--fluency-only'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)


if __name__ == '__main__':
    unittest.main()
