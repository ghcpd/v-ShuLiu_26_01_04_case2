"""Presentation helpers for rendering the aggregated report.

These are intentionally thin layers over the pure aggregation core.
"""
from typing import Any, Dict
import json


def format_json(report: Dict[str, Any]) -> str:
    return json.dumps(report, indent=2, sort_keys=True) + "\n"


def format_text(report: Dict[str, Any]) -> str:
    lines = []
    lines.append("Analytics Report")
    lines.append("================")
    lines.append(f"Total events: {report.get('total_events', 0)}")

    lines.append("")
    lines.append("Events by type:")
    for t, count in sorted(report.get("events_by_type", {}).items()):
        lines.append(f"  - {t}: {count}")

    lines.append("")
    lines.append("Events by user:")
    for user, count in sorted(report.get("events_by_user", {}).items()):
        lines.append(f"  - {user}: {count}")

    duration = report.get("duration_ms", {})
    if duration and duration.get("count", 0) > 0:
        lines.append("")
        lines.append("Duration (ms):")
        lines.append(f"  count = {duration.get('count')}")
        avg = duration.get("avg_ms")
        lines.append(f"  avg   = {avg:.2f}" if isinstance(avg, (int, float)) else "  avg   = None")
        lines.append(f"  p50   = {duration.get('p50_ms')}")
        lines.append(f"  p95   = {duration.get('p95_ms')}")
        lines.append(f"  p99   = {duration.get('p99_ms')}")
    else:
        lines.append("")
        lines.append("Duration (ms): no duration data available")

    return "\n".join(lines) + "\n"
