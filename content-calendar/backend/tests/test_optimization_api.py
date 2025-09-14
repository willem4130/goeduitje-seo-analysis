"""
Comprehensive Test Suite for Optimization API Endpoints

This test suite provides extensive coverage for the optimization API, testing:
- Content analysis endpoints with quality scoring and improvement suggestions
- Real-time scheduling suggestions with competition analysis
- Batch optimization endpoints with multiple strategies
- AI service health monitoring and status reporting
- Performance forecasting and trend analysis
- Pattern analysis and content pillar optimization
- Error handling, validation, and edge cases
"""

import pytest
from datetime import datetime, timedelta
from typing import Dict, Any, List
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
import json

from main import app
from api.optimization import router
from services.ai_optimizer import AIOptimizer, OptimizationStrategy, OptimizationResult, ScheduleSuggestion
from services.content_analysis import ContentAnalyzer, ContentScore, ContentQuality, ContentPattern, PillarAnalysis
from models.content import SocialPost, ContentPillar, PlatformType, PostType, PostStatus


class TestOptimizationAPIEndpoints:
    """Test optimization API endpoint functionality"""

    @pytest.fixture
    def test_client(self, test_db_session):
        """Create test client with database override"""
        from api.content import get_db

        def override_get_db():
            yield test_db_session

        app.dependency_overrides[get_db] = override_get_db
        client = TestClient(app)
        yield client
        app.dependency_overrides.clear()

    @pytest.fixture
    def sample_optimization_request(self):
        """Sample batch optimization request"""
        return {
            "posts": [
                {
                    "content": "Amazing team building workshop! Join us for cooking and fun!",
                    "platform": "instagram",
                    "post_type": "image",
                    "pillar_id": 1,
                    "category": "workshop"
                },
                {
                    "content": "Professional development through team collaboration experiences.",
                    "platform": "linkedin",
                    "post_type": "text",
                    "pillar_id": 2,
                    "category": "business"
                },
                {
                    "content": "Behind the scenes: Our chefs preparing amazing meals!",
                    "platform": "facebook",
                    "post_type": "video",
                    "pillar_id": 3,
                    "category": "behind-scenes"
                }
            ],
            "start_date": (datetime.now() + timedelta(days=1)).isoformat(),
            "end_date": (datetime.now() + timedelta(days=14)).isoformat(),
            "strategy": "engagement_focused",
            "max_posts_per_day": 3,
            "pillar_balance": True
        }

    @pytest.fixture
    def sample_content_analysis_request(self):
        """Sample content analysis request"""
        return {
            "content": "🌍 Join us for an amazing international cooking workshop! Perfect for team building and discovering new flavors together. Book your spot now! 🚀",
            "platform": "instagram",
            "post_type": "image",
            "hashtags": "#cooking #teambuilding #international #goeduitje #workshop"
        }

    @pytest.fixture
    def created_posts_with_scores(self, test_db_session, created_content_pillars):
        """Create posts with actual scores for testing"""
        posts = []
        base_date = datetime.now() - timedelta(days=30)

        posts_data = [
            {
                "content": "International cooking workshop with amazing flavors!",
                "platform": PlatformType.INSTAGRAM,
                "post_type": PostType.IMAGE,
                "pillar_id": created_content_pillars[0].id,
                "actual_score": 450,
                "predicted_score": 420,
                "created_at": base_date + timedelta(days=1)
            },
            {
                "content": "Behind the scenes preparation for team workshops",
                "platform": PlatformType.FACEBOOK,
                "post_type": PostType.VIDEO,
                "pillar_id": created_content_pillars[1].id,
                "actual_score": 320,
                "predicted_score": 350,
                "created_at": base_date + timedelta(days=5)
            },
            {
                "content": "Professional team building strategies that work",
                "platform": PlatformType.LINKEDIN,
                "post_type": PostType.TEXT,
                "pillar_id": created_content_pillars[2].id,
                "actual_score": 280,
                "predicted_score": 300,
                "created_at": base_date + timedelta(days=10)
            }
        ]

        for post_data in posts_data:
            post = SocialPost(**post_data)
            test_db_session.add(post)
            posts.append(post)

        test_db_session.commit()

        for post in posts:
            test_db_session.refresh(post)

        return posts

    @pytest.mark.api
    def test_health_check_endpoint(self, test_client):
        """Test optimization service health check"""
        response = test_client.get("/api/optimization/health")

        assert response.status_code == 200
        data = response.json()

        # Verify health check structure
        assert "status" in data
        assert "services" in data
        assert "statistics" in data
        assert "capabilities" in data
        assert "timestamp" in data

        # Verify service statuses
        services = data["services"]
        assert "ai_optimizer" in services
        assert "content_analyzer" in services
        assert "database" in services

        # Verify capabilities
        capabilities = data["capabilities"]
        expected_capabilities = [
            "batch_optimization",
            "realtime_suggestions",
            "content_analysis",
            "pattern_recognition",
            "performance_forecasting",
            "hashtag_optimization",
            "similarity_detection"
        ]
        for capability in expected_capabilities:
            assert capability in capabilities

    @pytest.mark.api
    def test_batch_optimization_endpoint(self, test_client, sample_optimization_request):
        """Test batch schedule optimization endpoint"""
        response = test_client.post(
            "/api/optimization/schedule/batch",
            json=sample_optimization_request
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert data["success"] is True
        assert "optimization_result" in data
        assert "metadata" in data

        # Verify optimization result
        result = data["optimization_result"]
        assert "optimized_posts" in result
        assert "total_predicted_engagement" in result
        assert "optimization_score" in result
        assert "pillar_balance_score" in result
        assert "time_distribution_score" in result
        assert "warnings" in result
        assert "suggestions" in result

        # Verify metadata
        metadata = data["metadata"]
        assert "total_posts" in metadata
        assert "scheduled_posts" in metadata
        assert "unscheduled_posts" in metadata
        assert "optimization_strategy" in metadata
        assert "date_range" in metadata

        # Verify values
        assert result["optimization_score"] >= 0
        assert result["total_predicted_engagement"] >= 0
        assert metadata["total_posts"] == len(sample_optimization_request["posts"])
        assert metadata["optimization_strategy"] == "engagement_focused"

    @pytest.mark.api
    def test_batch_optimization_validation_errors(self, test_client):
        """Test batch optimization validation errors"""
        # Test with invalid date range
        invalid_request = {
            "posts": [{"content": "test", "platform": "instagram", "post_type": "text"}],
            "start_date": (datetime.now() + timedelta(days=10)).isoformat(),
            "end_date": (datetime.now() + timedelta(days=5)).isoformat(),  # End before start
            "strategy": "engagement_focused"
        }

        response = test_client.post(
            "/api/optimization/schedule/batch",
            json=invalid_request
        )

        assert response.status_code == 400
        assert "End date must be after start date" in response.json()["detail"]

        # Test with empty posts
        empty_request = {
            "posts": [],
            "start_date": (datetime.now() + timedelta(days=1)).isoformat(),
            "end_date": (datetime.now() + timedelta(days=14)).isoformat(),
            "strategy": "engagement_focused"
        }

        response = test_client.post(
            "/api/optimization/schedule/batch",
            json=empty_request
        )

        assert response.status_code == 400
        assert "At least one post is required" in response.json()["detail"]

    @pytest.mark.api
    def test_realtime_suggestions_endpoint(self, test_client):
        """Test real-time scheduling suggestions endpoint"""
        request_data = {
            "platform": "instagram",
            "post_type": "image",
            "current_schedule": [
                (datetime.now() + timedelta(days=1, hours=14)).isoformat(),
                (datetime.now() + timedelta(days=2, hours=19)).isoformat()
            ],
            "content_length": 150
        }

        response = test_client.post(
            "/api/optimization/suggestions/realtime",
            json=request_data
        )

        assert response.status_code == 200
        suggestions = response.json()

        assert isinstance(suggestions, list)
        assert len(suggestions) <= 10  # Should limit suggestions

        for suggestion in suggestions:
            # Verify suggestion structure
            assert "datetime" in suggestion
            assert "predicted_score" in suggestion
            assert "confidence" in suggestion
            assert "platform" in suggestion
            assert "post_type" in suggestion
            assert "reasoning" in suggestion
            assert "competition_score" in suggestion
            assert "day_of_week" in suggestion
            assert "time_slot" in suggestion
            assert "relative_timing" in suggestion

            # Verify values
            assert suggestion["platform"] == "instagram"
            assert suggestion["post_type"] == "image"
            assert suggestion["predicted_score"] > 0
            assert 0 <= suggestion["confidence"] <= 1
            assert suggestion["competition_score"] >= 0

    @pytest.mark.api
    def test_content_analysis_endpoint(self, test_client, sample_content_analysis_request):
        """Test content quality analysis endpoint"""
        response = test_client.post(
            "/api/optimization/analyze/content",
            json=sample_content_analysis_request
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert data["success"] is True
        assert "content_analysis" in data
        assert "engagement_prediction" in data
        assert "content_metrics" in data

        # Verify content analysis
        analysis = data["content_analysis"]
        assert "overall_score" in analysis
        assert "quality_level" in analysis
        assert "detailed_scores" in analysis
        assert "strengths" in analysis
        assert "improvement_suggestions" in analysis

        # Verify detailed scores
        detailed_scores = analysis["detailed_scores"]
        assert "readability" in detailed_scores
        assert "engagement_potential" in detailed_scores
        assert "hashtag_effectiveness" in detailed_scores
        assert "length_optimization" in detailed_scores

        # Verify score ranges
        assert 0 <= analysis["overall_score"] <= 100
        assert analysis["quality_level"] in ["excellent", "good", "average", "needs_improvement"]

        # Verify engagement prediction
        engagement = data["engagement_prediction"]
        assert "predicted_engagement" in engagement
        assert "confidence" in engagement
        assert "engagement_factors" in engagement

        # Verify content metrics
        metrics = data["content_metrics"]
        assert metrics["platform"] == "instagram"
        assert metrics["post_type"] == "image"
        assert metrics["character_count"] > 0
        assert metrics["word_count"] > 0

    @pytest.mark.api
    def test_content_analysis_validation_errors(self, test_client):
        """Test content analysis validation errors"""
        # Test with invalid platform
        invalid_request = {
            "content": "Valid content here",
            "platform": "invalid_platform",
            "post_type": "text"
        }

        response = test_client.post(
            "/api/optimization/analyze/content",
            json=invalid_request
        )

        assert response.status_code == 422  # Validation error

        # Test with empty content
        empty_request = {
            "content": "",
            "platform": "instagram",
            "post_type": "image"
        }

        response = test_client.post(
            "/api/optimization/analyze/content",
            json=empty_request
        )

        assert response.status_code == 422  # Validation error

    @pytest.mark.api
    def test_performance_forecasting_endpoint(self, test_client):
        """Test performance forecasting endpoint"""
        posts_data = [
            {
                "platform": "instagram",
                "post_type": "image",
                "scheduled_date": (datetime.now() + timedelta(days=1)).isoformat(),
                "content": "Amazing team workshop!",
                "pillar_id": 1
            },
            {
                "platform": "linkedin",
                "post_type": "text",
                "scheduled_date": (datetime.now() + timedelta(days=2)).isoformat(),
                "content": "Professional development insights",
                "pillar_id": 2
            }
        ]

        response = test_client.post(
            "/api/optimization/forecast/performance",
            json=posts_data,
            params={"forecast_days": 14}
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert data["success"] is True
        assert "forecast" in data
        assert "pillar_insights" in data
        assert "recommendations" in data
        assert "metadata" in data

        # Verify forecast structure
        forecast = data["forecast"]
        assert "forecast_period_days" in forecast
        assert "total_predicted_engagement" in forecast
        assert "average_daily_engagement" in forecast
        assert "daily_breakdown" in forecast
        assert "platform_breakdown" in forecast
        assert "pillar_performance" in forecast
        assert "insights" in forecast

        # Verify values
        assert forecast["forecast_period_days"] == 14
        assert forecast["total_predicted_engagement"] >= 0
        assert forecast["average_daily_engagement"] >= 0

        # Verify metadata
        metadata = data["metadata"]
        assert metadata["total_posts_analyzed"] == 2
        assert metadata["forecast_period"] == 14

    @pytest.mark.api
    def test_pattern_analysis_endpoint(self, test_client, created_posts_with_scores):
        """Test content pattern analysis endpoint"""
        response = test_client.post(
            "/api/optimization/analyze/patterns",
            params={"min_frequency": 2, "days_back": 60}
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert data["success"] is True
        assert "patterns" in data
        assert "analysis_summary" in data
        assert "insights" in data

        # Verify analysis summary
        summary = data["analysis_summary"]
        assert "total_posts_analyzed" in summary
        assert "patterns_found" in summary
        assert "analysis_period_days" in summary
        assert "min_frequency_threshold" in summary

        assert summary["analysis_period_days"] == 60
        assert summary["min_frequency_threshold"] == 2

        # Verify patterns structure if found
        patterns = data["patterns"]
        for pattern in patterns:
            assert "type" in pattern
            assert "frequency" in pattern
            assert "performance_impact" in pattern
            assert "examples" in pattern
            assert "recommendation" in pattern

            assert pattern["frequency"] >= 2
            assert pattern["performance_impact"] >= 0

    @pytest.mark.api
    def test_pillar_analysis_endpoint(self, test_client, created_content_pillars, created_posts_with_scores):
        """Test pillar performance analysis endpoint"""
        response = test_client.post(
            "/api/optimization/analyze/pillars",
            params={"days_back": 60}
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert data["success"] is True
        assert "pillar_analysis" in data
        assert "summary" in data
        assert "recommendations" in data

        # Verify summary
        summary = data["summary"]
        assert "total_pillars_analyzed" in summary
        assert "total_posts_analyzed" in summary
        assert "overall_average_performance" in summary
        assert "analysis_period_days" in summary

        assert summary["analysis_period_days"] == 60

        # Verify pillar analysis structure
        pillar_analysis = data["pillar_analysis"]
        for analysis in pillar_analysis:
            assert "pillar_id" in analysis
            assert "pillar_name" in analysis
            assert "metrics" in analysis
            assert "top_content" in analysis
            assert "themes" in analysis
            assert "suggestions" in analysis

            # Verify metrics
            metrics = analysis["metrics"]
            assert "post_count" in metrics
            assert "average_performance" in metrics
            assert "engagement_trend" in metrics

            assert metrics["post_count"] >= 0
            assert metrics["average_performance"] >= 0
            assert metrics["engagement_trend"] in ["improving", "declining", "stable", "insufficient_data"]

    @pytest.mark.api
    def test_hashtag_optimization_endpoint(self, test_client):
        """Test hashtag optimization endpoint"""
        request_data = {
            "content": "Behind the scenes of our amazing cooking workshop! Watch our chefs prepare international dishes while teams collaborate in the kitchen.",
            "platform": "instagram",
            "pillar_name": "Kijkje in de keuken",
            "current_hashtags": ["#cooking", "#workshop"]
        }

        response = test_client.post(
            "/api/optimization/optimize/hashtags",
            json=request_data
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert data["success"] is True
        assert "hashtag_optimization" in data
        assert "content_analysis" in data

        # Verify hashtag optimization
        optimization = data["hashtag_optimization"]
        assert "suggested_hashtags" in optimization
        assert "optimal_count" in optimization
        assert "platform_guidelines" in optimization
        assert "optimization_tips" in optimization

        # Verify suggestions
        suggestions = optimization["suggested_hashtags"]
        assert isinstance(suggestions, list)
        assert len(suggestions) > 0

        # Should not duplicate current hashtags
        current_lower = ["cooking", "workshop"]
        for tag in suggestions:
            tag_clean = tag.lower().replace("#", "")
            assert tag_clean not in current_lower

    @pytest.mark.api
    def test_similarity_check_endpoint(self, test_client, created_posts_with_scores):
        """Test content similarity detection endpoint"""
        request_data = {
            "content": "🌍 Join us for an incredible international cooking workshop! Discover amazing flavors from around the world while building team connections.",
            "similarity_threshold": 0.7,
            "days_back": 60
        }

        response = test_client.post(
            "/api/optimization/check/similarity",
            json=request_data
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert data["success"] is True
        assert "similarity_analysis" in data
        assert "analysis_parameters" in data

        # Verify similarity analysis
        analysis = data["similarity_analysis"]
        assert "diversity_score" in analysis
        assert "similar_posts_found" in analysis
        assert "similar_posts" in analysis
        assert "recommendations" in analysis
        assert "overall_similarity" in analysis

        # Verify values
        assert 0 <= analysis["diversity_score"] <= 100
        assert analysis["similar_posts_found"] >= 0
        assert isinstance(analysis["similar_posts"], list)
        assert len(analysis["similar_posts"]) <= 3  # Should return top 3

        # Verify analysis parameters
        params = data["analysis_parameters"]
        assert params["similarity_threshold"] == 0.7
        assert params["days_back"] == 60

    @pytest.mark.api
    def test_performance_prediction_endpoint(self, test_client):
        """Test content performance prediction endpoint"""
        future_time = datetime.now() + timedelta(days=2, hours=14)

        request_data = {
            "content": "Exciting announcement! 🎉 We are launching new team building workshops combining cooking and city exploration. Perfect for companies looking to strengthen team bonds!",
            "platform": "linkedin",
            "post_type": "image",
            "scheduled_time": future_time.isoformat(),
            "hashtags": "#teambuilding #announcement #corporate #workshop",
            "pillar_id": 1
        }

        response = test_client.post(
            "/api/optimization/predict/performance",
            json=request_data
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert data["success"] is True
        assert "performance_prediction" in data
        assert "scheduling_info" in data
        assert "recommendations" in data

        # Verify performance prediction
        prediction = data["performance_prediction"]
        assert "combined_score" in prediction
        assert "combined_confidence" in prediction
        assert "time_based_prediction" in prediction
        assert "content_based_prediction" in prediction

        # Verify values
        assert prediction["combined_score"] > 0
        assert 0 <= prediction["combined_confidence"] <= 1

        # Verify scheduling info
        scheduling = data["scheduling_info"]
        assert scheduling["platform"] == "linkedin"
        assert scheduling["post_type"] == "image"
        assert "day_of_week" in scheduling
        assert "hour" in scheduling


class TestOptimizationAPIErrorHandling:
    """Test error handling and edge cases for optimization API"""

    @pytest.fixture
    def test_client(self, test_db_session):
        """Create test client with database override"""
        from api.content import get_db

        def override_get_db():
            yield test_db_session

        app.dependency_overrides[get_db] = override_get_db
        client = TestClient(app)
        yield client
        app.dependency_overrides.clear()

    @pytest.mark.api
    def test_malformed_json_requests(self, test_client):
        """Test handling of malformed JSON requests"""
        # Test with invalid JSON
        response = test_client.post(
            "/api/optimization/analyze/content",
            data="invalid json data",
            headers={"Content-Type": "application/json"}
        )

        assert response.status_code == 422

    @pytest.mark.api
    def test_missing_required_fields(self, test_client):
        """Test handling of missing required fields"""
        # Test content analysis with missing content
        incomplete_request = {
            "platform": "instagram",
            "post_type": "image"
            # Missing 'content' field
        }

        response = test_client.post(
            "/api/optimization/analyze/content",
            json=incomplete_request
        )

        assert response.status_code == 422

    @pytest.mark.api
    def test_invalid_field_values(self, test_client):
        """Test handling of invalid field values"""
        # Test with invalid platform value
        invalid_request = {
            "content": "Valid content",
            "platform": "invalid_platform",
            "post_type": "text"
        }

        response = test_client.post(
            "/api/optimization/analyze/content",
            json=invalid_request
        )

        assert response.status_code == 422

        # Test with invalid post type
        invalid_request2 = {
            "content": "Valid content",
            "platform": "instagram",
            "post_type": "invalid_type"
        }

        response = test_client.post(
            "/api/optimization/analyze/content",
            json=invalid_request2
        )

        assert response.status_code == 422

    @pytest.mark.api
    def test_extreme_parameter_values(self, test_client):
        """Test handling of extreme parameter values"""
        # Test with very large content
        large_content = "A" * 5000  # Exceeds max length

        large_request = {
            "content": large_content,
            "platform": "instagram",
            "post_type": "text"
        }

        response = test_client.post(
            "/api/optimization/analyze/content",
            json=large_request
        )

        assert response.status_code == 422

    @pytest.mark.api
    def test_database_error_handling(self, test_client):
        """Test handling of database errors"""
        with patch('api.optimization.get_database_session') as mock_db:
            # Simulate database connection error
            mock_db.side_effect = Exception("Database connection failed")

            request_data = {
                "content": "Test content",
                "platform": "instagram",
                "post_type": "text"
            }

            response = test_client.post(
                "/api/optimization/analyze/content",
                json=request_data
            )

            # Should handle database errors gracefully
            assert response.status_code in [500, 503]

    @pytest.mark.api
    def test_service_unavailable_simulation(self, test_client):
        """Test handling when AI services are unavailable"""
        with patch('services.ai_optimizer.AIOptimizer.predict_post_performance') as mock_predict:
            # Simulate service error
            mock_predict.side_effect = Exception("AI service unavailable")

            future_time = datetime.now() + timedelta(days=1, hours=14)

            request_data = {
                "content": "Test content for prediction",
                "platform": "instagram",
                "post_type": "image",
                "scheduled_time": future_time.isoformat()
            }

            response = test_client.post(
                "/api/optimization/predict/performance",
                json=request_data
            )

            assert response.status_code == 500


class TestOptimizationAPIPerformance:
    """Test performance characteristics of optimization API"""

    @pytest.fixture
    def test_client(self, test_db_session):
        """Create test client with database override"""
        from api.content import get_db

        def override_get_db():
            yield test_db_session

        app.dependency_overrides[get_db] = override_get_db
        client = TestClient(app)
        yield client
        app.dependency_overrides.clear()

    @pytest.mark.api
    @pytest.mark.performance
    def test_batch_optimization_performance(self, test_client):
        """Test batch optimization performance with larger datasets"""
        # Create larger post set
        large_post_set = []
        for i in range(25):  # 25 posts to optimize
            large_post_set.append({
                "content": f"Test post content {i} with team building and workshop elements",
                "platform": ["instagram", "linkedin", "facebook"][i % 3],
                "post_type": ["text", "image", "video"][i % 3],
                "pillar_id": (i % 3) + 1,
                "category": f"category_{i % 5}"
            })

        optimization_request = {
            "posts": large_post_set,
            "start_date": (datetime.now() + timedelta(days=1)).isoformat(),
            "end_date": (datetime.now() + timedelta(days=30)).isoformat(),
            "strategy": "engagement_focused",
            "max_posts_per_day": 3,
            "pillar_balance": True
        }

        import time
        start_time = time.time()

        response = test_client.post(
            "/api/optimization/schedule/batch",
            json=optimization_request
        )

        execution_time = time.time() - start_time

        # Performance requirements
        assert execution_time < 15.0  # Should complete within 15 seconds
        assert response.status_code == 200

        data = response.json()
        assert data["success"] is True
        assert len(data["optimization_result"]["optimized_posts"]) > 0

    @pytest.mark.api
    @pytest.mark.performance
    def test_concurrent_api_requests(self, test_client):
        """Test handling of concurrent API requests"""
        import threading
        import time

        results = []
        errors = []

        def make_request():
            try:
                request_data = {
                    "content": "Concurrent test content for analysis",
                    "platform": "instagram",
                    "post_type": "image"
                }

                response = test_client.post(
                    "/api/optimization/analyze/content",
                    json=request_data
                )
                results.append(response.status_code)
            except Exception as e:
                errors.append(e)

        # Create multiple concurrent requests
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)

        # Start all requests
        start_time = time.time()
        for thread in threads:
            thread.start()

        # Wait for completion
        for thread in threads:
            thread.join()

        execution_time = time.time() - start_time

        # Verify concurrent handling
        assert len(errors) == 0  # No errors should occur
        assert len(results) == 5  # All requests should complete
        assert all(status == 200 for status in results)  # All should succeed
        assert execution_time < 10.0  # Should complete within 10 seconds

    @pytest.mark.api
    def test_response_time_requirements(self, test_client):
        """Test API response time requirements"""
        import time

        endpoints_and_data = [
            ("/api/optimization/health", "GET", None),
            ("/api/optimization/analyze/content", "POST", {
                "content": "Test content for performance analysis",
                "platform": "instagram",
                "post_type": "image"
            }),
            ("/api/optimization/suggestions/realtime", "POST", {
                "platform": "linkedin",
                "post_type": "text",
                "current_schedule": []
            }),
            ("/api/optimization/optimize/hashtags", "POST", {
                "content": "Test content for hashtag optimization",
                "platform": "instagram"
            })
        ]

        for endpoint, method, data in endpoints_and_data:
            start_time = time.time()

            if method == "GET":
                response = test_client.get(endpoint)
            else:
                response = test_client.post(endpoint, json=data)

            execution_time = time.time() - start_time

            # Response time requirements
            assert execution_time < 5.0  # Should respond within 5 seconds
            assert response.status_code in [200, 201]


class TestOptimizationAPIIntegration:
    """Integration tests for complete API workflows"""

    @pytest.fixture
    def test_client(self, test_db_session):
        """Create test client with database override"""
        from api.content import get_db

        def override_get_db():
            yield test_db_session

        app.dependency_overrides[get_db] = override_get_db
        client = TestClient(app)
        yield client
        app.dependency_overrides.clear()

    @pytest.mark.integration
    def test_complete_content_optimization_workflow(self, test_client, created_content_pillars):
        """Test complete content optimization workflow through API"""
        # Step 1: Analyze content quality
        content = "🌍 Join our amazing international cooking workshop! Perfect for team building and discovering new flavors together. Book your spot now! 🚀"

        analysis_response = test_client.post(
            "/api/optimization/analyze/content",
            json={
                "content": content,
                "platform": "instagram",
                "post_type": "image",
                "hashtags": "#cooking #teambuilding #international"
            }
        )

        assert analysis_response.status_code == 200
        analysis_data = analysis_response.json()

        # Step 2: Get hashtag suggestions
        hashtag_response = test_client.post(
            "/api/optimization/optimize/hashtags",
            json={
                "content": content,
                "platform": "instagram",
                "pillar_name": "Proef de wereld",
                "current_hashtags": ["#cooking", "#teambuilding"]
            }
        )

        assert hashtag_response.status_code == 200
        hashtag_data = hashtag_response.json()

        # Step 3: Check content similarity
        similarity_response = test_client.post(
            "/api/optimization/check/similarity",
            json={
                "content": content,
                "similarity_threshold": 0.7,
                "days_back": 30
            }
        )

        assert similarity_response.status_code == 200
        similarity_data = similarity_response.json()

        # Step 4: Get scheduling suggestions
        suggestions_response = test_client.post(
            "/api/optimization/suggestions/realtime",
            json={
                "platform": "instagram",
                "post_type": "image",
                "current_schedule": [],
                "content_length": len(content)
            }
        )

        assert suggestions_response.status_code == 200
        suggestions_data = suggestions_response.json()

        # Step 5: Predict performance for optimal time
        if suggestions_data and len(suggestions_data) > 0:
            optimal_time = suggestions_data[0]["datetime"]

            prediction_response = test_client.post(
                "/api/optimization/predict/performance",
                json={
                    "content": content,
                    "platform": "instagram",
                    "post_type": "image",
                    "scheduled_time": optimal_time,
                    "hashtags": " ".join(hashtag_data["hashtag_optimization"]["suggested_hashtags"][:8]),
                    "pillar_id": created_content_pillars[0].id
                }
            )

            assert prediction_response.status_code == 200
            prediction_data = prediction_response.json()

            # Verify workflow coherence
            assert analysis_data["success"] is True
            assert hashtag_data["success"] is True
            assert similarity_data["success"] is True
            assert len(suggestions_data) > 0
            assert prediction_data["success"] is True

            # Quality should correlate with predicted performance
            quality_score = analysis_data["content_analysis"]["overall_score"]
            predicted_performance = prediction_data["performance_prediction"]["combined_score"]

            if quality_score > 80:
                assert predicted_performance > 200  # Good quality should predict good performance

    @pytest.mark.integration
    @pytest.mark.slow
    def test_comprehensive_content_calendar_optimization(self, test_client, created_content_pillars):
        """Test comprehensive content calendar optimization workflow"""
        # Create comprehensive post set representing a real content calendar
        calendar_posts = []

        # Different content types across pillars
        content_themes = {
            1: ["International cooking workshop with global flavors", "Cultural food exploration with teams", "World cuisine team building experience"],
            2: ["Behind the scenes kitchen preparation", "Chef preparation for workshop sessions", "Cooking setup and team coordination"],
            3: ["Team building tips for corporate events", "Professional development through collaboration", "Effective team workshop strategies"],
            4: ["Workshop announcement and updates", "New program launches", "Event scheduling and bookings"]
        }

        for pillar_id in range(1, 5):
            for theme_idx, theme in enumerate(content_themes.get(pillar_id, [])):
                for platform in ["instagram", "linkedin", "facebook"]:
                    calendar_posts.append({
                        "content": f"{theme} - {platform} version with platform-specific elements",
                        "platform": platform,
                        "post_type": ["image", "text", "video"][theme_idx % 3],
                        "pillar_id": pillar_id,
                        "category": f"pillar_{pillar_id}_theme_{theme_idx}"
                    })

        # Step 1: Batch optimize the entire calendar
        optimization_response = test_client.post(
            "/api/optimization/schedule/batch",
            json={
                "posts": calendar_posts,
                "start_date": (datetime.now() + timedelta(days=1)).isoformat(),
                "end_date": (datetime.now() + timedelta(days=60)).isoformat(),
                "strategy": "pillar_balanced",
                "max_posts_per_day": 4,
                "pillar_balance": True
            }
        )

        assert optimization_response.status_code == 200
        optimization_data = optimization_response.json()

        # Step 2: Forecast performance of optimized calendar
        optimized_posts = optimization_data["optimization_result"]["optimized_posts"]

        forecast_response = test_client.post(
            "/api/optimization/forecast/performance",
            json=optimized_posts,
            params={"forecast_days": 60}
        )

        assert forecast_response.status_code == 200
        forecast_data = forecast_response.json()

        # Step 3: Analyze patterns in the optimized calendar
        # This would typically be done after some posts are published with actual scores
        pattern_response = test_client.post(
            "/api/optimization/analyze/patterns",
            params={"min_frequency": 3, "days_back": 90}
        )

        assert pattern_response.status_code == 200
        pattern_data = pattern_response.json()

        # Verify comprehensive optimization results
        assert optimization_data["success"] is True
        assert len(optimized_posts) > 0
        assert optimization_data["optimization_result"]["optimization_score"] > 0

        assert forecast_data["success"] is True
        assert forecast_data["forecast"]["total_predicted_engagement"] > 0

        assert pattern_data["success"] is True

        # Verify pillar balance in optimized posts
        pillar_counts = {}
        for post in optimized_posts:
            pillar_id = post.get("pillar_id")
            if pillar_id:
                pillar_counts[pillar_id] = pillar_counts.get(pillar_id, 0) + 1

        # Should have reasonable distribution across pillars
        if len(pillar_counts) > 1:
            max_count = max(pillar_counts.values())
            min_count = min(pillar_counts.values())
            balance_ratio = max_count / max(min_count, 1)
            assert balance_ratio <= 3.0  # Not too imbalanced