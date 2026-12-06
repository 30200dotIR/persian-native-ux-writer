"""Regression tests for structural and performance-oriented changes."""
import json, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from verify_locale import compare
from icu import parse, compare_messages, ParseError
from lookup import lookup,load_rows,norm
from audit import scan

class StructuralTests(unittest.TestCase):
    def issues(self,a,b):
        with tempfile.TemporaryDirectory() as d:
            x,y=Path(d)/'a.json',Path(d)/'b.json'
            x.write_text(json.dumps(a),encoding='utf-8');y.write_text(json.dumps(b),encoding='utf-8')
            return [i['kind'] for i in compare(x,y)['issues']]
    def test_branch_text_not_argument(self):
        self.assertEqual(self.issues({'x':'{n, plural, other {items}}'},{'x':'{n, plural, other {موارد}}'}),[])
    def test_adjacent_braces(self):
        self.assertEqual(self.issues({'x':'{n, plural, other {{name}}}'},{'x':'{n, plural, other {{name} مورد}}'}),[])
    def test_missing_nested_other(self):
        a='{n, plural, other {{g, select, male {Hi} other {Hello}}}}'
        b='{n, plural, other {{g, select, male {سلام}}}}'
        self.assertIn('icu_parse_review',self.issues({'x':a},{'x':b}))
    def test_missing_explicit_number(self):
        self.assertIn('icu_selectors_changed',self.issues({'x':'{n, plural, =0 {None} other {#}}'},{'x':'{n, plural, other {#}}'}))
    def test_locale_categories(self):
        self.assertEqual(self.issues({'x':'{n, plural, one {One} other {#}}'},{'x':'{n, plural, other {#}}'}),[])
    def test_select_branch(self):
        self.assertIn('icu_selectors_changed',self.issues({'x':'{g, select, male {Hi} other {Hello}}'},{'x':'{g, select, other {سلام}}'}))
    def test_branch_specific_placeholder(self):
        a='{g, select, male {{name}} other {{id}}}'
        b='{g, select, male {{id}} other {{name}}}'
        self.assertIn('icu_branch_placeholders',self.issues({'x':a},{'x':b}))
    def test_offset(self):
        self.assertIn('icu_argument_structure',self.issues({'x':'{n, plural, offset:1 other {#}}'},{'x':'{n, plural, other {#}}'}))
    def test_hash(self):
        self.assertIn('icu_branch_number_reference',self.issues({'x':'{n, plural, other {# items}}'},{'x':'{n, plural, other {موارد}}'}))
    def test_quote(self):
        self.assertEqual(compare_messages(parse("{n, plural, other {'#' {name}}}"),parse("{n, plural, other {'#' {name}}}")),[])
    def test_duplicate_selector(self):
        with self.assertRaises(ParseError): parse('{n, plural, other {a} other {b}}')
    def test_nested_array(self):
        self.assertIn('different_named',self.issues({'x':['Hello {name}']},{'x':['سلام']}))
    def test_nonstring(self):
        self.assertIn('non_string_value_changed',self.issues({'x':5},{'x':6}))

class ToolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.rows=load_rows()
    def test_normalization(self): self.assertEqual(norm('كليد ۱۲'),norm('کلید 12'))
    def test_lookup(self): self.assertTrue(lookup(self.rows,'Cancel',limit=3)['results'])
    def test_exact_rank(self): self.assertEqual(lookup(self.rows,'Live scores',domain='football')['results'][0]['concept'],'Live scores')
    def test_empty_query(self): self.assertEqual(lookup(self.rows,'')['matches'],0)
    def test_limit(self): self.assertLessEqual(len(lookup(self.rows,'file',limit=2)['results']),2)
    def test_prune(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'node_modules').mkdir();(p/'node_modules'/'ignored.json').write_text('{"x":"کنار کشیدن"}')
            (p/'fa.json').write_text('{"x":"کنار کشیدن"}')
            self.assertEqual(scan([p])['files_scanned'],1)
    def test_missing_path(self): self.assertTrue(scan(['/not-a-real-path-farsi-skill'])['scan_notes'])
    def test_replacement(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fa.txt';p.write_text('\ufffd',encoding='utf-8')
            self.assertEqual(scan([p])['warnings'][0]['rule'],'replacement_character')

if __name__=='__main__': unittest.main()

class EvaluationTests(unittest.TestCase):
    def test_blind(self):
        from evaluate import read_cases,blind_cases
        cases=read_cases();r=blind_cases(cases)
        self.assertEqual(len(r),len(cases));self.assertNotIn('preferred_example',r[0]);self.assertNotIn('evaluation_note',r[0]);self.assertEqual(len(set(x['id'] for x in r)),len(r))
    def test_incomplete(self):
        from evaluate import read_cases,summarize
        self.assertFalse(summarize(read_cases(),[])['release_gate_met'])
    def test_critical_gate(self):
        from evaluate import summarize
        self.assertFalse(summarize([{'id':'x','domain':'a'}],[{'id':'x','meaning':2,'naturalness':2,'ux':2,'technical':2,'critical_failure':True}])['release_gate_met'])
