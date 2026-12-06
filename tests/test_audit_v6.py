import tempfile,unittest,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit import scan
class AuditV6(unittest.TestCase):
    def test_decoded_json_and_skip_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'app_fa.arb';p.write_text(json.dumps({'cancel':'کنار کشیدن','@cancel':{'description':'تسلیم کردن'}}),encoding='utf-8')
            r=scan([p]);self.assertEqual(r['structured_files_parsed'],1);self.assertEqual(len(r['warnings']),1);self.assertEqual(r['warnings'][0]['key'],['cancel'])
    def test_source_scan(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'app.dart';p.write_text("final label = 'می باشد';",encoding='utf-8');self.assertTrue(scan([p])['warnings'])
if __name__=='__main__':unittest.main()
