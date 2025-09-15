"""
Model Refinement Agent for GoedUitje AI Pipeline

Implements continuous learning and model refinement based on performance feedback.
Updates analysis patterns, brand voice rules, and scoring mechanisms.

Implementation follows specifications in daddy_project.md lines 625-630
"""

import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
from scipy.optimize import minimize
from sklearn.metrics import mean_absolute_error, r2_score
import logging

from .performance_tracker import PerformanceTracker, PerformanceFeedback

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ModelRefinement:
    """Model refinement record for tracking changes."""
    refinement_id: str
    refinement_type: str  # 'pattern_weight', 'brand_voice_rule', 'cultural_score', 'platform_param'
    target_area: str  # platform_contentpillar
    old_value: Any
    new_value: Any
    performance_improvement: float
    confidence_score: float
    timestamp: datetime

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


@dataclass
class BrandVoiceAdjustment:
    """Brand voice rule adjustment based on feedback."""
    rule_id: str
    rule_category: str
    original_weight: float
    adjusted_weight: float
    performance_impact: float
    cultural_context: str
    validation_source: str  # 'human_feedback', 'engagement_data', 'cultural_analysis'

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


class ModelRefinementAgent:
    """
    Implements continuous learning and model refinement based on performance feedback.
    Updates analysis patterns, brand voice rules, and scoring mechanisms.
    """

    def __init__(self,
                 brand_voice_rules_path: str,
                 platform_optimization_path: str,
                 performance_tracker: PerformanceTracker,
                 refinement_data_path: str = None):
        """Initialize the Model Refinement Agent.

        Args:
            brand_voice_rules_path: Path to brand voice rules JSON
            platform_optimization_path: Path to platform optimization rules JSON
            performance_tracker: Performance tracker instance
            refinement_data_path: Path to store refinement data
        """
        self.brand_voice_path = Path(brand_voice_rules_path)
        self.platform_optimization_path = Path(platform_optimization_path)
        self.performance_tracker = performance_tracker
        self.refinement_data_path = refinement_data_path or "./data/performance_feedback"
        self.refinement_dir = Path(self.refinement_data_path)
        self.refinement_dir.mkdir(parents=True, exist_ok=True)

        # Load current rules and parameters
        self.brand_voice_rules = self._load_brand_voice_rules()
        self.platform_optimization_rules = self._load_platform_optimization_rules()

        # Refinement history
        self.refinement_history: List[ModelRefinement] = []
        self.brand_voice_adjustments: List[BrandVoiceAdjustment] = []

        # Learning parameters
        self.min_improvement_threshold = 0.05  # 5% minimum improvement
        self.confidence_threshold = 0.7
        self.learning_rate = 0.1

        self._load_refinement_history()

    def _load_brand_voice_rules(self) -> Dict[str, Any]:
        """Load brand voice rules from JSON file."""
        try:
            with open(self.brand_voice_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading brand voice rules: {e}")
            return {}

    def _load_platform_optimization_rules(self) -> Dict[str, Any]:
        """Load platform optimization rules from JSON file."""
        try:
            with open(self.platform_optimization_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading platform optimization rules: {e}")
            return {}

    def _load_refinement_history(self) -> None:
        """Load refinement history from storage."""
        refinement_file = self.refinement_dir / "refinement_history.json"
        if refinement_file.exists():
            try:
                with open(refinement_file, 'r') as f:
                    data = json.load(f)
                    self.refinement_history = [
                        ModelRefinement(**item) for item in data.get('refinements', [])
                    ]
                    self.brand_voice_adjustments = [
                        BrandVoiceAdjustment(**item) for item in data.get('brand_voice_adjustments', [])
                    ]
                logger.info(f"Loaded {len(self.refinement_history)} refinement records")
            except Exception as e:
                logger.error(f"Error loading refinement history: {e}")

    def _save_refinement_history(self) -> None:
        """Save refinement history to storage."""
        refinement_file = self.refinement_dir / "refinement_history.json"
        try:
            data = {
                'refinements': [r.to_dict() for r in self.refinement_history],
                'brand_voice_adjustments': [a.to_dict() for a in self.brand_voice_adjustments],
                'last_updated': datetime.now().isoformat()
            }
            with open(refinement_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            logger.info(f"Saved refinement history")
        except Exception as e:
            logger.error(f"Error saving refinement history: {e}")

    def analyze_pattern_performance(self, feedback_records: List[PerformanceFeedback]) -> Dict[str, Any]:
        """Analyze which content patterns are performing better or worse.

        Args:
            feedback_records: List of performance feedback records

        Returns:
            Pattern performance analysis
        """
        pattern_analysis = {}

        # Group by platform and content pillar
        grouped_feedback = {}
        for feedback in feedback_records:
            key = f"{feedback.platform}_{feedback.content_pillar}"
            if key not in grouped_feedback:
                grouped_feedback[key] = {
                    'accurate': [],
                    'overperformed': [],
                    'underperformed': []
                }
            grouped_feedback[key][feedback.performance_category].append(feedback)

        # Analyze patterns for each group
        for group_key, categories in grouped_feedback.items():
            total_count = sum(len(cat) for cat in categories.values())
            if total_count < 5:  # Need minimum samples
                continue

            # Calculate performance distribution
            accuracy_rate = len(categories['accurate']) / total_count
            overperform_rate = len(categories['overperformed']) / total_count
            underperform_rate = len(categories['underperformed']) / total_count

            # Calculate average errors
            all_feedback = categories['accurate'] + categories['overperformed'] + categories['underperformed']
            avg_error = np.mean([f.accuracy_error for f in all_feedback])

            # Identify if this area needs attention
            needs_refinement = (
                accuracy_rate < 0.6 or  # Less than 60% accurate predictions
                avg_error > 0.2 or      # High average error
                underperform_rate > 0.4  # Many underperformances
            )

            pattern_analysis[group_key] = {
                'platform': group_key.split('_')[0],
                'content_pillar': '_'.join(group_key.split('_')[1:]),
                'accuracy_rate': accuracy_rate,
                'overperform_rate': overperform_rate,
                'underperform_rate': underperform_rate,
                'average_error': avg_error,
                'sample_size': total_count,
                'needs_refinement': needs_refinement,
                'confidence_level': min(1.0, total_count / 20.0)  # Higher confidence with more samples
            }

        return pattern_analysis

    def refine_engagement_prediction_weights(self, pattern_analysis: Dict[str, Any]) -> List[ModelRefinement]:
        """Refine engagement prediction weights based on pattern analysis.

        Args:
            pattern_analysis: Pattern performance analysis

        Returns:
            List of model refinements made
        """
        refinements = []

        for area, analysis in pattern_analysis.items():
            if not analysis['needs_refinement'] or analysis['confidence_level'] < 0.5:
                continue

            platform = analysis['platform']
            content_pillar = analysis['content_pillar']

            # Find current platform optimization rules
            platform_rules = self.platform_optimization_rules.get(platform, {})

            # Adjust engagement prediction weights based on performance
            if analysis['underperform_rate'] > 0.4:  # Many underperformances
                # Increase conservative prediction (reduce weight multipliers)
                for metric in ['likes_weight', 'comments_weight', 'shares_weight']:
                    if metric in platform_rules:
                        old_value = platform_rules[metric]
                        new_value = old_value * (1 - self.learning_rate)

                        refinement = ModelRefinement(
                            refinement_id=f"{area}_{metric}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            refinement_type='pattern_weight',
                            target_area=area,
                            old_value=old_value,
                            new_value=new_value,
                            performance_improvement=analysis['underperform_rate'],
                            confidence_score=analysis['confidence_level'],
                            timestamp=datetime.now()
                        )

                        platform_rules[metric] = new_value
                        refinements.append(refinement)

            elif analysis['overperform_rate'] > 0.3:  # Many overperformances
                # Increase aggressive prediction (increase weight multipliers)
                for metric in ['likes_weight', 'comments_weight', 'shares_weight']:
                    if metric in platform_rules:
                        old_value = platform_rules[metric]
                        new_value = old_value * (1 + self.learning_rate)

                        refinement = ModelRefinement(
                            refinement_id=f"{area}_{metric}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            refinement_type='pattern_weight',
                            target_area=area,
                            old_value=old_value,
                            new_value=new_value,
                            performance_improvement=analysis['overperform_rate'],
                            confidence_score=analysis['confidence_level'],
                            timestamp=datetime.now()
                        )

                        platform_rules[metric] = new_value
                        refinements.append(refinement)

        return refinements

    def refine_brand_voice_rules(self, feedback_records: List[PerformanceFeedback]) -> List[BrandVoiceAdjustment]:
        """Refine brand voice rules based on content performance.

        Args:
            feedback_records: List of performance feedback records

        Returns:
            List of brand voice adjustments made
        """
        adjustments = []

        # Analyze high-performing vs low-performing content
        high_performers = [f for f in feedback_records
                          if f.performance_category in ['accurate', 'underperformed']]
        low_performers = [f for f in feedback_records
                         if f.performance_category == 'overperformed']

        if len(high_performers) < 5 or len(low_performers) < 5:
            logger.info("Insufficient data for brand voice refinement")
            return adjustments

        # Analyze cultural authenticity rules
        cultural_rules = self.brand_voice_rules.get('cultural_authenticity', {})

        for rule_category, rules in cultural_rules.items():
            if isinstance(rules, dict) and 'weight' in rules:
                current_weight = rules['weight']

                # Calculate performance correlation with this rule category
                # This is a simplified approach - in practice, you'd need more sophisticated analysis
                performance_impact = self._calculate_rule_performance_impact(
                    rule_category, high_performers, low_performers
                )

                if abs(performance_impact) > self.min_improvement_threshold:
                    # Adjust weight based on performance impact
                    weight_adjustment = performance_impact * self.learning_rate
                    new_weight = max(0.1, min(2.0, current_weight + weight_adjustment))

                    adjustment = BrandVoiceAdjustment(
                        rule_id=f"{rule_category}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        rule_category=rule_category,
                        original_weight=current_weight,
                        adjusted_weight=new_weight,
                        performance_impact=performance_impact,
                        cultural_context=rules.get('context', 'general'),
                        validation_source='engagement_data'
                    )

                    rules['weight'] = new_weight
                    adjustments.append(adjustment)

        return adjustments

    def _calculate_rule_performance_impact(self,
                                         rule_category: str,
                                         high_performers: List[PerformanceFeedback],
                                         low_performers: List[PerformanceFeedback]) -> float:
        """Calculate the performance impact of a specific rule category.

        Args:
            rule_category: The rule category to analyze
            high_performers: List of high-performing feedback
            low_performers: List of low-performing feedback

        Returns:
            Performance impact score (-1 to 1)
        """
        # Simplified impact calculation
        # In practice, you'd analyze actual content against rule categories

        # For demonstration, use platform distribution as proxy
        high_platforms = [f.platform for f in high_performers]
        low_platforms = [f.platform for f in low_performers]

        # Calculate platform diversity as a proxy for cultural adaptability
        high_diversity = len(set(high_platforms)) / len(high_platforms) if high_platforms else 0
        low_diversity = len(set(low_platforms)) / len(low_platforms) if low_platforms else 0

        # Return difference as impact score
        return high_diversity - low_diversity

    def optimize_cultural_authenticity_scoring(self,
                                             feedback_records: List[PerformanceFeedback]) -> Dict[str, Any]:
        """Optimize cultural authenticity scoring based on performance feedback.

        Args:
            feedback_records: List of performance feedback records

        Returns:
            Optimization results
        """
        optimization_results = {
            'adjustments_made': 0,
            'confidence_improvements': {},
            'cultural_score_refinements': {}
        }

        # Group feedback by cultural context (using platform as proxy)
        cultural_groups = {}
        for feedback in feedback_records:
            platform = feedback.platform
            if platform not in cultural_groups:
                cultural_groups[platform] = []
            cultural_groups[platform].append(feedback)

        # Optimize scoring for each cultural context
        for platform, platform_feedback in cultural_groups.items():
            if len(platform_feedback) < 10:  # Need sufficient data
                continue

            # Calculate current accuracy for this platform
            accuracies = [1 - (f.accuracy_error / f.actual_score)
                         for f in platform_feedback if f.actual_score > 0]
            current_accuracy = np.mean(accuracies) if accuracies else 0

            # Find cultural authenticity parameters for this platform
            cultural_params = self.brand_voice_rules.get('cultural_authenticity', {}).get(platform, {})

            if cultural_params:
                # Optimize parameters using performance data
                optimized_params = self._optimize_cultural_parameters(
                    platform_feedback, cultural_params
                )

                if optimized_params:
                    optimization_results['cultural_score_refinements'][platform] = {
                        'original_params': cultural_params.copy(),
                        'optimized_params': optimized_params,
                        'expected_improvement': abs(optimized_params.get('accuracy_improvement', 0))
                    }

                    # Update the rules
                    self.brand_voice_rules['cultural_authenticity'][platform].update(optimized_params)
                    optimization_results['adjustments_made'] += 1

        return optimization_results

    def _optimize_cultural_parameters(self,
                                    feedback: List[PerformanceFeedback],
                                    current_params: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize cultural parameters for a specific context.

        Args:
            feedback: Feedback records for this context
            current_params: Current parameter values

        Returns:
            Optimized parameters
        """
        # Simplified optimization - in practice, use more sophisticated methods
        optimized = current_params.copy()

        # Calculate performance metrics
        high_performers = [f for f in feedback if f.performance_category != 'overperformed']
        low_performers = [f for f in feedback if f.performance_category == 'overperformed']

        if len(high_performers) == 0 or len(low_performers) == 0:
            return None

        # Adjust cultural sensitivity based on performance
        high_avg_score = np.mean([f.actual_score for f in high_performers])
        low_avg_score = np.mean([f.actual_score for f in low_performers])

        if high_avg_score > low_avg_score:
            # Current approach is working, minor adjustments
            adjustment_factor = 1.05
        else:
            # Need more significant changes
            adjustment_factor = 0.9

        # Update cultural weight parameters
        for param in ['cultural_weight', 'authenticity_threshold']:
            if param in optimized and isinstance(optimized[param], (int, float)):
                optimized[param] = optimized[param] * adjustment_factor

        # Add accuracy improvement estimate
        optimized['accuracy_improvement'] = abs(high_avg_score - low_avg_score) / max(high_avg_score, low_avg_score, 1)

        return optimized

    def apply_refinements(self,
                         refinements: List[ModelRefinement],
                         brand_adjustments: List[BrandVoiceAdjustment]) -> Dict[str, Any]:
        """Apply refinements to the model files.

        Args:
            refinements: Model refinements to apply
            brand_adjustments: Brand voice adjustments to apply

        Returns:
            Application results
        """
        results = {
            'refinements_applied': 0,
            'brand_adjustments_applied': 0,
            'files_updated': [],
            'errors': []
        }

        try:
            # Save updated platform optimization rules
            if refinements:
                with open(self.platform_optimization_path, 'w') as f:
                    json.dump(self.platform_optimization_rules, f, indent=2, ensure_ascii=False)
                results['files_updated'].append(str(self.platform_optimization_path))
                results['refinements_applied'] = len(refinements)

            # Save updated brand voice rules
            if brand_adjustments:
                with open(self.brand_voice_path, 'w', encoding='utf-8') as f:
                    json.dump(self.brand_voice_rules, f, indent=2, ensure_ascii=False)
                results['files_updated'].append(str(self.brand_voice_path))
                results['brand_adjustments_applied'] = len(brand_adjustments)

            # Update history
            self.refinement_history.extend(refinements)
            self.brand_voice_adjustments.extend(brand_adjustments)
            self._save_refinement_history()

            logger.info(f"Applied {len(refinements)} refinements and {len(brand_adjustments)} brand adjustments")

        except Exception as e:
            error_msg = f"Error applying refinements: {e}"
            results['errors'].append(error_msg)
            logger.error(error_msg)

        return results

    def run_model_refinement(self) -> Dict[str, Any]:
        """Run complete model refinement process.

        Returns:
            Refinement results
        """
        logger.info("Running model refinement process")

        # Get recent performance feedback
        performance_data = self.performance_tracker.collect_performance_data(days_back=30)
        if performance_data.empty:
            return {'error': 'No performance data available for refinement'}

        feedback_records = self.performance_tracker.generate_feedback_records(performance_data)
        if not feedback_records:
            return {'error': 'No feedback records generated'}

        # Analyze patterns
        pattern_analysis = self.analyze_pattern_performance(feedback_records)

        # Generate refinements
        weight_refinements = self.refine_engagement_prediction_weights(pattern_analysis)
        brand_adjustments = self.refine_brand_voice_rules(feedback_records)

        # Optimize cultural scoring
        cultural_optimization = self.optimize_cultural_authenticity_scoring(feedback_records)

        # Apply refinements
        application_results = self.apply_refinements(weight_refinements, brand_adjustments)

        # Compile results
        results = {
            'refinement_summary': {
                'feedback_records_analyzed': len(feedback_records),
                'pattern_areas_analyzed': len(pattern_analysis),
                'weight_refinements': len(weight_refinements),
                'brand_voice_adjustments': len(brand_adjustments),
                'cultural_optimizations': cultural_optimization['adjustments_made']
            },
            'pattern_analysis': pattern_analysis,
            'refinements_applied': application_results,
            'cultural_optimization': cultural_optimization,
            'timestamp': datetime.now().isoformat()
        }

        # Save refinement report
        report_file = self.refinement_dir / f"refinement_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)

        logger.info(f"Model refinement completed - {len(weight_refinements)} refinements, {len(brand_adjustments)} adjustments")
        return results

    def get_refinement_summary(self) -> Dict[str, Any]:
        """Get a summary of refinement activities.

        Returns:
            Refinement summary
        """
        recent_refinements = [r for r in self.refinement_history
                            if r.timestamp > datetime.now() - timedelta(days=30)]
        recent_adjustments = [a for a in self.brand_voice_adjustments
                            if hasattr(a, 'timestamp') and a.timestamp > datetime.now() - timedelta(days=30)]

        return {
            'total_refinements': len(self.refinement_history),
            'total_brand_adjustments': len(self.brand_voice_adjustments),
            'recent_refinements': len(recent_refinements),
            'recent_brand_adjustments': len(recent_adjustments),
            'learning_rate': self.learning_rate,
            'confidence_threshold': self.confidence_threshold,
            'min_improvement_threshold': self.min_improvement_threshold
        }


if __name__ == "__main__":
    # Demo usage
    from performance_tracker import PerformanceTracker

    performance_tracker = PerformanceTracker(
        database_path="../../content-calendar/backend/content_calendar.db"
    )

    refinement_agent = ModelRefinementAgent(
        brand_voice_rules_path="../data/brand_voice_rules.json",
        platform_optimization_path="../data/platform_optimization_rules.json",
        performance_tracker=performance_tracker
    )

    # Run refinement
    results = refinement_agent.run_model_refinement()
    print(json.dumps(results, indent=2, default=str))