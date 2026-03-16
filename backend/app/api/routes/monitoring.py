"""
Monitoring & Dashboard API Routes
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from pydantic import BaseModel, Field

from app.monitoring import (
    get_metrics_collector,
    get_performance_monitor,
    get_analytics_engine,
    get_dashboard_provider
)

router = APIRouter(prefix="/monitoring", tags=["Monitoring & Analytics"])


@router.get("/health")
async def get_health():
    """
    Get system health status
    
    Returns current health metrics and status.
    """
    try:
        monitor = get_performance_monitor()
        health = monitor.get_health_status()
        return health
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_metrics():
    """
    Get all collected metrics
    
    Returns counters, gauges, histograms, and timers.
    """
    try:
        collector = get_metrics_collector()
        metrics = collector.get_all_metrics()
        return {
            "success": True,
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance")
async def get_performance():
    """
    Get performance metrics
    
    Returns system resource usage and performance statistics.
    """
    try:
        monitor = get_performance_monitor()
        performance = monitor.get_performance_summary()
        return {
            "success": True,
            "performance": performance
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/vulnerabilities")
async def get_vulnerability_analytics(
    time_range_hours: int = Query(24, ge=1, le=168, description="Time range in hours")
):
    """
    Get vulnerability detection analytics
    
    Returns trends, statistics, and insights about detected vulnerabilities.
    """
    try:
        analytics = get_analytics_engine()
        trends = analytics.get_vulnerability_trends(time_range_hours)
        return {
            "success": True,
            "analytics": trends
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/top-vulnerabilities")
async def get_top_vulnerabilities(
    limit: int = Query(10, ge=1, le=50, description="Number of results")
):
    """
    Get most common vulnerabilities
    
    Returns the most frequently detected vulnerability types.
    """
    try:
        analytics = get_analytics_engine()
        top_vulns = analytics.get_top_vulnerabilities(limit)
        return {
            "success": True,
            "top_vulnerabilities": top_vulns
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/languages")
async def get_language_statistics():
    """
    Get statistics by programming language
    
    Returns vulnerability rates and scan counts per language.
    """
    try:
        analytics = get_analytics_engine()
        lang_stats = analytics.get_language_statistics()
        return {
            "success": True,
            "language_statistics": lang_stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/performance")
async def get_performance_analytics(
    time_range_hours: int = Query(24, ge=1, le=168, description="Time range in hours")
):
    """
    Get performance trends
    
    Returns performance metrics over time.
    """
    try:
        analytics = get_analytics_engine()
        perf_trends = analytics.get_performance_trends(time_range_hours)
        return {
            "success": True,
            "performance_trends": perf_trends
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/fixes")
async def get_fix_analytics():
    """
    Get fix generation statistics
    
    Returns statistics about generated fixes.
    """
    try:
        analytics = get_analytics_engine()
        fix_stats = analytics.get_fix_statistics()
        return {
            "success": True,
            "fix_statistics": fix_stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/github")
async def get_github_analytics():
    """
    Get GitHub integration activity
    
    Returns statistics about GitHub webhook events.
    """
    try:
        analytics = get_analytics_engine()
        github_activity = analytics.get_github_activity()
        return {
            "success": True,
            "github_activity": github_activity
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/insights")
async def get_insights():
    """
    Get actionable insights
    
    Returns AI-generated insights and recommendations.
    """
    try:
        analytics = get_analytics_engine()
        insights = analytics.get_insights()
        return {
            "success": True,
            "insights": insights["insights"],
            "generated_at": insights["generated_at"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/time-series/{metric_name}")
async def get_time_series(
    metric_name: str,
    time_range_hours: int = Query(24, ge=1, le=168, description="Time range in hours"),
    bucket_size_minutes: int = Query(60, ge=1, le=1440, description="Bucket size in minutes")
):
    """
    Get time series data for a metric
    
    Returns time-bucketed metric values for charting.
    """
    try:
        analytics = get_analytics_engine()
        time_series = analytics.get_time_series_data(
            metric_name,
            time_range_hours,
            bucket_size_minutes
        )
        return {
            "success": True,
            "metric_name": metric_name,
            "time_series": time_series,
            "time_range_hours": time_range_hours,
            "bucket_size_minutes": bucket_size_minutes
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/overview")
async def get_dashboard_overview():
    """
    Get dashboard overview
    
    Returns high-level summary for main dashboard.
    """
    try:
        dashboard = get_dashboard_provider()
        overview = dashboard.get_overview()
        return {
            "success": True,
            "overview": overview
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/security")
async def get_security_dashboard():
    """
    Get security dashboard
    
    Returns security-focused metrics and analytics.
    """
    try:
        dashboard = get_dashboard_provider()
        security_data = dashboard.get_security_dashboard()
        return {
            "success": True,
            "dashboard": security_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/performance")
async def get_performance_dashboard():
    """
    Get performance dashboard
    
    Returns performance-focused metrics and analytics.
    """
    try:
        dashboard = get_dashboard_provider()
        performance_data = dashboard.get_performance_dashboard()
        return {
            "success": True,
            "dashboard": performance_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/activity")
async def get_activity_dashboard():
    """
    Get activity dashboard
    
    Returns recent activity and events.
    """
    try:
        dashboard = get_dashboard_provider()
        activity_data = dashboard.get_activity_dashboard()
        return {
            "success": True,
            "dashboard": activity_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/insights")
async def get_insights_dashboard():
    """
    Get insights dashboard
    
    Returns actionable insights and recommendations.
    """
    try:
        dashboard = get_dashboard_provider()
        insights_data = dashboard.get_insights_dashboard()
        return {
            "success": True,
            "dashboard": insights_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/time-series")
async def get_time_series_dashboard(
    metrics: Optional[List[str]] = Query(None, description="Metrics to include"),
    time_range_hours: int = Query(24, ge=1, le=168, description="Time range in hours"),
    bucket_size_minutes: int = Query(60, ge=1, le=1440, description="Bucket size in minutes")
):
    """
    Get time series dashboard
    
    Returns time series data for multiple metrics.
    """
    try:
        dashboard = get_dashboard_provider()
        time_series_data = dashboard.get_time_series_dashboard(
            metrics,
            time_range_hours,
            bucket_size_minutes
        )
        return {
            "success": True,
            "dashboard": time_series_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/complete")
async def get_complete_dashboard():
    """
    Get complete dashboard
    
    Returns all dashboard data in one response.
    """
    try:
        dashboard = get_dashboard_provider()
        complete_data = dashboard.get_complete_dashboard()
        return {
            "success": True,
            "dashboard": complete_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/metrics")
async def export_metrics():
    """
    Export metrics for external monitoring
    
    Returns metrics in Prometheus-compatible format.
    """
    try:
        dashboard = get_dashboard_provider()
        export_data = dashboard.get_metrics_export()
        return {
            "success": True,
            "export": export_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/metrics/reset")
async def reset_metrics():
    """
    Reset all metrics
    
    Clears all collected metrics (use with caution).
    """
    try:
        collector = get_metrics_collector()
        collector.reset_metrics()
        return {
            "success": True,
            "message": "All metrics have been reset"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/events/recent")
async def get_recent_events(
    limit: int = Query(100, ge=1, le=1000, description="Number of events"),
    event_type: Optional[str] = Query(None, description="Filter by event type")
):
    """
    Get recent events
    
    Returns recent metric events.
    """
    try:
        collector = get_metrics_collector()
        events = collector.get_recent_events(limit, event_type)
        return {
            "success": True,
            "events": events,
            "count": len(events)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
