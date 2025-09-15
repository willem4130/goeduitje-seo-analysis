"""
Performance Tracker Agent for GoedUitje AI Pipeline

Tracks generated content performance and provides feedback for model refinement.
Implements continuous learning based on actual engagement vs predictions.

Implementation follows specifications in daddy_project.md lines 625-630
"""

import json
import sqlite3
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
from scipy.stats import pearsonr, spearmanr
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PerformanceFeedback:
    """Performance feedback for content analysis."""
    content_id: str
    predicted_score: float
    actual_score: float
    platform: str
    content_pillar: str
    accuracy_error: float
    performance_category: str  # 'overperformed', 'underperformed', 'accurate'
    timestamp: datetime

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


@dataclass
class LearningMetrics:
    """Aggregated learning metrics for model refinement."""
    platform: str
    content_pillar: str
    accuracy_trend: float
    error_reduction: float
    prediction_correlation: float
    sample_size: int
    confidence_level: float

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


class PerformanceTracker:
    """
    Tracks content performance and provides feedback for model refinement.
    Analyzes prediction accuracy and identifies improvement opportunities.
    """

    def __init__(self, database_path: str, feedback_data_path: str = None):
        """Initialize the Performance Tracker.

        Args:
            database_path: Path to the content calendar database
            feedback_data_path: Path to store performance feedback data
        """
        self.db_path = database_path
        self.feedback_data_path = feedback_data_path or "./data/performance_feedback"
        self.feedback_dir = Path(self.feedback_data_path)
        self.feedback_dir.mkdir(parents=True, exist_ok=True)

        # Performance thresholds
        self.accuracy_threshold = 0.15  # 15% error tolerance
        self.confidence_threshold = 0.7
        self.min_sample_size = 10

        # Initialize feedback storage
        self.feedback_history: List[PerformanceFeedback] = []
        self.learning_metrics: Dict[str, LearningMetrics] = {}

        self._load_existing_feedback()

    def _load_existing_feedback(self) -> None:
        """Load existing feedback data from storage."""
        feedback_file = self.feedback_dir / "feedback_history.json"
        if feedback_file.exists():
            try:
                with open(feedback_file, 'r') as f:
                    data = json.load(f)
                    self.feedback_history = [
                        PerformanceFeedback(**item) for item in data
                    ]
                logger.info(f"Loaded {len(self.feedback_history)} feedback records")
            except Exception as e:
                logger.error(f"Error loading feedback history: {e}")

    def _save_feedback(self) -> None:
        """Save feedback data to storage."""
        feedback_file = self.feedback_dir / "feedback_history.json"
        try:
            with open(feedback_file, 'w') as f:
                json.dump([fb.to_dict() for fb in self.feedback_history], f,
                         indent=2, default=str)
            logger.info(f"Saved {len(self.feedback_history)} feedback records")
        except Exception as e:
            logger.error(f"Error saving feedback history: {e}")

    def collect_performance_data(self, days_back: int = 30) -> pd.DataFrame:
        """Collect recent performance data from database.

        Args:
            days_back: Number of days to look back for data

        Returns:
            DataFrame with performance data
        """
        try:
            conn = sqlite3.connect(self.db_path)

            # Get posts with both predicted and actual scores
            query = """
            SELECT
                sp.id,
                sp.content,
                sp.platform,
                sp.category as content_pillar,
                sp.predicted_score,
                sp.actual_score,
                sp.created_at,
                sp.updated_at,
                em.likes,
                em.comments,
                em.shares,
                em.views,
                em.engagement_score,
                em.reach_score,
                em.virality_score,
                em.recorded_at
            FROM social_posts sp
            LEFT JOIN engagement_metrics em ON sp.id = em.post_id
            WHERE sp.predicted_score IS NOT NULL
                AND sp.actual_score IS NOT NULL
                AND sp.created_at >= datetime('now', '-{} days')
            ORDER BY sp.created_at DESC
            """.format(days_back)

            df = pd.read_sql_query(query, conn)
            conn.close()

            logger.info(f"Collected {len(df)} performance records")
            return df

        except Exception as e:
            logger.error(f"Error collecting performance data: {e}")
            return pd.DataFrame()

    def analyze_prediction_accuracy(self, performance_data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze prediction accuracy across different dimensions.

        Args:
            performance_data: DataFrame with performance data

        Returns:
            Dictionary with accuracy analysis
        """
        if performance_data.empty:
            return {}

        # Calculate accuracy metrics
        performance_data['accuracy_error'] = abs(
            performance_data['predicted_score'] - performance_data['actual_score']
        )
        performance_data['relative_error'] = (
            performance_data['accuracy_error'] / performance_data['actual_score']
        )

        # Overall accuracy
        overall_mae = performance_data['accuracy_error'].mean()
        overall_mape = performance_data['relative_error'].mean() * 100

        # Correlation analysis
        correlation_pearson = pearsonr(
            performance_data['predicted_score'],
            performance_data['actual_score']
        )[0] if len(performance_data) > 1 else 0

        correlation_spearman = spearmanr(
            performance_data['predicted_score'],
            performance_data['actual_score']
        )[0] if len(performance_data) > 1 else 0

        # Platform-specific accuracy
        platform_accuracy = {}
        for platform in performance_data['platform'].unique():
            if pd.isna(platform):
                continue
            platform_data = performance_data[performance_data['platform'] == platform]
            platform_accuracy[platform] = {
                'mae': platform_data['accuracy_error'].mean(),
                'mape': platform_data['relative_error'].mean() * 100,
                'correlation': pearsonr(
                    platform_data['predicted_score'],
                    platform_data['actual_score']
                )[0] if len(platform_data) > 1 else 0,
                'sample_size': len(platform_data)
            }

        # Content pillar accuracy
        pillar_accuracy = {}
        for pillar in performance_data['content_pillar'].unique():
            if pd.isna(pillar):
                continue
            pillar_data = performance_data[performance_data['content_pillar'] == pillar]
            pillar_accuracy[pillar] = {
                'mae': pillar_data['accuracy_error'].mean(),
                'mape': pillar_data['relative_error'].mean() * 100,
                'correlation': pearsonr(
                    pillar_data['predicted_score'],
                    pillar_data['actual_score']
                )[0] if len(pillar_data) > 1 else 0,
                'sample_size': len(pillar_data)
            }

        return {
            'overall': {
                'mae': overall_mae,
                'mape': overall_mape,
                'correlation_pearson': correlation_pearson,
                'correlation_spearman': correlation_spearman,
                'sample_size': len(performance_data)
            },
            'by_platform': platform_accuracy,
            'by_content_pillar': pillar_accuracy,
            'analysis_timestamp': datetime.now().isoformat()
        }

    def generate_feedback_records(self, performance_data: pd.DataFrame) -> List[PerformanceFeedback]:
        """Generate structured feedback records from performance data.

        Args:
            performance_data: DataFrame with performance data

        Returns:
            List of PerformanceFeedback objects
        """
        feedback_records = []

        for _, row in performance_data.iterrows():
            if pd.isna(row['predicted_score']) or pd.isna(row['actual_score']):
                continue

            accuracy_error = abs(row['predicted_score'] - row['actual_score'])
            relative_error = accuracy_error / row['actual_score'] if row['actual_score'] > 0 else float('inf')

            # Categorize performance
            if relative_error <= self.accuracy_threshold:
                performance_category = 'accurate'
            elif row['actual_score'] > row['predicted_score']:
                performance_category = 'underperformed'
            else:
                performance_category = 'overperformed'

            feedback = PerformanceFeedback(
                content_id=str(row['id']),
                predicted_score=row['predicted_score'],
                actual_score=row['actual_score'],
                platform=row['platform'] or 'unknown',
                content_pillar=row['content_pillar'] or 'unknown',
                accuracy_error=accuracy_error,
                performance_category=performance_category,
                timestamp=datetime.now()
            )

            feedback_records.append(feedback)

        return feedback_records

    def update_learning_metrics(self, feedback_records: List[PerformanceFeedback]) -> None:
        """Update learning metrics based on new feedback.

        Args:
            feedback_records: List of new feedback records
        """
        # Add new feedback to history
        self.feedback_history.extend(feedback_records)

        # Group by platform and content pillar
        grouped_feedback = {}
        for feedback in self.feedback_history:
            key = f"{feedback.platform}_{feedback.content_pillar}"
            if key not in grouped_feedback:
                grouped_feedback[key] = []
            grouped_feedback[key].append(feedback)

        # Calculate learning metrics for each group
        for key, feedback_list in grouped_feedback.items():
            if len(feedback_list) < self.min_sample_size:
                continue

            platform, content_pillar = key.split('_', 1)

            # Calculate accuracy trend (recent vs older)
            recent_feedback = [f for f in feedback_list
                             if f.timestamp > datetime.now() - timedelta(days=14)]
            older_feedback = [f for f in feedback_list
                            if f.timestamp <= datetime.now() - timedelta(days=14)]

            recent_accuracy = np.mean([f.accuracy_error for f in recent_feedback]) if recent_feedback else 0
            older_accuracy = np.mean([f.accuracy_error for f in older_feedback]) if older_feedback else recent_accuracy

            accuracy_trend = (older_accuracy - recent_accuracy) / older_accuracy if older_accuracy > 0 else 0

            # Calculate prediction correlation
            predicted_scores = [f.predicted_score for f in feedback_list]
            actual_scores = [f.actual_score for f in feedback_list]

            correlation = pearsonr(predicted_scores, actual_scores)[0] if len(feedback_list) > 1 else 0

            # Calculate confidence level based on consistency
            errors = [f.accuracy_error for f in feedback_list]
            error_std = np.std(errors)
            error_mean = np.mean(errors)
            confidence_level = max(0, 1 - (error_std / error_mean)) if error_mean > 0 else 0

            self.learning_metrics[key] = LearningMetrics(
                platform=platform,
                content_pillar=content_pillar,
                accuracy_trend=accuracy_trend,
                error_reduction=accuracy_trend,
                prediction_correlation=correlation,
                sample_size=len(feedback_list),
                confidence_level=confidence_level
            )

    def identify_improvement_opportunities(self) -> Dict[str, Any]:
        """Identify areas for model improvement based on learning metrics.

        Returns:
            Dictionary with improvement opportunities
        """
        opportunities = {
            'low_accuracy_areas': [],
            'declining_performance': [],
            'high_error_patterns': [],
            'platform_specific_issues': [],
            'content_pillar_issues': []
        }

        for key, metrics in self.learning_metrics.items():
            # Low accuracy areas
            if metrics.prediction_correlation < 0.5:
                opportunities['low_accuracy_areas'].append({
                    'area': key,
                    'correlation': metrics.prediction_correlation,
                    'sample_size': metrics.sample_size
                })

            # Declining performance
            if metrics.accuracy_trend < -0.1:  # 10% decline
                opportunities['declining_performance'].append({
                    'area': key,
                    'decline_rate': metrics.accuracy_trend,
                    'confidence': metrics.confidence_level
                })

            # Low confidence areas
            if metrics.confidence_level < self.confidence_threshold:
                opportunities['high_error_patterns'].append({
                    'area': key,
                    'confidence': metrics.confidence_level,
                    'correlation': metrics.prediction_correlation
                })

        # Platform-specific analysis
        platform_performance = {}
        for key, metrics in self.learning_metrics.items():
            platform = metrics.platform
            if platform not in platform_performance:
                platform_performance[platform] = []
            platform_performance[platform].append(metrics.prediction_correlation)

        for platform, correlations in platform_performance.items():
            avg_correlation = np.mean(correlations)
            if avg_correlation < 0.6:
                opportunities['platform_specific_issues'].append({
                    'platform': platform,
                    'avg_correlation': avg_correlation,
                    'pillar_count': len(correlations)
                })

        return opportunities

    def generate_learning_recommendations(self) -> List[Dict[str, Any]]:
        """Generate actionable recommendations based on performance analysis.

        Returns:
            List of recommendation dictionaries
        """
        opportunities = self.identify_improvement_opportunities()
        recommendations = []

        # Recommendations for low accuracy areas
        for area in opportunities['low_accuracy_areas']:
            recommendations.append({
                'type': 'model_refinement',
                'priority': 'high',
                'area': area['area'],
                'action': f"Retrain prediction model for {area['area']} - correlation only {area['correlation']:.3f}",
                'data_requirement': f"Minimum {self.min_sample_size * 2} samples needed",
                'expected_improvement': '15-25% accuracy boost'
            })

        # Recommendations for declining performance
        for area in opportunities['declining_performance']:
            recommendations.append({
                'type': 'trend_analysis',
                'priority': 'medium',
                'area': area['area'],
                'action': f"Investigate declining performance in {area['area']} ({area['decline_rate']:.1%} decline)",
                'data_requirement': 'Analyze recent content changes or platform algorithm updates',
                'expected_improvement': 'Stabilize performance trends'
            })

        # Platform-specific recommendations
        for issue in opportunities['platform_specific_issues']:
            recommendations.append({
                'type': 'platform_optimization',
                'priority': 'medium',
                'area': issue['platform'],
                'action': f"Review {issue['platform']} prediction parameters - poor correlation {issue['avg_correlation']:.3f}",
                'data_requirement': f"Analyze platform-specific engagement patterns",
                'expected_improvement': '10-20% platform accuracy improvement'
            })

        return recommendations

    def run_performance_analysis(self, days_back: int = 30) -> Dict[str, Any]:
        """Run complete performance analysis and generate feedback.

        Args:
            days_back: Number of days to analyze

        Returns:
            Complete analysis results
        """
        logger.info(f"Running performance analysis for last {days_back} days")

        # Collect performance data
        performance_data = self.collect_performance_data(days_back)
        if performance_data.empty:
            return {'error': 'No performance data available'}

        # Analyze accuracy
        accuracy_analysis = self.analyze_prediction_accuracy(performance_data)

        # Generate feedback records
        feedback_records = self.generate_feedback_records(performance_data)

        # Update learning metrics
        self.update_learning_metrics(feedback_records)

        # Save feedback data
        self._save_feedback()

        # Generate recommendations
        recommendations = self.generate_learning_recommendations()

        # Compile results
        results = {
            'analysis_summary': {
                'data_points_analyzed': len(performance_data),
                'new_feedback_records': len(feedback_records),
                'learning_areas_tracked': len(self.learning_metrics),
                'recommendations_generated': len(recommendations)
            },
            'accuracy_analysis': accuracy_analysis,
            'learning_metrics': {k: v.to_dict() for k, v in self.learning_metrics.items()},
            'recommendations': recommendations,
            'feedback_records_generated': len(feedback_records),
            'timestamp': datetime.now().isoformat()
        }

        # Save complete analysis
        analysis_file = self.feedback_dir / f"performance_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(analysis_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)

        logger.info(f"Performance analysis completed - {len(feedback_records)} new feedback records")
        return results

    def get_performance_summary(self) -> Dict[str, Any]:
        """Get a summary of current performance tracking status.

        Returns:
            Performance summary
        """
        return {
            'total_feedback_records': len(self.feedback_history),
            'learning_areas': len(self.learning_metrics),
            'latest_analysis': max([f.timestamp for f in self.feedback_history]) if self.feedback_history else None,
            'accuracy_threshold': self.accuracy_threshold,
            'confidence_threshold': self.confidence_threshold,
            'min_sample_size': self.min_sample_size
        }


if __name__ == "__main__":
    # Demo usage
    tracker = PerformanceTracker(
        database_path="../content-calendar/backend/content_calendar.db",
        feedback_data_path="./data/performance_feedback"
    )

    # Run analysis
    results = tracker.run_performance_analysis(days_back=30)
    print(json.dumps(results, indent=2, default=str))