import sys,tempfile,csv,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from corpus import analyze
from audit import scan
class Tests(unittest.TestCase):
    def test_corpus(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'apps.csv'
            with p.open('w',encoding='utf-8',newline='') as f:
                w=csv.writer(f);w.writerow(['app_id','domain','source_url','description']);w.writerow(['a','football','https://example.test/a','نتایج زنده فوتبال و برنامه بازی‌ها '+ 'تیم محبوب شما '+ 'خبرهای ورزشی و آمار بازی '*8]);w.writerow(['a','football','https://example.test/a','خبرهای فوتبال '*20]);w.writerow(['b','tools','https://example.test/b','short'])
            x=analyze([p]);self.assertEqual(x['distinct_usable_app_records'],1);self.assertFalse(x['target_met']);self.assertEqual(x['rejected']['duplicate_app_id'],1)
    def test_audit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.arb';p.write_text('{"cancel":"کنار کشیدن"}',encoding='utf-8');self.assertEqual(scan([p])['warnings'][0]['rule'],'possible_literal_translation')
if __name__=='__main__':unittest.main()
