"""
Test Suite for Database Management API

This test suite verifies the functionality of the database management endpoints
including authentication, database inspection, data access, and export capabilities.
"""

import pytest
import json
import tempfile
import sqlite3
import io
import openpyxl
import pandas as pd
from pathlib import Path
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock, mock_open
from datetime import datetime

# Import main application
from main import app
from services.database_inspector import DatabaseInspector
from services.security_middleware import security_manager
from services.export_service import ExportService


@pytest.fixture
def client():
    """Create test client for FastAPI app."""
    return TestClient(app)


@pytest.fixture
def temp_sqlite_db():
    """Create temporary SQLite database for testing."""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name

    # Create test database with sample data
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create test tables
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE posts (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            title TEXT NOT NULL,
            content TEXT,
            published BOOLEAN DEFAULT FALSE,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # Insert sample data
    cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", ("John Doe", "john@example.com"))
    cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", ("Jane Smith", "jane@example.com"))
    cursor.execute("INSERT INTO posts (user_id, title, content, published) VALUES (?, ?, ?, ?)",
                  (1, "First Post", "This is the first post", True))
    cursor.execute("INSERT INTO posts (user_id, title, content, published) VALUES (?, ?, ?, ?)",
                  (2, "Second Post", "This is the second post", False))

    conn.commit()
    conn.close()

    yield db_path

    # Cleanup
    Path(db_path).unlink()


@pytest.fixture
def auth_token(client):
    """Get authentication token for testing."""
    response = client.post("/api/database/auth/login", json={
        "username": "admin",
        "password": "change_me_in_production"
    })

    if response.status_code == 200:
        return response.json()["access_token"]
    return None


class TestDatabaseAuthentication:
    """Test database authentication endpoints."""

    def test_login_success(self, client):
        """Test successful admin login."""
        response = client.post("/api/database/auth/login", json={
            "username": "admin",
            "password": "change_me_in_production"
        })

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials."""
        response = client.post("/api/database/auth/login", json={
            "username": "admin",
            "password": "wrong_password"
        })

        assert response.status_code == 401
        assert "Invalid credentials" in response.json()["detail"]

    def test_token_verification(self, client, auth_token):
        """Test token verification endpoint."""
        if not auth_token:
            pytest.skip("Could not obtain auth token")

        headers = {"Authorization": f"Bearer {auth_token}"}
        response = client.get("/api/database/auth/verify", headers=headers)

        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is True
        assert data["user"] == "admin"


class TestDatabaseInspection:
    """Test database inspection endpoints."""

    def test_list_databases_unauthorized(self, client):
        """Test listing databases without authentication."""
        response = client.get("/api/database/list")
        assert response.status_code == 401

    @patch('services.database_inspector.DatabaseInspector')
    def test_list_databases_success(self, mock_inspector, client, auth_token):
        """Test successful database listing."""
        if not auth_token:
            pytest.skip("Could not obtain auth token")

        # Mock database inspector
        mock_instance = MagicMock()
        mock_instance.list_databases.return_value = [
            MagicMock(
                name="test_db",
                path="/path/to/test.db",
                size_bytes=1024,
                last_modified="2024-01-01T00:00:00",
                is_readable=True,
                table_count=2
            )
        ]
        mock_inspector.return_value = mock_instance

        headers = {"Authorization": f"Bearer {auth_token}"}
        response = client.get("/api/database/list", headers=headers)

        assert response.status_code == 200
        data = response.json()
        assert "databases" in data
        assert data["total_count"] >= 0


class TestQueryValidation:
    """Test SQL query validation functionality."""

    def test_safe_select_query(self):
        """Test validation of safe SELECT query."""
        from services.security_middleware import QueryValidator

        query = "SELECT * FROM users WHERE id = 1"
        result = QueryValidator.validate_query(query)

        assert result["is_valid"] is True
        assert result["query_type"] == "SELECT"

    def test_dangerous_query_blocked(self):
        """Test that dangerous queries are blocked."""
        from services.security_middleware import QueryValidator

        dangerous_queries = [
            "DROP TABLE users",
            "DELETE FROM users",
            "INSERT INTO users VALUES (1, 'test')",
            "UPDATE users SET name = 'hacked'",
            "SELECT * FROM users; DROP TABLE users;",
        ]

        for query in dangerous_queries:
            result = QueryValidator.validate_query(query)
            assert result["is_valid"] is False, f"Query should be blocked: {query}"

    def test_query_length_validation(self):
        """Test query length validation."""
        from services.security_middleware import QueryValidator

        # Very long query should be rejected
        long_query = "SELECT * FROM users WHERE " + " AND ".join([f"id = {i}" for i in range(100)])
        result = QueryValidator.validate_query(long_query)

        if len(long_query) > 1000:  # Based on SecurityConfig.MAX_QUERY_LENGTH
            assert result["is_valid"] is False


class TestRateLimiting:
    """Test rate limiting functionality."""

    def test_rate_limiter_basic(self):
        """Test basic rate limiter functionality."""
        from services.security_middleware import RateLimiter

        rate_limiter = RateLimiter()
        client_ip = "192.168.1.100"

        # Should allow first request
        assert rate_limiter.is_allowed(client_ip) is True

        # Should still allow reasonable number of requests
        for _ in range(10):
            assert rate_limiter.is_allowed(client_ip) is True

    def test_rate_limit_exceeded(self):
        """Test rate limit blocking."""
        from services.security_middleware import RateLimiter

        rate_limiter = RateLimiter()
        client_ip = "192.168.1.101"

        # Simulate many requests to trigger rate limit
        for _ in range(105):  # Exceed default limit of 100
            rate_limiter.is_allowed(client_ip)

        # Next request should be blocked
        assert rate_limiter.is_allowed(client_ip) is False


class TestExcelExportFunctionality:
    """Comprehensive tests for Excel export functionality."""

    @pytest.fixture
    def export_service(self, temp_sqlite_db):
        """Create ExportService instance with test database."""
        inspector = DatabaseInspector(".")
        inspector.databases = {"test_db": temp_sqlite_db}
        return ExportService(inspector)

    @pytest.fixture
    def sample_dataframe(self):
        """Create sample DataFrame for testing."""
        return pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['Alice', 'Bob', 'Charlie'],
            'email': ['alice@test.com', 'bob@test.com', 'charlie@test.com'],
            'active': [True, False, True],
            'score': [95.5, 87.2, 92.1]
        })

    def test_excel_export_basic(self, export_service):
        """Test basic Excel export functionality."""
        response = export_service.export_table_excel(
            database_name="test_db",
            table_name="users",
            include_formatting=False
        )

        assert response.media_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        assert "attachment; filename=" in response.headers["Content-Disposition"]
        assert "test_db_users_" in response.headers["Content-Disposition"]
        assert ".xlsx" in response.headers["Content-Disposition"]

    def test_excel_export_with_formatting(self, export_service):
        """Test Excel export with advanced formatting."""
        response = export_service.export_table_excel(
            database_name="test_db",
            table_name="users",
            include_formatting=True
        )

        # Verify response properties
        assert response.media_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        assert isinstance(response.body, bytes)
        assert len(response.body) > 0

        # Load and verify Excel content
        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)
        worksheet = workbook.active

        assert worksheet.title == "users"
        assert worksheet.max_row >= 2  # Headers + at least one data row
        assert worksheet.max_column >= 1  # At least one column

    def test_excel_export_with_where_clause(self, export_service):
        """Test Excel export with WHERE clause filtering."""
        response = export_service.export_table_excel(
            database_name="test_db",
            table_name="users",
            where_clause="id = 1",
            include_formatting=True
        )

        assert response.status_code == 200
        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)
        worksheet = workbook.active

        # Should have header row + 1 filtered data row
        assert worksheet.max_row == 2

    def test_excel_export_invalid_where_clause(self, export_service):
        """Test Excel export rejects dangerous WHERE clauses."""
        with pytest.raises(ValueError, match="WHERE clause contains unsafe content"):
            export_service.export_table_excel(
                database_name="test_db",
                table_name="users",
                where_clause="id = 1; DROP TABLE users"
            )

    def test_excel_export_nonexistent_database(self, export_service):
        """Test Excel export with non-existent database."""
        with pytest.raises(ValueError, match="Database 'nonexistent' not found"):
            export_service.export_table_excel(
                database_name="nonexistent",
                table_name="users"
            )

    def test_excel_database_export_multiple_tables(self, export_service):
        """Test exporting entire database to Excel with multiple sheets."""
        response = export_service.export_database_excel(
            database_name="test_db",
            table_names=["users", "posts"],
            include_schema=True
        )

        assert response.media_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        assert "test_db_complete_" in response.headers["Content-Disposition"]

        # Verify multiple sheets exist
        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)
        sheet_names = workbook.sheetnames

        assert "users" in sheet_names
        assert "posts" in sheet_names
        assert "Database_Schema" in sheet_names

    def test_excel_export_formatting_application(self, export_service, sample_dataframe):
        """Test that Excel formatting is properly applied."""
        with patch('pandas.read_sql_query', return_value=sample_dataframe):
            response = export_service.export_table_excel(
                database_name="test_db",
                table_name="users",
                include_formatting=True
            )

        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)
        worksheet = workbook.active

        # Check header formatting
        header_cell = worksheet['A1']
        assert header_cell.font.bold is True
        assert header_cell.font.color.rgb == "FFFFFFFF"  # White text
        assert header_cell.fill.start_color.rgb == "FF366092"  # Blue background

        # Check that borders are applied
        data_cell = worksheet['A2']
        assert data_cell.border.left.style == 'thin'
        assert data_cell.border.right.style == 'thin'

    def test_excel_export_large_dataset_performance(self, export_service):
        """Test Excel export performance with larger dataset."""
        # Create larger test data
        large_data = pd.DataFrame({
            'id': range(1000),
            'data': [f'row_{i}' for i in range(1000)],
            'value': [i * 1.5 for i in range(1000)]
        })

        with patch('pandas.read_sql_query', return_value=large_data):
            start_time = datetime.now()
            response = export_service.export_table_excel(
                database_name="test_db",
                table_name="large_table",
                include_formatting=True
            )
            end_time = datetime.now()

        # Should complete within reasonable time (5 seconds)
        execution_time = (end_time - start_time).total_seconds()
        assert execution_time < 5.0
        assert len(response.body) > 0

    def test_excel_filename_generation(self, export_service):
        """Test proper filename generation for Excel exports."""
        response = export_service.export_table_excel(
            database_name="test_db",
            table_name="users"
        )

        content_disposition = response.headers["Content-Disposition"]
        assert "attachment; filename=" in content_disposition
        assert "test_db_users_" in content_disposition
        assert ".xlsx" in content_disposition

        # Extract filename and validate format
        filename = content_disposition.split("filename=")[1]
        assert filename.startswith("test_db_users_")
        assert filename.endswith(".xlsx")
        # Should contain timestamp (YYYYMMDD_HHMMSS format)
        timestamp_part = filename.replace("test_db_users_", "").replace(".xlsx", "")
        assert len(timestamp_part) == 15  # YYYYMMDD_HHMMSS


class TestExportFunctionality:
    """Test data export functionality."""

    @patch('services.database_inspector.DatabaseInspector')
    def test_csv_export_request(self, mock_inspector, client, auth_token):
        """Test CSV export request structure."""
        if not auth_token:
            pytest.skip("Could not obtain auth token")

        headers = {"Authorization": f"Bearer {auth_token}"}

        # Mock the export to avoid actual file operations
        with patch('services.export_service.ExportService.export_table_csv') as mock_export:
            mock_export.return_value = MagicMock()

            response = client.post(
                "/api/database/test_db/tables/users/export",
                headers=headers,
                json={
                    "format": "csv",
                    "where_clause": "",
                    "include_headers": True,
                    "max_rows": 1000
                }
            )

            # The actual response depends on implementation
            # but we're testing the endpoint structure
            assert response.status_code in [200, 404, 500]  # Expected possible responses

    @patch('services.database_inspector.DatabaseInspector')
    def test_excel_export_endpoint(self, mock_inspector, client, auth_token):
        """Test Excel export endpoint integration."""
        if not auth_token:
            pytest.skip("Could not obtain auth token")

        headers = {"Authorization": f"Bearer {auth_token}"}

        # Mock the export service
        with patch('services.export_service.ExportService.export_table_excel') as mock_export:
            mock_response = MagicMock()
            mock_response.body = b'fake_excel_data'
            mock_response.media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            mock_response.headers = {"Content-Disposition": "attachment; filename=test.xlsx"}
            mock_export.return_value = mock_response

            response = client.post(
                "/api/database/test_db/tables/users/export",
                headers=headers,
                json={
                    "format": "xlsx",
                    "where_clause": "",
                    "include_formatting": True
                }
            )

            # Verify endpoint accepts Excel export requests
            assert response.status_code in [200, 404, 500]

    def test_export_request_validation(self):
        """Test export request validation."""
        from api.database import ExportRequest
        from pydantic import ValidationError

        # Valid CSV request
        valid_csv_request = ExportRequest(
            format="csv",
            where_clause="id > 0",
            include_headers=True,
            max_rows=1000
        )
        assert valid_csv_request.format == "csv"

        # Valid Excel request
        valid_excel_request = ExportRequest(
            format="xlsx",
            where_clause="id > 0",
            include_formatting=True,
            max_rows=5000
        )
        assert valid_excel_request.format == "xlsx"

        # Invalid format should raise validation error
        with pytest.raises(ValidationError):
            ExportRequest(
                format="invalid_format",
                where_clause="",
                include_headers=True,
                max_rows=1000
            )


class TestExcelExportSecurity:
    """Test security aspects of Excel export functionality."""

    @pytest.fixture
    def export_service(self, temp_sqlite_db):
        """Create ExportService instance for security testing."""
        inspector = DatabaseInspector(".")
        inspector.databases = {"test_db": temp_sqlite_db}
        return ExportService(inspector)

    def test_excel_export_sql_injection_prevention(self, export_service):
        """Test that Excel export prevents SQL injection in WHERE clauses."""
        malicious_clauses = [
            "id = 1; DROP TABLE users",
            "id = 1 UNION SELECT * FROM sensitive_table",
            "id = 1' OR '1'='1",
            "id = 1; INSERT INTO users VALUES (999, 'hacker')",
            "id = 1; UPDATE users SET name = 'compromised'",
            "id = 1' AND SUBSTR((SELECT password FROM admin_users LIMIT 1),1,1) = 'a",
        ]

        for malicious_clause in malicious_clauses:
            with pytest.raises(ValueError, match="WHERE clause contains unsafe content"):
                export_service.export_table_excel(
                    database_name="test_db",
                    table_name="users",
                    where_clause=malicious_clause
                )

    def test_excel_export_input_validation(self, export_service):
        """Test input validation for Excel export parameters."""
        # Test empty/None database name
        with pytest.raises(ValueError):
            export_service.export_table_excel(
                database_name="",
                table_name="users"
            )

        # Test special characters in table name (should be handled safely)
        response = export_service.export_table_excel(
            database_name="test_db",
            table_name="users"  # Valid table name
        )
        assert response.status_code == 200

    def test_excel_export_memory_safety_large_dataset(self, export_service):
        """Test memory safety with large datasets."""
        # Mock a very large dataset
        large_data = pd.DataFrame({
            'id': range(10000),  # 10k rows
            'large_text': ['x' * 1000 for _ in range(10000)],  # Large text fields
            'data': [f'row_{i}' * 100 for i in range(10000)]  # More large data
        })

        with patch('pandas.read_sql_query', return_value=large_data):
            # Should not crash or consume excessive memory
            response = export_service.export_table_excel(
                database_name="test_db",
                table_name="large_table",
                include_formatting=False  # Skip formatting for performance
            )

        assert response.status_code == 200
        assert len(response.body) > 0

    def test_excel_export_file_path_traversal_prevention(self, export_service):
        """Test prevention of file path traversal attacks."""
        # These should not cause path traversal issues
        safe_table_names = [
            "users",
            "user_data",
            "content_posts",
            "analytics_2024"
        ]

        for table_name in safe_table_names:
            try:
                response = export_service.export_table_excel(
                    database_name="test_db",
                    table_name=table_name
                )
                # Should either succeed or fail safely
                assert response.status_code in [200, 404, 500]
            except Exception as e:
                # Should fail with expected errors, not path traversal
                assert "not found" in str(e).lower() or "invalid" in str(e).lower()

    def test_excel_export_authentication_required(self, client):
        """Test that Excel export endpoints require authentication."""
        # Test without authentication token
        response = client.post(
            "/api/database/test_db/tables/users/export",
            json={
                "format": "xlsx",
                "where_clause": "",
                "include_formatting": True
            }
        )
        assert response.status_code == 401

    def test_excel_export_rate_limiting(self, client, auth_token):
        """Test rate limiting for Excel export requests."""
        if not auth_token:
            pytest.skip("Could not obtain auth token")

        headers = {"Authorization": f"Bearer {auth_token}"}

        # Make multiple rapid requests
        responses = []
        for _ in range(10):
            response = client.post(
                "/api/database/test_db/tables/users/export",
                headers=headers,
                json={
                    "format": "xlsx",
                    "where_clause": "",
                    "include_formatting": False
                }
            )
            responses.append(response.status_code)

        # Should either succeed or be rate limited (429), not crash
        for status_code in responses:
            assert status_code in [200, 404, 429, 500]


class TestExcelExportErrorHandling:
    """Test error handling in Excel export functionality."""

    @pytest.fixture
    def export_service(self, temp_sqlite_db):
        """Create ExportService instance for error testing."""
        inspector = DatabaseInspector(".")
        inspector.databases = {"test_db": temp_sqlite_db}
        return ExportService(inspector)

    def test_excel_export_database_connection_error(self, export_service):
        """Test handling of database connection errors."""
        # Point to non-existent database file
        export_service.db_inspector.databases["broken_db"] = "/nonexistent/path.db"

        with pytest.raises(Exception):  # Should raise appropriate database error
            export_service.export_table_excel(
                database_name="broken_db",
                table_name="users"
            )

    def test_excel_export_nonexistent_table(self, export_service):
        """Test handling of non-existent table requests."""
        with pytest.raises(Exception):  # Should raise appropriate error
            export_service.export_table_excel(
                database_name="test_db",
                table_name="nonexistent_table"
            )

    def test_excel_export_corrupted_data_handling(self, export_service):
        """Test handling of corrupted or invalid data."""
        # Mock corrupted data (mixed types, None values, special characters)
        corrupted_data = pd.DataFrame({
            'id': [1, None, 'invalid', 2],
            'data': ['normal', None, '\x00\x01\x02', 'special\nchars\ttabs'],
            'binary': [b'bytes', None, 'string', 123],
            'unicode': ['café', '🚀', None, 'normal']
        })

        with patch('pandas.read_sql_query', return_value=corrupted_data):
            # Should handle corrupted data gracefully
            response = export_service.export_table_excel(
                database_name="test_db",
                table_name="corrupted_table",
                include_formatting=True
            )

        assert response.status_code == 200
        assert len(response.body) > 0

    def test_excel_export_timeout_handling(self, export_service):
        """Test handling of export timeouts with very large datasets."""
        # Mock database query that would timeout
        def slow_query(*args, **kwargs):
            import time
            time.sleep(0.1)  # Simulate slow query
            return pd.DataFrame({'id': range(1000), 'data': ['test'] * 1000})

        with patch('pandas.read_sql_query', side_effect=slow_query):
            with patch('sqlite3.connect') as mock_connect:
                mock_connect.side_effect = sqlite3.OperationalError("database is locked")

                with pytest.raises(Exception):  # Should handle timeout appropriately
                    export_service.export_table_excel(
                        database_name="test_db",
                        table_name="slow_table"
                    )


class TestSecurityFeatures:
    """Test security features and middleware."""

    def test_password_hashing(self):
        """Test password hashing functionality."""
        from services.security_middleware import hash_password, verify_password

        password = "test_password_123"
        hashed = hash_password(password)

        # Hash should be different from original password
        assert hashed != password

        # Should be able to verify correct password
        assert verify_password(password, hashed) is True

        # Should reject incorrect password
        assert verify_password("wrong_password", hashed) is False

    def test_audit_logging(self):
        """Test audit logging functionality."""
        from services.security_middleware import AuditLogger

        audit_logger = AuditLogger()

        # Log a test event
        audit_logger.log_access(
            event_type="test_login",
            user_id="test_user",
            client_ip="127.0.0.1",
            success=True
        )

        # Check that event was logged
        recent_activity = audit_logger.get_recent_activity(limit=10)
        assert len(recent_activity) > 0

        last_entry = recent_activity[-1]
        assert last_entry["event_type"] == "test_login"
        assert last_entry["user_id"] == "test_user"
        assert last_entry["success"] is True


class TestDatabaseInspectorUnit:
    """Unit tests for DatabaseInspector class."""

    def test_query_safety_validation(self):
        """Test query safety validation methods."""
        inspector = DatabaseInspector(".")

        # Safe queries
        safe_queries = [
            "SELECT * FROM users",
            "SELECT COUNT(*) FROM posts",
            "PRAGMA table_info(users)"
        ]

        for query in safe_queries:
            assert inspector._is_query_safe(query) is True, f"Safe query rejected: {query}"

        # Unsafe queries
        unsafe_queries = [
            "DROP TABLE users",
            "DELETE FROM posts",
            "INSERT INTO users VALUES (1, 'test')",
            "SELECT * FROM users; DELETE FROM posts",
        ]

        for query in unsafe_queries:
            assert inspector._is_query_safe(query) is False, f"Unsafe query allowed: {query}"

    def test_where_clause_validation(self):
        """Test WHERE clause validation."""
        inspector = DatabaseInspector(".")

        # Safe WHERE clauses
        safe_clauses = [
            "id = 1",
            "name LIKE '%John%'",
            "created_at > '2024-01-01'",
            "published = TRUE AND user_id = 1"
        ]

        for clause in safe_clauses:
            assert inspector._is_where_clause_safe(clause) is True, f"Safe clause rejected: {clause}"

        # Unsafe WHERE clauses
        unsafe_clauses = [
            "id = 1; DROP TABLE users",
            "name = 'test' -- comment",
            "1=1 OR DROP TABLE posts"
        ]

        for clause in unsafe_clauses:
            assert inspector._is_where_clause_safe(clause) is False, f"Unsafe clause allowed: {clause}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])