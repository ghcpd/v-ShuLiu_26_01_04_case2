"""Aggregation core for the analytics report generator.

This module provides a pure, well-typed function `summarize_events`
that operates on an in-memory list of event dicts and returns a
serializable summary (plain data structure). The implementation is
small, deterministic, and easy to unit-test.

Percentiles use linear interpolation (numpy-compatible) so results are
predictable for small sample sizes.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional


def _percentile(sorted_vals: List[float], p: float) -> float:
    """Compute the p-th percentile (0-100) with linear interpolation.

    Args:
        sorted_vals: values already sorted in ascending order
        p: percentile in [0, 100]
    Returns:
        interpolated percentile as float
    """
    if not sorted_vals:
        raise ValueError("cannot compute percentile of empty list")
    if p <= 0:
        return float(sorted_vals[0])
    if p >= 100:
        return float(sorted_vals[-1])

    n = len(sorted_vals)
    # rank in [0, n-1]
    rank = (p / 100.0) * (n - 1)
    lower = int(rank)
    upper = min(lower + 1, n - 1)
    frac = rank - lower
    return float(sorted_vals[lower] + frac * (sorted_vals[upper] - sorted_vals[lower]))


def summarize_events(events: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    """Summarize a sequence of event objects into a plain-data report.

    The returned structure strictly follows the contract described in
    the project prompt (keys and types must be preserved).

    Returned structure:
    {
      "total_events": int,
      "events_by_type": {str: int},
      "events_by_user": {str: int},
      "duration_ms": {
          "count": int,
          "avg_ms": float,
          "p50_ms": float,
          "p95_ms": float,
          "p99_ms": float,
      }
    }
    """
    total = 0
    by_type: Dict[str, int] = {}
    by_user: Dict[str, int] = {}
    durations: List[float] = []

    for ev in events:
        total += 1
        ev_type = ev.get("event_type")
        if ev_type:
            by_type[ev_type] = by_type.get(ev_type, 0) + 1
        user = ev.get("user_id")
        if user:
            by_user[user] = by_user.get(user, 0) + 1
        dur = ev.get("duration_ms")
        if isinstance(dur, (int, float)):
            durations.append(float(dur))

    durations.sort()
    duration_summary: Optional[Dict[str, Any]]
    if durations:
        count = len(durations)
        avg = sum(durations) / count
        p50 = _percentile(durations, 50.0)
        p95 = _percentile(durations, 95.0)
        p99 = _percentile(durations, 99.0)
        duration_summary = {
            "count": count,
            "avg_ms": avg,
            "p50_ms": p50,
            "p95_ms": p95,
            "p99_ms": p99,
        }
    else:
        duration_summary = {"count": 0, "avg_ms": 0.0, "p50_ms": 0.0, "p95_ms": 0.0, "p99_ms": 0.0}

    return {
        "total_events": total,
        "events_by_type": by_type,
        "events_by_user": by_user,
        "duration_ms": duration_summary,
    }
