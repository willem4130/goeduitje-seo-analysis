"""
Comprehensive tests for AI Optimizer service
Tests the actual service methods with realistic scenarios
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, List, Any

from services.ai_optimizer import AIOptimizer, OptimizationResult, ScheduleSuggestion, OptimizationStrategy
from models.content import PlatformType, PostType, PostStatus


class TestAIOptimizerService:
    """Test AI Optimizer service functionality"""

    @pytest.fixture
    def ai_optimizer(self):
        """Create AIOptimizer instance for testing"""
        return AIOptimizer()

    @pytest.fixture
    def sample_historical_data(self):
        """Sample historical data for testing"""
        return [
            {
                "platform": "instagram",
                "post_type": "image",
                "likes": 150,
                "comments": 25,
                "created_at": datetime.now() - timedelta(days=1),
                "hour": 14
            },
            {
                "platform": "instagram",
                "post_type": "text",
                "likes": 100,
                "comments": 15,
                "created_at": datetime.now() - timedelta(days=2),
                "hour": 9
            }
        ]

    def test_ai_optimizer_initialization(self, ai_optimizer):
        """Test AI optimizer initializes correctly"""
        assert ai_optimizer is not None
        assert hasattr(ai_optimizer, 'predict_post_performance')
        assert hasattr(ai_optimizer, 'optimize_schedule_batch')
        assert hasattr(ai_optimizer, 'get_real_time_suggestions')

    @pytest.mark.unit
    def test_predict_post_performance(self, ai_optimizer):
        """Test post performance prediction"""
        scheduled_time = datetime.now() + timedelta(hours=2)

        result = ai_optimizer.predict_post_performance(
            platform="instagram",
            post_type="image",
            scheduled_time=scheduled_time,
            content_length=100
        )

        assert isinstance(result, dict)
        assert "predicted_score" in result
        assert "confidence" in result
        assert "reasoning" in result
        assert isinstance(result["predicted_score"], (int, float))
        assert 0 <= result["confidence"] <= 1

    @pytest.mark.unit
    def test_optimize_schedule_batch(self, ai_optimizer, sample_historical_data):
        """Test batch schedule optimization"""
        posts_data = [
            {
                "content": "Morning motivation post",
                "platform": "linkedin",
                "post_type": "text",
                "pillar_id": 1
            },
            {
                "content": "Product showcase",
                "platform": "instagram",
                "post_type": "image",
                "pillar_id": 2
            }
        ]

        start_date = datetime.now()
        end_date = start_date + timedelta(days=7)

        result = ai_optimizer.optimize_schedule_batch(
            posts=posts_data,
            start_date=start_date,
            end_date=end_date,
            strategy=OptimizationStrategy.ENGAGEMENT_FOCUSED
        )

        assert isinstance(result, OptimizationResult)
        assert hasattr(result, 'optimized_posts')
        assert hasattr(result, 'total_predicted_engagement')
        assert len(result.optimized_posts) <= len(posts_data)  # May be fewer due to optimization

        # Verify each scheduled post has required fields
        for scheduled_post in result.optimized_posts:
            assert "scheduled_date" in scheduled_post
            assert "predicted_score" in scheduled_post

    @pytest.mark.unit
    def test_get_real_time_suggestions(self, ai_optimizer):
        """Test real-time suggestions"""
        current_time = datetime.now()

        suggestions = ai_optimizer.get_real_time_suggestions(
            platform="twitter",
            post_type="text",
            current_schedule=[],
            content_length=120
        )

        assert isinstance(suggestions, list)
        if suggestions:  # If any suggestions returned
            for suggestion in suggestions:
                assert isinstance(suggestion, ScheduleSuggestion)
                assert hasattr(suggestion, 'datetime')
                assert hasattr(suggestion, 'predicted_score')
                assert hasattr(suggestion, 'confidence')

    @pytest.mark.unit
    def test_forecast_content_performance(self, ai_optimizer):
        """Test content performance forecasting"""
        posts_data = [
            {
                "content": "Weekly update post",
                "platform": "linkedin",
                "post_type": "text"
            }
        ]

        forecast = ai_optimizer.forecast_content_performance(
            posts=posts_data,
            forecast_days=30
        )

        assert isinstance(forecast, dict)
        assert "daily_breakdown" in forecast
        assert "platform_breakdown" in forecast
        assert "insights" in forecast

    @pytest.mark.unit
    def test_calculate_base_score(self, ai_optimizer):
        """Test base score calculation"""
        platform = "instagram"
        post_type = "image"
        profile = ai_optimizer.platform_profiles[platform]

        score = ai_optimizer._calculate_base_score(platform, post_type, profile)

        assert isinstance(score, (int, float))
        assert score > 0  # Should return positive base score

    @pytest.mark.unit
    def test_calculate_time_multiplier(self, ai_optimizer):
        """Test time-based score multiplier"""
        # Test peak time
        peak_time = datetime.now().replace(hour=14, minute=0, second=0)
        profile = ai_optimizer.platform_profiles["instagram"]

        multiplier = ai_optimizer._calculate_time_multiplier(peak_time, profile)

        assert isinstance(multiplier, (int, float))
        assert multiplier > 0

    @pytest.mark.unit
    def test_calculate_content_multiplier(self, ai_optimizer):
        """Test content-based multiplier calculation"""
        multiplier = ai_optimizer._calculate_content_multiplier(150, "image", "instagram")

        assert isinstance(multiplier, (int, float))
        assert multiplier > 0

    @pytest.mark.unit
    def test_calculate_competition_factor(self, ai_optimizer):
        """Test competition factor calculation"""
        scheduled_time = datetime.now() + timedelta(hours=2)

        factor = ai_optimizer._calculate_competition_factor(scheduled_time, "instagram")

        assert isinstance(factor, (int, float))
        assert 0 < factor <= 1  # Should be between 0 and 1

    @pytest.mark.unit
    def test_generate_alternative_times(self, ai_optimizer):
        """Test alternative time generation"""
        base_time = datetime.now() + timedelta(hours=2)

        alternatives = ai_optimizer._generate_alternative_times("instagram", base_time)

        assert isinstance(alternatives, list)
        assert len(alternatives) <= 3

        for alt_time in alternatives:
            assert isinstance(alt_time, str)  # Returns formatted time strings

    @pytest.mark.unit
    def test_generate_reasoning(self, ai_optimizer):
        """Test reasoning generation"""
        base_time = datetime.now() + timedelta(hours=2)
        reasoning = ai_optimizer._generate_reasoning("instagram", "image", base_time, 350.5)

        assert isinstance(reasoning, list)
        assert len(reasoning) > 0
        assert all(isinstance(reason, str) for reason in reasoning)

    @pytest.mark.unit
    def test_different_platforms(self, ai_optimizer):
        """Test optimization works for different platforms"""
        platforms = ["instagram", "twitter", "linkedin", "facebook", "youtube"]
        scheduled_time = datetime.now() + timedelta(hours=2)

        for platform in platforms:
            result = ai_optimizer.predict_post_performance(
                platform=platform,
                post_type="text",
                scheduled_time=scheduled_time
            )

            assert isinstance(result, dict)
            assert "predicted_score" in result
            # Each platform should potentially give different results

    @pytest.mark.unit
    def test_different_post_types(self, ai_optimizer):
        """Test optimization works for different post types"""
        post_types = ["text", "image", "video", "carousel"]
        scheduled_time = datetime.now() + timedelta(hours=2)

        for post_type in post_types:
            result = ai_optimizer.predict_post_performance(
                platform="instagram",
                post_type=post_type,
                scheduled_time=scheduled_time
            )

            assert isinstance(result, dict)
            assert "predicted_score" in result

    @pytest.mark.unit
    def test_optimization_strategies(self, ai_optimizer, sample_historical_data):
        """Test different optimization strategies"""
        posts_data = [{
            "content": "Test post",
            "platform": "instagram",
            "post_type": "text",
            "pillar_id": 1
        }]

        strategies = [
            OptimizationStrategy.ENGAGEMENT_FOCUSED,
            OptimizationStrategy.BALANCED_REACH,
            OptimizationStrategy.FREQUENCY_OPTIMIZED,
            OptimizationStrategy.PILLAR_BALANCED
        ]

        for strategy in strategies:
            start_date = datetime.now()
            end_date = start_date + timedelta(days=7)
            result = ai_optimizer.optimize_schedule_batch(
                posts=posts_data,
                start_date=start_date,
                end_date=end_date,
                strategy=strategy
            )

            assert isinstance(result, OptimizationResult)
            assert hasattr(result, 'optimized_posts')

    @pytest.mark.unit
    def test_error_handling_invalid_platform(self, ai_optimizer):
        """Test error handling for invalid platform"""
        scheduled_time = datetime.now() + timedelta(hours=2)

        result = ai_optimizer.predict_post_performance(
            platform="invalid_platform",
            post_type="text",
            scheduled_time=scheduled_time
        )

        # Should handle gracefully, possibly with default values
        assert isinstance(result, dict)

    @pytest.mark.unit
    def test_error_handling_invalid_post_type(self, ai_optimizer):
        """Test error handling for invalid post type"""
        scheduled_time = datetime.now() + timedelta(hours=2)

        result = ai_optimizer.predict_post_performance(
            platform="instagram",
            post_type="invalid_type",
            scheduled_time=scheduled_time
        )

        # Should handle gracefully
        assert isinstance(result, dict)

    @pytest.mark.unit
    def test_historical_data_influence(self, ai_optimizer):
        """Test that historical data influences predictions"""
        scheduled_time = datetime.now() + timedelta(hours=2)

        # Prediction without historical data
        result_without_history = ai_optimizer.predict_post_performance(
            platform="instagram",
            post_type="image",
            scheduled_time=scheduled_time
        )

        # Prediction with historical data
        historical_data = [
            {
                "platform": "instagram",
                "post_type": "image",
                "likes": 200,
                "comments": 50,
                "created_at": scheduled_time - timedelta(days=1),
                "hour": scheduled_time.hour
            }
        ]

        result_with_history = ai_optimizer.predict_post_performance(
            platform="instagram",
            post_type="image",
            scheduled_time=scheduled_time,
            historical_data=historical_data
        )

        # Results should be different when historical data is provided
        assert result_without_history["predicted_score"] != result_with_history["predicted_score"] or \
               result_without_history["confidence"] != result_with_history["confidence"]

    @pytest.mark.integration
    def test_full_optimization_workflow(self, ai_optimizer, sample_historical_data):
        """Test complete optimization workflow"""
        # Step 1: Get real-time suggestions
        suggestions = ai_optimizer.get_real_time_suggestions(
            platform="instagram",
            post_type="image",
            current_schedule=[],
            content_length=100
        )

        assert isinstance(suggestions, list)

        # Step 2: Optimize schedule for multiple posts
        posts_data = [
            {
                "content": "Morning motivation",
                "platform": "instagram",
                "post_type": "image",
                "pillar_id": 1
            },
            {
                "content": "Product showcase",
                "platform": "instagram",
                "post_type": "video",
                "pillar_id": 2
            }
        ]

        start_date = datetime.now()
        end_date = start_date + timedelta(days=7)
        batch_result = ai_optimizer.optimize_schedule_batch(
            posts=posts_data,
            start_date=start_date,
            end_date=end_date,
            strategy=OptimizationStrategy.ENGAGEMENT_FOCUSED
        )

        assert hasattr(batch_result, 'optimized_posts')
        assert len(batch_result.optimized_posts) <= 2

        # Step 3: Forecast performance
        forecast = ai_optimizer.forecast_content_performance(
            posts=posts_data,
            forecast_days=14
        )

        assert "daily_breakdown" in forecast
        assert "insights" in forecast

    @pytest.mark.performance
    def test_optimization_performance(self, ai_optimizer):
        """Test optimization performance with larger datasets"""
        import time

        # Create larger dataset
        posts_data = []
        for i in range(50):
            posts_data.append({
                "content": f"Test post {i}",
                "platform": "instagram",
                "post_type": "text",
                "pillar_id": i % 5 + 1
            })

        start_time = time.time()
        start_date = datetime.now()
        end_date = start_date + timedelta(days=30)
        result = ai_optimizer.optimize_schedule_batch(
            posts=posts_data,
            start_date=start_date,
            end_date=end_date,
            strategy=OptimizationStrategy.ENGAGEMENT_FOCUSED
        )
        end_time = time.time()

        # Should complete in reasonable time
        processing_time = end_time - start_time
        assert processing_time < 10.0  # Should process 50 posts in under 10 seconds

        assert len(result.optimized_posts) <= 50  # May be fewer due to optimization constraints