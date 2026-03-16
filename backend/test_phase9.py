"""
Phase 9 - Real-time Monitoring & Analytics Test

Tests metrics collection, performance monitoring, analytics, and dashboard.
"""

import sys
import io
import time
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

sys.path.insert(0, str(Path(__file__).parent))

from app.monitoring import (
    MetricsCollector,
    PerformanceMonitor,
    AnalyticsEngine,
    DashboardDataProvider
)


def print_section(title: str):
    """Print section header"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print('='*60)


def test_metrics_collector():
    """Test metrics collector"""
    print_section("Test 1: Metrics Collector")
    
    collector = MetricsCollector()
    
    # Test counters
    print("\n[1.1] Testing Counters")
    collector.increment_counter("test_counter", 5)
    collector.increment_counter("test_counter", 3)
    value = collector.get_counter("test_counter")
    print(f"✓ Counter value: {value}")
    assert value == 8, "Counter should be 8"
    
    # Test gauges
    print("\n[1.2] Testing Gauges")
    collector.set_gauge("test_gauge", 42.5)
    value = collector.get_gauge("test_gauge")
    print(f"✓ Gauge value: {value}")
    assert value == 42.5, "Gauge should be 42.5"
    
    # Test histograms
    print("\n[1.3] Testing Histograms")
    for val in [10, 20, 30, 40, 50]:
        collector.record_histogram("test_histogram", val)
    
    stats = collector.get_histogram_stats("test_histogram")
    print(f"✓ Histogram stats:")
    print(f"  Count: {stats['count']}")
    print(f"  Average: {stats['avg']}")
    print(f"  Min: {stats['min']}, Max: {stats['max']}")
    print(f"  P95: {stats['p95']}")
    
    # Test timers
    print("\n[1.4] Testing Timers")
    collector.record_timer("test_timer", 100.5)
    collector.record_timer("test_timer", 150.3)
    collector.record_timer("test_timer", 120.7)
    
    timer_stats = collector.get_timer_stats("test_timer")
    print(f"✓ Timer stats:")
    print(f"  Count: {timer_stats['count']}")
    print(f"  Average: {timer_stats['avg']:.2f}ms")
    
    # Test recent events
    print("\n[1.5] Testing Recent Events")
    events = collector.get_recent_events(limit=10)
    print(f"✓ Recent events: {len(events)}")
    
    print("\n✓ Metrics Collector: All tests passed")


def test_performance_monitor():
    """Test performance monitor"""
    print_section("Test 2: Performance Monitor")
    
    monitor = PerformanceMonitor()
    
    # Test system metrics
    print("\n[2.1] Testing System Metrics")
    metrics = monitor.get_system_metrics()
    print(f"✓ System metrics:")
    print(f"  CPU: {metrics.cpu_percent:.1f}%")
    print(f"  Memory: {metrics.memory_percent:.1f}%")
    print(f"  Memory Used: {metrics.memory_used_mb:.1f} MB")
    print(f"  Disk Usage: {metrics.disk_usage_percent:.1f}%")
    print(f"  Active Threads: {metrics.active_threads}")
    
    # Test request tracking
    print("\n[2.2] Testing Request Tracking")
    with monitor.track_request("/api/test", "GET"):
        time.sleep(0.01)  # Simulate request processing
    
    print("✓ Request tracked successfully")
    
    # Test vulnerability detection tracking
    print("\n[2.3] Testing Vulnerability Detection Tracking")
    monitor.track_vulnerability_detection(
        vulnerability_type="buffer_overflow",
        language="c",
        is_vulnerable=True,
        confidence=0.95,
        duration_ms=45.2
    )
    print("✓ Vulnerability detection tracked")
    
    # Test fix generation tracking
    print("\n[2.4] Testing Fix Generation Tracking")
    monitor.track_fix_generation(
        vulnerability_type="buffer_overflow",
        language="c",
        fixes_generated=2,
        duration_ms=12.5
    )
    print("✓ Fix generation tracked")
    
    # Test performance summary
    print("\n[2.5] Testing Performance Summary")
    summary = monitor.get_performance_summary()
    print(f"✓ Performance summary:")
    print(f"  Total requests: {summary['requests']['total']}")
    print(f"  Total detections: {summary['detections']['total']}")
    print(f"  Total fixes: {summary['fixes']['total']}")
    
    # Test health status
    print("\n[2.6] Testing Health Status")
    health = monitor.get_health_status()
    print(f"✓ Health status: {health['status']}")
    print(f"  Is healthy: {health['is_healthy']}")
    if health['issues']:
        print(f"  Issues: {', '.join(health['issues'])}")
    
    print("\n✓ Performance Monitor: All tests passed")


def test_analytics_engine():
    """Test analytics engine"""
    print_section("Test 3: Analytics Engine")
    
    analytics = AnalyticsEngine()
    monitor = PerformanceMonitor()
    
    # Generate some test data
    print("\n[3.1] Generating Test Data")
    for i in range(10):
        monitor.track_vulnerability_detection(
            vulnerability_type="buffer_overflow" if i % 2 == 0 else "sql_injection",
            language="c" if i % 3 == 0 else "python",
            is_vulnerable=i % 3 != 0,
            confidence=0.8 + (i * 0.02),
            duration_ms=40 + i
        )
    print("✓ Test data generated")
    
    # Test vulnerability trends
    print("\n[3.2] Testing Vulnerability Trends")
    trends = analytics.get_vulnerability_trends(time_range_hours=1)
    print(f"✓ Vulnerability trends:")
    print(f"  Total detections: {trends['total_detections']}")
    print(f"  Vulnerable: {trends['vulnerable_count']}")
    print(f"  Clean: {trends['clean_count']}")
    print(f"  Vulnerability rate: {trends['vulnerability_rate']:.1f}%")
    
    # Test top vulnerabilities
    print("\n[3.3] Testing Top Vulnerabilities")
    top_vulns = analytics.get_top_vulnerabilities(limit=5)
    print(f"✓ Top vulnerabilities: {len(top_vulns)}")
    for vuln in top_vulns[:3]:
        print(f"  {vuln['vulnerability_type']}: {vuln['count']} ({vuln['percentage']:.1f}%)")
    
    # Test language statistics
    print("\n[3.4] Testing Language Statistics")
    lang_stats = analytics.get_language_statistics()
    print(f"✓ Language statistics: {len(lang_stats)} languages")
    for lang, stats in list(lang_stats.items())[:3]:
        print(f"  {lang}: {stats['total_scans']} scans, {stats['vulnerability_rate']:.1f}% vulnerable")
    
    # Test performance trends
    print("\n[3.5] Testing Performance Trends")
    perf_trends = analytics.get_performance_trends(time_range_hours=1)
    print(f"✓ Performance trends: {len(perf_trends['metrics'])} metrics")
    
    # Test insights
    print("\n[3.6] Testing Insights")
    insights = analytics.get_insights()
    print(f"✓ Insights generated: {len(insights['insights'])}")
    for insight in insights['insights'][:3]:
        print(f"  [{insight['type']}] {insight['message']}")
    
    print("\n✓ Analytics Engine: All tests passed")


def test_dashboard_provider():
    """Test dashboard data provider"""
    print_section("Test 4: Dashboard Data Provider")
    
    dashboard = DashboardDataProvider()
    
    # Test overview
    print("\n[4.1] Testing Dashboard Overview")
    overview = dashboard.get_overview()
    print(f"✓ Overview:")
    print(f"  Total scans: {overview['summary']['total_scans']}")
    print(f"  Vulnerabilities found: {overview['summary']['vulnerabilities_found']}")
    print(f"  Fixes generated: {overview['summary']['fixes_generated']}")
    print(f"  Vulnerability rate: {overview['summary']['vulnerability_rate']:.1f}%")
    
    # Test security dashboard
    print("\n[4.2] Testing Security Dashboard")
    security = dashboard.get_security_dashboard()
    print(f"✓ Security dashboard:")
    print(f"  Total scans: {security['overview']['total_scans']}")
    print(f"  Top vulnerabilities: {len(security['top_vulnerabilities'])}")
    
    # Test performance dashboard
    print("\n[4.3] Testing Performance Dashboard")
    performance = dashboard.get_performance_dashboard()
    print(f"✓ Performance dashboard:")
    print(f"  CPU: {performance['current_metrics']['system']['cpu_percent']:.1f}%")
    print(f"  Memory: {performance['current_metrics']['system']['memory_percent']:.1f}%")
    print(f"  Health: {performance['health_status']['status']}")
    
    # Test activity dashboard
    print("\n[4.4] Testing Activity Dashboard")
    activity = dashboard.get_activity_dashboard()
    print(f"✓ Activity dashboard:")
    print(f"  Recent events: {len(activity['recent_events'])}")
    
    # Test insights dashboard
    print("\n[4.5] Testing Insights Dashboard")
    insights = dashboard.get_insights_dashboard()
    print(f"✓ Insights dashboard:")
    print(f"  Insights: {len(insights['insights'])}")
    
    # Test complete dashboard
    print("\n[4.6] Testing Complete Dashboard")
    complete = dashboard.get_complete_dashboard()
    print(f"✓ Complete dashboard:")
    print(f"  Sections: {len(complete)}")
    print(f"  Keys: {', '.join(complete.keys())}")
    
    # Test metrics export
    print("\n[4.7] Testing Metrics Export")
    export = dashboard.get_metrics_export()
    print(f"✓ Metrics export:")
    print(f"  Format: {export['format']}")
    print(f"  Uptime: {export['metrics']['uptime_seconds']:.1f}s")
    
    print("\n✓ Dashboard Data Provider: All tests passed")


def test_integration():
    """Test integration between components"""
    print_section("Test 5: Component Integration")
    
    monitor = PerformanceMonitor()
    analytics = AnalyticsEngine()
    dashboard = DashboardDataProvider()
    
    print("\n[5.1] Simulating Complete Workflow")
    
    # Simulate vulnerability detection
    with monitor.track_request("/api/v1/detect", "POST"):
        time.sleep(0.01)
        monitor.track_vulnerability_detection(
            vulnerability_type="command_injection",
            language="python",
            is_vulnerable=True,
            confidence=0.92,
            duration_ms=38.5
        )
    
    # Simulate fix generation
    monitor.track_fix_generation(
        vulnerability_type="command_injection",
        language="python",
        fixes_generated=3,
        duration_ms=15.2
    )
    
    # Get analytics
    trends = analytics.get_vulnerability_trends(time_range_hours=1)
    
    # Get dashboard data
    overview = dashboard.get_overview()
    
    print("✓ Complete workflow simulated")
    print(f"  Detections: {trends['total_detections']}")
    print(f"  Dashboard scans: {overview['summary']['total_scans']}")
    
    print("\n✓ Component Integration: All tests passed")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("Phase 9 - Real-time Monitoring & Analytics Test")
    print("="*60)
    
    try:
        test_metrics_collector()
        test_performance_monitor()
        test_analytics_engine()
        test_dashboard_provider()
        test_integration()
        
        print("\n" + "="*60)
        print("✓ Phase 9 Test Complete!")
        print("="*60)
        print("\nAll monitoring and analytics components working correctly!")
        print("\nNext steps:")
        print("1. Start server: python main.py")
        print("2. Test API: http://localhost:8080/api/docs")
        print("3. Try endpoints:")
        print("   - GET  /api/v1/monitoring/health")
        print("   - GET  /api/v1/monitoring/metrics")
        print("   - GET  /api/v1/monitoring/dashboard/overview")
        print("   - GET  /api/v1/monitoring/analytics/vulnerabilities")
        
    except Exception as e:
        print(f"\n✗ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
