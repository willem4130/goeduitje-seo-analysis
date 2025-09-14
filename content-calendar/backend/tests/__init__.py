"""
Content Calendar API Test Suite

This package contains comprehensive tests for the Content Calendar FastAPI application.

Test Structure:
- conftest.py: Test configuration and fixtures
- test_api.py: API endpoint integration tests
- test_models.py: Database model unit tests
- test_performance.py: Performance and load tests
- test_facebook_import.py: Facebook import service tests

Test Categories:
- Unit tests: Individual component testing
- Integration tests: Multi-component interaction testing
- API tests: HTTP endpoint testing
- Performance tests: Load and stress testing
- Database tests: Data persistence and integrity testing

Running Tests:
- All tests: pytest
- Specific category: pytest -m "unit"
- With coverage: pytest --cov=.
- Parallel execution: pytest -n auto
"""

__version__ = "1.0.0"
__author__ = "Content Calendar Development Team"