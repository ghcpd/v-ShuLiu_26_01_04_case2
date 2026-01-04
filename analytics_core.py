"""Aggregation core for the analytics report generator.

This module contains a pure function `summarize_events` which accepts
an in-memory list of event dicts and returns a plain dictionary
containing the summary statistics described in the task contract.

The function is deliberately small, well-typed and free of I/O so it
is easy to unit-test and reuse from multiple formatters.
"""
from typing import Any, Dict, List


def _percentile(sorted_values: List[float], percentile: float) -> float:
    """Compute a percentile using linear interpolation (0-100 scale).

    - `sorted_values` must be non-empty and already sorted ascending.
    - `percentile` is in [0, 100].

    Returns the interpolated value.
    """
    if not sorted_values:
        return 0.0
    if percentile <= 0:
        return float(sorted_values[0])
    if percentile >= 100:
        return float(sorted_values[-1])

    n = len(sorted_values)
    # position using the "R-7" (common) style: rank = p*(N-1)
    rank = (percentile / 100.0) * (n - 1)
    lower = int(rank)
    upper = min(lower + 1, n - 1)
    frac = rank - lower
    lower_val = sorted_values[lower]
    upper_val = sorted_values[upper]
    return lower_val + (upper_val - lower_val) * frac


def summarize_events(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Produce a summary report dict from a list of event objects.

    Expected input event keys (based on sample data):
    - `event_type` (str)
    - `user_id` (str)
    - `duration_ms` (number, optional)

    Returned dictionary follows the contract in the prompt:
    - total_events: int
    - events_by_type: { str: int }
    - events_by_user: { str: int }
    - duration_ms: { count, avg_ms, p50_ms, p95_ms, p99_ms }
    """
    total = len(events)

    events_by_type: Dict[str, int] = {}
    events_by_user: Dict[str, int] = {}
    durations: List[float] = []

    for ev in events:
        # tolerate both 'event_type' and 'type' if present
        ev_type = ev.get("event_type") or ev.get("type")
        user = ev.get("user_id") or ev.get("user")

        if ev_type:
            events_by_type[ev_type] = events_by_type.get(ev_type, 0) + 1
        if user:
            events_by_user[user] = events_by_user.get(user, 0) + 1

        dur = ev.get("duration_ms")
        if isinstance(dur, (int, float)):
            durations.append(float(dur))

    durations.sort()
    dur_count = len(durations)
    if dur_count:
        avg = sum(durations) / dur_count
        p50 = _percentile(durations, 50.0)
        p95 = _percentile(durations, 95.0)
        p99 = _percentile(durations, 99.0)
    else:
        avg = 0.0
        p50 = p95 = p99 = 0.0

    # Round percentile outputs to integers to keep the JSON compact and
    # predictable for consumers; avg_ms kept as float for precision.
    duration_summary = {
        "count": dur_count,
        "avg_ms": round(avg, 3),
        "p50_ms": int(round(p50)),
        "p95_ms": int(round(p95)),
        "p99_ms": int(round(p99)),
    }

    return {
        "total_events": total,
        "events_by_type": events_by_type,
        "events_by_user": events_by_user,
        "duration_ms": duration_summary,
    }
