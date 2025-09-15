#!/usr/bin/env python3
"""
Demo Script for GoedUitje Content Performance Feedback Loop and Learning System

Demonstrates the complete learning system functionality including:
- Performance tracking and analysis
- Model refinement based on feedback
- Brand voice tuning
- Continuous learning loop operation

Usage:
    python demo_learning_system.py
"""

import json
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
from typing import Dict, List, Any
import logging

from agents.performance_tracker import PerformanceTracker
from agents.model_refinement import ModelRefinementAgent
from agents.learning_loop import LearningLoopCoordinator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LearningSystemDemo:
    """Demonstrates the complete learning system functionality."""

    def __init__(self):
        """Initialize the demo with proper paths."""
        self.base_path = Path(__file__).parent
        self.database_path = str(self.base_path.parent / "content-calendar/backend/content_calendar.db")
        self.brand_voice_path = str(self.base_path / "data/brand_voice_rules.json")
        self.platform_optimization_path = str(self.base_path / "data/platform_optimization_rules.json")
        self.learning_config_path = str(self.base_path / "data/performance_feedback/learning_config.json")
        self.learning_data_path = str(self.base_path / "data/performance_feedback")

        # Verify paths exist
        self._verify_paths()

    def _verify_paths(self):
        """Verify that required paths exist."""
        paths_to_check = [
            (self.database_path, "Content calendar database"),
            (self.brand_voice_path, "Brand voice rules"),
            (self.platform_optimization_path, "Platform optimization rules"),
            (self.learning_config_path, "Learning configuration")
        ]

        for path, description in paths_to_check:
            if not Path(path).exists():
                logger.warning(f"{description} not found at {path}")

    def create_sample_performance_data(self):
        """Create sample performance data for demo purposes."""
        logger.info("Creating sample performance data for demonstration")

        try:
            conn = sqlite3.connect(self.database_path)
            cursor = conn.cursor()

            # Check if we already have recent data
            cursor.execute("""
                SELECT COUNT(*) FROM social_posts
                WHERE predicted_score IS NOT NULL
                AND actual_score IS NOT NULL
                AND created_at >= datetime('now', '-7 days')
            """)
            count = cursor.fetchone()[0]

            if count >= 20:
                logger.info(f"Found {count} recent performance records - using existing data")
                conn.close()
                return

            logger.info("Generating sample performance data...")

            # Create sample posts with predicted vs actual scores
            sample_posts = [
                {
                    'content': 'Nieuwe Libanese mezze workshop! Kom leren hoe je authentieke hummus, tabbouleh en baba ganoush maakt. 🥙✨ #LibaneesKoken #Workshop #GoedUitje',
                    'platform': 'instagram',
                    'category': 'workshop_announcements',
                    'predicted_score': 8.5,
                    'actual_score': 9.2,
                    'post_type': 'workshop_announcement'
                },
                {
                    'content': 'Het geheim van perfecte falafel? De juiste kruiden en veel geduld! Morgen leer je het in onze workshop. 🌿',
                    'platform': 'facebook',
                    'category': 'recipe_sharing',
                    'predicted_score': 7.2,
                    'actual_score': 6.8,
                    'post_type': 'educational'
                },
                {
                    'content': 'Dankjewel Maria voor deze prachtige feedback over onze Marokkaanse kookworkshop! 🌟 #Klantervaring #Dankbaar',
                    'platform': 'instagram',
                    'category': 'community_highlights',
                    'predicted_score': 6.5,
                    'actual_score': 8.9,
                    'post_type': 'testimonial'
                },
                {
                    'content': 'Wist je dat za\'atar niet alleen lekker is, maar ook vol antiox idanten zit? Leer meer over deze speciale kruidenmix in onze workshop!',
                    'platform': 'linkedin',
                    'category': 'cultural_food_education',
                    'predicted_score': 5.8,
                    'actual_score': 6.1,
                    'post_type': 'educational'
                },
                {
                    'content': 'Deze week in de spotlight: Chef Yasmin\'s geheime recept voor Syrische kibbeh! 🥘 Reserveer je plek nu.',
                    'platform': 'facebook',
                    'category': 'workshop_announcements',
                    'predicted_score': 7.8,
                    'actual_score': 7.1,
                    'post_type': 'chef_feature'
                },
                {
                    'content': 'Van onze cursisten: "De beste Turkse börek die ik ooit heb gemaakt!" Wat een compliment! 😊 #StudentSuccess',
                    'platform': 'instagram',
                    'category': 'community_highlights',
                    'predicted_score': 6.0,
                    'actual_score': 7.8,
                    'post_type': 'testimonial'
                },
                {
                    'content': 'Vandaag maken we verse pasta met een mediterrane twist. De geur van basilicum en knoflook vult de keuken! 🍝',
                    'platform': 'facebook',
                    'category': 'recipe_sharing',
                    'predicted_score': 7.5,
                    'actual_score': 8.3,
                    'post_type': 'behind_scenes'
                },
                {
                    'content': 'Professional development tip: Expand your culinary network by learning traditional cooking techniques. Our workshops offer authentic cultural experiences.',
                    'platform': 'linkedin',
                    'category': 'cultural_food_education',
                    'predicted_score': 4.2,
                    'actual_score': 5.9,
                    'post_type': 'professional'
                }
            ]

            # Add temporal variation for more realistic data
            base_date = datetime.now() - timedelta(days=30)

            for i, post_data in enumerate(sample_posts * 3):  # Triple the data for more samples
                post_date = base_date + timedelta(days=i, hours=np.random.randint(0, 24))

                # Add some realistic variation to scores
                variation = np.random.normal(0, 0.3)
                predicted_score = max(0, post_data['predicted_score'] + variation)
                actual_score = max(0, post_data['actual_score'] + variation)

                cursor.execute("""
                    INSERT INTO social_posts (
                        content, platform, category, predicted_score, actual_score,
                        post_type, scheduled_date, status, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, 'published', ?, ?)
                """, (
                    post_data['content'],
                    post_data['platform'],
                    post_data['category'],
                    predicted_score,
                    actual_score,
                    post_data['post_type'],
                    post_date,
                    post_date,
                    post_date
                ))

                # Add corresponding engagement metrics
                post_id = cursor.lastrowid

                # Generate realistic engagement metrics based on actual score
                likes = int(actual_score * 12 + np.random.randint(0, 10))
                comments = int(actual_score * 2 + np.random.randint(0, 5))
                shares = int(actual_score * 1.5 + np.random.randint(0, 3))
                views = int(actual_score * 25 + np.random.randint(0, 50))

                cursor.execute("""
                    INSERT INTO engagement_metrics (
                        post_id, platform, likes, comments, shares, views,
                        engagement_score, reach_score, virality_score,
                        recorded_at, post_published_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    post_id,
                    post_data['platform'],
                    likes,
                    comments,
                    shares,
                    views,
                    actual_score,
                    actual_score * 0.8,
                    actual_score * 0.6,
                    post_date + timedelta(hours=2),
                    post_date
                ))

            conn.commit()
            conn.close()

            logger.info(f"Created {len(sample_posts) * 3} sample performance records")

        except Exception as e:
            logger.error(f"Error creating sample data: {e}")

    def demo_performance_tracking(self):
        """Demonstrate performance tracking functionality."""
        print("\n" + "="*60)
        print("🔍 DEMO: Performance Tracking")
        print("="*60)

        tracker = PerformanceTracker(
            database_path=self.database_path,
            feedback_data_path=self.learning_data_path
        )

        # Run performance analysis
        print("⏳ Running performance analysis...")
        results = tracker.run_performance_analysis(days_back=30)

        if 'error' in results:
            print(f"❌ Error: {results['error']}")
            return None

        # Display results
        summary = results['analysis_summary']
        accuracy = results.get('accuracy_analysis', {}).get('overall', {})

        print(f"\n📊 Analysis Summary:")
        print(f"   Data Points Analyzed: {summary['data_points_analyzed']}")
        print(f"   New Feedback Records: {summary['new_feedback_records']}")
        print(f"   Learning Areas: {summary['learning_areas_tracked']}")
        print(f"   Recommendations: {summary['recommendations_generated']}")

        if accuracy:
            print(f"\n🎯 Overall Accuracy:")
            print(f"   Mean Absolute Error: {accuracy.get('mae', 0):.3f}")
            print(f"   Mean Absolute % Error: {accuracy.get('mape', 0):.1f}%")
            print(f"   Correlation (Pearson): {accuracy.get('correlation_pearson', 0):.3f}")
            print(f"   Sample Size: {accuracy.get('sample_size', 0)}")

        # Platform breakdown
        platform_accuracy = results.get('accuracy_analysis', {}).get('by_platform', {})
        if platform_accuracy:
            print(f"\n📱 Platform Performance:")
            for platform, metrics in platform_accuracy.items():
                print(f"   {platform.capitalize()}:")
                print(f"     Correlation: {metrics.get('correlation', 0):.3f}")
                print(f"     MAPE: {metrics.get('mape', 0):.1f}%")
                print(f"     Samples: {metrics.get('sample_size', 0)}")

        # Show recommendations
        recommendations = results.get('recommendations', [])
        if recommendations:
            print(f"\n💡 Generated Recommendations:")
            for i, rec in enumerate(recommendations[:3], 1):
                print(f"   {i}. [{rec['priority'].upper()}] {rec['action']}")

        return tracker

    def demo_model_refinement(self, performance_tracker):
        """Demonstrate model refinement functionality."""
        print("\n" + "="*60)
        print("🔧 DEMO: Model Refinement")
        print("="*60)

        refinement_agent = ModelRefinementAgent(
            brand_voice_rules_path=self.brand_voice_path,
            platform_optimization_path=self.platform_optimization_path,
            performance_tracker=performance_tracker,
            refinement_data_path=self.learning_data_path
        )

        print("⏳ Running model refinement...")
        results = refinement_agent.run_model_refinement()

        if 'error' in results:
            print(f"❌ Error: {results['error']}")
            return None

        # Display results
        summary = results['refinement_summary']
        print(f"\n🔧 Refinement Summary:")
        print(f"   Feedback Records Analyzed: {summary['feedback_records_analyzed']}")
        print(f"   Pattern Areas Analyzed: {summary['pattern_areas_analyzed']}")
        print(f"   Weight Refinements: {summary['weight_refinements']}")
        print(f"   Brand Voice Adjustments: {summary['brand_voice_adjustments']}")
        print(f"   Cultural Optimizations: {summary['cultural_optimizations']}")

        # Show pattern analysis results
        pattern_analysis = results.get('pattern_analysis', {})
        if pattern_analysis:
            print(f"\n📊 Pattern Analysis:")
            for area, analysis in list(pattern_analysis.items())[:3]:
                print(f"   {area}:")
                print(f"     Accuracy Rate: {analysis['accuracy_rate']:.1%}")
                print(f"     Needs Refinement: {'Yes' if analysis['needs_refinement'] else 'No'}")
                print(f"     Sample Size: {analysis['sample_size']}")

        # Show applied refinements
        applied = results.get('refinements_applied', {})
        if applied.get('refinements_applied', 0) > 0 or applied.get('brand_adjustments_applied', 0) > 0:
            print(f"\n✅ Applied Changes:")
            print(f"   Refinements Applied: {applied['refinements_applied']}")
            print(f"   Brand Adjustments Applied: {applied['brand_adjustments_applied']}")
            print(f"   Files Updated: {len(applied.get('files_updated', []))}")

        return refinement_agent

    def demo_learning_loop(self):
        """Demonstrate the complete learning loop."""
        print("\n" + "="*60)
        print("🔄 DEMO: Complete Learning Loop")
        print("="*60)

        coordinator = LearningLoopCoordinator(
            database_path=self.database_path,
            brand_voice_rules_path=self.brand_voice_path,
            platform_optimization_path=self.platform_optimization_path,
            learning_config_path=self.learning_config_path,
            learning_data_path=self.learning_data_path
        )

        # Check trigger conditions
        should_trigger, reason = coordinator.should_trigger_learning_cycle()
        print(f"⚡ Trigger Check: {reason}")

        # Run a learning cycle
        print("⏳ Running complete learning cycle...")
        cycle_report = coordinator.run_learning_cycle()

        print(f"\n✅ Learning Cycle Completed!")
        print(f"   Cycle ID: {cycle_report.cycle_id}")
        print(f"   Data Points Processed: {cycle_report.data_points_processed}")
        print(f"   Refinements Applied: {cycle_report.refinements_applied}")
        print(f"   Brand Voice Adjustments: {cycle_report.brand_voice_adjustments}")
        print(f"   Cultural Optimizations: {cycle_report.cultural_optimizations}")
        print(f"   Performance Improvement: {cycle_report.performance_improvement:.3f}")
        print(f"   Confidence Score: {cycle_report.confidence_score:.3f}")
        print(f"   Duration: {(cycle_report.end_time - cycle_report.start_time).total_seconds():.1f} seconds")

        if cycle_report.next_cycle_recommendations:
            print(f"\n💡 Next Cycle Recommendations:")
            for i, rec in enumerate(cycle_report.next_cycle_recommendations, 1):
                print(f"   {i}. {rec}")

        return coordinator

    def demo_system_status_and_reporting(self, coordinator):
        """Demonstrate system status and reporting."""
        print("\n" + "="*60)
        print("📊 DEMO: System Status & Reporting")
        print("="*60)

        # Get system status
        print("⏳ Generating system status...")
        status = coordinator.get_learning_status()

        print(f"\n🔄 System Status:")
        print(f"   Running: {'Yes' if status['is_running'] else 'No'}")
        print(f"   Total Cycles: {status['total_cycles_completed']}")
        print(f"   Last Cycle: {status['last_cycle_time'] or 'Never'}")

        perf_status = status['performance_tracker_status']
        print(f"\n📊 Performance Tracker:")
        print(f"   Feedback Records: {perf_status['total_feedback_records']}")
        print(f"   Learning Areas: {perf_status['learning_areas']}")

        refine_status = status['model_refinement_status']
        print(f"\n🔧 Model Refinement:")
        print(f"   Total Refinements: {refine_status['total_refinements']}")
        print(f"   Brand Adjustments: {refine_status['total_brand_adjustments']}")

        # Generate comprehensive report
        print("\n⏳ Generating comprehensive report...")
        report = coordinator.generate_learning_report(days_back=30)

        cycles = report['learning_cycles']
        print(f"\n📈 30-Day Learning Report:")
        print(f"   Learning Cycles: {cycles['total_cycles']}")
        print(f"   Data Points Processed: {cycles['total_data_points']}")
        print(f"   Total Refinements: {cycles['total_refinements']}")
        print(f"   Total Brand Adjustments: {cycles['total_brand_adjustments']}")
        print(f"   Avg Performance Improvement: {cycles['average_performance_improvement']:.3f}")
        print(f"   Avg Confidence: {cycles['average_confidence']:.3f}")

        # Show recommendations summary
        if report.get('recommendations_summary'):
            rec_summary = report['recommendations_summary']
            print(f"\n💡 Recommendations Summary:")
            print(f"   Total Recommendations: {rec_summary['total_recommendations']}")
            print(f"   Unique Types: {rec_summary['unique_recommendation_types']}")

            if rec_summary.get('most_common_recommendations'):
                print("   Most Common:")
                for rec, count in rec_summary['most_common_recommendations'][:3]:
                    print(f"     • {rec} ({count}x)")

        # Performance trends
        if report.get('performance_trends') and 'improvement_trend' in report['performance_trends']:
            trends = report['performance_trends']
            print(f"\n📊 Performance Trends:")
            print(f"   Improvement Trend: {trends['improvement_trend']}")
            print(f"   Confidence Trend: {trends['confidence_trend']}")

    def run_complete_demo(self):
        """Run the complete learning system demonstration."""
        print("🚀 GoedUitje Content Performance Feedback Loop & Learning System Demo")
        print("=" * 80)
        print("This demo showcases the complete learning system functionality:")
        print("• Performance tracking and analysis")
        print("• Model refinement based on feedback")
        print("• Brand voice tuning")
        print("• Continuous learning loop operation")
        print("=" * 80)

        try:
            # Step 1: Create sample data
            print("\n📝 Step 1: Preparing sample performance data...")
            self.create_sample_performance_data()

            # Step 2: Demo performance tracking
            performance_tracker = self.demo_performance_tracking()
            if performance_tracker is None:
                print("❌ Performance tracking demo failed")
                return

            # Step 3: Demo model refinement
            model_refinement = self.demo_model_refinement(performance_tracker)
            if model_refinement is None:
                print("❌ Model refinement demo failed")
                return

            # Step 4: Demo complete learning loop
            learning_coordinator = self.demo_learning_loop()

            # Step 5: Demo system status and reporting
            self.demo_system_status_and_reporting(learning_coordinator)

            # Summary
            print("\n" + "="*60)
            print("✅ DEMO COMPLETED SUCCESSFULLY")
            print("="*60)
            print("The learning system is now operational and has:")
            print("• ✅ Analyzed content performance data")
            print("• ✅ Applied model refinements based on feedback")
            print("• ✅ Tuned brand voice rules for better cultural authenticity")
            print("• ✅ Completed a full learning cycle")
            print("• ✅ Generated performance reports and recommendations")
            print("\n🔄 The system will continue learning and improving automatically!")
            print("💡 Use the CLI tool to monitor and control the learning system:")
            print("   python cli_tools/learning_system_cli.py status")
            print("   python cli_tools/learning_system_cli.py run-cycle")
            print("   python cli_tools/learning_system_cli.py report --days 30")

        except Exception as e:
            logger.error(f"Demo failed with error: {e}")
            print(f"\n❌ Demo failed: {e}")
            import traceback
            traceback.print_exc()

    def quick_status_check(self):
        """Quick status check for existing system."""
        print("🔍 Quick System Status Check")
        print("=" * 40)

        try:
            coordinator = LearningLoopCoordinator(
                database_path=self.database_path,
                brand_voice_rules_path=self.brand_voice_path,
                platform_optimization_path=self.platform_optimization_path,
                learning_config_path=self.learning_config_path,
                learning_data_path=self.learning_data_path
            )

            status = coordinator.get_learning_status()
            print(f"✅ System initialized successfully")
            print(f"   Total learning cycles: {status['total_cycles_completed']}")
            print(f"   Last cycle: {status['last_cycle_time'] or 'Never'}")

            should_trigger, reason = coordinator.should_trigger_learning_cycle()
            print(f"   Should trigger cycle: {should_trigger} ({reason})")

        except Exception as e:
            print(f"❌ System check failed: {e}")


if __name__ == "__main__":
    import sys

    demo = LearningSystemDemo()

    if len(sys.argv) > 1 and sys.argv[1] == "status":
        demo.quick_status_check()
    else:
        demo.run_complete_demo()