"""Presentation helpers for the analytics report generator.

Contains thin formatters that convert the pure summary data structure
into JSON or human-readable text. These functions do not perform any
I/O themselves and are easy to test in isolation.
"""
from typing import Dict, Any


def render_text(summary: Dict[str, Any]) -> str:
    """Render a compact human-readable report from the summary dict."""
    lines = []
    lines.append("Analytics report")
    lines.append(f"Total events: {summary.get('total_events', 0)}")
    lines.append("")

    lines.append("Events by type:")
    for etype, cnt in sorted(summary.get("events_by_type", {}).items()):
        lines.append(f"- {etype}: {cnt}")
    lines.append("")

    lines.append("Events by user:")
    for user, cnt in sorted(summary.get("events_by_user", {}).items()):
        lines.append(f"- {user}: {cnt}")
    lines.append("")

    dur = summary.get("duration_ms", {})
    if dur and dur.get("count", 0) > 0:
        lines.append("Duration (ms):")
        lines.append(f"- count: {dur.get('count')}")
        lines.append(f"- avg_ms: {dur.get('avg_ms')}")
        lines.append(f"- p50_ms: {dur.get('p50_ms')}")
        lines.append(f"- p95_ms: {dur.get('p95_ms')}")
        lines.append(f"- p99_ms: {dur.get('p99_ms')}")
        lines.append("")

    return "\n".join(lines).rstrip()
