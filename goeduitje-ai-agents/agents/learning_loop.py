"""
Learning Loop Coordinator for GoedUitje AI Pipeline

Orchestrates the complete content performance feedback loop and learning system.
Coordinates performance tracking, model refinement, and continuous improvement.

Implementation follows specifications in daddy_project.md lines 625-630
"""

import json
import schedule
import time
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import logging

from .performance_tracker import PerformanceTracker
from .model_refinement import ModelRefinementAgent
from .analysis_agent import AnalysisAgent
from .content_generation_agent import ContentGenerationAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class LearningCycleReport:
    """Report for a complete learning cycle."""
    cycle_id: str
    start_time: datetime
    end_time: datetime
    data_points_processed: int
    refinements_applied: int
    brand_voice_adjustments: int
    cultural_optimizations: int
    performance_improvement: float
    confidence_score: float
    next_cycle_recommendations: List[str]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


class LearningLoopCoordinator:
    """
    Orchestrates the complete content performance feedback loop and learning system.
    Coordinates performance tracking, model refinement, and continuous improvement.
    """

    def __init__(self,
                 database_path: str,
                 brand_voice_rules_path: str,
                 platform_optimization_path: str,
                 learning_config_path: str = None,
                 learning_data_path: str = None):
        """Initialize the Learning Loop Coordinator.

        Args:
            database_path: Path to the content calendar database
            brand_voice_rules_path: Path to brand voice rules JSON
            platform_optimization_path: Path to platform optimization rules JSON
            learning_config_path: Path to learning configuration
            learning_data_path: Path to store learning data
        """
        self.database_path = database_path
        self.learning_data_path = learning_data_path or "./data/performance_feedback"
        self.learning_dir = Path(self.learning_data_path)
        self.learning_dir.mkdir(parents=True, exist_ok=True)

        # Load learning configuration
        self.config = self._load_learning_config(learning_config_path)

        # Initialize agents
        self.performance_tracker = PerformanceTracker(
            database_path=database_path,
            feedback_data_path=self.learning_data_path
        )

        self.model_refinement = ModelRefinementAgent(
            brand_voice_rules_path=brand_voice_rules_path,
            platform_optimization_path=platform_optimization_path,
            performance_tracker=self.performance_tracker,
            refinement_data_path=self.learning_data_path
        )

        # Learning state
        self.learning_cycles: List[LearningCycleReport] = []
        self.is_running = False
        self.last_cycle_time = None

        # Load existing learning history
        self._load_learning_history()

    def _load_learning_config(self, config_path: str = None) -> Dict[str, Any]:
        """Load learning configuration from JSON file."""
        if config_path is None:
            config_path = self.learning_data_path + "/learning_config.json"

        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load learning config: {e}, using defaults")
            return {
                "learning_parameters": {
                    "feedback_collection_interval_hours": 24,
                    "minimum_samples_for_refinement": 10,
                    "accuracy_threshold": 0.15,
                    "confidence_threshold": 0.7,
                    "learning_rate": 0.1,
                    "performance_window_days": 30
                }
            }

    def _load_learning_history(self) -> None:
        """Load learning cycle history from storage."""
        history_file = self.learning_dir / "learning_cycles.json"
        if history_file.exists():
            try:
                with open(history_file, 'r') as f:
                    data = json.load(f)
                    self.learning_cycles = [
                        LearningCycleReport(**item) for item in data
                    ]
                    if self.learning_cycles:
                        self.last_cycle_time = max(cycle.end_time for cycle in self.learning_cycles)
                logger.info(f"Loaded {len(self.learning_cycles)} learning cycle records")
            except Exception as e:
                logger.error(f"Error loading learning history: {e}")

    def _save_learning_history(self) -> None:
        """Save learning cycle history to storage."""
        history_file = self.learning_dir / "learning_cycles.json"
        try:
            with open(history_file, 'w') as f:
                json.dump([cycle.to_dict() for cycle in self.learning_cycles], f,
                         indent=2, default=str)
            logger.info(f"Saved learning cycle history")
        except Exception as e:
            logger.error(f"Error saving learning history: {e}")

    def should_trigger_learning_cycle(self) -> Tuple[bool, str]:
        """Determine if a learning cycle should be triggered.

        Returns:
            Tuple of (should_trigger, reason)
        """
        config = self.config.get('learning_parameters', {})
        interval_hours = config.get('feedback_collection_interval_hours', 24)

        # Check time-based trigger
        if self.last_cycle_time is None:
            return True, "Initial learning cycle"

        if isinstance(self.last_cycle_time, str):
            self.last_cycle_time = datetime.fromisoformat(self.last_cycle_time)

        time_since_last = datetime.now() - self.last_cycle_time
        if time_since_last > timedelta(hours=interval_hours):
            return True, f"Scheduled interval ({interval_hours}h) reached"

        # Check data availability trigger
        performance_data = self.performance_tracker.collect_performance_data(days_back=7)
        if len(performance_data) >= config.get('minimum_samples_for_refinement', 10):
            return True, f"Sufficient new data available ({len(performance_data)} samples)"

        # Check performance decline trigger
        recent_accuracy = self._calculate_recent_accuracy()
        triggers = self.config.get('refinement_triggers', {})
        if recent_accuracy < triggers.get('correlation_minimum', 0.5):
            return True, f"Performance decline detected (accuracy: {recent_accuracy:.3f})"

        return False, "No trigger conditions met"

    def _calculate_recent_accuracy(self) -> float:
        """Calculate recent prediction accuracy."""
        try:
            performance_data = self.performance_tracker.collect_performance_data(days_back=7)
            if performance_data.empty:
                return 1.0  # Assume good performance if no recent data

            accuracy_analysis = self.performance_tracker.analyze_prediction_accuracy(performance_data)
            return accuracy_analysis.get('overall', {}).get('correlation_pearson', 1.0)
        except Exception as e:
            logger.error(f"Error calculating recent accuracy: {e}")
            return 1.0

    def run_learning_cycle(self) -> LearningCycleReport:
        """Run a complete learning cycle.

        Returns:
            Learning cycle report
        """
        cycle_id = f"cycle_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        start_time = datetime.now()

        logger.info(f"Starting learning cycle: {cycle_id}")

        try:
            # Step 1: Collect and analyze performance data
            logger.info("Step 1: Collecting performance data")
            performance_window = self.config.get('learning_parameters', {}).get('performance_window_days', 30)
            performance_analysis = self.performance_tracker.run_performance_analysis(
                days_back=performance_window
            )

            data_points_processed = performance_analysis.get('analysis_summary', {}).get('data_points_analyzed', 0)

            if data_points_processed == 0:
                logger.warning("No performance data available for learning cycle")
                return self._create_empty_cycle_report(cycle_id, start_time, "No performance data available")

            # Step 2: Run model refinement
            logger.info("Step 2: Running model refinement")
            refinement_results = self.model_refinement.run_model_refinement()

            refinements_applied = refinement_results.get('refinement_summary', {}).get('weight_refinements', 0)
            brand_voice_adjustments = refinement_results.get('refinement_summary', {}).get('brand_voice_adjustments', 0)
            cultural_optimizations = refinement_results.get('refinement_summary', {}).get('cultural_optimizations', 0)

            # Step 3: Calculate performance improvement
            logger.info("Step 3: Calculating performance improvement")
            performance_improvement = self._calculate_performance_improvement(performance_analysis, refinement_results)

            # Step 4: Generate next cycle recommendations
            logger.info("Step 4: Generating recommendations")
            recommendations = self._generate_next_cycle_recommendations(performance_analysis, refinement_results)

            # Step 5: Calculate confidence score
            confidence_score = self._calculate_cycle_confidence(performance_analysis, refinement_results)

            end_time = datetime.now()

            # Create cycle report
            cycle_report = LearningCycleReport(
                cycle_id=cycle_id,
                start_time=start_time,
                end_time=end_time,
                data_points_processed=data_points_processed,
                refinements_applied=refinements_applied,
                brand_voice_adjustments=brand_voice_adjustments,
                cultural_optimizations=cultural_optimizations,
                performance_improvement=performance_improvement,
                confidence_score=confidence_score,
                next_cycle_recommendations=recommendations
            )

            # Save cycle report
            self.learning_cycles.append(cycle_report)
            self.last_cycle_time = end_time
            self._save_learning_history()

            # Save detailed cycle data
            cycle_file = self.learning_dir / f"{cycle_id}_detailed.json"
            with open(cycle_file, 'w') as f:
                json.dump({
                    'cycle_report': cycle_report.to_dict(),
                    'performance_analysis': performance_analysis,
                    'refinement_results': refinement_results,
                    'timestamp': datetime.now().isoformat()
                }, f, indent=2, default=str)

            logger.info(f"Learning cycle completed: {cycle_id}")
            logger.info(f"  Data points: {data_points_processed}")
            logger.info(f"  Refinements: {refinements_applied}")
            logger.info(f"  Brand adjustments: {brand_voice_adjustments}")
            logger.info(f"  Performance improvement: {performance_improvement:.3f}")
            logger.info(f"  Confidence: {confidence_score:.3f}")

            return cycle_report

        except Exception as e:
            logger.error(f"Error in learning cycle {cycle_id}: {e}")
            return self._create_error_cycle_report(cycle_id, start_time, str(e))

    def _create_empty_cycle_report(self, cycle_id: str, start_time: datetime, reason: str) -> LearningCycleReport:
        """Create an empty cycle report for cases with no data."""
        return LearningCycleReport(
            cycle_id=cycle_id,
            start_time=start_time,
            end_time=datetime.now(),
            data_points_processed=0,
            refinements_applied=0,
            brand_voice_adjustments=0,
            cultural_optimizations=0,
            performance_improvement=0.0,
            confidence_score=0.0,
            next_cycle_recommendations=[f"Wait for more data: {reason}"]
        )

    def _create_error_cycle_report(self, cycle_id: str, start_time: datetime, error: str) -> LearningCycleReport:
        """Create an error cycle report for failed cycles."""
        return LearningCycleReport(
            cycle_id=cycle_id,
            start_time=start_time,
            end_time=datetime.now(),
            data_points_processed=0,
            refinements_applied=0,
            brand_voice_adjustments=0,
            cultural_optimizations=0,
            performance_improvement=0.0,
            confidence_score=0.0,
            next_cycle_recommendations=[f"Debug error: {error}"]
        )

    def _calculate_performance_improvement(self,
                                         performance_analysis: Dict[str, Any],
                                         refinement_results: Dict[str, Any]) -> float:
        """Calculate estimated performance improvement from this cycle."""
        # Use correlation improvement as proxy for performance improvement
        overall_correlation = performance_analysis.get('accuracy_analysis', {}).get('overall', {}).get('correlation_pearson', 0)

        # Estimate improvement based on number of refinements and their expected impact
        refinements = refinement_results.get('refinement_summary', {}).get('weight_refinements', 0)
        adjustments = refinement_results.get('refinement_summary', {}).get('brand_voice_adjustments', 0)

        # Simple improvement estimation
        base_improvement = max(0, 1 - overall_correlation) * 0.1  # 10% of remaining accuracy gap
        refinement_boost = (refinements + adjustments) * 0.05  # 5% per refinement/adjustment

        return min(0.5, base_improvement + refinement_boost)  # Cap at 50% improvement

    def _calculate_cycle_confidence(self,
                                  performance_analysis: Dict[str, Any],
                                  refinement_results: Dict[str, Any]) -> float:
        """Calculate confidence score for this learning cycle."""
        # Base confidence on data quality and quantity
        data_points = performance_analysis.get('analysis_summary', {}).get('data_points_analyzed', 0)
        data_confidence = min(1.0, data_points / 50.0)  # Full confidence at 50+ data points

        # Factor in correlation quality
        correlation = performance_analysis.get('accuracy_analysis', {}).get('overall', {}).get('correlation_pearson', 0)
        correlation_confidence = max(0, correlation)

        # Factor in refinement consistency
        refinement_confidence = 0.8 if refinement_results.get('refinements_applied', {}).get('errors') else 1.0

        return (data_confidence + correlation_confidence + refinement_confidence) / 3.0

    def _generate_next_cycle_recommendations(self,
                                           performance_analysis: Dict[str, Any],
                                           refinement_results: Dict[str, Any]) -> List[str]:
        """Generate recommendations for the next learning cycle."""
        recommendations = []

        # Analyze current state
        overall_accuracy = performance_analysis.get('accuracy_analysis', {}).get('overall', {})
        correlation = overall_accuracy.get('correlation_pearson', 0)
        sample_size = overall_accuracy.get('sample_size', 0)

        # Data quality recommendations
        if sample_size < 20:
            recommendations.append("Collect more performance data (minimum 20 samples needed)")

        # Accuracy recommendations
        if correlation < 0.6:
            recommendations.append("Focus on improving prediction accuracy - correlation below 60%")

        # Platform-specific recommendations
        platform_accuracy = performance_analysis.get('accuracy_analysis', {}).get('by_platform', {})
        for platform, metrics in platform_accuracy.items():
            if metrics.get('correlation', 0) < 0.5:
                recommendations.append(f"Improve {platform} predictions - poor correlation ({metrics.get('correlation', 0):.3f})")

        # Refinement recommendations
        refinements_applied = refinement_results.get('refinement_summary', {}).get('weight_refinements', 0)
        if refinements_applied == 0:
            recommendations.append("No refinements applied - consider adjusting learning thresholds")

        # Cultural optimization recommendations
        cultural_opts = refinement_results.get('cultural_optimization', {}).get('adjustments_made', 0)
        if cultural_opts == 0:
            recommendations.append("Consider cultural authenticity refinements based on community feedback")

        if not recommendations:
            recommendations.append("Continue monitoring - performance appears stable")

        return recommendations[:5]  # Limit to top 5 recommendations

    def start_continuous_learning(self) -> None:
        """Start continuous learning loop with scheduled cycles."""
        if self.is_running:
            logger.warning("Learning loop is already running")
            return

        self.is_running = True

        # Schedule learning cycles
        interval_hours = self.config.get('learning_parameters', {}).get('feedback_collection_interval_hours', 24)
        schedule.every(interval_hours).hours.do(self._scheduled_learning_cycle)

        logger.info(f"Started continuous learning loop with {interval_hours}h intervals")

        # Run initial cycle if needed
        should_trigger, reason = self.should_trigger_learning_cycle()
        if should_trigger:
            logger.info(f"Running initial learning cycle: {reason}")
            self.run_learning_cycle()

        # Keep running scheduled tasks
        try:
            while self.is_running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Learning loop interrupted by user")
        finally:
            self.stop_continuous_learning()

    def _scheduled_learning_cycle(self) -> None:
        """Run a learning cycle as part of scheduled execution."""
        should_trigger, reason = self.should_trigger_learning_cycle()
        if should_trigger:
            logger.info(f"Running scheduled learning cycle: {reason}")
            self.run_learning_cycle()
        else:
            logger.info(f"Skipping scheduled cycle: {reason}")

    def stop_continuous_learning(self) -> None:
        """Stop the continuous learning loop."""
        self.is_running = False
        schedule.clear()
        logger.info("Stopped continuous learning loop")

    def get_learning_status(self) -> Dict[str, Any]:
        """Get current status of the learning system.

        Returns:
            Learning system status
        """
        return {
            'is_running': self.is_running,
            'total_cycles_completed': len(self.learning_cycles),
            'last_cycle_time': self.last_cycle_time,
            'next_scheduled_check': 'continuous' if self.is_running else 'manual',
            'performance_tracker_status': self.performance_tracker.get_performance_summary(),
            'model_refinement_status': self.model_refinement.get_refinement_summary(),
            'recent_cycle_performance': self._get_recent_cycle_summary(),
            'configuration': self.config
        }

    def _get_recent_cycle_summary(self) -> Dict[str, Any]:
        """Get summary of recent learning cycles."""
        if not self.learning_cycles:
            return {'message': 'No learning cycles completed yet'}

        recent_cycles = sorted(self.learning_cycles, key=lambda x: x.end_time, reverse=True)[:5]

        return {
            'recent_cycles_count': len(recent_cycles),
            'average_performance_improvement': sum(c.performance_improvement for c in recent_cycles) / len(recent_cycles),
            'average_confidence': sum(c.confidence_score for c in recent_cycles) / len(recent_cycles),
            'total_refinements': sum(c.refinements_applied for c in recent_cycles),
            'total_brand_adjustments': sum(c.brand_voice_adjustments for c in recent_cycles),
            'latest_cycle': recent_cycles[0].to_dict() if recent_cycles else None
        }

    def generate_learning_report(self, days_back: int = 30) -> Dict[str, Any]:
        """Generate a comprehensive learning system report.

        Args:
            days_back: Number of days to include in the report

        Returns:
            Comprehensive learning report
        """
        cutoff_date = datetime.now() - timedelta(days=days_back)
        recent_cycles = [c for c in self.learning_cycles if c.end_time > cutoff_date]

        return {
            'report_period': f"Last {days_back} days",
            'report_generated': datetime.now().isoformat(),
            'learning_cycles': {
                'total_cycles': len(recent_cycles),
                'total_data_points': sum(c.data_points_processed for c in recent_cycles),
                'total_refinements': sum(c.refinements_applied for c in recent_cycles),
                'total_brand_adjustments': sum(c.brand_voice_adjustments for c in recent_cycles),
                'average_performance_improvement': sum(c.performance_improvement for c in recent_cycles) / max(len(recent_cycles), 1),
                'average_confidence': sum(c.confidence_score for c in recent_cycles) / max(len(recent_cycles), 1)
            },
            'system_status': self.get_learning_status(),
            'recommendations_summary': self._compile_recommendations_summary(recent_cycles),
            'performance_trends': self._analyze_performance_trends(recent_cycles)
        }

    def _compile_recommendations_summary(self, cycles: List[LearningCycleReport]) -> Dict[str, Any]:
        """Compile summary of recommendations from recent cycles."""
        all_recommendations = []
        for cycle in cycles:
            all_recommendations.extend(cycle.next_cycle_recommendations)

        # Count recommendation frequencies
        rec_counts = {}
        for rec in all_recommendations:
            key = rec.split(' - ')[0]  # Use first part as key
            rec_counts[key] = rec_counts.get(key, 0) + 1

        return {
            'total_recommendations': len(all_recommendations),
            'unique_recommendation_types': len(rec_counts),
            'most_common_recommendations': sorted(rec_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            'latest_recommendations': cycles[0].next_cycle_recommendations if cycles else []
        }

    def _analyze_performance_trends(self, cycles: List[LearningCycleReport]) -> Dict[str, Any]:
        """Analyze performance trends across learning cycles."""
        if len(cycles) < 2:
            return {'message': 'Insufficient data for trend analysis'}

        # Sort by end time
        sorted_cycles = sorted(cycles, key=lambda x: x.end_time)

        # Calculate trends
        improvements = [c.performance_improvement for c in sorted_cycles]
        confidences = [c.confidence_score for c in sorted_cycles]

        improvement_trend = 'improving' if improvements[-1] > improvements[0] else 'declining'
        confidence_trend = 'improving' if confidences[-1] > confidences[0] else 'declining'

        return {
            'improvement_trend': improvement_trend,
            'confidence_trend': confidence_trend,
            'average_improvement_per_cycle': sum(improvements) / len(improvements),
            'average_confidence_per_cycle': sum(confidences) / len(confidences),
            'most_productive_cycle': max(sorted_cycles, key=lambda x: x.refinements_applied + x.brand_voice_adjustments).cycle_id,
            'trend_analysis_period': f"{sorted_cycles[0].end_time} to {sorted_cycles[-1].end_time}"
        }


if __name__ == "__main__":
    # Demo usage
    learning_coordinator = LearningLoopCoordinator(
        database_path="../../content-calendar/backend/content_calendar.db",
        brand_voice_rules_path="../data/brand_voice_rules.json",
        platform_optimization_path="../data/platform_optimization_rules.json",
        learning_config_path="../data/performance_feedback/learning_config.json"
    )

    # Check if learning cycle should be triggered
    should_trigger, reason = learning_coordinator.should_trigger_learning_cycle()
    print(f"Should trigger learning cycle: {should_trigger} - {reason}")

    if should_trigger:
        # Run a single learning cycle
        cycle_report = learning_coordinator.run_learning_cycle()
        print(f"Learning cycle completed: {cycle_report.cycle_id}")

    # Get status
    status = learning_coordinator.get_learning_status()
    print(json.dumps(status, indent=2, default=str))