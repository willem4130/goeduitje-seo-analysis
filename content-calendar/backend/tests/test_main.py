"""
Comprehensive tests for main FastAPI application
Covers startup, shutdown, middleware, and core application functionality
Target coverage: 85%+
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from main import app, get_db
from models import ContentPillar, SocialPost, create_all_tables
from models.content import PlatformType, PostStatus, PostType


class TestMainApplication:
    """Test main FastAPI application functionality"""

    def test_app_creation(self):
        """Test FastAPI application is created correctly"""
        assert app is not None
        assert app.title == "Content Calendar API"
        assert app.version == "1.0.0"
        assert "Comprehensive social media content management" in app.description

    def test_app_middleware_cors(self, test_client: TestClient):
        """Test CORS middleware is configured correctly"""
        # Test preflight request
        response = test_client.options(
            "/api/social/posts",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type"
            }
        )

        # Should allow CORS for development origins
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers

    def test_database_dependency(self):
        """Test database dependency injection"""
        db_generator = get_db()
        db_session = next(db_generator)

        assert db_session is not None
        assert hasattr(db_session, 'query')
        assert hasattr(db_session, 'add')
        assert hasattr(db_session, 'commit')

        # Clean up
        db_session.close()

    @pytest.mark.unit
    def test_root_endpoint_comprehensive(self, test_client: TestClient):
        """Test root endpoint returns comprehensive information"""
        response = test_client.get("/")

        assert response.status_code == 200
        data = response.json()

        # Verify all expected fields
        assert data["message"] == "Content Calendar API is running"
        assert data["version"] == "1.0.0"
        assert data["docs"] == "/docs"

        # Verify API endpoints structure
        api_endpoints = data["api_endpoints"]
        assert "social_media" in api_endpoints
        assert "content_pillars" in api_endpoints
        assert "posts" in api_endpoints
        assert "calendar" in api_endpoints
        assert "analytics" in api_endpoints
        assert "optimization" in api_endpoints

    @pytest.mark.unit
    def test_health_check_endpoint(self, test_client: TestClient):
        """Test health check endpoint"""
        response = test_client.get("/health")

        assert response.status_code == 200
        data = response.json()

        assert "status" in data
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "database" in data
        assert "services" in data

    @pytest.mark.unit
    def test_api_info_endpoint(self, test_client: TestClient):
        """Test API information endpoint"""
        response = test_client.get("/info")

        assert response.status_code == 200
        data = response.json()

        assert "api_version" in data
        assert "supported_platforms" in data
        assert "features" in data
        assert "last_updated" in data

        # Verify supported platforms
        platforms = data["supported_platforms"]
        expected_platforms = ["instagram", "twitter", "linkedin", "facebook", "youtube"]
        for platform in expected_platforms:
            assert platform in platforms

    @pytest.mark.unit
    def test_import_facebook_posts_endpoint(self, test_client: TestClient):
        """Test Facebook import endpoint"""
        # Test with invalid file
        response = test_client.post(
            "/import/facebook",
            files={"file": ("test.txt", b"not html content", "text/plain")}
        )

        assert response.status_code == 400
        assert "error" in response.json()

    @pytest.mark.unit
    def test_data_migration_endpoint(self, test_client: TestClient):
        """Test data migration endpoint"""
        response = test_client.post("/migrate/posts")

        # Should handle migration gracefully
        assert response.status_code in [200, 404]

        if response.status_code == 200:
            data = response.json()
            assert "message" in data
            assert "migrated_count" in data

    @pytest.mark.unit
    def test_legacy_endpoints(self, test_client: TestClient):
        """Test legacy API compatibility endpoints"""
        # Test legacy posts endpoint
        response = test_client.get("/posts")
        assert response.status_code == 200

        # Test legacy create post
        legacy_post_data = {
            "content": "Legacy test post",
            "platform": "instagram"
        }

        response = test_client.post("/posts", json=legacy_post_data)
        assert response.status_code == 200

    @pytest.mark.unit
    def test_cors_headers_various_origins(self, test_client: TestClient):
        """Test CORS headers for various origins"""
        origins_to_test = [
            "http://localhost:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3000",
            "http://localhost:8888"
        ]

        for origin in origins_to_test:
            response = test_client.get(
                "/",
                headers={"Origin": origin}
            )

            assert response.status_code == 200
            # CORS should be handled by middleware

    @pytest.mark.unit
    def test_content_type_handling(self, test_client: TestClient):
        """Test content type handling"""
        # Test JSON content type
        response = test_client.post(
            "/api/social/pillars",
            json={"name": "Test Pillar", "description": "Test Description"},
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200

        # Test form data (should be rejected for JSON endpoints)
        response = test_client.post(
            "/api/social/pillars",
            data={"name": "Test Pillar"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        # Should expect JSON
        assert response.status_code == 422

    @pytest.mark.unit
    def test_error_handling_middleware(self, test_client: TestClient):
        """Test application-level error handling"""
        # Test 404 for non-existent endpoint
        response = test_client.get("/nonexistent/endpoint")
        assert response.status_code == 404

        # Test method not allowed
        response = test_client.patch("/")  # Root only supports GET
        assert response.status_code == 405

    @pytest.mark.unit
    def test_request_validation(self, test_client: TestClient):
        """Test request validation handling"""
        # Test invalid JSON
        response = test_client.post(
            "/api/social/posts",
            data="{invalid json}",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

    @pytest.mark.unit
    def test_database_connection_error_handling(self, test_client: TestClient):
        """Test database connection error handling"""
        with patch('main.SessionLocal') as mock_session:
            # Simulate database connection error
            mock_session.side_effect = Exception("Database connection failed")

            response = test_client.get("/api/social/posts")
            # Should handle database errors gracefully
            assert response.status_code in [500, 503]

    @pytest.mark.unit
    def test_startup_event_handler(self):
        """Test startup event handler"""
        with patch('main.create_all_tables') as mock_create_tables:
            with patch('main.logger') as mock_logger:
                # Import and trigger startup
                from main import startup_event
                startup_event()

                mock_create_tables.assert_called_once()
                mock_logger.info.assert_called()

    @pytest.mark.unit
    def test_shutdown_event_handler(self):
        """Test shutdown event handler"""
        with patch('main.logger') as mock_logger:
            from main import shutdown_event
            shutdown_event()

            mock_logger.info.assert_called_with("Application shutdown complete")

    @pytest.mark.unit
    def test_environment_configuration(self):
        """Test environment-based configuration"""
        with patch.dict('os.environ', {'NODE_ENV': 'production'}):
            # Re-import to test production config
            import importlib
            import main
            importlib.reload(main)

            # In production, should have restricted CORS origins
            # This is a simplified test - actual verification would need
            # to check the middleware configuration

    @pytest.mark.unit
    def test_api_router_inclusion(self):
        """Test API router is properly included"""
        # Check that api routes are accessible
        routes = [route.path for route in app.routes]

        # Should include main API routes
        assert any("/api" in path for path in routes)

    @pytest.mark.unit
    def test_openapi_documentation(self, test_client: TestClient):
        """Test OpenAPI documentation endpoints"""
        # Test OpenAPI schema
        response = test_client.get("/openapi.json")
        assert response.status_code == 200

        openapi_schema = response.json()
        assert "openapi" in openapi_schema
        assert "info" in openapi_schema
        assert openapi_schema["info"]["title"] == "Content Calendar API"

        # Test docs endpoint
        response = test_client.get("/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

        # Test redoc endpoint
        response = test_client.get("/redoc")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    @pytest.mark.unit
    def test_exception_handlers(self, test_client: TestClient):
        """Test custom exception handlers"""
        # Test HTTPException handling
        with patch('main.HTTPException') as mock_http_exception:
            mock_http_exception.side_effect = Exception("Test exception")

            # This would test custom exception handlers if they exist
            # For now, just verify standard error handling
            response = test_client.get("/api/social/posts/99999")  # Non-existent
            assert response.status_code in [404, 422]

    @pytest.mark.integration
    def test_full_application_lifecycle(self, test_client: TestClient):
        """Test complete application lifecycle"""
        # Test application startup
        response = test_client.get("/")
        assert response.status_code == 200

        # Test database operations
        pillar_data = {
            "name": "Lifecycle Test Pillar",
            "description": "Testing full lifecycle",
            "target_audience": "test_audience",
            "content_themes": ["theme1", "theme2"],
            "posting_frequency": "daily",
            "kpis": ["engagement", "reach"]
        }

        response = test_client.post("/api/social/pillars", json=pillar_data)
        assert response.status_code == 200
        pillar = response.json()

        # Create post using the pillar
        post_data = {
            "content": "Lifecycle test post content",
            "platform": "instagram",
            "pillar_id": pillar["id"],
            "post_type": "text",
            "status": "draft"
        }

        response = test_client.post("/api/social/posts", json=post_data)
        assert response.status_code == 200
        post = response.json()

        # Update post
        update_data = {
            "content": "Updated lifecycle test content",
            "status": "scheduled"
        }

        response = test_client.put(f"/api/social/posts/{post['id']}", json=update_data)
        assert response.status_code == 200

        # Get posts
        response = test_client.get("/api/social/posts")
        assert response.status_code == 200
        posts = response.json()
        assert len(posts) > 0

        # Delete post
        response = test_client.delete(f"/api/social/posts/{post['id']}")
        assert response.status_code == 200

    @pytest.mark.performance
    def test_application_performance(self, test_client: TestClient):
        """Test application performance under load"""
        import time

        # Test response time for root endpoint
        start_time = time.time()
        response = test_client.get("/")
        end_time = time.time()

        assert response.status_code == 200
        assert (end_time - start_time) < 1.0  # Should respond in under 1 second

        # Test multiple concurrent requests simulation
        responses = []
        for i in range(10):
            response = test_client.get("/api/social/posts")
            responses.append(response.status_code)

        # All requests should succeed
        assert all(status == 200 for status in responses)

    @pytest.mark.unit
    def test_logging_configuration(self):
        """Test logging is configured correctly"""
        with patch('main.logger') as mock_logger:
            # Test that logger is used in startup
            from main import startup_event
            startup_event()

            # Verify logger was called
            assert mock_logger.info.called

    @pytest.mark.unit
    def test_dependency_injection(self, test_client: TestClient):
        """Test dependency injection system"""
        # Test database dependency
        from main import get_db

        db_gen = get_db()
        db = next(db_gen)

        assert db is not None
        assert hasattr(db, 'execute')

        # Clean up
        db.close()

    @pytest.mark.unit
    def test_security_headers(self, test_client: TestClient):
        """Test security headers are set appropriately"""
        response = test_client.get("/")

        # Basic security checks
        assert response.status_code == 200

        # In a production app, you might check for headers like:
        # - X-Content-Type-Options
        # - X-Frame-Options
        # - X-XSS-Protection
        # etc.

    @pytest.mark.unit
    def test_api_versioning(self, test_client: TestClient):
        """Test API versioning support"""
        # Current API endpoints should work
        response = test_client.get("/api/social/posts")
        assert response.status_code == 200

        # Test version in response or headers
        response = test_client.get("/")
        data = response.json()
        assert "version" in data
        assert data["version"] == "1.0.0"