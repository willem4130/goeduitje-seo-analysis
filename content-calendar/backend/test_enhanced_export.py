#!/usr/bin/env python3
"""
Test script for Enhanced Database Export API

This script tests the new platform-specific export functionality
without requiring a running server by directly testing the service classes.
"""

import sys
import os
import tempfile
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

try:
    from services.database_inspector import DatabaseInspector
    from services.export_service import ExportService
    print("✅ Successfully imported enhanced services")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("This test requires the FastAPI dependencies to be installed.")
    print("Run: pip install -r requirements.txt")
    sys.exit(1)


def test_platform_discovery():
    """Test platform discovery functionality."""
    print("\n🔍 Testing Platform Discovery")
    print("-" * 40)

    # Initialize database inspector
    base_path = "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses"
    db_inspector = DatabaseInspector(base_path)

    # List available databases
    databases = db_inspector.list_databases()
    print(f"Found {len(databases)} databases")

    # Find the main database
    target_db = None
    for db in databases:
        if "step0_original_data" in db.name:
            target_db = db.name.replace('.sqlite', '')
            break

    if not target_db:
        print("❌ Target database not found")
        return False

    print(f"Using database: {target_db}")

    # Get database schema
    try:
        schema = db_inspector.get_database_schema(target_db)
        print(f"✅ Retrieved schema with {len(schema['tables'])} tables")

        # Check for social media tables
        social_tables = []
        for table_name in schema['tables'].keys():
            if any(platform in table_name.lower() for platform in ['instagram', 'linkedin', 'facebook', 'twitter']):
                social_tables.append(table_name)

        print(f"✅ Found {len(social_tables)} social media tables:")
        for table in social_tables:
            table_info = schema['tables'][table]
            print(f"   📊 {table}: {table_info.row_count} rows, {table_info.column_count} columns")

        return len(social_tables) > 0

    except Exception as e:
        print(f"❌ Error getting schema: {e}")
        return False


def test_export_preview():
    """Test export preview functionality."""
    print("\n📏 Testing Export Preview")
    print("-" * 40)

    try:
        # Initialize services
        base_path = "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses"
        db_inspector = DatabaseInspector(base_path)
        export_service = ExportService(db_inspector)

        # Get preview for Instagram platform
        database_name = "step0_original_data"
        platform = "instagram"

        preview = export_service.get_export_preview(
            database_name=database_name,
            platform=platform
        )

        print(f"✅ Generated export preview for {platform}:")
        print(f"   Total estimated size: {preview['total_estimated_size_mb']} MB")
        print(f"   Tables included: {list(preview['row_counts'].keys())}")

        for table, row_count in preview['row_counts'].items():
            size_info = preview['estimated_file_sizes'][table]
            print(f"   📊 {table}:")
            print(f"      Rows: {row_count:,}")
            print(f"      Excel size: {size_info['excel_mb']} MB")

        return True

    except Exception as e:
        print(f"❌ Error testing export preview: {e}")
        return False


def test_platform_export():
    """Test platform-specific export functionality."""
    print("\n📥 Testing Platform Export")
    print("-" * 40)

    try:
        # Initialize services
        base_path = "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses"
        db_inspector = DatabaseInspector(base_path)
        export_service = ExportService(db_inspector)

        # Test Instagram export
        database_name = "step0_original_data"
        platform = "instagram"

        print(f"Testing {platform} export...")

        # Generate Excel export
        response = export_service.export_platform_excel(
            database_name=database_name,
            platform=platform,
            include_metadata=True
        )

        print(f"✅ Excel export generated successfully")
        print(f"   Content type: {response.media_type}")
        print(f"   Content size: {len(response.body):,} bytes")

        # Extract filename from headers
        content_disposition = response.headers.get('content-disposition', '')
        if 'filename=' in content_disposition:
            filename = content_disposition.split('filename=')[1].strip('\"')
            print(f"   Filename: {filename}")

            # Verify enhanced naming convention
            if platform in filename and 'social_data' in filename:
                print("✅ Enhanced filename convention working")
            else:
                print("⚠️  Filename doesn't match expected pattern")

        # Save to temporary file for verification
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as temp_file:
            temp_file.write(response.body)
            temp_path = temp_file.name

        print(f"   💾 Saved test export to: {temp_path}")

        # Verify file size
        file_size = os.path.getsize(temp_path)
        if file_size > 1000:  # Should be at least 1KB for real data
            print(f"✅ Export file has reasonable size: {file_size:,} bytes")
        else:
            print(f"⚠️  Export file seems small: {file_size} bytes")

        # Clean up
        os.unlink(temp_path)

        return True

    except Exception as e:
        print(f"❌ Error testing platform export: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_enhanced_tests():
    """Run all enhanced functionality tests."""
    print("🧪 Enhanced Database Export API Tests")
    print("=" * 50)

    tests = [
        ("Platform Discovery", test_platform_discovery),
        ("Export Preview", test_export_preview),
        ("Platform Export", test_platform_export),
    ]

    results = []

    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("-" * 25)

    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1

    print(f"\nOverall: {passed}/{len(results)} tests passed")

    if passed == len(results):
        print("🎉 All enhanced features working correctly!")
        return True
    else:
        print("⚠️  Some tests failed - check implementation")
        return False


if __name__ == "__main__":
    success = run_enhanced_tests()
    sys.exit(0 if success else 1)