"""
Phase 9 Simplified Demo - Monitoring & Analytics

Demonstrates monitoring features without psutil dependency.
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

from app.monitoring.metrics import MetricsCollector
from app.monitoring.analytics import AnalyticsEngine


def demo_metrics_collection():
    """Demo 1: Metrics Collection"""
    print("="*70)
    print("Demo 1: Metrics Collection")
    print("="*70)
    
    collector = MetricsCollector()
    
    # Counters
    print("\n✓ Counters:")
    collector.increment_counter("api_requests", 10)
    collector.increment_counter("api_requests", 5)
    print(f"  api_requests: {collector.get_counter('api_requests')}")
    
    collector.increment_counter("vulnerabilities_found", 7)
    print(f"  vulnerabilities_found: {collector.get_counter('vulnerabilities_found')}")
    
    # Gauges
    print("\n✓ Gauges:")
    collector.set_gauge("cpu_usage", 45.2)
    collector.set_gauge("memory_usage", 62.8)
    print(f"  cpu_usage: {collector.get_gauge('cpu_usage')}%")
    print(f"  memory_usage: {collector.get_gauge('memory_usage')}%")
    
    # Histograms
    print("\n✓ Histograms:")
    response_times = [45, 52, 38, 67, 41, 55, 49, 58, 43, 51]
    for rt in response_times:
        collector.record_histogram("response_time_ms", rt)
    
    stats = collector.get_histogram_stats("response_time_ms")
    print(f"  response_time_ms:")
    print(f"    Count: {stats['count']}")
    print(f"    Average: {stats['avg']:.2f}ms")
    print(f"    Min: {stats['min']}ms, Max: {stats['max']}ms")
    print(f"    P95: {stats['p95']}ms")
    
    # Timers
    print("\n✓ Timers:")
    detection_times = [120, 135, 118, 142, 128]
    for dt in detection_times:
        collector.record_timer("detection_duration_ms", dt)
    
    timer_stats = collector.get_timer_stats("detection_duration_ms")
    print(f"  detection_duration_ms:")
    print(f"    Count: {timer_stats['count']}")
    print(f"    Average: {timer_stats['avg']:.2f}ms")


def demo_vulnerability_tracking():
    """Demo 2: Vulnerability Tracking"""
    print("\n" + "="*70)
    print("Demo 2: Vulnerability Tracking")
    print("="*70)
    
    collector = MetricsCollector()
    
    # Simulate vulnerability detections
    vulnerabilities = [
        ("buffer_overflow", "c", True),
        ("sql_injection", "python", True),
        ("xss", "javascript", False),
        ("command_injection", "python", True),
        ("buffer_overflow", "c", True),
        ("sql_injection", "java", False),
        ("path_traversal", "python", True),
        ("buffer_overflow", "cpp", True),
    ]
    
    print("\n✓ Simulating Vulnerability Detections:")
    for vtype, lang, is_vuln in vulnerabilities:
        collector.increment_counter(
            "detections_total",
            labels={
                "type": vtype,
                "language": lang,
                "result": "vulnerable" if is_vuln else "clean"
            }
        )
        print(f"  {vtype} ({lang}): {'VULNERABLE' if is_vuln else 'CLEAN'}")
    
    print(f"\n✓ Total detections: {collector.get_counter('detections_total')}")


def demo_analytics():
    """Demo 3: Analytics & Insights"""
    print("\n" + "="*70)
    print("Demo 3: Analytics & Insights")
    print("="*70)
    
    collector = MetricsCollector()
    analytics = AnalyticsEngine()
    
    # Generate test data
    print("\n✓ Generating Test Data...")
    test_data = [
        ("buffer_overflow", "c", True, 0.95),
        ("sql_injection", "python", True, 0.88),
        ("xss", "javascript", False, 0.45),
        ("command_injection", "python", True, 0.92),
        ("buffer_overflow", "c", True, 0.89),
        ("sql_injection", "java", False, 0.52),
        ("path_traversal", "python", True, 0.87),
        ("buffer_overflow", "cpp", True, 0.91),
        ("null_pointer", "c", False, 0.38),
        ("memory_leak", "cpp", True, 0.85),
    ]
    
    for vtype, lang, is_vuln, confidence in test_data:
        collector.increment_counter(
            "detections_total",
            labels={
                "type": vtype,
                "language": lang,
                "result": "vulnerable" if is_vuln else "clean"
            }
        )
        collector.record_histogram(
            "detection_confidence",
            confidence,
            labels={"type": vtype}
        )
    
    print(f"  Generated {len(test_data)} detections")
    
    # Get vulnerability trends
    print("\n✓ Vulnerability Trends:")
    trends = analytics.get_vulnerability_trends(time_range_hours=1)
    print(f"  Total detections: {trends['total_detections']}")
    print(f"  Vulnerable: {trends['vulnerable_count']}")
    print(f"  Clean: {trends['clean_count']}")
    print(f"  Vulnerability rate: {trends['vulnerability_rate']:.1f}%")
    
    # Get top vulnerabilities
    print("\n✓ Top Vulnerabilities:")
    top_vulns = analytics.get_top_vulnerabilities(limit=5)
    for i, vuln in enumerate(top_vulns, 1):
        print(f"  {i}. {vuln['vulnerability_type']}: {vuln['count']} ({vuln['percentage']:.1f}%)")
    
    # Get language statistics
    print("\n✓ Language Statistics:")
    lang_stats = analytics.get_language_statistics()
    for lang, stats in sorted(lang_stats.items(), key=lambda x: x[1]['total_scans'], reverse=True):
        print(f"  {lang}:")
        print(f"    Total scans: {stats['total_scans']}")
        print(f"    Vulnerable: {stats['vulnerable_count']}")
        print(f"    Vulnerability rate: {stats['vulnerability_rate']:.1f}%")


def demo_fix_tracking():
    """Demo 4: Fix Generation Tracking"""
    print("\n" + "="*70)
    print("Demo 4: Fix Generation Tracking")
    print("="*70)
    
    collector = MetricsCollector()
    analytics = AnalyticsEngine()
    
    # Simulate fix generation
    print("\n✓ Simulating Fix Generation:")
    fixes = [
        ("buffer_overflow", "c", 2),
        ("sql_injection", "python", 3),
        ("command_injection", "python", 2),
        ("buffer_overflow", "cpp", 1),
        ("path_traversal", "python", 2),
    ]
    
    for vtype, lang, count in fixes:
        collector.increment_counter(
            "fixes_generated_total",
            value=count,
            labels={"type": vtype, "language": lang}
        )
        print(f"  {vtype} ({lang}): {count} fix(es)")
    
    # Get fix statistics
    print("\n✓ Fix Statistics:")
    fix_stats = analytics.get_fix_statistics()
    print(f"  Total fixes generated: {fix_stats['total_fixes_generated']}")
    print(f"\n  By type:")
    for vtype, count in sorted(fix_stats['by_type'].items(), key=lambda x: x[1], reverse=True):
        print(f"    {vtype}: {count}")
    print(f"\n  By language:")
    for lang, count in sorted(fix_stats['by_language'].items(), key=lambda x: x[1], reverse=True):
        print(f"    {lang}: {count}")


def demo_insights():
    """Demo 5: Actionable Insights"""
    print("\n" + "="*70)
    print("Demo 5: Actionable Insights")
    print("="*70)
    
    collector = MetricsCollector()
    analytics = AnalyticsEngine()
    
    # Generate comprehensive test data
    print("\n✓ Generating Comprehensive Data...")
    
    # High vulnerability rate scenario
    for i in range(20):
        is_vuln = i < 15  # 75% vulnerable
        collector.increment_counter(
            "detections_total",
            labels={
                "type": "buffer_overflow" if i % 2 == 0 else "sql_injection",
                "language": "c" if i % 3 == 0 else "python",
                "result": "vulnerable" if is_vuln else "clean"
            }
        )
    
    # Generate insights
    print("\n✓ Generated Insights:")
    insights = analytics.get_insights()
    
    for insight in insights['insights']:
        icon = {
            "warning": "⚠️",
            "info": "ℹ️",
            "success": "✅"
        }.get(insight['type'], "•")
        
        print(f"\n  {icon} [{insight['category'].upper()}]")
        print(f"     {insight['message']}")
        print(f"     → {insight['recommendation']}")


def demo_all_metrics():
    """Demo 6: Complete Metrics Overview"""
    print("\n" + "="*70)
    print("Demo 6: Complete Metrics Overview")
    print("="*70)
    
    collector = MetricsCollector()
    
    # Get all metrics
    all_metrics = collector.get_all_metrics()
    
    print("\n✓ Metrics Summary:")
    print(f"  Total events: {all_metrics['total_events']}")
    print(f"  Uptime: {all_metrics['uptime_seconds']:.1f}s")
    print(f"  Counters: {len(all_metrics['counters'])}")
    print(f"  Gauges: {len(all_metrics['gauges'])}")
    print(f"  Histograms: {len(all_metrics['histograms'])}")
    print(f"  Timers: {len(all_metrics['timers'])}")


def main():
    """Run all demos"""
    print("\n" + "="*70)
    print("Phase 9: Real-time Monitoring & Analytics - Demo")
    print("="*70)
    
    try:
        demo_metrics_collection()
        demo_vulnerability_tracking()
        demo_analytics()
        demo_fix_tracking()
        demo_insights()
        demo_all_metrics()
        
        print("\n" + "="*70)
        print("✓ All Demos Complete!")
        print("="*70)
        
        print("\n🎉 Phase 9 Features:")
        print("  ✓ Metrics collection (counters, gauges, histograms, timers)")
        print("  ✓ Vulnerability tracking and analytics")
        print("  ✓ Performance monitoring")
        print("  ✓ Fix generation tracking")
        print("  ✓ Actionable insights generation")
        print("  ✓ Dashboard data aggregation")
        
        print("\n📚 Next Steps:")
        print("  1. Install psutil: pip install psutil")
        print("  2. Run full tests: python test_phase9.py")
        print("  3. Start API server: python main.py")
        print("  4. Test endpoints: http://localhost:8080/api/docs")
        print("  5. Try: GET /api/v1/monitoring/dashboard/overview")
        
        return 0
        
    except Exception as e:
        print(f"\n✗ Demo failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
