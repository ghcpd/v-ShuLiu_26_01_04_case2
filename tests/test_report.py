import json
import os
import tempfile
import unittest

from analytics_core import summarize_events
import formatters
import report_generator


HERE = os.path.dirname(__file__)
DATA_PATH = os.path.join(HERE, "..", "data", "events.json")


class ReportTests(unittest.TestCase):
    def setUp(self):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            self.sample_events = json.load(f)

    def test_summarize_events_structure_and_values(self):
        summary = summarize_events(self.sample_events)
        # top-level keys
        self.assertIn("total_events", summary)
        self.assertIn("events_by_type", summary)
        self.assertIn("events_by_user", summary)
        self.assertIn("duration_ms", summary)

        self.assertEqual(summary["total_events"], 10)

        # event type counts
        self.assertEqual(summary["events_by_type"].get("view"), 5)
        self.assertEqual(summary["events_by_type"].get("click"), 3)
        self.assertEqual(summary["events_by_type"].get("purchase"), 2)

        # user counts
        self.assertEqual(summary["events_by_user"].get("u1"), 4)
        self.assertEqual(summary["events_by_user"].get("u2"), 3)
        self.assertEqual(summary["events_by_user"].get("u3"), 3)

        # duration summary (deterministic values)
        dur = summary["duration_ms"]
        self.assertEqual(dur["count"], 10)
        # avg should be ~236.0
        self.assertAlmostEqual(dur["avg_ms"], 236.0, places=6)
        self.assertEqual(dur["p50_ms"], 135)
        self.assertEqual(dur["p95_ms"], 683)
        self.assertEqual(dur["p99_ms"], 777)

    def test_text_report_contains_expected_sections(self):
        text = report_generator.generate_text_report(self.sample_events)
        self.assertIn("Total events", text)
        self.assertIn("Events by type:", text)
        self.assertIn("Events by user:", text)
        self.assertIn("Duration (ms):", text)
        # ensure some counts are present in the textual output
        self.assertIn("- view: 5", text)
        self.assertIn("- u1: 4", text)

    def test_cli_bad_args_and_missing_file_and_malformed_json(self):
        # wrong number of args -> exit code 1
        rc = report_generator.main(["report_generator.py"])
        self.assertEqual(rc, 1)

        # missing file -> non-zero (file load failure)
        rc = report_generator.main(["report_generator.py", "no-such-file.json", "json"])
        self.assertNotEqual(rc, 0)

        # malformed JSON -> non-zero
        fd, path = tempfile.mkstemp(suffix=".json")
        try:
            os.write(fd, b"not a json\n")
            os.close(fd)
            rc = report_generator.main(["report_generator.py", path, "json"])
            self.assertNotEqual(rc, 0)
        finally:
            if os.path.exists(path):
                os.remove(path)


if __name__ == "__main__":
    unittest.main()
