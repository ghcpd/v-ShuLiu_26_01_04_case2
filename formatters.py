"""Presentation layer: render the canonical summary as text.

Keep the formatters thin — they receive the canonical plain-data
summary returned by `analytics_core.summarize_events` and produce the
final textual representation. This keeps presentation concerns
separated from aggregation logic and makes both pieces easy to test.
"""
from typing import Any, Dict


def _format_kv_list(title: str, items: Dict[str, int]) -> str:
    lines = [f"{title}:\n"]
    for key, val in sorted(items.items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"  {key}: {val}\n")
    return "".join(lines)


def render_text(summary: Dict[str, Any]) -> str:
    """Render a human-readable report from the canonical summary."""
    lines = []
    lines.append("=== Analytics report ===\n")
    lines.append(f"Total events: {summary.get('total_events', 0)}\n\n")

    lines.append(_format_kv_list("Events by type", summary.get("events_by_type", {})))
    lines.append("\n")
    lines.append(_format_kv_list("Events by user", summary.get("events_by_user", {})))
    lines.append("\n")

    dur = summary.get("duration_ms", {}) or {}
    if dur.get("count", 0):
        lines.append("Duration (ms):\n")
        lines.append(f"  count: {dur.get('count')}\n")
        lines.append(f"  avg_ms: {dur.get('avg_ms'):.2f}\n")
        lines.append(f"  p50_ms: {dur.get('p50_ms'):.2f}\n")
        lines.append(f"  p95_ms: {dur.get('p95_ms'):.2f}\n")
        lines.append(f"  p99_ms: {dur.get('p99_ms'):.2f}\n")
    else:
        lines.append("Duration (ms): no duration data available\n")

    return "".join(lines).rstrip()
