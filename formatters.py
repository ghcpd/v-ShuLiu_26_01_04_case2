"""
Formatters module.

Contains functions to render reports in different formats.
"""

from typing import Any, Dict


def render_text_report(report: Dict[str, Any]) -> str:
    """Render the aggregated report as a human-readable text string."""
    total_events = report["total_events"]
    events_by_type = report["events_by_type"]
    events_by_user = report["events_by_user"]
    duration_ms = report["duration_ms"]
    
    lines = []
    lines.append("Analytics Report")
    lines.append(f"Total Events: {total_events}")
    lines.append("")
    lines.append("Events by Type:")
    for typ, count in sorted(events_by_type.items()):
        lines.append(f"{typ}: {count}")
    lines.append("")
    lines.append("Events by User:")
    for user, count in sorted(events_by_user.items()):
        lines.append(f"{user}: {count}")
    
    if duration_ms["count"] > 0:
        lines.append("")
        lines.append("Duration Summary (ms):")
        lines.append(f"Count: {duration_ms['count']}")
        lines.append(f"Average: {duration_ms['avg_ms']}")
        lines.append(f"50th Percentile: {duration_ms['p50_ms']}")
        lines.append(f"95th Percentile: {duration_ms['p95_ms']}")
        lines.append(f"99th Percentile: {duration_ms['p99_ms']}")
    
    return "\n".join(lines)