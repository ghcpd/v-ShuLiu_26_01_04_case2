"""
Core analytics aggregation logic.

This module extracts the pure aggregation logic that was previously
duplicated across JSON and text report generators.

Responsibility: Transform raw event data into a summary data structure.
Does NOT handle I/O, CLI, or formatting concerns.
"""

import statistics
from collections import Counter
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class DurationSummary:
    """Summary statistics for duration data."""
    count: int
    avg_ms: Optional[float]
    p50_ms: Optional[int]
    p95_ms: Optional[int]
    p99_ms: Optional[int]


@dataclass
class AnalyticsSummary:
    """Pure data structure containing aggregated analytics."""
    total_events: int
    events_by_type: Dict[str, int]
    events_by_user: Dict[str, int]
    duration_ms: DurationSummary


def aggregate_events(events: List[Dict[str, Any]]) -> AnalyticsSummary:
    """
    Aggregate a list of event objects into a summary.
    
    Args:
        events: List of event dictionaries with optional keys:
            - event_type: str (default "unknown")
            - user_id: str (default "unknown")
            - duration_ms: int or float (optional)
    
    Returns:
        AnalyticsSummary containing aggregated statistics.
    """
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
    
    # Calculate duration percentiles
    duration_summary = _calculate_duration_summary(durations)
    
    return AnalyticsSummary(
        total_events=total_events,
        events_by_type=dict(event_type_counter),
        events_by_user=dict(user_counter),
        duration_ms=duration_summary,
    )


def _calculate_duration_summary(durations: List[int]) -> DurationSummary:
    """
    Calculate percentile and average statistics for a list of durations.
    
    Args:
        durations: List of duration values in milliseconds.
    
    Returns:
        DurationSummary with computed statistics.
    """
    if not durations:
        return DurationSummary(
            count=0,
            avg_ms=None,
            p50_ms=None,
            p95_ms=None,
            p99_ms=None,
        )
    
    sorted_durations = sorted(durations)
    p50_index = int(0.5 * (len(sorted_durations) - 1))
    p95_index = int(0.95 * (len(sorted_durations) - 1))
    p99_index = int(0.99 * (len(sorted_durations) - 1))
    
    return DurationSummary(
        count=len(durations),
        avg_ms=statistics.mean(sorted_durations),
        p50_ms=sorted_durations[p50_index],
        p95_ms=sorted_durations[p95_index],
        p99_ms=sorted_durations[p99_index],
    )
