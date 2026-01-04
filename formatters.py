"""
Formatting logic for analytics reports.

This module provides thin rendering layers over an AnalyticsSummary.
Responsibility: Transform structured analytics data into output formats.
"""

import json
from typing import Any, Dict

from analytics_core import AnalyticsSummary


def format_json(summary: AnalyticsSummary) -> str:
    """
    Format an AnalyticsSummary as a JSON string.
    
    Args:
        summary: AnalyticsSummary object to format.
    
    Returns:
        JSON string representation of the summary.
    """
    data: Dict[str, Any] = {
        "total_events": summary.total_events,
        "events_by_type": summary.events_by_type,
        "events_by_user": summary.events_by_user,
        "duration_ms": {
            "count": summary.duration_ms.count,
            "avg_ms": summary.duration_ms.avg_ms,
            "p50_ms": summary.duration_ms.p50_ms,
            "p95_ms": summary.duration_ms.p95_ms,
            "p99_ms": summary.duration_ms.p99_ms,
        },
    }
    return json.dumps(data, indent=2, sort_keys=True)


def format_text(summary: AnalyticsSummary) -> str:
    """
    Format an AnalyticsSummary as a human-readable text report.
    
    Args:
        summary: AnalyticsSummary object to format.
    
    Returns:
        Text report string.
    """
    lines = []
    lines.append("Analytics Report")
    lines.append("================")
    lines.append(f"Total events: {summary.total_events}")
    
    lines.append("")
    lines.append("Events by type:")
    for event_type, count in sorted(summary.events_by_type.items()):
        lines.append(f"  - {event_type}: {count}")
    
    lines.append("")
    lines.append("Events by user:")
    for user_id, count in sorted(summary.events_by_user.items()):
        lines.append(f"  - {user_id}: {count}")
    
    lines.append("")
    lines.append("Duration (ms):")
    if summary.duration_ms.count > 0:
        lines.append(f"  count = {summary.duration_ms.count}")
        lines.append(f"  avg   = {summary.duration_ms.avg_ms:.2f}")
        lines.append(f"  p50   = {summary.duration_ms.p50_ms}")
        lines.append(f"  p95   = {summary.duration_ms.p95_ms}")
        lines.append(f"  p99   = {summary.duration_ms.p99_ms}")
    else:
        lines[-1] = "Duration (ms): no duration data available"
    
    return "\n".join(lines)
