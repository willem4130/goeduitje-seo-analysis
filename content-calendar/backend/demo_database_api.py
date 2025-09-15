#!/usr/bin/env python3
"""
Database API Demo Script

This script demonstrates the SQLite database management API functionality
including authentication, database inspection, querying, and export capabilities.

Usage:
    python demo_database_api.py

Requirements:
    - FastAPI server running on http://localhost:8888
    - Admin credentials: admin / change_me_in_production
"""

import asyncio
import json
import requests
import time
from pathlib import Path
from typing import Optional, Dict, Any


class DatabaseAPIDemo:
    """Demo client for the Database Management API."""

    def __init__(self, base_url: str = "http://localhost:8888"):
        """
        Initialize API demo client.

        Args:
            base_url: Base URL of the FastAPI server
        """
        self.base_url = base_url.rstrip('/')
        self.api_base = f"{self.base_url}/api/database"
        self.session = requests.Session()
        self.access_token: Optional[str] = None

    def authenticate(self, username: str = "admin", password: str = "change_me_in_production") -> bool:
        """
        Authenticate with the API and get access token.

        Args:
            username: Admin username
            password: Admin password

        Returns:
            True if authentication successful, False otherwise
        """
        print("🔐 Authenticating with Database API...")

        try:
            response = self.session.post(
                f"{self.api_base}/auth/login",
                json={"username": username, "password": password},
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                self.access_token = data["access_token"]
                self.session.headers.update({
                    "Authorization": f"Bearer {self.access_token}"
                })
                print(f"✅ Authentication successful! Token expires in {data.get('expires_in', 3600)} seconds")
                return True
            else:
                print(f"❌ Authentication failed: {response.status_code} - {response.text}")
                return False

        except requests.RequestException as e:
            print(f"❌ Connection error during authentication: {e}")
            return False

    def verify_token(self) -> bool:
        """Verify current access token."""
        if not self.access_token:
            print("❌ No access token available")
            return False

        try:
            response = self.session.get(f"{self.api_base}/auth/verify", timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Token valid for user: {data.get('user')}")
                return True
            else:
                print(f"❌ Token verification failed: {response.status_code}")
                return False

        except requests.RequestException as e:
            print(f"❌ Error verifying token: {e}")
            return False

    def list_databases(self) -> Optional[Dict[str, Any]]:
        """List all available databases."""
        print("\n📁 Listing available databases...")

        try:
            response = self.session.get(f"{self.api_base}/list", timeout=10)

            if response.status_code == 200:
                data = response.json()
                print(f"✅ Found {data['total_count']} databases:")

                for db in data["databases"]:
                    print(f"  📊 {db['name']}")
                    print(f"     Path: {db['path']}")
                    print(f"     Size: {db['size_mb']:.2f} MB")
                    print(f"     Tables: {db['table_count']}")
                    print(f"     Readable: {'✅' if db['is_readable'] else '❌'}")
                    print(f"     Modified: {db['last_modified'][:19]}")
                    print()

                return data

            else:
                print(f"❌ Failed to list databases: {response.status_code} - {response.text}")
                return None

        except requests.RequestException as e:
            print(f"❌ Error listing databases: {e}")
            return None

    def get_database_schema(self, database_name: str) -> Optional[Dict[str, Any]]:
        """Get schema information for a specific database."""
        print(f"\n🔍 Getting schema for database: {database_name}")

        try:
            response = self.session.get(f"{self.api_base}/{database_name}/schema", timeout=10)

            if response.status_code == 200:
                schema = response.json()
                print(f"✅ Schema retrieved for {schema['database_name']}")
                print(f"   📊 Total size: {schema.get('total_size_kb', 0):.2f} KB")
                print(f"   📋 Tables: {schema['table_count']}")

                for table_name, table_info in schema["tables"].items():
                    print(f"\n   📋 Table: {table_name}")
                    print(f"      Rows: {table_info['row_count']:,}")
                    print(f"      Columns: {table_info['column_count']}")
                    print(f"      Primary Key: {'✅' if table_info['has_primary_key'] else '❌'}")
                    print(f"      Indexes: {len(table_info['indexes'])}")
                    print(f"      Foreign Keys: {len(table_info['foreign_keys'])}")

                return schema

            else:
                print(f"❌ Failed to get schema: {response.status_code} - {response.text}")
                return None

        except requests.RequestException as e:
            print(f"❌ Error getting schema: {e}")
            return None

    def get_table_data(self, database_name: str, table_name: str, limit: int = 5) -> Optional[Dict[str, Any]]:
        """Get sample data from a table."""
        print(f"\n📊 Getting sample data from {database_name}.{table_name} (limit: {limit})")

        try:
            response = self.session.post(
                f"{self.api_base}/{database_name}/tables/{table_name}/data",
                json={
                    "page": 1,
                    "page_size": limit,
                    "where_clause": "",
                    "order_by": ""
                },
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                print(f"✅ Retrieved {len(data['data'])} rows from {data['total_rows']} total")

                if data['data']:
                    print(f"\n📋 Columns: {', '.join(data['columns'])}")
                    print("📊 Sample data:")

                    for i, row in enumerate(data['data'][:3], 1):
                        formatted_row = []
                        for cell in row:
                            if cell is None:
                                formatted_row.append("NULL")
                            elif isinstance(cell, str) and len(cell) > 30:
                                formatted_row.append(cell[:27] + "...")
                            else:
                                formatted_row.append(str(cell))

                        print(f"   Row {i}: {formatted_row}")

                return data

            else:
                print(f"❌ Failed to get table data: {response.status_code} - {response.text}")
                return None

        except requests.RequestException as e:
            print(f"❌ Error getting table data: {e}")
            return None

    def execute_query(self, database_name: str, query: str) -> Optional[Dict[str, Any]]:
        """Execute a safe query on the database."""
        print(f"\n🔍 Executing query on {database_name}")
        print(f"   SQL: {query}")

        try:
            response = self.session.post(
                f"{self.api_base}/{database_name}/query",
                json={
                    "query": query,
                    "parameters": []
                },
                timeout=15
            )

            if response.status_code == 200:
                result = response.json()
                print(f"✅ Query executed successfully!")
                print(f"   ⏱️  Execution time: {result['execution_time_ms']:.2f}ms")
                print(f"   📊 Rows returned: {result['row_count']}")

                if result['warnings']:
                    print(f"   ⚠️  Warnings: {', '.join(result['warnings'])}")

                if result['data'] and len(result['data']) <= 5:
                    print(f"\n📋 Columns: {', '.join(result['columns'])}")
                    print("📊 Results:")
                    for i, row in enumerate(result['data'], 1):
                        print(f"   Row {i}: {row}")

                return result

            else:
                print(f"❌ Query failed: {response.status_code} - {response.text}")
                return None

        except requests.RequestException as e:
            print(f"❌ Error executing query: {e}")
            return None

    def export_table_csv(self, database_name: str, table_name: str, where_clause: str = "") -> bool:
        """Export table data as CSV."""
        print(f"\n📤 Exporting {database_name}.{table_name} to CSV...")

        try:
            response = self.session.post(
                f"{self.api_base}/{database_name}/tables/{table_name}/export",
                json={
                    "format": "csv",
                    "where_clause": where_clause,
                    "include_headers": True,
                    "max_rows": 1000
                },
                timeout=30
            )

            if response.status_code == 200:
                # Save CSV content
                filename = f"{database_name}_{table_name}_export.csv"
                with open(filename, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)

                file_size = Path(filename).stat().st_size
                print(f"✅ CSV export completed!")
                print(f"   📁 File: {filename}")
                print(f"   📊 Size: {file_size:,} bytes")
                return True

            else:
                print(f"❌ Export failed: {response.status_code} - {response.text}")
                return False

        except requests.RequestException as e:
            print(f"❌ Error during export: {e}")
            return False

    def get_admin_stats(self) -> Optional[Dict[str, Any]]:
        """Get administrative statistics."""
        print("\n📈 Getting administrative statistics...")

        try:
            response = self.session.get(f"{self.api_base}/admin/stats", timeout=10)

            if response.status_code == 200:
                stats = response.json()
                print("✅ Administrative Statistics:")

                db_stats = stats.get("database_stats", {})
                print(f"\n📊 Database Statistics:")
                print(f"   Total Databases: {db_stats.get('total_databases', 0)}")
                print(f"   Readable Databases: {db_stats.get('readable_databases', 0)}")
                print(f"   Total Tables: {db_stats.get('total_tables', 0)}")
                print(f"   Total Size: {db_stats.get('total_size_mb', 0):.2f} MB")

                activity_stats = stats.get("activity_stats", {})
                print(f"\n📈 Activity Statistics:")
                print(f"   Recent Queries: {activity_stats.get('recent_queries', 0)}")
                print(f"   Recent Exports: {activity_stats.get('recent_exports', 0)}")
                print(f"   Total Audit Entries: {activity_stats.get('total_audit_entries', 0)}")

                return stats

            else:
                print(f"❌ Failed to get stats: {response.status_code} - {response.text}")
                return None

        except requests.RequestException as e:
            print(f"❌ Error getting stats: {e}")
            return None

    def run_demo(self):
        """Run complete demo showcasing all API features."""
        print("🚀 Database Management API Demo")
        print("=" * 50)

        # Step 1: Authentication
        if not self.authenticate():
            print("❌ Demo failed - could not authenticate")
            return

        # Step 2: Verify token
        if not self.verify_token():
            print("❌ Demo failed - token verification failed")
            return

        # Step 3: List databases
        databases = self.list_databases()
        if not databases or not databases["databases"]:
            print("❌ No databases found - demo cannot continue")
            return

        # Step 4: Pick first readable database
        target_db = None
        for db in databases["databases"]:
            if db["is_readable"] and db["table_count"] > 0:
                target_db = db
                break

        if not target_db:
            print("❌ No readable database with tables found")
            return

        db_name = target_db["name"]
        print(f"\n🎯 Using database: {db_name}")

        # Step 5: Get schema
        schema = self.get_database_schema(db_name)
        if not schema:
            return

        # Step 6: Pick first table
        table_names = list(schema["tables"].keys())
        if not table_names:
            print("❌ No tables found in database")
            return

        table_name = table_names[0]
        print(f"\n🎯 Using table: {table_name}")

        # Step 7: Get sample data
        self.get_table_data(db_name, table_name)

        # Step 8: Execute sample queries
        queries = [
            f"SELECT COUNT(*) as row_count FROM [{table_name}]",
            f"SELECT * FROM [{table_name}] LIMIT 3",
        ]

        for query in queries:
            self.execute_query(db_name, query)
            time.sleep(1)  # Rate limiting courtesy

        # Step 9: Export data (optional - commented out to avoid file creation)
        # print(f"\n📤 Would export {table_name} to CSV (skipped in demo)")
        # self.export_table_csv(db_name, table_name)

        # Step 10: Get admin stats
        self.get_admin_stats()

        print("\n🎉 Demo completed successfully!")
        print("\n📚 API Documentation available at: http://localhost:8888/docs")


def main():
    """Main demo function."""
    print("Database Management API Demo")
    print("\nEnsure the FastAPI server is running on http://localhost:8888")
    print("Default admin credentials: admin / change_me_in_production\n")

    try:
        demo = DatabaseAPIDemo()
        demo.run_demo()

    except KeyboardInterrupt:
        print("\n\n⏹️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")


if __name__ == "__main__":
    main()