import json, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from verify_locale import compare, signatures

class VerifyTests(unittest.TestCase):
    def run_pair(self,a,b):
        with tempfile.TemporaryDirectory() as d:
            x,y=Path(d)/'en.arb',Path(d)/'fa.arb'
            x.write_text(json.dumps(a),encoding='utf-8');y.write_text(json.dumps(b),encoding='utf-8')
            return compare(x,y)['issues']
    def test_reorder(self): self.assertEqual(self.run_pair({'x':'{name}: {count}'},{'x':'{count} برای {name}'}),[])
    def test_missing_key(self): self.assertIn('missing_key',[x['kind'] for x in self.run_pair({'x':'Hi'},{})])
    def test_placeholder(self): self.assertIn('different_named',[x['kind'] for x in self.run_pair({'x':'Hi {name}'},{'x':'سلام'})])
    def test_icu_type(self): self.assertIn('different_icu_types',[x['kind'] for x in self.run_pair({'x':'{n, plural, other {items}}'},{'x':'{n} مورد'})])
    def test_double_and_dollar(self): self.assertEqual(signatures('{{name}} ${id}')['named'],[])
    def test_html(self): self.assertIn('different_tags',[x['kind'] for x in self.run_pair({'x':'<b>Hi</b>'},{'x':'سلام'})])
    def test_empty(self): self.assertIn('empty_translation',[x['kind'] for x in self.run_pair({'x':'Hi'},{'x':''})])
    def test_metadata(self): self.assertEqual(self.run_pair({'@@locale':'en','x':'Hi','@x':{'description':'Greeting'}},{'@@locale':'fa','x':'سلام'}),[])
    def test_nested_key(self): self.assertEqual(self.run_pair({'a':{'b':'Hi'}},{'a':{'b':'سلام'}}),[])
    def test_percent(self): self.assertIn('different_percent',[x['kind'] for x in self.run_pair({'x':'%d items'},{'x':'%s مورد'})])
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            x,y=Path(d)/'en.json',Path(d)/'fa.json';x.write_text('{"a":"Hi"}');y.write_text('{"a":"one","a":"two"}')
            self.assertIn('duplicate_target_key',[i['kind'] for i in compare(x,y)['issues']])
if __name__=='__main__': unittest.main()
