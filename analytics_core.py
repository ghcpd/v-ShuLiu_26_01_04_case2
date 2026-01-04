"""
Analytics core module.

Contains the pure aggregation logic for events.
"""

import statistics
from collections import Counter
from typing import Any, Dict, List


def aggregate_events(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate events into a summary report data structure."""
    total_events = len(events)
    events_by_type = Counter(event['event_type'] for event in events)
    events_by_user = Counter(event['user_id'] for event in events)
    durations = [event['duration_ms'] for event in events if 'duration_ms' in event]
    
    if durations:
        count = len(durations)
        avg_ms = statistics.mean(durations)
        p50_ms = statistics.median(durations)
        p95_ms = statistics.quantiles(durations, n=20)[18]  # 95th percentile
        p99_ms = statistics.quantiles(durations, n=100)[98]  # 99th percentile
    else:
        count = 0
        avg_ms = 0
        p50_ms = 0
        p95_ms = 0
        p99_ms = 0
    
    return {
        "total_events": total_events,
        "events_by_type": dict(events_by_type),
        "events_by_user": dict(events_by_user),
        "duration_ms": {
            "count": count,
            "avg_ms": avg_ms,
            "p50_ms": p50_ms,
            "p95_ms": p95_ms,
            "p99_ms": p99_ms,
        }
    }