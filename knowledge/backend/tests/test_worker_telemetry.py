import unittest
from unittest.mock import patch
from knowledge.backend.app.worker_telemetry import new_worker_id, recover_if_due

class WorkerTelemetryTests(unittest.TestCase):
    def test_ids_are_unique_and_process_scoped(self):
        a = new_worker_id("info")
        b = new_worker_id("info")
        self.assertNotEqual(a, b)
        self.assertTrue(a.startswith("info-"))
        self.assertNotIn("/", a)
        self.assertNotIn("\\", a)

    def test_recovery_rpc_is_throttled_per_process(self):
        class RPC:
            def __init__(self): self.calls = 0
            def execute(self): self.calls += 1
        class Client:
            def __init__(self): self.call = RPC()
            def rpc(self, name, args):
                self.assertion = (name, args)
                return self.call
        client = Client()
        with patch("knowledge.backend.app.worker_telemetry.time.monotonic", side_effect=[100.0, 120.0, 161.0]):
            recover_if_due(client)
            recover_if_due(client)
            recover_if_due(client)
        self.assertEqual(client.call.calls, 2)
        self.assertEqual(client.assertion[0], "recover_stale_worker_jobs")

if __name__ == "__main__":
    unittest.main()
