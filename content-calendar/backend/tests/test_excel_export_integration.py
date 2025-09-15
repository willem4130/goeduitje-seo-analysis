"""
Integration Tests for Excel Export System

Complete end-to-end testing of the Excel export functionality including:
- Database integration with real SQLite files
- Excel file generation and validation
- Performance testing with various data sizes
- Security testing for malicious inputs
- Cross-platform compatibility testing
"""

import pytest
import tempfile
import sqlite3
import pandas as pd
import openpyxl
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
import io
import zipfile
from typing import Dict, List, Any

from services.export_service import ExportService
from services.database_inspector import DatabaseInspector
from services.security_middleware import QueryValidator, RateLimiter


@pytest.fixture(scope="module")
def real_test_database():
    """Create a realistic test database with substantial data."""
    db_file = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
    db_path = db_file.name
    db_file.close()

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create comprehensive social media tables
    cursor.execute("""
        CREATE TABLE social_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL,
            content TEXT NOT NULL,
            hashtags TEXT,
            media_url TEXT,
            scheduled_date TIMESTAMP,
            published_date TIMESTAMP,
            status TEXT DEFAULT 'draft',
            predicted_score REAL DEFAULT 0.0,
            actual_engagement INTEGER DEFAULT 0,
            pillar_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE content_pillars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            color TEXT DEFAULT '#3B82F6',
            target_frequency INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE engagement_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            platform TEXT NOT NULL,
            likes INTEGER DEFAULT 0,
            comments INTEGER DEFAULT 0,
            shares INTEGER DEFAULT 0,
            saves INTEGER DEFAULT 0,
            reach INTEGER DEFAULT 0,
            impressions INTEGER DEFAULT 0,
            clicks INTEGER DEFAULT 0,
            date_recorded TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES social_posts (id)
        )
    """)

    cursor.execute("""
        CREATE TABLE platform_optimizations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            platform TEXT NOT NULL,
            optimal_time TIMESTAMP,
            character_count INTEGER,
            hashtag_suggestions TEXT,
            engagement_prediction TEXT,
            confidence_score REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES social_posts (id)
        )
    """)

    # Insert realistic test data
    platforms = ['instagram', 'linkedin', 'facebook', 'twitter', 'tiktok']
    statuses = ['draft', 'scheduled', 'published', 'cancelled']

    # Insert content pillars
    pillars = [
        ('Brand Awareness', 'Content to increase brand visibility', '#FF6B6B'),
        ('Product Education', 'Educational content about our products', '#4ECDC4'),
        ('Community Building', 'Content to engage our community', '#45B7D1'),
        ('Industry Insights', 'Thought leadership and industry news', '#96CEB4'),
        ('Behind the Scenes', 'Company culture and team content', '#FFEAA7'),
    ]

    for pillar in pillars:
        cursor.execute(
            "INSERT INTO content_pillars (name, description, color) VALUES (?, ?, ?)",
            pillar
        )

    # Insert 1000 social posts with realistic data
    base_date = datetime.now() - timedelta(days=90)

    for i in range(1000):
        platform = platforms[i % len(platforms)]
        status = statuses[i % len(statuses)]
        pillar_id = (i % len(pillars)) + 1

        # Generate realistic content
        content_templates = [
            f"Exciting news about our latest {platform} campaign! 🚀",
            f"Did you know? Here's an interesting fact about {platform} marketing.",
            f"Behind the scenes: How we create content for {platform}",
            f"Customer spotlight: Amazing results on {platform}!",
            f"Tips and tricks for better {platform} engagement",
        ]

        content = content_templates[i % len(content_templates)]
        hashtags = f"#{platform} #marketing #socialmedia #content #{i}"

        scheduled_date = base_date + timedelta(days=i/10, hours=i%24)
        published_date = scheduled_date if status == 'published' else None
        predicted_score = 50 + (i % 50)  # Score between 50-100
        actual_engagement = (i * 3) % 1000 if status == 'published' else 0

        cursor.execute("""
            INSERT INTO social_posts (
                platform, content, hashtags, scheduled_date, published_date,
                status, predicted_score, actual_engagement, pillar_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (platform, content, hashtags, scheduled_date, published_date,
              status, predicted_score, actual_engagement, pillar_id))

        post_id = cursor.lastrowid

        # Add engagement metrics for published posts
        if status == 'published':
            likes = (i * 5) % 200
            comments = (i * 2) % 50
            shares = (i * 1) % 25
            reach = (i * 10) % 5000

            cursor.execute("""
                INSERT INTO engagement_metrics (
                    post_id, platform, likes, comments, shares, reach,
                    impressions, date_recorded
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (post_id, platform, likes, comments, shares, reach,
                  reach * 2, scheduled_date))

        # Add platform optimizations
        cursor.execute("""
            INSERT INTO platform_optimizations (
                post_id, platform, optimal_time, character_count,
                hashtag_suggestions, engagement_prediction, confidence_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (post_id, platform, scheduled_date, len(content),
              hashtags, 'high' if predicted_score > 75 else 'medium',
              predicted_score / 100.0))

    conn.commit()
    conn.close()

    yield db_path

    # Cleanup
    Path(db_path).unlink()


@pytest.fixture
def export_service_with_real_data(real_test_database):
    """Create ExportService with real test database."""
    inspector = DatabaseInspector(".")
    inspector.databases = {"test_social_db": real_test_database}
    return ExportService(inspector)


class TestExcelExportIntegration:
    """Integration tests for Excel export functionality."""

    def test_export_small_dataset_performance(self, export_service_with_real_data):
        """Test Excel export performance with small dataset."""
        start_time = datetime.now()

        response = export_service_with_real_data.export_table_excel(
            database_name="test_social_db",
            table_name="content_pillars",
            include_formatting=True
        )

        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds()

        # Small dataset should export quickly (under 2 seconds)
        assert execution_time < 2.0
        assert response.status_code == 200
        assert len(response.body) > 0

        # Validate Excel file structure
        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)
        worksheet = workbook.active

        # Should have headers and data rows
        assert worksheet.max_row >= 6  # 5 pillars + header
        assert worksheet.max_column >= 4  # id, name, description, color

    def test_export_medium_dataset_with_filtering(self, export_service_with_real_data):
        """Test Excel export with medium dataset and WHERE clause."""
        response = export_service_with_real_data.export_table_excel(
            database_name="test_social_db",
            table_name="social_posts",
            where_clause="platform = 'instagram' AND status = 'published'",
            include_formatting=True
        )

        assert response.status_code == 200

        # Validate Excel content
        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)
        worksheet = workbook.active

        # Check that filtering worked by examining data
        # Find platform column and verify all entries are 'instagram'
        headers = [cell.value for cell in worksheet[1]]
        platform_col_idx = headers.index('platform') + 1  # openpyxl is 1-indexed

        for row in range(2, min(worksheet.max_row + 1, 20)):  # Check first 20 rows
            platform_value = worksheet.cell(row=row, column=platform_col_idx).value
            if platform_value:  # Skip empty cells
                assert platform_value == 'instagram'

    def test_export_large_dataset_streaming_performance(self, export_service_with_real_data):
        """Test Excel export performance with large dataset."""
        start_time = datetime.now()

        response = export_service_with_real_data.export_table_excel(
            database_name="test_social_db",
            table_name="social_posts",
            include_formatting=False  # Skip formatting for performance
        )

        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds()

        # Large dataset should still complete in reasonable time (under 10 seconds)
        assert execution_time < 10.0
        assert response.status_code == 200
        assert len(response.body) > 10000  # Should be substantial file

        # Validate Excel file is not corrupted
        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)
        worksheet = workbook.active

        # Should have many rows (close to 1000 posts)
        assert worksheet.max_row > 500
        assert worksheet.max_column >= 10  # Many columns in social_posts

    def test_multi_table_database_export(self, export_service_with_real_data):
        """Test exporting multiple tables to single Excel workbook."""
        response = export_service_with_real_data.export_database_excel(
            database_name="test_social_db",
            table_names=["social_posts", "content_pillars", "engagement_metrics"],
            include_schema=True
        )

        assert response.status_code == 200

        # Validate multi-sheet Excel workbook
        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)

        # Should have separate sheets for each table plus schema
        expected_sheets = ["social_posts", "content_pillars", "engagement_metrics", "Database_Schema"]
        actual_sheets = workbook.sheetnames

        for expected_sheet in expected_sheets:
            assert expected_sheet in actual_sheets

        # Validate each sheet has data
        for sheet_name in ["social_posts", "content_pillars", "engagement_metrics"]:
            worksheet = workbook[sheet_name]
            assert worksheet.max_row > 1  # Should have header + data
            assert worksheet.max_column >= 3  # Should have multiple columns

    def test_excel_formatting_quality(self, export_service_with_real_data):
        """Test quality of Excel formatting and styling."""
        response = export_service_with_real_data.export_table_excel(
            database_name="test_social_db",
            table_name="content_pillars",
            include_formatting=True
        )

        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)
        worksheet = workbook.active

        # Test header formatting
        for col in range(1, worksheet.max_column + 1):
            header_cell = worksheet.cell(row=1, column=col)

            # Headers should be bold
            assert header_cell.font.bold is True

            # Headers should have background color
            assert header_cell.fill.start_color.rgb is not None

            # Headers should be centered
            assert header_cell.alignment.horizontal == 'center'

        # Test border formatting
        data_cell = worksheet.cell(row=2, column=1)
        assert data_cell.border.left.style == 'thin'
        assert data_cell.border.right.style == 'thin'
        assert data_cell.border.top.style == 'thin'
        assert data_cell.border.bottom.style == 'thin'

        # Test column width adjustment
        for column in worksheet.columns:
            column_letter = column[0].column_letter
            width = worksheet.column_dimensions[column_letter].width
            assert 10 <= width <= 50  # Should be within reasonable range

    def test_unicode_and_special_characters_handling(self, export_service_with_real_data):
        """Test Excel export handles Unicode and special characters correctly."""
        # Add some Unicode test data
        conn = sqlite3.connect(export_service_with_real_data.db_inspector.databases["test_social_db"])
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO content_pillars (name, description, color)
            VALUES (?, ?, ?)
        """, ("Café Culture ☕", "Émojis and spëcial chars: 🎉🚀🌟", "#FF69B4"))

        conn.commit()
        conn.close()

        response = export_service_with_real_data.export_table_excel(
            database_name="test_social_db",
            table_name="content_pillars",
            include_formatting=True
        )

        assert response.status_code == 200

        # Validate Unicode content is preserved
        excel_data = io.BytesIO(response.body)
        workbook = openpyxl.load_workbook(excel_data)
        worksheet = workbook.active

        # Find the Unicode row
        found_unicode = False
        for row in range(1, worksheet.max_row + 1):
            name_cell = worksheet.cell(row=row, column=2)  # Name column
            if name_cell.value and "Café Culture" in str(name_cell.value):
                found_unicode = True
                assert "☕" in str(name_cell.value)

                desc_cell = worksheet.cell(row=row, column=3)  # Description column
                assert "🎉🚀🌟" in str(desc_cell.value)
                break

        assert found_unicode, "Unicode test data not found in export"

    def test_security_sql_injection_prevention(self, export_service_with_real_data):
        """Test that Excel export prevents SQL injection attacks."""
        malicious_clauses = [
            "1=1; DROP TABLE social_posts",
            "1=1 UNION SELECT password FROM users",
            "1=1' OR 1=1 --",
            "'; DELETE FROM content_pillars; --",
        ]

        for malicious_clause in malicious_clauses:
            with pytest.raises(ValueError, match="WHERE clause contains unsafe content"):
                export_service_with_real_data.export_table_excel(
                    database_name="test_social_db",
                    table_name="social_posts",
                    where_clause=malicious_clause
                )

    def test_concurrent_export_requests(self, export_service_with_real_data):
        """Test handling of concurrent Excel export requests."""
        import concurrent.futures
        import threading

        # Create multiple export requests concurrently
        def create_export(table_name):
            return export_service_with_real_data.export_table_excel(
                database_name="test_social_db",
                table_name=table_name,
                include_formatting=False  # Faster for concurrency test
            )

        tables = ["social_posts", "content_pillars", "engagement_metrics"]

        # Execute exports concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = [executor.submit(create_export, table) for table in tables]
            responses = [future.result() for future in concurrent.futures.as_completed(futures)]

        # All exports should succeed
        assert len(responses) == 3
        for response in responses:
            assert response.status_code == 200
            assert len(response.body) > 0

    def test_memory_efficiency_large_export(self, export_service_with_real_data):
        """Test memory efficiency during large Excel exports."""
        import psutil
        import os

        # Measure memory before export
        process = psutil.Process(os.getpid())
        memory_before = process.memory_info().rss

        # Perform large export
        response = export_service_with_real_data.export_table_excel(
            database_name="test_social_db",
            table_name="social_posts",
            include_formatting=True
        )

        # Measure memory after export
        memory_after = process.memory_info().rss
        memory_increase = (memory_after - memory_before) / 1024 / 1024  # MB

        assert response.status_code == 200

        # Memory increase should be reasonable (less than 100MB for 1000 rows)
        assert memory_increase < 100, f"Memory increase too high: {memory_increase:.2f}MB"

    def test_cross_platform_file_compatibility(self, export_service_with_real_data):
        """Test Excel file compatibility across platforms."""
        response = export_service_with_real_data.export_table_excel(
            database_name="test_social_db",
            table_name="social_posts",
            include_formatting=True
        )

        assert response.status_code == 200

        # Validate Excel file is a proper ZIP archive (XLSX format)
        excel_data = io.BytesIO(response.body)

        try:
            with zipfile.ZipFile(excel_data, 'r') as zip_file:
                # Excel files should contain specific internal files
                expected_files = [
                    '[Content_Types].xml',
                    '_rels/.rels',
                    'xl/workbook.xml',
                    'xl/worksheets/sheet1.xml'
                ]

                zip_contents = zip_file.namelist()
                for expected_file in expected_files:
                    assert expected_file in zip_contents

                # Validate no corruption
                assert zip_file.testzip() is None

        except zipfile.BadZipFile:
            pytest.fail("Generated Excel file is not a valid ZIP archive")

    def test_error_recovery_and_logging(self, export_service_with_real_data):
        """Test error recovery and proper logging during exports."""
        with patch('services.export_service.logger') as mock_logger:
            # Test with non-existent table
            with pytest.raises(Exception):
                export_service_with_real_data.export_table_excel(
                    database_name="test_social_db",
                    table_name="nonexistent_table"
                )

            # Verify error was logged
            mock_logger.error.assert_called()

            # Test with corrupted database path
            export_service_with_real_data.db_inspector.databases["broken_db"] = "/invalid/path.db"

            with pytest.raises(Exception):
                export_service_with_real_data.export_table_excel(
                    database_name="broken_db",
                    table_name="any_table"
                )

            # Verify error logging
            assert mock_logger.error.call_count >= 2

    def test_filename_generation_and_headers(self, export_service_with_real_data):
        """Test proper filename generation and HTTP headers."""
        response = export_service_with_real_data.export_table_excel(
            database_name="test_social_db",
            table_name="social_posts"
        )

        # Validate Content-Type header
        assert response.media_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

        # Validate Content-Disposition header
        content_disposition = response.headers["Content-Disposition"]
        assert "attachment; filename=" in content_disposition
        assert "test_social_db_social_posts_" in content_disposition
        assert ".xlsx" in content_disposition

        # Extract and validate filename format
        filename = content_disposition.split("filename=")[1]
        assert filename.startswith("test_social_db_social_posts_")
        assert filename.endswith(".xlsx")

        # Validate timestamp format in filename (YYYYMMDD_HHMMSS)
        timestamp_part = filename.replace("test_social_db_social_posts_", "").replace(".xlsx", "")
        assert len(timestamp_part) == 15  # YYYYMMDD_HHMMSS format

        # Should be parseable as datetime
        try:
            datetime.strptime(timestamp_part, "%Y%m%d_%H%M%S")
        except ValueError:
            pytest.fail(f"Invalid timestamp format in filename: {timestamp_part}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])