"""
Dashboard Data Provider

Aggregates data from all monitoring components for dashboard display.
"""

import time
from typing import Dict, Any, List
from datetime import datetime

from .metrics import get_metrics_collector
from .analytics import get_analytics_engine

# Try to import performance monitor
try:
    from .performance import get_performance_monitor
    HAS_PERFORMANCE_MONITOR = True
except ImportError:
    HAS_PERFORMANCE_MONITOR = False


class DashboardDataProvider:
    """Provides aggregated data for dashboard"""
    
    def __init__(self):
        self.metrics_collector = get_metrics_collector()
        if HAS_PERFORMANCE_MONITOR:
            self.performance_monitor = get_performance_monitor()
        else:
            self.performance_monitor = None
        self.analytics_engine = get_analytics_engine()
    
    def get_overview(self) -> Dict[str, Any]:
        """Get dashboard overview"""
        vuln_trends = self.analytics_engine.get_vulnerability_trends(time_range_hours=24)
        fix_stats = self.analytics_engine.get_fix_statistics()
        
        if self.performance_monitor:
            perf_summary = self.performance_monitor.get_performance_summary()
            avg_response_time = perf_summary["requests"]["avg_response_time_ms"]
            error_rate = perf_summary["requests"]["error_rate"]
            cpu_percent = perf_summary["system"]["cpu_percent"]
            memory_percent = perf_summary["system"]["memory_percent"]
            disk_usage_percent = perf_summary["system"]["disk_usage_percent"]
        else:
            avg_response_time = 0.0
            error_rate = 0.0
            cpu_percent = 0.0
            memory_percent = 0.0
            disk_usage_percent = 0.0
        
        return {
            "summary": {
                "total_scans": vuln_trends["total_detections"],
                "vulnerabilities_found": vuln_trends["vulnerable_count"],
                "fixes_generated": fix_stats["total_fixes_generated"],
                "vulnerability_rate": vuln_trends["vulnerability_rate"],
                "avg_response_time_ms": avg_response_time,
                "error_rate": error_rate
            },
            "system_health": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory_percent,
                "disk_usage_percent": disk_usage_percent
            },
            "timestamp": time.time()
        }
    
    def get_security_dashboard(self) -> Dict[str, Any]:
        """Get security-focused dashboard data"""
        vuln_trends = self.analytics_engine.get_vulnerability_trends(time_range_hours=24)
        top_vulns = self.analytics_engine.get_top_vulnerabilities(limit=10)
        lang_stats = self.analytics_engine.get_language_statistics()
        fix_stats = self.analytics_engine.get_fix_statistics()
        
        return {
            "overview": {
                "total_scans": vuln_trends["total_detections"],
                "vulnerabilities_found": vuln_trends["vulnerable_count"],
                "clean_scans": vuln_trends["clean_count"],
                "vulnerability_rate": vuln_trends["vulnerability_rate"]
            },
            "vulnerability_trends": vuln_trends,
            "top_vulnerabilities": top_vulns,
            "language_statistics": lang_stats,
            "fix_statistics": fix_stats,
            "timestamp": time.time()
        }
    
    def get_performance_dashboard(self) -> Dict[str, Any]:
        """Get performance-focused dashboard data"""
        if not self.performance_monitor:
            return {
                "error": "Performance monitoring unavailable (psutil not installed)",
                "timestamp": time.time()
            }
        
        perf_summary = self.performance_monitor.get_performance_summary()
        perf_trends = self.analytics_engine.get_performance_trends(time_range_hours=24)
        health_status = self.performance_monitor.get_health_status()
        
        return {
            "current_metrics": perf_summary,
            "performance_trends": perf_trends,
            "health_status": health_status,
            "timestamp": time.time()
        }
    
    def get_activity_dashboard(self) -> Dict[str, Any]:
        """Get activity-focused dashboard data"""
        github_activity = self.analytics_engine.get_github_activity()
        recent_events = self.metrics_collector.get_recent_events(limit=50)
        
        # Format recent events
        formatted_events = []
        for event in recent_events:
            formatted_events.append({
                "timestamp": event["timestamp"],
                "datetime": datetime.fromtimestamp(event["timestamp"]).isoformat(),
                "type": event["event_type"],
                "metric": event["metric_name"],
                "value": event["value"],
                "labels": event.get("labels", {})
            })
        
        return {
            "github_activity": github_activity,
            "recent_events": formatted_events,
            "timestamp": time.time()
        }
    
    def get_insights_dashboard(self) -> Dict[str, Any]:
        """Get insights and recommendations"""
        insights = self.analytics_engine.get_insights()
        
        return {
            "insights": insights["insights"],
            "generated_at": insights["generated_at"],
            "timestamp": time.time()
        }
    
    def get_time_series_dashboard(
        self,
        metrics: List[str] = None,
        time_range_hours: int = 24,
        bucket_size_minutes: int = 60
    ) -> Dict[str, Any]:
        """Get time series data for multiple metrics"""
        if metrics is None:
            metrics = [
                "request_duration_ms",
                "detection_duration_ms",
                "fix_generation_duration_ms"
            ]
        
        time_series_data = {}
        for metric in metrics:
            time_series_data[metric] = self.analytics_engine.get_time_series_data(
                metric,
                time_range_hours,
                bucket_size_minutes
            )
        
        return {
            "metrics": time_series_data,
            "time_range_hours": time_range_hours,
            "bucket_size_minutes": bucket_size_minutes,
            "timestamp": time.time()
        }
    
    def get_complete_dashboard(self) -> Dict[str, Any]:
        """Get complete dashboard with all data"""
        return {
            "overview": self.get_overview(),
            "security": self.get_security_dashboard(),
            "performance": self.get_performance_dashboard(),
            "activity": self.get_activity_dashboard(),
            "insights": self.get_insights_dashboard(),
            "timestamp": time.time()
        }
    
    def get_metrics_export(self) -> Dict[str, Any]:
        """Export all metrics for external monitoring systems"""
        all_metrics = self.metrics_collector.get_all_metrics()
        
        if self.performance_monitor:
            perf_summary = self.performance_monitor.get_performance_summary()
        else:
            perf_summary = {"note": "Performance monitoring unavailable"}
        
        return {
            "metrics": all_metrics,
            "performance": perf_summary,
            "timestamp": time.time(),
            "format": "prometheus_compatible"
        }


# Global dashboard data provider instance
_dashboard_provider = None


def get_dashboard_provider() -> DashboardDataProvider:
    """Get global dashboard data provider instance"""
    global _dashboard_provider
    if _dashboard_provider is None:
        _dashboard_provider = DashboardDataProvider()
    return _dashboard_provider
