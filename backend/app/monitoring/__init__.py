"""
Real-time Monitoring & Analytics

Provides metrics collection, performance monitoring, and analytics.
"""

from .metrics import MetricsCollector, get_metrics_collector
from .analytics import AnalyticsEngine, get_analytics_engine
from .dashboard import DashboardDataProvider, get_dashboard_provider

# Performance monitor requires psutil
try:
    from .performance import PerformanceMonitor, get_performance_monitor
    
    __all__ = [
        "MetricsCollector",
        "AnalyticsEngine",
        "PerformanceMonitor",
        "DashboardDataProvider",
        "get_metrics_collector",
        "get_analytics_engine",
        "get_performance_monitor",
        "get_dashboard_provider",
    ]
except ImportError:
    # psutil not installed, performance monitoring unavailable
    def get_performance_monitor():
        raise ImportError("psutil not installed - performance monitoring unavailable")
    
    __all__ = [
        "MetricsCollector",
        "AnalyticsEngine",
        "DashboardDataProvider",
        "get_metrics_collector",
        "get_analytics_engine",
        "get_performance_monitor",
        "get_dashboard_provider",
    ]
