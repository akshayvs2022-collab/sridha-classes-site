import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).with_name("supabase_agent_e2e_test.py")
SPEC = importlib.util.spec_from_file_location("agent_e2e", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class AgentToolPlanTests(unittest.TestCase):
    def test_plain_json_is_accepted(self):
        raw = '{"tool_calls":[{"name":"supabase.read_table","arguments":{"table":"domains","columns":["*"],"limit":1}},{"name":"supabase.read_table","arguments":{"table":"topics","columns":["*"],"limit":1}},{"name":"supabase.read_table","arguments":{"table":"knowledge_records","columns":["*"],"limit":1}},{"name":"supabase.read_table","arguments":{"table":"record_topics","columns":["*"],"limit":1}}]}'
        plan, status = MODULE._validated_tool_plan(raw)
        self.assertEqual(len(plan["tool_calls"]), 4)
        self.assertEqual(status, "AI plan validated")

    def test_markdown_fence_is_accepted(self):
        raw = 'Here is the plan:\n```json\n{"tool_calls": []}\n```'
        self.assertEqual(MODULE._extract_json_object(raw), {"tool_calls": []})

    def test_invalid_json_uses_fixed_allowlisted_plan(self):
        plan, status = MODULE._validated_tool_plan("not json")
        self.assertEqual({x["arguments"]["table"] for x in plan["tool_calls"]}, set(MODULE.TABLES))
        self.assertIn("Safe fixed", status)

    def test_unapproved_table_uses_fixed_plan(self):
        raw = '{"tool_calls":[{"name":"supabase.read_table","arguments":{"table":"users","columns":["*"],"limit":1}}]}'
        plan, status = MODULE._validated_tool_plan(raw)
        self.assertEqual({x["arguments"]["table"] for x in plan["tool_calls"]}, set(MODULE.TABLES))
        self.assertIn("Safe fixed", status)

if __name__ == "__main__":
    unittest.main()
