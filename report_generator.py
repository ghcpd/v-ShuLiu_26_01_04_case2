#!/usr/bin/env python
"""
Baseline analytics report generator.

This script intentionally contains code duplication and mixed concerns
(loading data, aggregation, and formatting all tangled together).
It exists as a starting point for a Refactor task.

Current behavior (contract that must be preserved by refactors):

- Loads a list of event objects from a JSON file.
- Supports two output formats via CLI:
  - json: prints a JSON summary report to stdout
  - text: prints a human-readable text report to stdout
- Exits with non-zero status code on invalid input.

Usage:
    python report_generator.py data/events.json json
    python report_generator.py data/events.json text

The JSON and text outputs are considered part of the external contract:
refactors should NOT intentionally change the structure of the JSON
or the semantics of the text lines (though minor whitespace changes
are acceptable).
"""

import json
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List


def load_events(path: str) -> List[Dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Events file not found: {p}")
    with p.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("Expected a list of event objects")
    return data


def generate_json_report(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    # NOTE: The aggregation logic here is intentionally duplicated in
    # generate_text_report to create a realistic refactor target.
    total_events = len(events)

    event_type_counter: Counter[str] = Counter()
    user_counter: Counter[str] = Counter()
    durations: List[int] = []

    for ev in events:
        event_type = str(ev.get("event_type") or "unknown")
        user_id = str(ev.get("user_id") or "unknown")
        event_type_counter[event_type] += 1
        user_counter[user_id] += 1
        if "duration_ms" in ev and isinstance(ev["duration_ms"], (int, float)):
            durations.append(int(ev["duration_ms"]))

    duration_summary: Dict[str, Any]
    if durations:
        sorted_durations = sorted(durations)
        p50_index = int(0.5 * (len(sorted_durations) - 1))
        p95_index = int(0.95 * (len(sorted_durations) - 1))
        p99_index = int(0.99 * (len(sorted_durations) - 1))
        duration_summary = {
            "count": len(durations),
            "avg_ms": statistics.mean(sorted_durations),
            "p50_ms": sorted_durations[p50_index],
            "p95_ms": sorted_durations[p95_index],
            "p99_ms": sorted_durations[p99_index],
        }
    else:
        duration_summary = {
            "count": 0,
            "avg_ms": None,
            "p50_ms": None,
            "p95_ms": None,
            "p99_ms": None,
        }

    report: Dict[str, Any] = {
        "total_events": total_events,
        "events_by_type": dict(event_type_counter),
        "events_by_user": dict(user_counter),
        "duration_ms": duration_summary,
    }
    return report


def generate_text_report(events: List[Dict[str, Any]]) -> str:
    # Intentionally repeats most of the logic from generate_json_report.
    total_events = len(events)

    event_type_counter: Counter[str] = Counter()
    user_counter: Counter[str] = Counter()
    durations: List[int] = []

    for ev in events:
        event_type = str(ev.get("event_type") or "unknown")
        user_id = str(ev.get("user_id") or "unknown")
        event_type_counter[event_type] += 1
        user_counter[user_id] += 1
        if "duration_ms" in ev and isinstance(ev["duration_ms"], (int, float)):
            durations.append(int(ev["duration_ms"]))

    lines = []
    lines.append("Analytics Report")
    lines.append("================")
    lines.append(f"Total events: {total_events}")

    lines.append("")
    lines.append("Events by type:")
    for t, count in sorted(event_type_counter.items()):
        lines.append(f"  - {t}: {count}")

    lines.append("")
    lines.append("Events by user:")
    for user, count in sorted(user_counter.items()):
        lines.append(f"  - {user}: {count}")

    if durations:
        sorted_durations = sorted(durations)
        p50_index = int(0.5 * (len(sorted_durations) - 1))
        p95_index = int(0.95 * (len(sorted_durations) - 1))
        p99_index = int(0.99 * (len(sorted_durations) - 1))
        avg_ms = statistics.mean(sorted_durations)
        lines.append("")
        lines.append("Duration (ms):")
        lines.append(f"  count = {len(durations)}")
        lines.append(f"  avg   = {avg_ms:.2f}")
        lines.append(f"  p50   = {sorted_durations[p50_index]}")
        lines.append(f"  p95   = {sorted_durations[p95_index]}")
        lines.append(f"  p99   = {sorted_durations[p99_index]}")
    else:
        lines.append("")
        lines.append("Duration (ms): no duration data available")

    return "\n".join(lines)


def main(argv: List[str]) -> int:
    if len(argv) != 3:
        sys.stderr.write(
            "Usage: python report_generator.py <events.json> <format>\\n"
            "  <format>: json | text\\n"
        )
        return 1

    events_path = argv[1]
    output_format = argv[2].strip().lower()

    try:
        events = load_events(events_path)
    except Exception as exc:  # noqa: BLE001 (kept simple on purpose)
        sys.stderr.write(f"Failed to load events: {exc}\n")
        return 2

    if output_format == "json":
        report = generate_json_report(events)
        json.dump(report, sys.stdout, indent=2, sort_keys=True)
        sys.stdout.write("\n")
        return 0
    elif output_format == "text":
        text = generate_text_report(events)
        sys.stdout.write(text + "\n")
        return 0
    else:
        sys.stderr.write("Invalid format, expected 'json' or 'text'\n")
        return 3


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main(sys.argv))
