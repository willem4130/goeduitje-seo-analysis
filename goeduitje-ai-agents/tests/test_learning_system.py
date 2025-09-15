#!/usr/bin/env python3
"""
Test suite for the Content Performance Feedback Loop and Learning System

Tests the complete integration of performance tracking, model refinement,
and continuous learning components.
"""

import unittest
import json
import tempfile
import sqlite3
import os
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from agents.performance_tracker import PerformanceTracker, PerformanceFeedback
from agents.model_refinement import ModelRefinementAgent
from agents.learning_loop import LearningLoopCoordinator


class TestLearningSystem(unittest.TestCase):
    """Test cases for the learning system components."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.test_db = os.path.join(self.test_dir, "test_db.db")
        self.test_brand_voice = os.path.join(self.test_dir, "brand_voice.json")
        self.test_platform_opt = os.path.join(self.test_dir, "platform_opt.json")
        self.test_learning_config = os.path.join(self.test_dir, "learning_config.json")

        # Create test database with schema
        self._create_test_database()
        self._create_test_files()

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.test_dir)

    def _create_test_database(self):
        """Create test database with required schema."""
        conn = sqlite3.connect(self.test_db)
        cursor = conn.cursor()

        # Create required tables (simplified version)
        cursor.execute("""
            CREATE TABLE social_posts (
                id INTEGER PRIMARY KEY,
                content TEXT,
                platform VARCHAR(20),
                category VARCHAR(100),
                predicted_score FLOAT,
                actual_score FLOAT,
                post_type VARCHAR(20),
                created_at DATETIME,
                updated_at DATETIME
            )
        """)

        cursor.execute("""
            CREATE TABLE engagement_metrics (
                id INTEGER PRIMARY KEY,
                post_id INTEGER,
                platform VARCHAR(20),
                likes INTEGER,
                comments INTEGER,
                shares INTEGER,
                views INTEGER,
                engagement_score FLOAT,
                reach_score FLOAT,
                virality_score FLOAT,
                recorded_at DATETIME,
                post_published_at DATETIME,
                FOREIGN KEY(post_id) REFERENCES social_posts(id)
            )
        """)

        # Add sample data with recent dates
        now = datetime.now()
        sample_posts = [
            (1, "Test post 1", "instagram", "workshop_announcements", 7.5, 8.2, "announcement", (now - timedelta(days=1)).isoformat(), (now - timedelta(days=1)).isoformat()),
            (2, "Test post 2", "facebook", "recipe_sharing", 6.0, 5.5, "recipe", (now - timedelta(days=2)).isoformat(), (now - timedelta(days=2)).isoformat()),
            (3, "Test post 3", "instagram", "community_highlights", 8.0, 9.1, "highlight", (now - timedelta(days=3)).isoformat(), (now - timedelta(days=3)).isoformat()),
            (4, "Test post 4", "linkedin", "cultural_food_education", 5.5, 6.8, "education", (now - timedelta(days=4)).isoformat(), (now - timedelta(days=4)).isoformat())
        ]

        cursor.executemany("""
            INSERT INTO social_posts (id, content, platform, category, predicted_score, actual_score, post_type, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_posts)

        # Add engagement metrics with recent dates
        engagement_data = [
            (1, 1, "instagram", 95, 12, 5, 250, 8.2, 7.8, 6.5, (now - timedelta(days=1, hours=-2)).isoformat(), (now - timedelta(days=1)).isoformat()),
            (2, 2, "facebook", 45, 8, 3, 180, 5.5, 5.2, 4.1, (now - timedelta(days=2, hours=-2)).isoformat(), (now - timedelta(days=2)).isoformat()),
            (3, 3, "instagram", 120, 18, 8, 320, 9.1, 8.9, 7.8, (now - timedelta(days=3, hours=-2)).isoformat(), (now - timedelta(days=3)).isoformat()),
            (4, 4, "linkedin", 75, 15, 4, 200, 6.8, 6.2, 5.5, (now - timedelta(days=4, hours=-2)).isoformat(), (now - timedelta(days=4)).isoformat())
        ]

        cursor.executemany("""
            INSERT INTO engagement_metrics (id, post_id, platform, likes, comments, shares, views, engagement_score, reach_score, virality_score, recorded_at, post_published_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, engagement_data)

        conn.commit()
        conn.close()

    def _create_test_files(self):
        """Create test configuration files."""
        # Brand voice rules
        brand_voice_rules = {
            "cultural_authenticity": {
                "dutch_cultural_context": {
                    "weight": 1.2,
                    "context": "Dutch food culture integration"
                },
                "instagram": {
                    "weight": 1.1,
                    "cultural_weight": 1.0,
                    "authenticity_threshold": 0.7
                },
                "facebook": {
                    "weight": 1.0,
                    "cultural_weight": 1.1,
                    "authenticity_threshold": 0.6
                }
            }
        }

        with open(self.test_brand_voice, 'w') as f:
            json.dump(brand_voice_rules, f, indent=2)

        # Platform optimization rules
        platform_rules = {
            "instagram": {
                "likes_weight": 1.2,
                "comments_weight": 2.0,
                "shares_weight": 3.0,
                "optimal_times": ["09:00", "18:00", "21:00"]
            },
            "facebook": {
                "likes_weight": 1.0,
                "comments_weight": 1.8,
                "shares_weight": 2.5,
                "optimal_times": ["12:00", "15:00", "19:00"]
            }
        }

        with open(self.test_platform_opt, 'w') as f:
            json.dump(platform_rules, f, indent=2)

        # Learning configuration
        learning_config = {
            "learning_parameters": {
                "feedback_collection_interval_hours": 1,  # Short interval for testing
                "minimum_samples_for_refinement": 3,
                "accuracy_threshold": 0.15,
                "confidence_threshold": 0.7,
                "learning_rate": 0.1,
                "performance_window_days": 7
            }
        }

        with open(self.test_learning_config, 'w') as f:
            json.dump(learning_config, f, indent=2)

    def test_performance_tracker_initialization(self):
        """Test performance tracker initialization."""
        tracker = PerformanceTracker(
            database_path=self.test_db,
            feedback_data_path=self.test_dir
        )

        self.assertEqual(tracker.db_path, self.test_db)
        self.assertEqual(tracker.accuracy_threshold, 0.15)
        self.assertEqual(tracker.min_sample_size, 10)

    def test_performance_data_collection(self):
        """Test performance data collection from database."""
        tracker = PerformanceTracker(
            database_path=self.test_db,
            feedback_data_path=self.test_dir
        )

        data = tracker.collect_performance_data(days_back=30)
        self.assertFalse(data.empty)
        self.assertEqual(len(data), 4)  # Should match our sample data

        # Verify data structure
        expected_columns = ['id', 'content', 'platform', 'content_pillar', 'predicted_score', 'actual_score']
        for col in expected_columns:
            self.assertIn(col, data.columns)

    def test_prediction_accuracy_analysis(self):
        """Test prediction accuracy analysis."""
        tracker = PerformanceTracker(
            database_path=self.test_db,
            feedback_data_path=self.test_dir
        )

        data = tracker.collect_performance_data(days_back=30)
        analysis = tracker.analyze_prediction_accuracy(data)

        self.assertIn('overall', analysis)
        self.assertIn('by_platform', analysis)
        self.assertIn('by_content_pillar', analysis)

        # Check overall metrics
        overall = analysis['overall']
        self.assertIn('mae', overall)
        self.assertIn('mape', overall)
        self.assertIn('correlation_pearson', overall)
        self.assertEqual(overall['sample_size'], 4)

    def test_feedback_record_generation(self):
        """Test generation of structured feedback records."""
        tracker = PerformanceTracker(
            database_path=self.test_db,
            feedback_data_path=self.test_dir
        )

        data = tracker.collect_performance_data(days_back=30)
        feedback_records = tracker.generate_feedback_records(data)

        self.assertEqual(len(feedback_records), 4)

        # Check feedback record structure
        for feedback in feedback_records:
            self.assertIsInstance(feedback, PerformanceFeedback)
            self.assertIn(feedback.performance_category, ['accurate', 'overperformed', 'underperformed'])
            self.assertGreaterEqual(feedback.accuracy_error, 0)

    def test_model_refinement_initialization(self):
        """Test model refinement agent initialization."""
        tracker = PerformanceTracker(
            database_path=self.test_db,
            feedback_data_path=self.test_dir
        )

        refinement_agent = ModelRefinementAgent(
            brand_voice_rules_path=self.test_brand_voice,
            platform_optimization_path=self.test_platform_opt,
            performance_tracker=tracker,
            refinement_data_path=self.test_dir
        )

        self.assertIsNotNone(refinement_agent.brand_voice_rules)
        self.assertIsNotNone(refinement_agent.platform_optimization_rules)
        self.assertEqual(refinement_agent.learning_rate, 0.1)

    def test_pattern_performance_analysis(self):
        """Test pattern performance analysis."""
        tracker = PerformanceTracker(
            database_path=self.test_db,
            feedback_data_path=self.test_dir
        )

        refinement_agent = ModelRefinementAgent(
            brand_voice_rules_path=self.test_brand_voice,
            platform_optimization_path=self.test_platform_opt,
            performance_tracker=tracker,
            refinement_data_path=self.test_dir
        )

        # Generate feedback records
        data = tracker.collect_performance_data(days_back=30)
        feedback_records = tracker.generate_feedback_records(data)

        # Analyze patterns
        pattern_analysis = refinement_agent.analyze_pattern_performance(feedback_records)

        self.assertIsInstance(pattern_analysis, dict)
        # Should have analysis for different platform_contentpillar combinations

    def test_learning_loop_coordinator(self):
        """Test learning loop coordinator functionality."""
        coordinator = LearningLoopCoordinator(
            database_path=self.test_db,
            brand_voice_rules_path=self.test_brand_voice,
            platform_optimization_path=self.test_platform_opt,
            learning_config_path=self.test_learning_config,
            learning_data_path=self.test_dir
        )

        self.assertFalse(coordinator.is_running)
        self.assertEqual(len(coordinator.learning_cycles), 0)

        # Test trigger conditions
        should_trigger, reason = coordinator.should_trigger_learning_cycle()
        self.assertTrue(should_trigger)
        self.assertEqual(reason, "Initial learning cycle")

    def test_complete_learning_cycle(self):
        """Test a complete learning cycle execution."""
        coordinator = LearningLoopCoordinator(
            database_path=self.test_db,
            brand_voice_rules_path=self.test_brand_voice,
            platform_optimization_path=self.test_platform_opt,
            learning_config_path=self.test_learning_config,
            learning_data_path=self.test_dir
        )

        # Run a learning cycle
        cycle_report = coordinator.run_learning_cycle()

        self.assertIsNotNone(cycle_report)
        self.assertGreater(cycle_report.data_points_processed, 0)
        self.assertIsNotNone(cycle_report.cycle_id)
        self.assertIsInstance(cycle_report.confidence_score, float)
        self.assertIsInstance(cycle_report.performance_improvement, float)

        # Verify cycle was recorded
        self.assertEqual(len(coordinator.learning_cycles), 1)

    def test_system_status_reporting(self):
        """Test system status and reporting functionality."""
        coordinator = LearningLoopCoordinator(
            database_path=self.test_db,
            brand_voice_rules_path=self.test_brand_voice,
            platform_optimization_path=self.test_platform_opt,
            learning_config_path=self.test_learning_config,
            learning_data_path=self.test_dir
        )

        # Get initial status
        status = coordinator.get_learning_status()
        self.assertIn('is_running', status)
        self.assertIn('total_cycles_completed', status)
        self.assertIn('performance_tracker_status', status)
        self.assertIn('model_refinement_status', status)

        # Run a cycle and check updated status
        coordinator.run_learning_cycle()
        updated_status = coordinator.get_learning_status()
        self.assertEqual(updated_status['total_cycles_completed'], 1)

    def test_learning_report_generation(self):
        """Test comprehensive learning report generation."""
        coordinator = LearningLoopCoordinator(
            database_path=self.test_db,
            brand_voice_rules_path=self.test_brand_voice,
            platform_optimization_path=self.test_platform_opt,
            learning_config_path=self.test_learning_config,
            learning_data_path=self.test_dir
        )

        # Run a cycle to have data for the report
        coordinator.run_learning_cycle()

        # Generate report
        report = coordinator.generate_learning_report(days_back=7)

        self.assertIn('learning_cycles', report)
        self.assertIn('system_status', report)
        self.assertIn('report_period', report)

        cycles = report['learning_cycles']
        self.assertEqual(cycles['total_cycles'], 1)
        self.assertGreater(cycles['total_data_points'], 0)

    def test_error_handling(self):
        """Test error handling in learning system."""
        # Test with invalid database path
        invalid_coordinator = LearningLoopCoordinator(
            database_path="/invalid/path/db.db",
            brand_voice_rules_path=self.test_brand_voice,
            platform_optimization_path=self.test_platform_opt,
            learning_config_path=self.test_learning_config,
            learning_data_path=self.test_dir
        )

        # Should handle the error gracefully
        cycle_report = invalid_coordinator.run_learning_cycle()
        self.assertEqual(cycle_report.data_points_processed, 0)
        self.assertIn("No performance data available", cycle_report.next_cycle_recommendations[0])


class TestPerformanceFeedback(unittest.TestCase):
    """Test cases for PerformanceFeedback data structure."""

    def test_performance_feedback_creation(self):
        """Test creation and serialization of PerformanceFeedback."""
        feedback = PerformanceFeedback(
            content_id="test_123",
            predicted_score=7.5,
            actual_score=8.2,
            platform="instagram",
            content_pillar="workshop_announcements",
            accuracy_error=0.7,
            performance_category="underperformed",
            timestamp=datetime.now()
        )

        self.assertEqual(feedback.content_id, "test_123")
        self.assertEqual(feedback.predicted_score, 7.5)
        self.assertEqual(feedback.actual_score, 8.2)
        self.assertEqual(feedback.performance_category, "underperformed")

        # Test serialization
        feedback_dict = feedback.to_dict()
        self.assertIsInstance(feedback_dict, dict)
        self.assertIn('content_id', feedback_dict)
        self.assertIn('accuracy_error', feedback_dict)


if __name__ == "__main__":
    # Run tests
    unittest.main(verbosity=2)