"""
Performance Monitor

Monitors system performance, request timing, and resource usage.
"""

import time
import psutil
from typing import Dict, Any, Optional
from contextlib import contextmanager
from dataclasses import dataclass, asdict

from .metrics import get_metrics_collector


@dataclass
class PerformanceMetrics:
    """Performance metrics snapshot"""
    timestamp: float
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_available_mb: float
    disk_usage_percent: float
    active_threads: int
    request_count: int
    avg_response_time_ms: float
    error_rate: float


class PerformanceMonitor:
    """Monitors system performance"""
    
    def __init__(self):
        self.metrics_collector = get_metrics_collector()
        self.process = psutil.Process()
    
    @contextmanager
    def track_request(self, endpoint: str, method: str = "GET"):
        """Context manager to track request performance"""
        start_time = time.time()
        error = False
        
        try:
            yield
        except Exception as e:
            error = True
            raise
        finally:
            duration = (time.time() - start_time) * 1000  # Convert to ms
            
            # Record metrics
            self.metrics_collector.record_timer(
                "request_duration_ms",
                duration,
                labels={"endpoint": endpoint, "method": method}
            )
            
            self.metrics_collector.increment_counter(
                "requests_total",
                labels={"endpoint": endpoint, "method": method, "status": "error" if error else "success"}
            )
            
            if error:
                self.metrics_collector.increment_counter(
                    "errors_total",
                    labels={"endpoint": endpoint, "method": method}
                )
    
    def track_vulnerability_detection(
        self,
        vulnerability_type: str,
        language: str,
        is_vulnerable: bool,
        confidence: float,
        duration_ms: float
    ):
        """Track vulnerability detection metrics"""
        self.metrics_collector.increment_counter(
            "detections_total",
            labels={
                "type": vulnerability_type,
                "language": language,
                "result": "vulnerable" if is_vulnerable else "clean"
            }
        )
        
        self.metrics_collector.record_histogram(
            "detection_confidence",
            confidence,
            labels={"type": vulnerability_type}
        )
        
        self.metrics_collector.record_timer(
            "detection_duration_ms",
            duration_ms,
            labels={"language": language}
        )
    
    def track_fix_generation(
        self,
        vulnerability_type: str,
        language: str,
        fixes_generated: int,
        duration_ms: float
    ):
        """Track fix generation metrics"""
        self.metrics_collector.increment_counter(
            "fixes_generated_total",
            value=fixes_generated,
            labels={"type": vulnerability_type, "language": language}
        )
        
        self.metrics_collector.record_timer(
            "fix_generation_duration_ms",
            duration_ms,
            labels={"language": language}
        )
    
    def track_github_event(self, event_type: str, action: str):
        """Track GitHub webhook events"""
        self.metrics_collector.increment_counter(
            "github_events_total",
            labels={"event_type": event_type, "action": action}
        )
    
    def get_system_metrics(self) -> PerformanceMetrics:
        """Get current system metrics"""
        # CPU usage
        cpu_percent = self.process.cpu_percent(interval=0.1)
        
        # Memory usage
        memory_info = self.process.memory_info()
        memory_percent = self.process.memory_percent()
        memory_used_mb = memory_info.rss / 1024 / 1024
        
        # System memory
        system_memory = psutil.virtual_memory()
        memory_available_mb = system_memory.available / 1024 / 1024
        
        # Disk usage
        disk_usage = psutil.disk_usage('/')
        disk_usage_percent = disk_usage.percent
        
        # Thread count
        active_threads = self.process.num_threads()
        
        # Request metrics
        request_count = self.metrics_collector.get_counter("requests_total")
        
        # Average response time
        timer_stats = self.metrics_collector.get_timer_stats("request_duration_ms")
        avg_response_time = timer_stats.get("avg", 0.0) if timer_stats else 0.0
        
        # Error rate
        total_requests = request_count
        error_count = self.metrics_collector.get_counter("errors_total")
        error_rate = (error_count / total_requests * 100) if total_requests > 0 else 0.0
        
        return PerformanceMetrics(
            timestamp=time.time(),
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            memory_used_mb=memory_used_mb,
            memory_available_mb=memory_available_mb,
            disk_usage_percent=disk_usage_percent,
            active_threads=active_threads,
            request_count=request_count,
            avg_response_time_ms=avg_response_time,
            error_rate=error_rate
        )
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        metrics = self.get_system_metrics()
        
        return {
            "system": {
                "cpu_percent": metrics.cpu_percent,
                "memory_percent": metrics.memory_percent,
                "memory_used_mb": metrics.memory_used_mb,
                "memory_available_mb": metrics.memory_available_mb,
                "disk_usage_percent": metrics.disk_usage_percent,
                "active_threads": metrics.active_threads
            },
            "requests": {
                "total": metrics.request_count,
                "avg_response_time_ms": metrics.avg_response_time_ms,
                "error_rate": metrics.error_rate
            },
            "detections": {
                "total": self.metrics_collector.get_counter("detections_total"),
                "vulnerable": self.metrics_collector.get_counter(
                    "detections_total",
                    labels={"result": "vulnerable"}
                ),
                "clean": self.metrics_collector.get_counter(
                    "detections_total",
                    labels={"result": "clean"}
                )
            },
            "fixes": {
                "total": self.metrics_collector.get_counter("fixes_generated_total")
            },
            "github": {
                "events": self.metrics_collector.get_counter("github_events_total")
            },
            "timestamp": metrics.timestamp
        }
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get system health status"""
        metrics = self.get_system_metrics()
        
        # Determine health status
        is_healthy = True
        issues = []
        
        if metrics.cpu_percent > 80:
            is_healthy = False
            issues.append("High CPU usage")
        
        if metrics.memory_percent > 85:
            is_healthy = False
            issues.append("High memory usage")
        
        if metrics.disk_usage_percent > 90:
            is_healthy = False
            issues.append("High disk usage")
        
        if metrics.error_rate > 10:
            is_healthy = False
            issues.append("High error rate")
        
        return {
            "status": "healthy" if is_healthy else "degraded",
            "is_healthy": is_healthy,
            "issues": issues,
            "metrics": asdict(metrics),
            "timestamp": time.time()
        }


# Global performance monitor instance
_performance_monitor = None


def get_performance_monitor() -> PerformanceMonitor:
    """Get global performance monitor instance"""
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor()
    return _performance_monitor
