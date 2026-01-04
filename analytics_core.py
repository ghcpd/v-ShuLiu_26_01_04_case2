"""Aggregation core for the analytics report.

This module provides pure functions that operate on in-memory event
lists and return a serializable summary data structure used by
formatters and the CLI.
"""
from typing import Any, Dict, List
import statistics


def _compute_duration_summary(durations: List[int]) -> Dict[str, Any]:
    if not durations:
        return {
            "count": 0,
            "avg_ms": None,
            "p50_ms": None,
            "p95_ms": None,
            "p99_ms": None,
        }
    sorted_durations = sorted(durations)
    n = len(sorted_durations)
    p50_index = int(0.5 * (n - 1))
    p95_index = int(0.95 * (n - 1))
    p99_index = int(0.99 * (n - 1))
    return {
        "count": n,
        "avg_ms": statistics.mean(sorted_durations),
        "p50_ms": sorted_durations[p50_index],
        "p95_ms": sorted_durations[p95_index],
        "p99_ms": sorted_durations[p99_index],
    }


def aggregate_events(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate a list of event objects into the canonical report dict.

    The returned dictionary follows the contract described in the task:
    keys `total_events`, `events_by_type`, `events_by_user`, and
    `duration_ms` (with sub-keys `count`, `avg_ms`, `p50_ms`, `p95_ms`, `p99_ms`).
    """
    total_events = len(events)
    events_by_type: Dict[str, int] = {}
    events_by_user: Dict[str, int] = {}
    durations: List[int] = []

    for ev in events:
        event_type = str(ev.get("event_type") or "unknown")
        user_id = str(ev.get("user_id") or "unknown")
        events_by_type[event_type] = events_by_type.get(event_type, 0) + 1
        events_by_user[user_id] = events_by_user.get(user_id, 0) + 1
        if "duration_ms" in ev and isinstance(ev["duration_ms"], (int, float)):
            durations.append(int(ev["duration_ms"]))

    duration_summary = _compute_duration_summary(durations)

    return {
        "total_events": total_events,
        "events_by_type": events_by_type,
        "events_by_user": events_by_user,
        "duration_ms": duration_summary,
    }
