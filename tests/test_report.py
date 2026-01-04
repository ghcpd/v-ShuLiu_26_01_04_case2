import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

from analytics_core import aggregate_events
import formatters
import report_generator


class TestAggregationAndFormatting(unittest.TestCase):
    def setUp(self):
        self.sample_path = os.path.join(os.path.dirname(__file__), "..", "data", "events.json")
        self.sample_path = os.path.normpath(self.sample_path)
        self.events = report_generator.load_events(self.sample_path)
        self.report = aggregate_events(self.events)

    def test_report_structure(self):
        self.assertIn("total_events", self.report)
        self.assertIsInstance(self.report["total_events"], int)
        self.assertIn("events_by_type", self.report)
        self.assertIsInstance(self.report["events_by_type"], dict)
        self.assertIn("events_by_user", self.report)
        self.assertIsInstance(self.report["events_by_user"], dict)
        self.assertIn("duration_ms", self.report)
        duration = self.report["duration_ms"]
        self.assertIn("count", duration)
        self.assertIsInstance(duration["count"], int)
        self.assertIn("avg_ms", duration)
        # avg_ms may be None or number

    def test_text_contains_sections(self):
        text = formatters.format_text(self.report)
        self.assertIn("Analytics Report", text)
        self.assertIn("Total events:", text)
        self.assertIn("Events by type:", text)
        self.assertIn("Events by user:", text)
        self.assertIn("Duration (ms):", text)


class TestCLIAndIO(unittest.TestCase):
    def test_load_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            report_generator.load_events("nonexistent_file_12345.json")

    def test_load_malformed_json(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False) as tmp:
            tmp.write("{}")
            tmp_path = tmp.name
        try:
            with self.assertRaises(ValueError):
                report_generator.load_events(tmp_path)
        finally:
            os.remove(tmp_path)

    def test_main_invalid_args(self):
        rc = report_generator.main(["prog"])
        self.assertEqual(rc, 1)

    def test_main_invalid_format(self):
        sample_path = os.path.join(os.path.dirname(__file__), "..", "data", "events.json")
        sample_path = os.path.normpath(sample_path)
        rc = report_generator.main(["prog", sample_path, "xml"])
        self.assertEqual(rc, 3)

    def test_main_missing_file(self):
        rc = report_generator.main(["prog", "no-such-file.json", "json"])
        self.assertEqual(rc, 2)

    def test_main_json_output(self):
        sample_path = os.path.join(os.path.dirname(__file__), "..", "data", "events.json")
        sample_path = os.path.normpath(sample_path)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = report_generator.main(["prog", sample_path, "json"])
        self.assertEqual(rc, 0)
        out = buf.getvalue()
        parsed = json.loads(out)
        self.assertIn("total_events", parsed)
        self.assertIn("events_by_type", parsed)
        self.assertIn("duration_ms", parsed)


if __name__ == "__main__":
    unittest.main()
