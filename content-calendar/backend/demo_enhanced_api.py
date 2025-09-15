#!/usr/bin/env python3
"""
Demo script for Enhanced Database API with Platform-Specific Export Features

This script demonstrates the new platform discovery and export capabilities
added to the FastAPI backend for social media data management.

New Features:
- GET /api/database/{db}/platforms - List available social media platforms
- GET /api/database/{db}/export/preview - Get export metadata and size estimates
- POST /api/database/{db}/export/platform/{platform} - Platform-specific exports

Enhanced Features:
- Improved file naming: {platform}_{datatype}_{timestamp}.xlsx
- Multi-sheet Excel exports for platforms with multiple tables
- Export preview with size estimates and download time predictions
- Platform-specific data aggregation and formatting
"""

import requests
import json
from datetime import datetime
from typing import Dict, Any


class EnhancedDatabaseAPIDemo:
    """Demo client for the enhanced database API with platform-specific features."""

    def __init__(self, base_url: str = "http://localhost:8888"):
        """Initialize demo client with API base URL."""
        self.base_url = base_url
        self.token = None
        self.headers = {}

    def authenticate(self, username: str = "admin", password: str = "secure_admin_password"):
        """Authenticate with the database API to get access token."""
        print("🔐 Authenticating with database API...")

        auth_data = {
            "username": username,
            "password": password
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/database/auth/login",
                json=auth_data,
                timeout=10
            )

            if response.status_code == 200:
                auth_result = response.json()
                self.token = auth_result["access_token"]
                self.headers = {"Authorization": f"Bearer {self.token}"}
                print("✅ Authentication successful")
                return True
            else:
                print(f"❌ Authentication failed: {response.status_code}")
                print(f"   Error: {response.text}")
                return False

        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error during authentication: {e}")
            return False

    def list_databases(self) -> Dict[str, Any]:
        """List all available databases."""
        print("\n📋 Listing available databases...")

        try:
            response = requests.get(
                f"{self.base_url}/api/database/list",
                headers=self.headers,
                timeout=10
            )

            if response.status_code == 200:
                databases = response.json()
                print(f"✅ Found {databases['total_count']} databases:")

                for db in databases['databases']:
                    print(f"   📊 {db['name']}")
                    print(f"      Size: {db['size_mb']} MB")
                    print(f"      Tables: {db['table_count']}")
                    print(f"      Readable: {'✅' if db['is_readable'] else '❌'}")
                    print()

                return databases
            else:
                print(f"❌ Failed to list databases: {response.status_code}")
                return {}

        except requests.exceptions.RequestException as e:
            print(f"❌ Error listing databases: {e}")
            return {}

    def discover_platforms(self, database_name: str) -> Dict[str, Any]:
        """Discover available social media platforms in a database."""
        print(f"\n🔍 Discovering platforms in database: {database_name}")

        try:
            response = requests.get(
                f"{self.base_url}/api/database/{database_name}/platforms",
                headers=self.headers,
                timeout=10
            )

            if response.status_code == 200:
                platforms_data = response.json()
                print(f"✅ Found {platforms_data['total_platforms']} platforms with data:")

                for platform in platforms_data['platforms']:
                    print(f"   📱 {platform['platform'].title()}")
                    print(f"      Total rows: {platform['total_rows']:,}")
                    print(f"      Export ready: {'✅' if platform['export_ready'] else '❌'}")

                    for table in platform['tables']:
                        print(f"         └─ {table['table_name']}: {table['row_count']:,} rows")
                    print()

                return platforms_data
            else:
                print(f"❌ Failed to discover platforms: {response.status_code}")
                print(f"   Error: {response.text}")
                return {}

        except requests.exceptions.RequestException as e:
            print(f"❌ Error discovering platforms: {e}")
            return {}

    def get_export_preview(self, database_name: str, platform: str = None) -> Dict[str, Any]:
        """Get export preview with size estimates."""
        print(f"\n📏 Getting export preview for {database_name}")
        if platform:
            print(f"   Platform filter: {platform}")

        params = {}
        if platform:
            params['platform'] = platform

        try:
            response = requests.get(
                f"{self.base_url}/api/database/{database_name}/export/preview",
                headers=self.headers,
                params=params,
                timeout=10
            )

            if response.status_code == 200:
                preview = response.json()
                print("✅ Export preview generated:")
                print(f"   Total estimated size: {preview['total_estimated_size_mb']} MB")
                print(f"   Estimated download time:")
                print(f"      Fast connection: {preview['estimated_download_time_seconds']['fast_connection']}s")
                print(f"      Slow connection: {preview['estimated_download_time_seconds']['slow_connection']}s")
                print()

                print("   📊 Table breakdown:")
                for table, size_info in preview['estimated_file_sizes'].items():
                    row_count = preview['row_counts'][table]
                    print(f"      {table}: {row_count:,} rows")
                    print(f"         CSV: {size_info['csv_mb']} MB")
                    print(f"         Excel: {size_info['excel_mb']} MB")

                return preview
            else:
                print(f"❌ Failed to get export preview: {response.status_code}")
                print(f"   Error: {response.text}")
                return {}

        except requests.exceptions.RequestException as e:
            print(f"❌ Error getting export preview: {e}")
            return {}

    def export_platform_data(self, database_name: str, platform: str, format: str = "excel") -> bool:
        """Export platform-specific data with enhanced naming."""
        print(f"\n📥 Exporting {platform} data from {database_name} as {format.upper()}")

        try:
            response = requests.post(
                f"{self.base_url}/api/database/{database_name}/export/platform/{platform}",
                headers=self.headers,
                params={
                    "format": format,
                    "include_metadata": True
                },
                timeout=30
            )

            if response.status_code == 200:
                # Extract filename from headers
                content_disposition = response.headers.get('content-disposition', '')
                filename = 'export_file'
                if 'filename=' in content_disposition:
                    filename = content_disposition.split('filename=')[1].strip('\"')

                print(f"✅ Export successful!")
                print(f"   Filename: {filename}")
                print(f"   Size: {len(response.content):,} bytes")
                print(f"   Content-Type: {response.headers.get('content-type', 'unknown')}")

                # Save to file for demonstration
                output_path = f"/tmp/{filename}"
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                print(f"   💾 Saved to: {output_path}")

                return True
            else:
                print(f"❌ Export failed: {response.status_code}")
                print(f"   Error: {response.text}")
                return False

        except requests.exceptions.RequestException as e:
            print(f"❌ Error during export: {e}")
            return False

    def run_complete_demo(self):
        """Run a complete demonstration of all enhanced features."""
        print("🚀 Enhanced Database API Feature Demonstration")
        print("=" * 60)

        # Step 1: Authentication
        if not self.authenticate():
            print("❌ Demo failed - could not authenticate")
            return

        # Step 2: List databases
        databases = self.list_databases()
        if not databases or not databases.get('databases'):
            print("❌ Demo failed - no databases found")
            return

        # Use the first readable database
        target_db = None
        for db in databases['databases']:
            if db['is_readable'] and db['table_count'] > 0:
                target_db = db['name']
                break

        if not target_db:
            print("❌ Demo failed - no readable databases with tables found")
            return

        print(f"\n🎯 Using database: {target_db}")

        # Step 3: Discover platforms
        platforms = self.discover_platforms(target_db)
        if not platforms or not platforms.get('platforms'):
            print("❌ Demo failed - no platforms with data found")
            return

        # Step 4: Get export previews for each platform
        for platform_info in platforms['platforms']:
            platform_name = platform_info['platform']
            if platform_info['export_ready']:
                self.get_export_preview(target_db, platform_name)

        # Step 5: Export data for the first available platform
        for platform_info in platforms['platforms']:
            platform_name = platform_info['platform']
            if platform_info['export_ready'] and platform_info['total_rows'] > 0:
                print(f"\n🎯 Demonstrating export for platform: {platform_name}")

                # Excel export
                success = self.export_platform_data(target_db, platform_name, "excel")
                if success:
                    print(f"✅ Excel export completed for {platform_name}")

                # Only demo one platform to keep output manageable
                break

        print("\n🎉 Enhanced Database API demonstration completed!")
        print("\nNew Features Demonstrated:")
        print("✅ Platform discovery API")
        print("✅ Export preview with size estimates")
        print("✅ Platform-specific Excel exports")
        print("✅ Enhanced file naming conventions")
        print("✅ Multi-sheet Excel workbooks with metadata")


def main():
    """Main demonstration function."""
    print("Enhanced Database API Demo")
    print("This demo requires the FastAPI server to be running on localhost:8888")
    print()

    # Create demo instance
    demo = EnhancedDatabaseAPIDemo()

    # Run complete demonstration
    demo.run_complete_demo()


if __name__ == "__main__":
    main()