import io
import json
import os
import sys
import tempfile
import unittest

from report_generator import generate_json_report, generate_text_report, load_events, main


HERE = os.path.dirname(__file__)
DATA_DIR = os.path.join(HERE, os.pardir, "data")
SAMPLE_EVENTS = os.path.join(DATA_DIR, "events.json")


class ReportGeneratorTests(unittest.TestCase):
    def test_json_structure_and_values(self):
        events = load_events(SAMPLE_EVENTS)
        rpt = generate_json_report(events)
        # top-level keys
        self.assertIn("total_events", rpt)
        self.assertIn("events_by_type", rpt)
        self.assertIn("events_by_user", rpt)
        self.assertIn("duration_ms", rpt)

        self.assertEqual(rpt["total_events"], 10)
        # duration summary
        dur = rpt["duration_ms"]
        self.assertEqual(dur["count"], 10)
        self.assertAlmostEqual(dur["avg_ms"], 236.0, places=3)
        self.assertAlmostEqual(dur["p50_ms"], 135.0, places=3)
        self.assertAlmostEqual(dur["p95_ms"], 683.0, places=3)
        self.assertAlmostEqual(dur["p99_ms"], 776.6, places=2)

    def test_text_report_contains_sections(self):
        events = load_events(SAMPLE_EVENTS)
        txt = generate_text_report(events)
        self.assertIn("Total events:", txt)
        self.assertIn("Events by type", txt)
        self.assertIn("Events by user", txt)
        self.assertIn("Duration (ms):", txt)

    def test_missing_file_returns_nonzero(self):
        rv = main(["report_generator.py", "no-such-file.json", "json"])
        self.assertNotEqual(rv, 0)

    def test_malformed_json_returns_nonzero(self):
        # create a temporary file with invalid JSON
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("{ bad json")
            rv = main(["report_generator.py", path, "json"])
            self.assertNotEqual(rv, 0)
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
