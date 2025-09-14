"""
Pytest Configuration and Fixtures for Content Calendar API Testing

This module provides:
- Database fixtures with test isolation
- FastAPI test client setup
- Mock data generators for comprehensive testing
- Authentication and session management
- Test database cleanup and migration helpers
"""

import pytest
import os
import tempfile
from datetime import datetime, timedelta
from typing import Generator, Dict, Any, List
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient

# Import application and models
from main import app
from models import Base, ContentPillar, SocialPost, ScheduledPost, PlatformOptimization
from models.content import PlatformType, PostStatus, PostType
from api.content import get_db


# Test Database Configuration
@pytest.fixture(scope="session")
def test_db_engine():
    """Create a test database engine with SQLite in-memory database"""
    # Use a temporary file for test database to enable concurrent tests
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)

    # Create engine with test database
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
        echo=False  # Set to True for SQL debugging
    )

    # Create all tables
    Base.metadata.create_all(bind=engine)

    yield engine

    # Cleanup: Remove test database file
    os.unlink(db_path)


@pytest.fixture(scope="function")
def test_db_session(test_db_engine) -> Generator[Session, None, None]:
    """Create a fresh database session for each test with rollback"""
    # Create session
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_db_engine)
    session = TestSessionLocal()

    try:
        yield session
    finally:
        # Close session properly
        session.rollback()  # Rollback any pending transactions
        session.close()


@pytest.fixture(scope="function")
def test_client(test_db_session: Session) -> TestClient:
    """Create FastAPI test client with test database dependency override"""

    def override_get_db():
        """Override database dependency to use test database"""
        try:
            yield test_db_session
        finally:
            pass  # Session cleanup handled by test_db_session fixture

    # Override dependency
    app.dependency_overrides[get_db] = override_get_db

    # Create test client
    client = TestClient(app)

    yield client

    # Clean up dependency override
    app.dependency_overrides.clear()


# Mock Data Fixtures
@pytest.fixture
def sample_content_pillars() -> List[Dict[str, Any]]:
    """Sample content pillars for testing"""
    return [
        {
            "name": "Proef de wereld",
            "color": "#28a745",
            "description": "Cultural food education and international cuisine"
        },
        {
            "name": "Kijkje in de keuken",
            "color": "#17a2b8",
            "description": "Behind-the-scenes cooking and preparation"
        },
        {
            "name": "Behind the scenes",
            "color": "#795548",
            "description": "Team and workshop insights"
        },
        {
            "name": "Teamuitje tips",
            "color": "#dc3545",
            "description": "Team building and event suggestions"
        }
    ]


@pytest.fixture
def created_content_pillars(test_db_session: Session, sample_content_pillars: List[Dict[str, Any]]) -> List[ContentPillar]:
    """Create content pillars in test database"""
    pillars = []
    for pillar_data in sample_content_pillars:
        pillar = ContentPillar(**pillar_data)
        test_db_session.add(pillar)
        pillars.append(pillar)

    test_db_session.commit()

    # Refresh to get IDs
    for pillar in pillars:
        test_db_session.refresh(pillar)

    return pillars


@pytest.fixture
def sample_social_posts(created_content_pillars: List[ContentPillar]) -> List[Dict[str, Any]]:
    """Sample social posts for testing"""
    now = datetime.utcnow()
    return [
        {
            "content": "🌍 Discover flavors from around the world in our international cooking workshop! Join us for an amazing culinary journey. #InternationalCuisine #CookingWorkshop",
            "platform": PlatformType.INSTAGRAM,
            "category": "workshop",
            "pillar_id": created_content_pillars[0].id,  # Proef de wereld
            "scheduled_date": now + timedelta(days=1, hours=14),
            "status": PostStatus.SCHEDULED,
            "post_type": PostType.IMAGE,
            "hashtags": "#InternationalCuisine #CookingWorkshop #GoedUitje",
            "predicted_score": 450.0
        },
        {
            "content": "Behind the scenes: Our chefs preparing for today's team building cooking session 👨‍🍳✨",
            "platform": PlatformType.FACEBOOK,
            "category": "behind-scenes",
            "pillar_id": created_content_pillars[2].id,  # Behind the scenes
            "scheduled_date": now + timedelta(days=2, hours=19),
            "status": PostStatus.DRAFT,
            "post_type": PostType.VIDEO,
            "hashtags": "#BehindTheScenes #TeamBuilding",
            "predicted_score": 320.0
        },
        {
            "content": "Professional team building activities that actually work. Here's what we learned from 500+ corporate events:",
            "platform": PlatformType.LINKEDIN,
            "category": "business-tips",
            "pillar_id": created_content_pillars[3].id,  # Teamuitje tips
            "scheduled_date": now + timedelta(days=3, hours=9),
            "status": PostStatus.SCHEDULED,
            "post_type": PostType.TEXT,
            "hashtags": "#TeamBuilding #CorporateEvents #Leadership",
            "predicted_score": 280.0
        }
    ]


@pytest.fixture
def created_social_posts(test_db_session: Session, sample_social_posts: List[Dict[str, Any]]) -> List[SocialPost]:
    """Create social posts in test database"""
    posts = []
    for post_data in sample_social_posts:
        post = SocialPost(**post_data)
        test_db_session.add(post)
        posts.append(post)

    test_db_session.commit()

    # Refresh to get IDs
    for post in posts:
        test_db_session.refresh(post)

    return posts


@pytest.fixture
def sample_scheduled_posts() -> List[Dict[str, Any]]:
    """Sample scheduled posts for legacy endpoint testing"""
    now = datetime.utcnow()
    return [
        {
            "title": "Instagram Workshop Video",
            "content": "Join our amazing cooking workshop this weekend!",
            "platform": "instagram",
            "post_type": "video",
            "scheduled_date": now + timedelta(days=1),
            "hashtags": "#cooking #workshop #teambuilding",
            "predicted_score": 500.0
        },
        {
            "title": "LinkedIn Business Tips",
            "content": "5 ways to improve team collaboration in your workplace",
            "platform": "linkedin",
            "post_type": "text",
            "scheduled_date": now + timedelta(days=2),
            "hashtags": "#business #teamwork #productivity",
            "predicted_score": 250.0
        }
    ]


@pytest.fixture
def created_scheduled_posts(test_db_session: Session, sample_scheduled_posts: List[Dict[str, Any]]) -> List[ScheduledPost]:
    """Create scheduled posts in test database"""
    posts = []
    for post_data in sample_scheduled_posts:
        post = ScheduledPost(**post_data)
        test_db_session.add(post)
        posts.append(post)

    test_db_session.commit()

    # Refresh to get IDs
    for post in posts:
        test_db_session.refresh(post)

    return posts


# Utility Fixtures
@pytest.fixture
def auth_headers() -> Dict[str, str]:
    """Authentication headers for API requests"""
    return {
        "Content-Type": "application/json",
        "Authorization": "Bearer test-token"  # Mock token for testing
    }


@pytest.fixture
def valid_datetime() -> datetime:
    """Valid future datetime for scheduling tests"""
    return datetime.utcnow() + timedelta(days=7, hours=14)  # Next week at 2 PM


@pytest.fixture
def performance_prediction_data() -> Dict[str, Any]:
    """Sample performance prediction data"""
    return {
        "platform": "instagram",
        "post_type": "video",
        "scheduled_time": datetime.utcnow() + timedelta(days=1, hours=14),
        "predicted_score": 650.0,
        "confidence": 0.8,
        "optimal_times": ["Tuesday 14:00", "Wednesday 11:00", "Thursday 13:00"]
    }


# Test Data Cleanup Helpers
@pytest.fixture(autouse=True)
def cleanup_test_data(test_db_session: Session):
    """Automatically cleanup test data after each test"""
    yield

    # Clean up all test data in proper order (respecting foreign keys)
    test_db_session.query(PlatformOptimization).delete()
    test_db_session.query(SocialPost).delete()
    test_db_session.query(ScheduledPost).delete()
    test_db_session.query(ContentPillar).delete()
    test_db_session.commit()


# Mock External Services
@pytest.fixture
def mock_facebook_html_file(tmp_path):
    """Create a mock Facebook HTML file for import testing"""
    html_content = """
    <html>
        <body>
            <div class="post-example proef-de-wereld">
                <div class="post-date">5 maart 2024</div>
                <div class="post-type">Workshop</div>
                <div class="post-content">🌍 Ontdek de smaken van de wereld in onze internationale kookworkshop!</div>
            </div>
            <div class="post-example behind-scenes">
                <div class="post-date">10 maart 2024</div>
                <div class="post-type">Behind the scenes</div>
                <div class="post-content">👨‍🍳 Kijkje in de keuken: onze chefs bereiden zich voor op de teambuilding sessie</div>
            </div>
        </body>
    </html>
    """

    html_file = tmp_path / "test_facebook_posts.html"
    html_file.write_text(html_content, encoding='utf-8')

    return str(html_file)


# Performance Testing Fixtures
@pytest.fixture
def performance_test_data():
    """Large dataset for performance testing"""
    posts = []
    platforms = ["facebook", "instagram", "linkedin"]
    post_types = ["text", "image", "video"]

    for i in range(100):  # Create 100 test posts
        posts.append({
            "content": f"Test post content number {i} with various hashtags #test #content",
            "platform": platforms[i % 3],
            "post_type": post_types[i % 3],
            "scheduled_date": datetime.utcnow() + timedelta(days=i % 30),
            "predicted_score": 100.0 + (i % 500)
        })

    return posts


# Configuration for different test environments
@pytest.fixture(params=["sqlite", "memory"])
def db_engine_type(request):
    """Parametrized fixture for testing different database engines"""
    return request.param


# Markers for test organization
def pytest_configure(config):
    """Configure custom pytest markers"""
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "unit: mark test as unit test")
    config.addinivalue_line("markers", "slow: mark test as slow running")
    config.addinivalue_line("markers", "api: mark test as API endpoint test")
    config.addinivalue_line("markers", "database: mark test as database operation test")


# Test environment setup
@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Setup test environment variables and configuration"""
    os.environ["TESTING"] = "1"
    os.environ["DATABASE_URL"] = "sqlite:///test.db"

    yield

    # Cleanup environment
    if "TESTING" in os.environ:
        del os.environ["TESTING"]
    if "DATABASE_URL" in os.environ:
        del os.environ["DATABASE_URL"]