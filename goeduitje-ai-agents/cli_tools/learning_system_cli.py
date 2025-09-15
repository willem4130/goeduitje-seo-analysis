#!/usr/bin/env python3
"""
Learning System CLI for GoedUitje AI Pipeline

Command-line interface for managing the content performance feedback loop and learning system.
Provides tools for running learning cycles, monitoring performance, and generating reports.

Usage:
    python learning_system_cli.py status
    python learning_system_cli.py run-cycle
    python learning_system_cli.py start-continuous
    python learning_system_cli.py report --days 30
    python learning_system_cli.py analyze-performance --days 7
"""

import sys
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from agents.learning_loop import LearningLoopCoordinator
from agents.performance_tracker import PerformanceTracker
from agents.model_refinement import ModelRefinementAgent


def setup_learning_coordinator():
    """Set up the learning coordinator with proper paths."""
    base_path = Path(__file__).parent.parent

    return LearningLoopCoordinator(
        database_path=str(base_path.parent / "content-calendar/backend/content_calendar.db"),
        brand_voice_rules_path=str(base_path / "data/brand_voice_rules.json"),
        platform_optimization_path=str(base_path / "data/platform_optimization_rules.json"),
        learning_config_path=str(base_path / "data/performance_feedback/learning_config.json"),
        learning_data_path=str(base_path / "data/performance_feedback")
    )


def cmd_status(args):
    """Show learning system status."""
    print("🔄 GoedUitje Learning System Status")
    print("=" * 50)

    coordinator = setup_learning_coordinator()
    status = coordinator.get_learning_status()

    print(f"Running: {'✅ Yes' if status['is_running'] else '❌ No'}")
    print(f"Total Cycles: {status['total_cycles_completed']}")
    print(f"Last Cycle: {status['last_cycle_time'] or 'Never'}")

    print("\n📊 Performance Tracker Status:")
    perf_status = status['performance_tracker_status']
    print(f"  Feedback Records: {perf_status['total_feedback_records']}")
    print(f"  Learning Areas: {perf_status['learning_areas']}")

    print("\n🔧 Model Refinement Status:")
    refine_status = status['model_refinement_status']
    print(f"  Total Refinements: {refine_status['total_refinements']}")
    print(f"  Brand Adjustments: {refine_status['total_brand_adjustments']}")

    recent_summary = status.get('recent_cycle_performance', {})
    if recent_summary.get('recent_cycles_count', 0) > 0:
        print(f"\n📈 Recent Performance (last 5 cycles):")
        print(f"  Avg Improvement: {recent_summary['average_performance_improvement']:.3f}")
        print(f"  Avg Confidence: {recent_summary['average_confidence']:.3f}")
        print(f"  Total Refinements: {recent_summary['total_refinements']}")


def cmd_run_cycle(args):
    """Run a single learning cycle."""
    print("🚀 Running Learning Cycle")
    print("=" * 50)

    coordinator = setup_learning_coordinator()

    # Check if cycle should be triggered
    should_trigger, reason = coordinator.should_trigger_learning_cycle()
    print(f"Trigger Check: {reason}")

    if not should_trigger and not args.force:
        print("❌ Learning cycle not triggered. Use --force to run anyway.")
        return

    print("⏳ Starting learning cycle...")
    cycle_report = coordinator.run_learning_cycle()

    print("✅ Learning Cycle Completed!")
    print(f"Cycle ID: {cycle_report.cycle_id}")
    print(f"Data Points: {cycle_report.data_points_processed}")
    print(f"Refinements: {cycle_report.refinements_applied}")
    print(f"Brand Adjustments: {cycle_report.brand_voice_adjustments}")
    print(f"Performance Improvement: {cycle_report.performance_improvement:.3f}")
    print(f"Confidence: {cycle_report.confidence_score:.3f}")

    if cycle_report.next_cycle_recommendations:
        print("\n💡 Recommendations for next cycle:")
        for i, rec in enumerate(cycle_report.next_cycle_recommendations, 1):
            print(f"  {i}. {rec}")


def cmd_start_continuous(args):
    """Start continuous learning loop."""
    print("🔄 Starting Continuous Learning Loop")
    print("=" * 50)
    print("Press Ctrl+C to stop")

    coordinator = setup_learning_coordinator()

    try:
        coordinator.start_continuous_learning()
    except KeyboardInterrupt:
        print("\n🛑 Learning loop stopped by user")
        coordinator.stop_continuous_learning()


def cmd_report(args):
    """Generate learning system report."""
    print(f"📊 Learning System Report (Last {args.days} days)")
    print("=" * 60)

    coordinator = setup_learning_coordinator()
    report = coordinator.generate_learning_report(days_back=args.days)

    cycles = report['learning_cycles']
    print(f"Learning Cycles: {cycles['total_cycles']}")
    print(f"Data Points Processed: {cycles['total_data_points']}")
    print(f"Refinements Applied: {cycles['total_refinements']}")
    print(f"Brand Adjustments: {cycles['total_brand_adjustments']}")
    print(f"Avg Performance Improvement: {cycles['average_performance_improvement']:.3f}")
    print(f"Avg Confidence: {cycles['average_confidence']:.3f}")

    if report.get('recommendations_summary'):
        rec_summary = report['recommendations_summary']
        print(f"\n💡 Recommendations Summary:")
        print(f"  Total: {rec_summary['total_recommendations']}")
        print(f"  Unique Types: {rec_summary['unique_recommendation_types']}")

        if rec_summary.get('most_common_recommendations'):
            print("  Most Common:")
            for rec, count in rec_summary['most_common_recommendations'][:3]:
                print(f"    • {rec} ({count}x)")

    if report.get('performance_trends'):
        trends = report['performance_trends']
        if 'improvement_trend' in trends:
            print(f"\n📈 Performance Trends:")
            print(f"  Improvement: {trends['improvement_trend']}")
            print(f"  Confidence: {trends['confidence_trend']}")

    if args.save:
        report_file = f"learning_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        print(f"\n💾 Report saved to: {report_file}")


def cmd_analyze_performance(args):
    """Analyze recent performance data."""
    print(f"🔍 Performance Analysis (Last {args.days} days)")
    print("=" * 50)

    base_path = Path(__file__).parent.parent
    tracker = PerformanceTracker(
        database_path=str(base_path.parent / "content-calendar/backend/content_calendar.db"),
        feedback_data_path=str(base_path / "data/performance_feedback")
    )

    print("⏳ Analyzing performance data...")
    analysis = tracker.run_performance_analysis(days_back=args.days)

    if 'error' in analysis:
        print(f"❌ Error: {analysis['error']}")
        return

    summary = analysis['analysis_summary']
    accuracy = analysis.get('accuracy_analysis', {}).get('overall', {})

    print("📊 Analysis Summary:")
    print(f"  Data Points: {summary['data_points_analyzed']}")
    print(f"  Feedback Records: {summary['new_feedback_records']}")
    print(f"  Learning Areas: {summary['learning_areas_tracked']}")
    print(f"  Recommendations: {summary['recommendations_generated']}")

    if accuracy:
        print(f"\n🎯 Overall Accuracy:")
        print(f"  Mean Absolute Error: {accuracy.get('mae', 0):.3f}")
        print(f"  Mean Absolute % Error: {accuracy.get('mape', 0):.1f}%")
        print(f"  Correlation (Pearson): {accuracy.get('correlation_pearson', 0):.3f}")
        print(f"  Sample Size: {accuracy.get('sample_size', 0)}")

    # Platform breakdown
    platform_accuracy = analysis.get('accuracy_analysis', {}).get('by_platform', {})
    if platform_accuracy:
        print(f"\n📱 Platform Performance:")
        for platform, metrics in platform_accuracy.items():
            print(f"  {platform}:")
            print(f"    Correlation: {metrics.get('correlation', 0):.3f}")
            print(f"    MAPE: {metrics.get('mape', 0):.1f}%")
            print(f"    Samples: {metrics.get('sample_size', 0)}")

    # Recommendations
    recommendations = analysis.get('recommendations', [])
    if recommendations:
        print(f"\n💡 Recommendations:")
        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. [{rec['priority'].upper()}] {rec['action']}")

    if args.save:
        analysis_file = f"performance_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(analysis_file, 'w') as f:
            json.dump(analysis, f, indent=2, default=str)
        print(f"\n💾 Analysis saved to: {analysis_file}")


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="GoedUitje Learning System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s status                     # Show system status
  %(prog)s run-cycle --force          # Force run a learning cycle
  %(prog)s start-continuous           # Start continuous learning
  %(prog)s report --days 30 --save    # Generate 30-day report and save
  %(prog)s analyze-performance --days 7  # Analyze last 7 days
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Status command
    status_parser = subparsers.add_parser('status', help='Show learning system status')
    status_parser.set_defaults(func=cmd_status)

    # Run cycle command
    cycle_parser = subparsers.add_parser('run-cycle', help='Run a single learning cycle')
    cycle_parser.add_argument('--force', action='store_true', help='Force run even if not triggered')
    cycle_parser.set_defaults(func=cmd_run_cycle)

    # Start continuous command
    continuous_parser = subparsers.add_parser('start-continuous', help='Start continuous learning loop')
    continuous_parser.set_defaults(func=cmd_start_continuous)

    # Report command
    report_parser = subparsers.add_parser('report', help='Generate learning system report')
    report_parser.add_argument('--days', type=int, default=30, help='Days to include in report')
    report_parser.add_argument('--save', action='store_true', help='Save report to file')
    report_parser.set_defaults(func=cmd_report)

    # Analyze performance command
    analyze_parser = subparsers.add_parser('analyze-performance', help='Analyze recent performance')
    analyze_parser.add_argument('--days', type=int, default=7, help='Days to analyze')
    analyze_parser.add_argument('--save', action='store_true', help='Save analysis to file')
    analyze_parser.set_defaults(func=cmd_analyze_performance)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    try:
        args.func(args)
    except Exception as e:
        print(f"❌ Error: {e}")
        if hasattr(args, 'debug') and args.debug:
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()