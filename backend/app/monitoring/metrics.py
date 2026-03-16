"""
Metrics Collector

Collects and stores system metrics for monitoring and analytics.
"""

import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from collections import defaultdict, deque
from threading import Lock


@dataclass
class MetricEvent:
    """Single metric event"""
    timestamp: float
    event_type: str
    metric_name: str
    value: float
    labels: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MetricSummary:
    """Aggregated metric summary"""
    metric_name: str
    count: int
    total: float
    average: float
    min_value: float
    max_value: float
    last_value: float
    last_timestamp: float


class MetricsCollector:
    """Collects and aggregates system metrics"""
    
    def __init__(self, max_events: int = 10000):
        self.max_events = max_events
        self.events: deque = deque(maxlen=max_events)
        self.counters: Dict[str, int] = defaultdict(int)
        self.gauges: Dict[str, float] = {}
        self.histograms: Dict[str, List[float]] = defaultdict(list)
        self.timers: Dict[str, List[float]] = defaultdict(list)
        self.lock = Lock()
        
        # Start time
        self.start_time = time.time()
    
    def record_event(
        self,
        event_type: str,
        metric_name: str,
        value: float = 1.0,
        labels: Dict[str, str] = None,
        metadata: Dict[str, Any] = None
    ):
        """Record a metric event"""
        with self.lock:
            event = MetricEvent(
                timestamp=time.time(),
                event_type=event_type,
                metric_name=metric_name,
                value=value,
                labels=labels or {},
                metadata=metadata or {}
            )
            self.events.append(event)
    
    def increment_counter(self, name: str, value: int = 1, labels: Dict[str, str] = None):
        """Increment a counter metric"""
        with self.lock:
            key = self._make_key(name, labels)
            self.counters[key] += value
            self.record_event("counter", name, value, labels)
    
    def set_gauge(self, name: str, value: float, labels: Dict[str, str] = None):
        """Set a gauge metric"""
        with self.lock:
            key = self._make_key(name, labels)
            self.gauges[key] = value
            self.record_event("gauge", name, value, labels)
    
    def record_histogram(self, name: str, value: float, labels: Dict[str, str] = None):
        """Record a histogram value"""
        with self.lock:
            key = self._make_key(name, labels)
            self.histograms[key].append(value)
            self.record_event("histogram", name, value, labels)
    
    def record_timer(self, name: str, duration: float, labels: Dict[str, str] = None):
        """Record a timer duration"""
        with self.lock:
            key = self._make_key(name, labels)
            self.timers[key].append(duration)
            self.record_event("timer", name, duration, labels)
    
    def get_counter(self, name: str, labels: Dict[str, str] = None) -> int:
        """Get counter value"""
        key = self._make_key(name, labels)
        return self.counters.get(key, 0)
    
    def get_gauge(self, name: str, labels: Dict[str, str] = None) -> Optional[float]:
        """Get gauge value"""
        key = self._make_key(name, labels)
        return self.gauges.get(key)
    
    def get_histogram_stats(self, name: str, labels: Dict[str, str] = None) -> Dict[str, float]:
        """Get histogram statistics"""
        key = self._make_key(name, labels)
        values = self.histograms.get(key, [])
        
        if not values:
            return {}
        
        return {
            "count": len(values),
            "sum": sum(values),
            "avg": sum(values) / len(values),
            "min": min(values),
            "max": max(values),
            "p50": self._percentile(values, 50),
            "p95": self._percentile(values, 95),
            "p99": self._percentile(values, 99)
        }
    
    def get_timer_stats(self, name: str, labels: Dict[str, str] = None) -> Dict[str, float]:
        """Get timer statistics"""
        return self.get_histogram_stats(name, labels)
    
    def get_all_counters(self) -> Dict[str, int]:
        """Get all counters"""
        return dict(self.counters)
    
    def get_all_gauges(self) -> Dict[str, float]:
        """Get all gauges"""
        return dict(self.gauges)
    
    def get_recent_events(self, limit: int = 100, event_type: str = None) -> List[Dict[str, Any]]:
        """Get recent events"""
        with self.lock:
            events = list(self.events)
        
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        
        events = events[-limit:]
        return [asdict(e) for e in events]
    
    def get_events_by_time_range(
        self,
        start_time: float,
        end_time: float,
        event_type: str = None
    ) -> List[Dict[str, Any]]:
        """Get events within time range"""
        with self.lock:
            events = [
                e for e in self.events
                if start_time <= e.timestamp <= end_time
            ]
        
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        
        return [asdict(e) for e in events]
    
    def get_metric_summary(self, metric_name: str) -> Optional[MetricSummary]:
        """Get summary for a specific metric"""
        with self.lock:
            events = [e for e in self.events if e.metric_name == metric_name]
        
        if not events:
            return None
        
        values = [e.value for e in events]
        
        return MetricSummary(
            metric_name=metric_name,
            count=len(values),
            total=sum(values),
            average=sum(values) / len(values),
            min_value=min(values),
            max_value=max(values),
            last_value=events[-1].value,
            last_timestamp=events[-1].timestamp
        )
    
    def get_all_metrics(self) -> Dict[str, Any]:
        """Get all metrics"""
        return {
            "counters": self.get_all_counters(),
            "gauges": self.get_all_gauges(),
            "histograms": {
                name: self.get_histogram_stats(name)
                for name in self.histograms.keys()
            },
            "timers": {
                name: self.get_timer_stats(name)
                for name in self.timers.keys()
            },
            "uptime_seconds": time.time() - self.start_time,
            "total_events": len(self.events)
        }
    
    def reset_metrics(self):
        """Reset all metrics"""
        with self.lock:
            self.events.clear()
            self.counters.clear()
            self.gauges.clear()
            self.histograms.clear()
            self.timers.clear()
    
    def _make_key(self, name: str, labels: Dict[str, str] = None) -> str:
        """Create metric key with labels"""
        if not labels:
            return name
        
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
    
    def _percentile(self, values: List[float], percentile: int) -> float:
        """Calculate percentile"""
        if not values:
            return 0.0
        
        sorted_values = sorted(values)
        index = int(len(sorted_values) * percentile / 100)
        return sorted_values[min(index, len(sorted_values) - 1)]


# Global metrics collector instance
_metrics_collector = None


def get_metrics_collector() -> MetricsCollector:
    """Get global metrics collector instance"""
    global _metrics_collector
    if _metrics_collector is None:
        _metrics_collector = MetricsCollector()
    return _metrics_collector


# Convenience functions
def increment_counter(name: str, value: int = 1, labels: Dict[str, str] = None):
    """Increment counter"""
    get_metrics_collector().increment_counter(name, value, labels)


def set_gauge(name: str, value: float, labels: Dict[str, str] = None):
    """Set gauge"""
    get_metrics_collector().set_gauge(name, value, labels)


def record_histogram(name: str, value: float, labels: Dict[str, str] = None):
    """Record histogram"""
    get_metrics_collector().record_histogram(name, value, labels)


def record_timer(name: str, duration: float, labels: Dict[str, str] = None):
    """Record timer"""
    get_metrics_collector().record_timer(name, duration, labels)
