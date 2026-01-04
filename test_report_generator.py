"""
Tests for the report generator.
"""

import json
import unittest
from unittest.mock import patch
from io import StringIO
from report_generator import load_events, generate_json_report, generate_text_report, main
from analytics_core import aggregate_events
from formatters import render_text_report


class TestReportGenerator(unittest.TestCase):
    
    def setUp(self):
        self.sample_events = [
            {"user_id": "u1", "event_type": "view", "duration_ms": 120},
            {"user_id": "u1", "event_type": "click", "duration_ms": 30},
            {"user_id": "u2", "event_type": "view", "duration_ms": 220},
        ]
    
    def test_load_events_valid(self):
        # Assuming data/events.json exists
        events = load_events("data/events.json")
        self.assertIsInstance(events, list)
        self.assertGreater(len(events), 0)
    
    def test_load_events_invalid_path(self):
        with self.assertRaises(FileNotFoundError):
            load_events("nonexistent.json")
    
    def test_generate_json_report(self):
        report = generate_json_report(self.sample_events)
        expected = aggregate_events(self.sample_events)
        self.assertEqual(report, expected)
        self.assertIn("total_events", report)
        self.assertEqual(report["total_events"], 3)
    
    def test_generate_text_report(self):
        text = generate_text_report(self.sample_events)
        report = aggregate_events(self.sample_events)
        expected_text = render_text_report(report)
        self.assertEqual(text, expected_text)
        self.assertIn("Analytics Report", text)
        self.assertIn("Total Events: 3", text)
    
    def test_main_json_output(self):
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            with patch('sys.argv', ['report_generator.py', 'data/events.json', 'json']):
                exit_code = main(['report_generator.py', 'data/events.json', 'json'])
                self.assertEqual(exit_code, 0)
                output = mock_stdout.getvalue()
                data = json.loads(output)
                self.assertIn("total_events", data)
    
    def test_main_text_output(self):
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            with patch('sys.argv', ['report_generator.py', 'data/events.json', 'text']):
                exit_code = main(['report_generator.py', 'data/events.json', 'text'])
                self.assertEqual(exit_code, 0)
                output = mock_stdout.getvalue()
                self.assertIn("Analytics Report", output)
    
    def test_main_invalid_args(self):
        with patch('sys.stderr', new_callable=StringIO):
            exit_code = main(['report_generator.py'])
            self.assertEqual(exit_code, 1)
    
    def test_main_invalid_format(self):
        with patch('sys.stderr', new_callable=StringIO):
            exit_code = main(['report_generator.py', 'data/events.json', 'invalid'])
            self.assertEqual(exit_code, 3)
    
    def test_main_missing_file(self):
        with patch('sys.stderr', new_callable=StringIO):
            exit_code = main(['report_generator.py', 'missing.json', 'json'])
            self.assertEqual(exit_code, 2)


if __name__ == '__main__':
    unittest.main()