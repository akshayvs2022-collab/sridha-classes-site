import unittest
from knowledge.backend.app.worker_telemetry import new_worker_id

class WorkerTelemetryTests(unittest.TestCase):
    def test_ids_are_unique_and_process_scoped(self):
        a = new_worker_id("info")
        b = new_worker_id("info")
        self.assertNotEqual(a, b)
        self.assertTrue(a.startswith("info-"))
        self.assertNotIn("/", a)
        self.assertNotIn("\\", a)

if __name__ == "__main__":
    unittest.main()
