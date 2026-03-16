"""
Analytics Engine

Provides analytics, trend analysis, and insights from collected metrics.
"""

import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict, Counter

from .metrics import get_metrics_collector


class AnalyticsEngine:
    """Analyzes metrics and provides insights"""
    
    def __init__(self):
        self.metrics_collector = get_metrics_collector()
    
    def get_vulnerability_trends(
        self,
        time_range_hours: int = 24
    ) -> Dict[str, Any]:
        """Get vulnerability detection trends"""
        start_time = time.time() - (time_range_hours * 3600)
        end_time = time.time()
        
        events = self.metrics_collector.get_events_by_time_range(
            start_time, end_time, event_type="counter"
        )
        
        # Filter detection events
        detection_events = [
            e for e in events
            if e["metric_name"] == "detections_total"
        ]
        
        # Group by vulnerability type
        by_type = defaultdict(int)
        by_language = defaultdict(int)
        by_result = defaultdict(int)
        
        for event in detection_events:
            labels = event.get("labels", {})
            vtype = labels.get("type", "unknown")
            language = labels.get("language", "unknown")
            result = labels.get("result", "unknown")
            
            by_type[vtype] += 1
            by_language[language] += 1
            by_result[result] += 1
        
        # Calculate vulnerability rate
        total_detections = sum(by_result.values())
        vulnerable_count = by_result.get("vulnerable", 0)
        vulnerability_rate = (vulnerable_count / total_detections * 100) if total_detections > 0 else 0
        
        return {
            "time_range_hours": time_range_hours,
            "total_detections": total_detections,
            "vulnerable_count": vulnerable_count,
            "clean_count": by_result.get("clean", 0),
            "vulnerability_rate": vulnerability_rate,
            "by_type": dict(by_type),
            "by_language": dict(by_language),
            "by_result": dict(by_result)
        }
    
    def get_top_vulnerabilities(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most common vulnerabilities"""
        events = self.metrics_collector.get_recent_events(limit=1000, event_type="counter")
        
        detection_events = [
            e for e in events
            if e["metric_name"] == "detections_total" and
            e.get("labels", {}).get("result") == "vulnerable"
        ]
        
        # Count by type
        type_counts = Counter()
        for event in detection_events:
            vtype = event.get("labels", {}).get("type", "unknown")
            type_counts[vtype] += 1
        
        # Format results
        results = []
        for vtype, count in type_counts.most_common(limit):
            results.append({
                "vulnerability_type": vtype,
                "count": count,
                "percentage": (count / len(detection_events) * 100) if detection_events else 0
            })
        
        return results
    
    def get_language_statistics(self) -> Dict[str, Any]:
        """Get statistics by programming language"""
        events = self.metrics_collector.get_recent_events(limit=1000, event_type="counter")
        
        detection_events = [
            e for e in events
            if e["metric_name"] == "detections_total"
        ]
        
        by_language = defaultdict(lambda: {"total": 0, "vulnerable": 0, "clean": 0})
        
        for event in detection_events:
            labels = event.get("labels", {})
            language = labels.get("language", "unknown")
            result = labels.get("result", "unknown")
            
            by_language[language]["total"] += 1
            if result == "vulnerable":
                by_language[language]["vulnerable"] += 1
            elif result == "clean":
                by_language[language]["clean"] += 1
        
        # Calculate vulnerability rates
        results = {}
        for language, stats in by_language.items():
            total = stats["total"]
            vulnerable = stats["vulnerable"]
            results[language] = {
                "total_scans": total,
                "vulnerable_count": vulnerable,
                "clean_count": stats["clean"],
                "vulnerability_rate": (vulnerable / total * 100) if total > 0 else 0
            }
        
        return results
    
    def get_performance_trends(
        self,
        time_range_hours: int = 24
    ) -> Dict[str, Any]:
        """Get performance trends over time"""
        start_time = time.time() - (time_range_hours * 3600)
        end_time = time.time()
        
        events = self.metrics_collector.get_events_by_time_range(
            start_time, end_time, event_type="timer"
        )
        
        # Group by metric name
        by_metric = defaultdict(list)
        for event in events:
            metric_name = event["metric_name"]
            by_metric[metric_name].append(event["value"])
        
        # Calculate statistics
        results = {}
        for metric_name, values in by_metric.items():
            if values:
                results[metric_name] = {
                    "count": len(values),
                    "avg": sum(values) / len(values),
                    "min": min(values),
                    "max": max(values),
                    "p95": self._percentile(values, 95)
                }
        
        return {
            "time_range_hours": time_range_hours,
            "metrics": results
        }
    
    def get_fix_statistics(self) -> Dict[str, Any]:
        """Get fix generation statistics"""
        events = self.metrics_collector.get_recent_events(limit=1000, event_type="counter")
        
        fix_events = [
            e for e in events
            if e["metric_name"] == "fixes_generated_total"
        ]
        
        by_type = defaultdict(int)
        by_language = defaultdict(int)
        
        for event in fix_events:
            labels = event.get("labels", {})
            vtype = labels.get("type", "unknown")
            language = labels.get("language", "unknown")
            
            by_type[vtype] += int(event.get("value", 0))
            by_language[language] += int(event.get("value", 0))
        
        total_fixes = sum(by_type.values())
        
        return {
            "total_fixes_generated": total_fixes,
            "by_type": dict(by_type),
            "by_language": dict(by_language)
        }
    
    def get_github_activity(self) -> Dict[str, Any]:
        """Get GitHub integration activity"""
        events = self.metrics_collector.get_recent_events(limit=1000, event_type="counter")
        
        github_events = [
            e for e in events
            if e["metric_name"] == "github_events_total"
        ]
        
        by_event_type = defaultdict(int)
        by_action = defaultdict(int)
        
        for event in github_events:
            labels = event.get("labels", {})
            event_type = labels.get("event_type", "unknown")
            action = labels.get("action", "unknown")
            
            by_event_type[event_type] += 1
            by_action[action] += 1
        
        return {
            "total_events": len(github_events),
            "by_event_type": dict(by_event_type),
            "by_action": dict(by_action)
        }
    
    def get_time_series_data(
        self,
        metric_name: str,
        time_range_hours: int = 24,
        bucket_size_minutes: int = 60
    ) -> List[Dict[str, Any]]:
        """Get time series data for a metric"""
        start_time = time.time() - (time_range_hours * 3600)
        end_time = time.time()
        bucket_size_seconds = bucket_size_minutes * 60
        
        events = self.metrics_collector.get_events_by_time_range(
            start_time, end_time
        )
        
        # Filter by metric name
        events = [e for e in events if e["metric_name"] == metric_name]
        
        # Group into time buckets
        buckets = defaultdict(list)
        for event in events:
            bucket_time = int(event["timestamp"] / bucket_size_seconds) * bucket_size_seconds
            buckets[bucket_time].append(event["value"])
        
        # Calculate statistics for each bucket
        time_series = []
        for bucket_time in sorted(buckets.keys()):
            values = buckets[bucket_time]
            time_series.append({
                "timestamp": bucket_time,
                "datetime": datetime.fromtimestamp(bucket_time).isoformat(),
                "count": len(values),
                "sum": sum(values),
                "avg": sum(values) / len(values),
                "min": min(values),
                "max": max(values)
            })
        
        return time_series
    
    def get_insights(self) -> Dict[str, Any]:
        """Get actionable insights from analytics"""
        insights = []
        
        # Check vulnerability trends
        trends = self.get_vulnerability_trends(time_range_hours=24)
        if trends["vulnerability_rate"] > 50:
            insights.append({
                "type": "warning",
                "category": "security",
                "message": f"High vulnerability rate: {trends['vulnerability_rate']:.1f}%",
                "recommendation": "Review code quality and security practices"
            })
        
        # Check top vulnerabilities
        top_vulns = self.get_top_vulnerabilities(limit=3)
        if top_vulns:
            most_common = top_vulns[0]
            insights.append({
                "type": "info",
                "category": "security",
                "message": f"Most common vulnerability: {most_common['vulnerability_type']} ({most_common['count']} occurrences)",
                "recommendation": f"Focus on preventing {most_common['vulnerability_type']} vulnerabilities"
            })
        
        # Check performance
        perf_trends = self.get_performance_trends(time_range_hours=1)
        if "request_duration_ms" in perf_trends["metrics"]:
            avg_duration = perf_trends["metrics"]["request_duration_ms"]["avg"]
            if avg_duration > 1000:
                insights.append({
                    "type": "warning",
                    "category": "performance",
                    "message": f"Slow average response time: {avg_duration:.0f}ms",
                    "recommendation": "Optimize request handling and consider caching"
                })
        
        # Check fix generation
        fix_stats = self.get_fix_statistics()
        if fix_stats["total_fixes_generated"] > 0:
            insights.append({
                "type": "success",
                "category": "remediation",
                "message": f"{fix_stats['total_fixes_generated']} fixes generated",
                "recommendation": "Review and apply suggested fixes"
            })
        
        return {
            "insights": insights,
            "generated_at": time.time()
        }
    
    def _percentile(self, values: List[float], percentile: int) -> float:
        """Calculate percentile"""
        if not values:
            return 0.0
        
        sorted_values = sorted(values)
        index = int(len(sorted_values) * percentile / 100)
        return sorted_values[min(index, len(sorted_values) - 1)]


# Global analytics engine instance
_analytics_engine = None


def get_analytics_engine() -> AnalyticsEngine:
    """Get global analytics engine instance"""
    global _analytics_engine
    if _analytics_engine is None:
        _analytics_engine = AnalyticsEngine()
    return _analytics_engine
