#!/usr/bin/env python3
"""
Content Calendar API Setup Validation Script

This script validates that the FastAPI foundation is properly set up with:
- Modular API structure
- Working endpoints
- Database connectivity
- Testing framework
- All dependencies installed
"""

import sys
import traceback
from pathlib import Path


def check_imports():
    """Test all critical imports"""
    print("🔍 Checking imports...")

    try:
        # Core FastAPI imports
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        print("✅ FastAPI imports successful")

        # Application imports
        from main import app
        print("✅ Main application import successful")

        # Modular API imports
        from api import api_router
        from api.content import router as content_router
        print("✅ Modular API imports successful")

        # Database and models
        from models import ContentPillar, SocialPost, SessionLocal
        print("✅ Database model imports successful")

        # Testing framework
        import pytest
        print("✅ Testing framework imports successful")

        return True

    except ImportError as e:
        print(f"❌ Import failed: {e}")
        traceback.print_exc()
        return False


def check_app_structure():
    """Validate FastAPI application structure"""
    print("\n🏗️ Checking application structure...")

    try:
        from main import app

        # Check app configuration
        assert app.title == "Content Calendar API"
        assert app.version == "1.0.0"
        print("✅ App metadata configured correctly")

        # Check routes are registered
        route_paths = [route.path for route in app.routes]
        expected_paths = ["/", "/api/social/posts", "/api/social/pillars", "/api/social/calendar"]

        for path in expected_paths:
            if any(path in route_path for route_path in route_paths):
                continue
            else:
                print(f"❌ Expected route not found: {path}")
                return False

        print(f"✅ Found {len(app.routes)} routes registered")

        return True

    except Exception as e:
        print(f"❌ App structure check failed: {e}")
        traceback.print_exc()
        return False


def check_api_endpoints():
    """Test API endpoints respond correctly"""
    print("\n🌐 Testing API endpoints...")

    try:
        from fastapi.testclient import TestClient
        from main import app

        client = TestClient(app)

        # Test root endpoint
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Content Calendar API is running" in data["message"]
        print("✅ Root endpoint working")

        # Test API documentation
        response = client.get("/docs")
        assert response.status_code == 200
        print("✅ API documentation accessible")

        # Test social media endpoints structure
        response = client.get("/api/social/pillars")
        assert response.status_code == 200
        print("✅ Social pillars endpoint working")

        response = client.get("/api/social/posts")
        assert response.status_code == 200
        print("✅ Social posts endpoint working")

        response = client.get("/api/social/calendar")
        assert response.status_code == 200
        print("✅ Calendar endpoint working")

        return True

    except Exception as e:
        print(f"❌ API endpoint test failed: {e}")
        traceback.print_exc()
        return False


def check_database_connection():
    """Test database connectivity"""
    print("\n🗄️ Testing database connection...")

    try:
        from models import SessionLocal, ContentPillar

        db = SessionLocal()
        try:
            # Try a simple query
            count = db.query(ContentPillar).count()
            print(f"✅ Database connected (found {count} content pillars)")
            return True
        finally:
            db.close()

    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        traceback.print_exc()
        return False


def check_testing_framework():
    """Validate testing framework setup"""
    print("\n🧪 Checking testing framework...")

    try:
        # Check test files exist
        test_dir = Path("tests")
        if not test_dir.exists():
            print("❌ Tests directory not found")
            return False

        test_files = [
            "conftest.py",
            "test_api.py",
            "__init__.py"
        ]

        for test_file in test_files:
            if not (test_dir / test_file).exists():
                print(f"❌ Test file missing: {test_file}")
                return False

        print("✅ Test files present")

        # Check pytest configuration
        if Path("pytest.ini").exists():
            print("✅ Pytest configuration found")
        else:
            print("❌ Pytest configuration missing")
            return False

        # Try importing test utilities
        from tests.conftest import test_client
        print("✅ Test fixtures importable")

        return True

    except Exception as e:
        print(f"❌ Testing framework check failed: {e}")
        traceback.print_exc()
        return False


def check_performance_prediction():
    """Test AI performance prediction functionality"""
    print("\n🤖 Testing AI performance prediction...")

    try:
        from api.content import predict_post_performance
        from datetime import datetime, timedelta

        # Test prediction function
        future_date = datetime.utcnow() + timedelta(days=1, hours=14)
        prediction = predict_post_performance("instagram", "video", future_date)

        assert "predicted_score" in prediction
        assert "confidence" in prediction
        assert "optimal_times" in prediction
        assert prediction["predicted_score"] > 0
        assert 0 <= prediction["confidence"] <= 1

        print("✅ AI performance prediction working")
        return True

    except Exception as e:
        print(f"❌ Performance prediction test failed: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all validation checks"""
    print("🚀 Content Calendar API Setup Validation")
    print("=" * 50)

    checks = [
        ("Import Validation", check_imports),
        ("Application Structure", check_app_structure),
        ("API Endpoints", check_api_endpoints),
        ("Database Connection", check_database_connection),
        ("Testing Framework", check_testing_framework),
        ("AI Performance Prediction", check_performance_prediction),
    ]

    passed = 0
    total = len(checks)

    for name, check_func in checks:
        print(f"\n{'=' * 20} {name} {'=' * 20}")
        if check_func():
            passed += 1
        else:
            print(f"❌ {name} validation failed")

    print("\n" + "=" * 60)
    print(f"📊 Validation Results: {passed}/{total} checks passed")

    if passed == total:
        print("🎉 All validations passed! FastAPI foundation is ready.")
        print("\n✨ Ready for:")
        print("   - Frontend development")
        print("   - React integration")
        print("   - Static HTML JavaScript calls")
        print("   - Comprehensive testing")
        print("   - Production deployment")
        return 0
    else:
        print("💥 Some validations failed. Please fix issues before proceeding.")
        return 1


if __name__ == "__main__":
    sys.exit(main())