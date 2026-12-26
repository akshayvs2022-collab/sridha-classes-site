import json, os, sys, unittest
from unittest.mock import patch, Mock
sys.path.insert(0, os.path.dirname(__file__))
from supabase_readonly_tools import execute_supabase_read_calls

class SupabaseReadonlyToolTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'SUPABASE_URL':'https://example.supabase.co','SUPABASE_ANON_KEY':'anon-test','SRIDHA_SUPABASE_READ_TABLES':'public_knowledge,public_faq'})
        self.env.start()
    def tearDown(self): self.env.stop()
    def test_disabled_without_allowlist(self):
        with patch.dict(os.environ, {'SRIDHA_SUPABASE_READ_TABLES':''}): self.assertEqual(execute_supabase_read_calls('{"tool_calls":[]}'), [])
    def test_rejects_non_allowlisted_table(self):
        raw=json.dumps({'tool_calls':[{'name':'supabase.read_table','arguments':{'table':'students','columns':['id'],'limit':2}}]})
        with self.assertRaises(SystemExit): execute_supabase_read_calls(raw)
    def test_rejects_large_limit(self):
        raw=json.dumps({'tool_calls':[{'name':'supabase.read_table','arguments':{'table':'public_faq','columns':['id'],'limit':100}}]})
        with self.assertRaises(SystemExit): execute_supabase_read_calls(raw)
    def test_rejects_invalid_column(self):
        raw=json.dumps({'tool_calls':[{'name':'supabase.read_table','arguments':{'table':'public_faq','columns':['id;drop'],'limit':2}}]})
        with self.assertRaises(SystemExit): execute_supabase_read_calls(raw)
    def test_performs_get_only(self):
        response=Mock(); response.__enter__=Mock(return_value=response); response.__exit__=Mock(return_value=False); response.read.return_value=b'[{"id":1}]'
        raw=json.dumps({'tool_calls':[{'name':'supabase.read_table','arguments':{'table':'public_faq','columns':['id'],'limit':2}}]})
        with patch('supabase_readonly_tools.urllib.request.urlopen',return_value=response) as opened:
            result=execute_supabase_read_calls(raw)
        self.assertEqual(result[0]['rows'], [{'id':1}])
        self.assertEqual(opened.call_args.args[0].get_method(),'GET')
        self.assertEqual(opened.call_args.args[0].get_header('Apikey'),'anon-test')
        self.assertIsNone(opened.call_args.args[0].get_header('Authorization'))
    def test_caps_tool_calls(self):
        raw=json.dumps({'tool_calls':[{'name':'supabase.read_table','arguments':{}}]*3})
        with self.assertRaises(SystemExit): execute_supabase_read_calls(raw)
    def test_allows_star_only_for_columns(self):
        response=Mock(); response.__enter__=Mock(return_value=response); response.__exit__=Mock(return_value=False); response.read.return_value=b'[]'
        raw=json.dumps({'tool_calls':[{'name':'supabase.read_table','arguments':{'table':'public_faq','columns':['*'],'limit':1}}]})
        with patch('supabase_readonly_tools.urllib.request.urlopen',return_value=response) as opened:
            execute_supabase_read_calls(raw)
        self.assertIn('select=%2A', opened.call_args.args[0].full_url)

if __name__ == '__main__': unittest.main()
