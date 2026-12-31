from pathlib import Path
import copy,tempfile,unittest,yaml
from forms import compile_guide,validate,run
ROOT=Path(__file__).resolve().parents[1]
class FormTests(unittest.TestCase):
 def setUp(self):self.html=(ROOT/'fixtures/support.html').read_text();self.form,self.sources=compile_guide(self.html,'https://example.test/support','x')
 def test_demo_and_yaml_round_trip(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'out';r=run(ROOT/'fixtures/manifest.json',out);self.assertEqual(r['summary'],{'fields':3,'required':2,'dropdowns':1});self.assertEqual(yaml.safe_load((out/'bug_report.yml').read_text()),self.form);self.assertFalse(r['github_rendering_verified'])
 def test_special_characters_preserved(self):self.assertEqual(self.form['body'][0]['attributes']['label'],'Summary: what changed?');self.assertIn('&',self.form['body'][0]['attributes']['description'])
 def test_duplicate_id_rejected(self):
  self.form['body'][1]['id']='summary'
  with self.assertRaises(ValueError):validate(self.form)
 def test_unsupported_type_rejected(self):
  self.form['body'][0]['type']='password'
  with self.assertRaises(ValueError):validate(self.form)
 def test_empty_label_rejected(self):
  self.form['body'][0]['attributes']['label']=''
  with self.assertRaises(ValueError):validate(self.form)
 def test_whitespace_only_metadata_and_option_rejected(self):
  for field in ['name','description']:
   form=copy.deepcopy(self.form);form[field]='   '
   with self.subTest(field=field),self.assertRaises(ValueError):validate(form)
  self.form['body'][2]['attributes']['options'][0]='   '
  with self.assertRaises(ValueError):validate(self.form)
 def test_duplicate_option_rejected(self):
  self.form['body'][2]['attributes']['options']=['same','same']
  with self.assertRaises(ValueError):validate(self.form)
 def test_required_type_rejected(self):
  self.form['body'][0]['validations']['required']='true'
  with self.assertRaises(ValueError):validate(self.form)
 def test_unknown_envelope_field_rejected(self):
  self.form['assignees']=['unknown']
  with self.assertRaises(ValueError):validate(self.form)
 def test_missing_explicit_required_marker(self):
  with self.assertRaises(ValueError):compile_guide(self.html.replace('data-required="true"','',1),'https://example.test','x')
 def test_options_on_input_rejected(self):
  with self.assertRaises(ValueError):compile_guide(self.html.replace('data-field-type="dropdown"','data-field-type="input"'),'https://example.test','x')
 def test_unknown_capture_refused(self):
  import json
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'manifest.json';p.write_text(json.dumps({'pages':[{'url':'https://example.test/support','task_status':'completed','success':True,'http_status':200,'truncated':None}]}))
   with self.assertRaises(ValueError):run(p,Path(d)/'out')
 def test_output_not_overwritten(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'out';run(ROOT/'fixtures/manifest.json',out)
   with self.assertRaises(FileExistsError):run(ROOT/'fixtures/manifest.json',out)
if __name__=='__main__':unittest.main()
