"""
Test suite for the analytics report generator.

Tests cover:
- Core aggregation logic (analytics_core.py)
- Formatting logic (formatters.py)
- CLI behavior (report_generator.py)
- Error handling
"""

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List

from analytics_core import AnalyticsSummary, DurationSummary, aggregate_events
from formatters import format_json, format_text
from report_generator import load_events, generate_json_report, generate_text_report, main


class TestEventLoading(unittest.TestCase):
    """Test event loading functionality."""

    def test_load_valid_events(self):
        """Test loading a valid events JSON file."""
        events = load_events("data/events.json")
        self.assertIsInstance(events, list)
        self.assertGreater(len(events), 0)
        self.assertIn("user_id", events[0])
        self.assertIn("event_type", events[0])

    def test_load_nonexistent_file(self):
        """Test that FileNotFoundError is raised for missing file."""
        with self.assertRaises(FileNotFoundError):
            load_events("nonexistent.json")

    def test_load_invalid_json(self):
        """Test that JSONDecodeError is raised for invalid JSON."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("{invalid json")
            f.flush()
            temp_path = f.name
        try:
            with self.assertRaises(json.JSONDecodeError):
                load_events(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_non_list_json(self):
        """Test that ValueError is raised when JSON is not a list."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({"not": "a list"}, f)
            f.flush()
            temp_path = f.name
        try:
            with self.assertRaises(ValueError):
                load_events(temp_path)
        finally:
            Path(temp_path).unlink()


class TestAggregation(unittest.TestCase):
    """Test core aggregation logic."""

    def setUp(self):
        """Load sample events for tests."""
        self.events = load_events("data/events.json")

    def test_aggregate_total_events(self):
        """Test that total event count is correct."""
        summary = aggregate_events(self.events)
        self.assertEqual(summary.total_events, len(self.events))

    def test_aggregate_events_by_type(self):
        """Test that event types are counted correctly."""
        summary = aggregate_events(self.events)
        # Known from data/events.json
        self.assertEqual(summary.events_by_type["view"], 5)
        self.assertEqual(summary.events_by_type["click"], 3)
        self.assertEqual(summary.events_by_type["purchase"], 2)

    def test_aggregate_events_by_user(self):
        """Test that events are aggregated by user."""
        summary = aggregate_events(self.events)
        # Known from data/events.json
        self.assertEqual(summary.events_by_user["u1"], 4)
        self.assertEqual(summary.events_by_user["u2"], 3)
        self.assertEqual(summary.events_by_user["u3"], 3)

    def test_aggregate_duration_statistics(self):
        """Test that duration statistics are calculated correctly."""
        summary = aggregate_events(self.events)
        # Known from data/events.json
        self.assertEqual(summary.duration_ms.count, 10)
        self.assertIsNotNone(summary.duration_ms.avg_ms)
        self.assertIsNotNone(summary.duration_ms.p50_ms)
        self.assertIsNotNone(summary.duration_ms.p95_ms)
        self.assertIsNotNone(summary.duration_ms.p99_ms)

    def test_aggregate_empty_events(self):
        """Test aggregation with empty event list."""
        summary = aggregate_events([])
        self.assertEqual(summary.total_events, 0)
        self.assertEqual(len(summary.events_by_type), 0)
        self.assertEqual(len(summary.events_by_user), 0)
        self.assertEqual(summary.duration_ms.count, 0)
        self.assertIsNone(summary.duration_ms.avg_ms)

    def test_aggregate_events_without_duration(self):
        """Test aggregation of events without duration data."""
        events_no_duration = [
            {"user_id": "u1", "event_type": "click"},
            {"user_id": "u2", "event_type": "view"},
        ]
        summary = aggregate_events(events_no_duration)
        self.assertEqual(summary.duration_ms.count, 0)
        self.assertIsNone(summary.duration_ms.avg_ms)

    def test_aggregate_missing_fields_default_to_unknown(self):
        """Test that missing event_type and user_id default to 'unknown'."""
        events = [
            {"event_type": "view"},  # missing user_id
            {"user_id": "u1"},  # missing event_type
        ]
        summary = aggregate_events(events)
        self.assertEqual(summary.events_by_type["view"], 1)
        self.assertEqual(summary.events_by_type["unknown"], 1)
        self.assertEqual(summary.events_by_user["u1"], 1)
        self.assertEqual(summary.events_by_user["unknown"], 1)


class TestJSONFormatting(unittest.TestCase):
    """Test JSON formatting."""

    def test_format_json_structure(self):
        """Test that JSON output has the correct structure."""
        summary = AnalyticsSummary(
            total_events=5,
            events_by_type={"view": 3, "click": 2},
            events_by_user={"u1": 3, "u2": 2},
            duration_ms=DurationSummary(
                count=5,
                avg_ms=100.0,
                p50_ms=95,
                p95_ms=150,
                p99_ms=200,
            ),
        )
        json_str = format_json(summary)
        data = json.loads(json_str)

        self.assertEqual(data["total_events"], 5)
        self.assertIn("events_by_type", data)
        self.assertIn("events_by_user", data)
        self.assertIn("duration_ms", data)
        self.assertEqual(data["duration_ms"]["count"], 5)
        self.assertEqual(data["duration_ms"]["avg_ms"], 100.0)

    def test_generate_json_report_integration(self):
        """Test JSON report generation end-to-end."""
        events = load_events("data/events.json")
        json_str = generate_json_report(events)
        data = json.loads(json_str)

        # Validate structure
        self.assertIn("total_events", data)
        self.assertIn("events_by_type", data)
        self.assertIn("events_by_user", data)
        self.assertIn("duration_ms", data)

        # Validate values
        self.assertEqual(data["total_events"], 10)
        self.assertIsInstance(data["events_by_type"], dict)
        self.assertIsInstance(data["events_by_user"], dict)


class TestTextFormatting(unittest.TestCase):
    """Test text formatting."""

    def test_format_text_contains_sections(self):
        """Test that text output contains all required sections."""
        summary = AnalyticsSummary(
            total_events=5,
            events_by_type={"view": 3, "click": 2},
            events_by_user={"u1": 3, "u2": 2},
            duration_ms=DurationSummary(
                count=5,
                avg_ms=100.0,
                p50_ms=95,
                p95_ms=150,
                p99_ms=200,
            ),
        )
        text = format_text(summary)

        # Check for required sections
        self.assertIn("Analytics Report", text)
        self.assertIn("Total events", text)
        self.assertIn("Events by type", text)
        self.assertIn("Events by user", text)
        self.assertIn("Duration (ms)", text)

    def test_format_text_without_duration(self):
        """Test text formatting when no duration data exists."""
        summary = AnalyticsSummary(
            total_events=2,
            events_by_type={"view": 2},
            events_by_user={"u1": 2},
            duration_ms=DurationSummary(
                count=0,
                avg_ms=None,
                p50_ms=None,
                p95_ms=None,
                p99_ms=None,
            ),
        )
        text = format_text(summary)

        # Should still have duration section but indicate no data
        self.assertIn("Duration (ms)", text)
        self.assertIn("no duration data", text)

    def test_generate_text_report_integration(self):
        """Test text report generation end-to-end."""
        events = load_events("data/events.json")
        text = generate_text_report(events)

        # Validate required sections
        self.assertIn("Analytics Report", text)
        self.assertIn("Total events: 10", text)
        self.assertIn("Events by type", text)
        self.assertIn("Events by user", text)
        self.assertIn("Duration (ms)", text)

        # Validate that specific data appears
        self.assertIn("view:", text)
        self.assertIn("u1:", text)


class TestCLIBehavior(unittest.TestCase):
    """Test CLI behavior."""

    def test_main_json_output(self):
        """Test main() with json format."""
        exit_code = main(["report_generator.py", "data/events.json", "json"])
        self.assertEqual(exit_code, 0)

    def test_main_text_output(self):
        """Test main() with text format."""
        exit_code = main(["report_generator.py", "data/events.json", "text"])
        self.assertEqual(exit_code, 0)

    def test_main_missing_file(self):
        """Test main() with missing file."""
        exit_code = main(["report_generator.py", "nonexistent.json", "json"])
        self.assertNotEqual(exit_code, 0)

    def test_main_invalid_format(self):
        """Test main() with invalid format."""
        exit_code = main(["report_generator.py", "data/events.json", "invalid"])
        self.assertEqual(exit_code, 3)

    def test_main_wrong_arg_count(self):
        """Test main() with wrong number of arguments."""
        exit_code = main(["report_generator.py"])
        self.assertNotEqual(exit_code, 0)
        exit_code = main(["report_generator.py", "data/events.json"])
        self.assertNotEqual(exit_code, 0)


if __name__ == "__main__":
    unittest.main()
