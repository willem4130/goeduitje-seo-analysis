"""
Comprehensive API Tests for Content Calendar FastAPI Application

This test suite covers:
- Content pillars management endpoints
- Social media posts CRUD operations
- Calendar integration and scheduling
- Performance prediction and analytics
- AI-powered scheduling optimization
- Legacy endpoint compatibility
- Error handling and edge cases
- Performance and load testing
"""

import pytest
from datetime import datetime, timedelta
from typing import Dict, Any, List
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from models import ContentPillar, SocialPost, ScheduledPost
from models.content import PlatformType, PostStatus, PostType


class TestHealthEndpoint:
    """Test basic health and root endpoints"""

    @pytest.mark.unit
    def test_root_endpoint(self, test_client: TestClient):
        """Test root endpoint returns comprehensive API information"""
        response = test_client.get("/")

        assert response.status_code == 200
        data = response.json()

        # Test basic information
        assert data["message"] == "Content Calendar API is running"
        assert data["version"] == "1.0.0"
        assert data["docs"] == "/docs"

        # Test API endpoints structure
        assert "api_endpoints" in data
        api_endpoints = data["api_endpoints"]
        expected_endpoints = {
            "social_media": "/api/social",
            "content_pillars": "/api/social/pillars",
            "posts": "/api/social/posts",
            "calendar": "/api/social/calendar",
            "analytics": "/api/social/analytics",
            "legacy": "/api/social/legacy"
        }

        for key, expected_path in expected_endpoints.items():
            assert key in api_endpoints
            assert api_endpoints[key] == expected_path


class TestContentPillarsAPI:
    """Test content pillars management endpoints"""

    @pytest.mark.api
    def test_get_empty_pillars(self, test_client: TestClient):
        """Test getting pillars when none exist"""
        response = test_client.get("/api/social/pillars")

        assert response.status_code == 200
        assert response.json() == []

    @pytest.mark.api
    def test_create_content_pillar(self, test_client: TestClient):
        """Test creating a new content pillar"""
        pillar_data = {
            "name": "Test Pillar",
            "color": "#FF5733",
            "description": "A test content pillar"
        }

        response = test_client.post("/api/social/pillars", json=pillar_data)

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == pillar_data["name"]
        assert data["color"] == pillar_data["color"]
        assert data["description"] == pillar_data["description"]
        assert "id" in data
        assert "created_at" in data

    @pytest.mark.api
    def test_get_all_pillars(self, test_client: TestClient, created_content_pillars: List[ContentPillar]):
        """Test retrieving all content pillars"""
        response = test_client.get("/api/social/pillars")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == len(created_content_pillars)

        # Verify pillar data
        pillar_names = {pillar["name"] for pillar in data}
        expected_names = {pillar.name for pillar in created_content_pillars}
        assert pillar_names == expected_names

    @pytest.mark.api
    def test_get_single_pillar(self, test_client: TestClient, created_content_pillars: List[ContentPillar]):
        """Test retrieving a single content pillar by ID"""
        pillar = created_content_pillars[0]

        response = test_client.get(f"/api/social/pillars/{pillar.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == pillar.id
        assert data["name"] == pillar.name
        assert data["color"] == pillar.color

    @pytest.mark.api
    def test_get_nonexistent_pillar(self, test_client: TestClient):
        """Test retrieving a nonexistent pillar returns 404"""
        response = test_client.get("/api/social/pillars/99999")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.api
    def test_create_pillar_validation(self, test_client: TestClient):
        """Test pillar creation with invalid data"""
        # Missing required fields
        invalid_data = {"color": "#FF5733"}

        response = test_client.post("/api/social/pillars", json=invalid_data)

        assert response.status_code == 422  # Validation error


class TestSocialPostsAPI:
    """Test social media posts management endpoints"""

    @pytest.mark.api
    def test_get_empty_posts(self, test_client: TestClient):
        """Test getting posts when none exist"""
        response = test_client.get("/api/social/posts")

        assert response.status_code == 200
        assert response.json() == []

    @pytest.mark.api
    def test_create_social_post(self, test_client: TestClient, created_content_pillars: List[ContentPillar]):
        """Test creating a new social media post"""
        pillar = created_content_pillars[0]
        post_data = {
            "content": "Test social media post content 🚀",
            "platform": "instagram",
            "category": "test",
            "pillar_id": pillar.id,
            "scheduled_date": (datetime.utcnow() + timedelta(days=1)).isoformat(),
            "status": "draft",
            "post_type": "text",
            "hashtags": "#test #socialmedia"
        }

        response = test_client.post("/api/social/posts", json=post_data)

        assert response.status_code == 200
        data = response.json()
        assert data["content"] == post_data["content"]
        assert data["platform"] == post_data["platform"]
        assert data["pillar_id"] == pillar.id
        assert data["predicted_score"] > 0  # Should have AI prediction
        assert "id" in data
        assert "created_at" in data

    @pytest.mark.api
    def test_get_all_posts(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test retrieving all social media posts"""
        response = test_client.get("/api/social/posts")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == len(created_social_posts)

    @pytest.mark.api
    def test_filter_posts_by_platform(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test filtering posts by platform"""
        response = test_client.get("/api/social/posts?platform=instagram")

        assert response.status_code == 200
        data = response.json()

        # All returned posts should be Instagram posts
        for post in data:
            assert post["platform"] == "instagram"

    @pytest.mark.api
    def test_filter_posts_by_status(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test filtering posts by status"""
        response = test_client.get("/api/social/posts?status=scheduled")

        assert response.status_code == 200
        data = response.json()

        # All returned posts should be scheduled
        for post in data:
            assert post["status"] == "scheduled"

    @pytest.mark.api
    def test_filter_posts_by_pillar(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test filtering posts by content pillar"""
        pillar_id = created_social_posts[0].pillar_id
        response = test_client.get(f"/api/social/posts?pillar_id={pillar_id}")

        assert response.status_code == 200
        data = response.json()

        # All returned posts should belong to the specified pillar
        for post in data:
            assert post["pillar_id"] == pillar_id

    @pytest.mark.api
    def test_get_posts_by_platform_endpoint(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test platform-specific posts endpoint"""
        response = test_client.get("/api/social/posts/platform/linkedin")

        assert response.status_code == 200
        data = response.json()

        # All returned posts should be LinkedIn posts
        for post in data:
            assert post["platform"] == "linkedin"

    @pytest.mark.api
    def test_get_single_post(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test retrieving a single post by ID"""
        post = created_social_posts[0]

        response = test_client.get(f"/api/social/posts/{post.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == post.id
        assert data["content"] == post.content

    @pytest.mark.api
    def test_update_social_post(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test updating a social media post"""
        post = created_social_posts[0]
        updated_data = {
            "content": "Updated post content 📝",
            "platform": post.platform,
            "status": "published",
            "post_type": post.post_type,
            "scheduled_date": (datetime.utcnow() + timedelta(days=2)).isoformat()
        }

        response = test_client.put(f"/api/social/posts/{post.id}", json=updated_data)

        assert response.status_code == 200
        data = response.json()
        assert data["content"] == updated_data["content"]
        assert data["status"] == updated_data["status"]
        assert "updated_at" in data

    @pytest.mark.api
    def test_delete_social_post(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test deleting a social media post"""
        post = created_social_posts[0]

        response = test_client.delete(f"/api/social/posts/{post.id}")

        assert response.status_code == 200
        assert "deleted successfully" in response.json()["message"]

        # Verify post is actually deleted
        get_response = test_client.get(f"/api/social/posts/{post.id}")
        assert get_response.status_code == 404

    @pytest.mark.api
    def test_post_crud_operations(self, test_client: TestClient, created_content_pillars: List[ContentPillar]):
        """Test complete CRUD cycle for social posts"""
        pillar = created_content_pillars[0]

        # Create
        create_data = {
            "content": "CRUD test post 🔄",
            "platform": "facebook",
            "pillar_id": pillar.id,
            "post_type": "image"
        }
        create_response = test_client.post("/api/social/posts", json=create_data)
        assert create_response.status_code == 200
        post_id = create_response.json()["id"]

        # Read
        read_response = test_client.get(f"/api/social/posts/{post_id}")
        assert read_response.status_code == 200
        assert read_response.json()["content"] == create_data["content"]

        # Update
        update_data = {**create_data, "content": "Updated CRUD test post ✅"}
        update_response = test_client.put(f"/api/social/posts/{post_id}", json=update_data)
        assert update_response.status_code == 200
        assert update_response.json()["content"] == update_data["content"]

        # Delete
        delete_response = test_client.delete(f"/api/social/posts/{post_id}")
        assert delete_response.status_code == 200


class TestCalendarIntegration:
    """Test calendar integration endpoints"""

    @pytest.mark.api
    def test_get_calendar_events(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test retrieving calendar events"""
        response = test_client.get("/api/social/calendar")

        assert response.status_code == 200
        data = response.json()

        # Should return calendar events for scheduled posts
        scheduled_posts = [post for post in created_social_posts if post.scheduled_date]
        assert len(data) >= len(scheduled_posts)

        # Verify event structure
        if data:
            event = data[0]
            assert "id" in event
            assert "title" in event
            assert "content" in event
            assert "platform" in event
            assert "date" in event
            assert "status" in event

    @pytest.mark.api
    def test_filter_calendar_by_date_range(self, test_client: TestClient, created_social_posts: List[SocialPost]):
        """Test filtering calendar events by date range"""
        start_date = datetime.utcnow().isoformat()
        end_date = (datetime.utcnow() + timedelta(days=30)).isoformat()

        response = test_client.get(f"/api/social/calendar?start_date={start_date}&end_date={end_date}")

        assert response.status_code == 200
        data = response.json()

        # All events should be within the date range
        for event in data:
            event_date = datetime.fromisoformat(event["date"])
            assert datetime.fromisoformat(start_date) <= event_date <= datetime.fromisoformat(end_date)


class TestPerformancePrediction:
    """Test AI performance prediction endpoints"""

    @pytest.mark.api
    def test_performance_prediction(self, test_client: TestClient):
        """Test performance prediction endpoint"""
        prediction_params = {
            "platform": "instagram",
            "post_type": "video",
            "scheduled_time": (datetime.utcnow() + timedelta(days=1, hours=14)).isoformat()
        }

        response = test_client.post("/api/social/predict", params=prediction_params)

        assert response.status_code == 200
        data = response.json()
        assert data["platform"] == prediction_params["platform"]
        assert data["post_type"] == prediction_params["post_type"]
        assert "predicted_score" in data
        assert "confidence" in data
        assert "optimal_times" in data
        assert data["predicted_score"] > 0
        assert 0 <= data["confidence"] <= 1

    @pytest.mark.api
    def test_optimal_times_endpoint(self, test_client: TestClient):
        """Test optimal posting times endpoint"""
        platforms = ["instagram", "linkedin", "facebook"]

        for platform in platforms:
            response = test_client.get(f"/api/social/analytics/optimal-times/{platform}")

            assert response.status_code == 200
            data = response.json()
            assert "best_days" in data
            assert "best_hours" in data
            assert "peak_performance" in data
            assert isinstance(data["best_days"], list)
            assert isinstance(data["best_hours"], list)

    @pytest.mark.api
    def test_invalid_platform_optimal_times(self, test_client: TestClient):
        """Test optimal times endpoint with invalid platform"""
        response = test_client.get("/api/social/analytics/optimal-times/invalid_platform")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestSchedulingOptimization:
    """Test AI-powered scheduling optimization"""

    @pytest.mark.api
    def test_schedule_optimization(self, test_client: TestClient, created_content_pillars: List[ContentPillar]):
        """Test AI scheduling optimization endpoint"""
        pillar = created_content_pillars[0]

        optimization_data = {
            "posts": [
                {
                    "content": "Test post 1 for optimization",
                    "platform": "instagram",
                    "post_type": "video",
                    "pillar_id": pillar.id
                },
                {
                    "content": "Test post 2 for optimization",
                    "platform": "linkedin",
                    "post_type": "text",
                    "pillar_id": pillar.id
                }
            ],
            "start_date": datetime.utcnow().isoformat(),
            "end_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
            "max_posts_per_day": 2
        }

        response = test_client.post("/api/social/schedule", json=optimization_data)

        assert response.status_code == 200
        data = response.json()
        assert "optimized_schedule" in data
        assert "total_posts" in data
        assert "scheduled_posts" in data
        assert data["total_posts"] == len(optimization_data["posts"])

        # Verify schedule structure
        if data["optimized_schedule"]:
            schedule_item = data["optimized_schedule"][0]
            assert "post" in schedule_item
            assert "scheduled_date" in schedule_item
            assert "predicted_score" in schedule_item
            assert "confidence" in schedule_item


class TestAnalyticsEndpoints:
    """Test analytics and performance tracking endpoints"""

    @pytest.mark.api
    def test_performance_analytics_no_data(self, test_client: TestClient):
        """Test analytics endpoint with no performance data"""
        response = test_client.get("/api/social/analytics/performance")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "no performance data" in data["message"].lower()

    @pytest.mark.api
    def test_social_stats(self, test_client: TestClient, created_social_posts: List[SocialPost], created_content_pillars: List[ContentPillar]):
        """Test social media statistics endpoint"""
        response = test_client.get("/api/social/stats")

        assert response.status_code == 200
        data = response.json()
        assert "total_posts" in data
        assert "total_pillars" in data
        assert "platform_counts" in data
        assert "status_counts" in data
        assert "recent_posts" in data

        assert data["total_posts"] == len(created_social_posts)
        assert data["total_pillars"] == len(created_content_pillars)
        assert isinstance(data["platform_counts"], dict)
        assert isinstance(data["status_counts"], dict)


class TestDataImportEndpoints:
    """Test data import functionality"""

    @pytest.mark.api
    def test_facebook_import_invalid_file(self, test_client: TestClient):
        """Test Facebook import with invalid file path"""
        response = test_client.post("/api/social/import/facebook?file_path=/nonexistent/path.html")

        assert response.status_code == 500
        assert "Import failed" in response.json()["detail"]

    @pytest.mark.api
    def test_facebook_import_with_mock_file(self, test_client: TestClient, mock_facebook_html_file: str):
        """Test Facebook import with mock HTML file"""
        response = test_client.post(f"/api/social/import/facebook?file_path={mock_facebook_html_file}")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "results" in data


class TestLegacyEndpoints:
    """Test legacy endpoints for backward compatibility"""

    @pytest.mark.api
    def test_legacy_get_posts(self, test_client: TestClient, created_scheduled_posts: List[ScheduledPost]):
        """Test legacy posts endpoint"""
        response = test_client.get("/api/social/legacy/posts")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == len(created_scheduled_posts)

    @pytest.mark.api
    def test_legacy_create_post(self, test_client: TestClient):
        """Test legacy post creation endpoint"""
        post_data = {
            "title": "Legacy Test Post",
            "content": "Test content for legacy endpoint",
            "platform": "instagram",
            "post_type": "text",
            "scheduled_date": (datetime.utcnow() + timedelta(days=1)).isoformat()
        }

        response = test_client.post("/api/social/legacy/posts", json=post_data)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == post_data["title"]
        assert data["content"] == post_data["content"]
        assert "predicted_score" in data


class TestErrorHandling:
    """Test error handling and edge cases"""

    @pytest.mark.api
    def test_invalid_json_request(self, test_client: TestClient):
        """Test API with invalid JSON"""
        response = test_client.post(
            "/api/social/posts",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )

        assert response.status_code == 422

    @pytest.mark.api
    def test_missing_required_fields(self, test_client: TestClient):
        """Test API with missing required fields"""
        incomplete_data = {"platform": "instagram"}

        response = test_client.post("/api/social/posts", json=incomplete_data)

        assert response.status_code == 422

    @pytest.mark.api
    def test_invalid_enum_values(self, test_client: TestClient):
        """Test API with invalid enum values"""
        invalid_data = {
            "content": "Test content",
            "platform": "invalid_platform",
            "post_type": "invalid_type"
        }

        response = test_client.post("/api/social/posts", json=invalid_data)

        assert response.status_code == 422

    @pytest.mark.api
    def test_nonexistent_resource(self, test_client: TestClient):
        """Test accessing nonexistent resources"""
        response = test_client.get("/api/social/posts/99999")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestPerformanceAndLoad:
    """Performance and load testing"""

    @pytest.mark.slow
    @pytest.mark.api
    def test_bulk_post_creation(self, test_client: TestClient, created_content_pillars: List[ContentPillar]):
        """Test creating multiple posts in sequence"""
        pillar = created_content_pillars[0]

        posts_created = 0
        for i in range(10):  # Create 10 posts
            post_data = {
                "content": f"Bulk test post {i}",
                "platform": "instagram",
                "pillar_id": pillar.id,
                "post_type": "text"
            }

            response = test_client.post("/api/social/posts", json=post_data)
            if response.status_code == 200:
                posts_created += 1

        assert posts_created == 10

    @pytest.mark.slow
    @pytest.mark.api
    def test_concurrent_requests_simulation(self, test_client: TestClient):
        """Simulate concurrent API requests"""
        import threading
        import time

        results = []

        def make_request():
            response = test_client.get("/api/social/posts")
            results.append(response.status_code)

        threads = []
        for _ in range(5):  # Simulate 5 concurrent requests
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # All requests should succeed
        assert all(status == 200 for status in results)
        assert len(results) == 5


class TestAPIIntegration:
    """Integration tests combining multiple API operations"""

    @pytest.mark.integration
    def test_complete_content_workflow(self, test_client: TestClient):
        """Test complete content creation and management workflow"""
        # 1. Create content pillar
        pillar_data = {
            "name": "Integration Test Pillar",
            "color": "#FF6B35",
            "description": "Pillar for integration testing"
        }
        pillar_response = test_client.post("/api/social/pillars", json=pillar_data)
        assert pillar_response.status_code == 200
        pillar_id = pillar_response.json()["id"]

        # 2. Create social post
        post_data = {
            "content": "Integration test post 🎯",
            "platform": "instagram",
            "pillar_id": pillar_id,
            "post_type": "image",
            "scheduled_date": (datetime.utcnow() + timedelta(days=1)).isoformat()
        }
        post_response = test_client.post("/api/social/posts", json=post_data)
        assert post_response.status_code == 200
        post_id = post_response.json()["id"]

        # 3. Verify post appears in calendar
        calendar_response = test_client.get("/api/social/calendar")
        assert calendar_response.status_code == 200
        calendar_events = calendar_response.json()
        post_in_calendar = any(event["id"] == post_id for event in calendar_events)
        assert post_in_calendar

        # 4. Update post
        updated_post_data = {**post_data, "content": "Updated integration test post ✅"}
        update_response = test_client.put(f"/api/social/posts/{post_id}", json=updated_post_data)
        assert update_response.status_code == 200

        # 5. Verify statistics updated
        stats_response = test_client.get("/api/social/stats")
        assert stats_response.status_code == 200
        stats = stats_response.json()
        assert stats["total_posts"] >= 1
        assert stats["total_pillars"] >= 1

        # 6. Clean up
        delete_response = test_client.delete(f"/api/social/posts/{post_id}")
        assert delete_response.status_code == 200

    @pytest.mark.integration
    def test_scheduling_optimization_workflow(self, test_client: TestClient):
        """Test complete AI scheduling workflow"""
        # 1. Create content pillar
        pillar_data = {
            "name": "Scheduling Test Pillar",
            "color": "#4ECDC4",
            "description": "Pillar for scheduling optimization testing"
        }
        pillar_response = test_client.post("/api/social/pillars", json=pillar_data)
        assert pillar_response.status_code == 200
        pillar_id = pillar_response.json()["id"]

        # 2. Request scheduling optimization
        optimization_data = {
            "posts": [
                {
                    "content": "Optimization test post 1 🚀",
                    "platform": "instagram",
                    "post_type": "video",
                    "pillar_id": pillar_id
                },
                {
                    "content": "Optimization test post 2 💼",
                    "platform": "linkedin",
                    "post_type": "text",
                    "pillar_id": pillar_id
                }
            ],
            "start_date": datetime.utcnow().isoformat(),
            "end_date": (datetime.utcnow() + timedelta(days=14)).isoformat(),
            "max_posts_per_day": 1
        }

        schedule_response = test_client.post("/api/social/schedule", json=optimization_data)
        assert schedule_response.status_code == 200

        schedule_data = schedule_response.json()
        assert len(schedule_data["optimized_schedule"]) == 2

        # 3. Create posts based on optimization
        for scheduled_item in schedule_data["optimized_schedule"]:
            if "warning" not in scheduled_item:  # Skip posts that couldn't be scheduled
                post_data = scheduled_item["post"]
                post_data["scheduled_date"] = scheduled_item["scheduled_date"]

                create_response = test_client.post("/api/social/posts", json=post_data)
                assert create_response.status_code == 200

        # 4. Verify posts appear in calendar
        calendar_response = test_client.get("/api/social/calendar")
        assert calendar_response.status_code == 200
        calendar_events = calendar_response.json()

        # Should have scheduled events
        assert len(calendar_events) > 0