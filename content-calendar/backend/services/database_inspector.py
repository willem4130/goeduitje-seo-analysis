"""
Database Inspector Service for SQLite Database Viewing and Analysis

This service provides comprehensive database inspection capabilities for SQLite databases,
including schema analysis, metadata extraction, and secure query execution.
"""

import sqlite3
import os
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import re
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class DatabaseInfo:
    """Database metadata information"""
    name: str
    path: str
    size_bytes: int
    last_modified: datetime
    is_readable: bool
    table_count: int

@dataclass
class TableInfo:
    """Table metadata information"""
    name: str
    row_count: int
    column_count: int
    has_primary_key: bool
    indexes: List[str]
    foreign_keys: List[Dict[str, str]]
    estimated_size_kb: Optional[float] = None

@dataclass
class ColumnInfo:
    """Column metadata information"""
    name: str
    data_type: str
    is_nullable: bool
    default_value: Optional[str]
    is_primary_key: bool
    is_foreign_key: bool
    foreign_table: Optional[str] = None
    foreign_column: Optional[str] = None

class DatabaseInspector:
    """
    SQLite database inspector for secure read-only database analysis.

    Provides comprehensive database inspection capabilities including:
    - Database file discovery and validation
    - Table schema analysis
    - Relationship mapping
    - Safe query execution with whitelisting
    """

    # Whitelisted SQL patterns for safe query execution
    SAFE_QUERY_PATTERNS = [
        r'^SELECT\s+.+\s+FROM\s+\w+(\s+WHERE\s+.+)?(\s+ORDER\s+BY\s+.+)?(\s+LIMIT\s+\d+)?(\s+OFFSET\s+\d+)?\s*;?\s*$',
        r'^PRAGMA\s+(table_info|foreign_key_list|index_list)\(\w+\)\s*;?\s*$',
        r'^SELECT\s+COUNT\(\*\)\s+FROM\s+\w+(\s+WHERE\s+.+)?\s*;?\s*$',
    ]

    def __init__(self, database_directory: str = "."):
        """
        Initialize database inspector.

        Args:
            database_directory: Directory to scan for SQLite databases
        """
        self.database_directory = Path(database_directory)
        self.databases: Dict[str, str] = {}
        self._discover_databases()

    def _discover_databases(self) -> None:
        """Discover all SQLite databases in the specified directory."""
        extensions = ['*.db', '*.sqlite', '*.sqlite3']
        for extension in extensions:
            for db_file in self.database_directory.rglob(extension):
                if db_file.is_file():
                    db_name = db_file.stem
                    self.databases[db_name] = str(db_file.absolute())

        logger.info(f"Discovered {len(self.databases)} SQLite databases")

    def list_databases(self) -> List[DatabaseInfo]:
        """
        List all available databases with metadata.

        Returns:
            List of DatabaseInfo objects with database metadata
        """
        database_list = []

        for name, path in self.databases.items():
            try:
                file_path = Path(path)
                stat_info = file_path.stat()

                # Get table count safely
                table_count = 0
                try:
                    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as conn:
                        cursor = conn.cursor()
                        cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
                        table_count = cursor.fetchone()[0]
                except Exception as e:
                    logger.warning(f"Could not read table count from {name}: {e}")

                database_list.append(DatabaseInfo(
                    name=name,
                    path=path,
                    size_bytes=stat_info.st_size,
                    last_modified=datetime.fromtimestamp(stat_info.st_mtime),
                    is_readable=os.access(path, os.R_OK),
                    table_count=table_count
                ))
            except Exception as e:
                logger.error(f"Error getting info for database {name}: {e}")
                database_list.append(DatabaseInfo(
                    name=name,
                    path=path,
                    size_bytes=0,
                    last_modified=datetime.now(),
                    is_readable=False,
                    table_count=0
                ))

        return database_list

    def get_database_schema(self, database_name: str) -> Dict[str, Any]:
        """
        Get complete schema information for a database.

        Args:
            database_name: Name of the database

        Returns:
            Dictionary containing schema information
        """
        if database_name not in self.databases:
            raise ValueError(f"Database '{database_name}' not found")

        db_path = self.databases[database_name]

        try:
            with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
                cursor = conn.cursor()

                # Get all tables
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
                table_names = [row[0] for row in cursor.fetchall()]

                tables = {}
                for table_name in table_names:
                    tables[table_name] = self._get_table_info(cursor, table_name)

                # Get database statistics
                cursor.execute("PRAGMA page_count")
                page_count = cursor.fetchone()[0]
                cursor.execute("PRAGMA page_size")
                page_size = cursor.fetchone()[0]

                return {
                    "database_name": database_name,
                    "database_path": db_path,
                    "table_count": len(table_names),
                    "tables": tables,
                    "total_size_kb": (page_count * page_size) / 1024,
                    "schema_version": self._get_schema_version(cursor)
                }

        except Exception as e:
            logger.error(f"Error reading schema from {database_name}: {e}")
            raise

    def _get_table_info(self, cursor: sqlite3.Cursor, table_name: str) -> TableInfo:
        """Get detailed information about a specific table."""
        # Validate table name to prevent injection
        if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', table_name):
            raise ValueError(f"Invalid table name: {table_name}")

        # Get row count using parameterized query for safety
        cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
        if not cursor.fetchone():
            raise ValueError(f"Table '{table_name}' does not exist")

        # Now safely get row count with quoted identifier (table name already validated)
        cursor.execute(f'SELECT COUNT(*) FROM "{table_name}"')
        row_count = cursor.fetchone()[0]

        # Get column information using PRAGMA with parameterized approach
        cursor.execute("PRAGMA table_info(?)", (table_name,))
        columns = cursor.fetchall()

        # Check for primary key
        has_primary_key = any(col[5] for col in columns)

        # Get indexes using PRAGMA with parameterized approach
        cursor.execute("PRAGMA index_list(?)", (table_name,))
        indexes = [idx[1] for idx in cursor.fetchall()]

        # Get foreign keys using PRAGMA with parameterized approach
        cursor.execute("PRAGMA foreign_key_list(?)", (table_name,))
        foreign_keys = []
        for fk in cursor.fetchall():
            foreign_keys.append({
                "column": fk[3],
                "references_table": fk[2],
                "references_column": fk[4]
            })

        return TableInfo(
            name=table_name,
            row_count=row_count,
            column_count=len(columns),
            has_primary_key=has_primary_key,
            indexes=indexes,
            foreign_keys=foreign_keys
        )

    def get_table_columns(self, database_name: str, table_name: str) -> List[ColumnInfo]:
        """
        Get detailed column information for a specific table.

        Args:
            database_name: Name of the database
            table_name: Name of the table

        Returns:
            List of ColumnInfo objects
        """
        if database_name not in self.databases:
            raise ValueError(f"Database '{database_name}' not found")

        db_path = self.databases[database_name]

        try:
            with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
                cursor = conn.cursor()

                # Validate table name to prevent injection
                if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', table_name):
                    raise ValueError(f"Invalid table name: {table_name}")

                # Get column information
                cursor.execute("PRAGMA table_info(?)", (table_name,))
                columns = cursor.fetchall()

                # Get foreign key information
                cursor.execute("PRAGMA foreign_key_list(?)", (table_name,))
                foreign_keys = {}
                for fk in cursor.fetchall():
                    foreign_keys[fk[3]] = {"table": fk[2], "column": fk[4]}

                column_info = []
                for col in columns:
                    col_name = col[1]
                    is_fk = col_name in foreign_keys
                    fk_info = foreign_keys.get(col_name, {})

                    column_info.append(ColumnInfo(
                        name=col_name,
                        data_type=col[2],
                        is_nullable=not col[3],
                        default_value=col[4],
                        is_primary_key=bool(col[5]),
                        is_foreign_key=is_fk,
                        foreign_table=fk_info.get("table"),
                        foreign_column=fk_info.get("column")
                    ))

                return column_info

        except Exception as e:
            logger.error(f"Error getting columns for {database_name}.{table_name}: {e}")
            raise

    def execute_safe_query(self, database_name: str, query: str, params: Tuple = ()) -> Dict[str, Any]:
        """
        Execute a safe, read-only query with whitelisting.

        Args:
            database_name: Name of the database
            query: SQL query to execute
            params: Query parameters for safe substitution

        Returns:
            Query results with metadata
        """
        if database_name not in self.databases:
            raise ValueError(f"Database '{database_name}' not found")

        # Validate query safety
        if not self._is_query_safe(query):
            raise ValueError("Query not allowed - only SELECT and PRAGMA queries are permitted")

        db_path = self.databases[database_name]

        try:
            with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)

                results = cursor.fetchall()
                column_names = [desc[0] for desc in cursor.description] if cursor.description else []

                return {
                    "query": query,
                    "row_count": len(results),
                    "columns": column_names,
                    "data": results
                }

        except Exception as e:
            logger.error(f"Error executing query on {database_name}: {e}")
            raise

    def _is_query_safe(self, query: str) -> bool:
        """Check if a query matches safe patterns."""
        query_upper = query.upper().strip()

        # Block dangerous keywords
        dangerous_keywords = ['DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'CREATE', 'GRANT', 'REVOKE']
        if any(keyword in query_upper for keyword in dangerous_keywords):
            return False

        # Check against whitelist patterns
        for pattern in self.SAFE_QUERY_PATTERNS:
            if re.match(pattern, query_upper, re.IGNORECASE):
                return True

        return False

    def _get_schema_version(self, cursor: sqlite3.Cursor) -> int:
        """Get SQLite schema version."""
        try:
            cursor.execute("PRAGMA schema_version")
            return cursor.fetchone()[0]
        except:
            return 0

    def get_table_data_paginated(
        self,
        database_name: str,
        table_name: str,
        page: int = 1,
        page_size: int = 50,
        where_clause: str = "",
        order_by: str = ""
    ) -> Dict[str, Any]:
        """
        Get paginated table data with filtering and sorting.

        Args:
            database_name: Name of the database
            table_name: Name of the table
            page: Page number (1-based)
            page_size: Number of rows per page
            where_clause: Optional WHERE clause (without WHERE keyword)
            order_by: Optional ORDER BY clause (without ORDER BY keyword)

        Returns:
            Paginated data with metadata
        """
        if database_name not in self.databases:
            raise ValueError(f"Database '{database_name}' not found")

        # Validate table name to prevent injection
        if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', table_name):
            raise ValueError(f"Invalid table name: {table_name}")

        # Validate table name exists
        schema = self.get_database_schema(database_name)
        if table_name not in schema["tables"]:
            raise ValueError(f"Table '{table_name}' not found in database '{database_name}'")

        offset = (page - 1) * page_size

        # Validate table exists using parameterized query
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
        if not cursor.fetchone()[0]:
            raise ValueError(f"Table '{table_name}' does not exist")

        # Build safe query with quoted identifiers (table name already validated)
        base_query = f'SELECT * FROM "{table_name}"'
        count_query = f'SELECT COUNT(*) FROM "{table_name}"'

        if where_clause:
            # Basic validation of WHERE clause
            if not self._is_where_clause_safe(where_clause):
                raise ValueError("WHERE clause contains potentially unsafe content")
            base_query += f" WHERE {where_clause}"
            count_query += f" WHERE {where_clause}"

        if order_by:
            # Basic validation of ORDER BY clause
            if not self._is_order_by_safe(order_by):
                raise ValueError("ORDER BY clause contains potentially unsafe content")
            base_query += f" ORDER BY {order_by}"

        data_query = f"{base_query} LIMIT ? OFFSET ?"

        db_path = self.databases[database_name]

        try:
            with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
                # Validate table exists using parameterized query
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
                if not cursor.fetchone()[0]:
                    raise ValueError(f"Table '{table_name}' does not exist")

                # Get total count
                cursor.execute(count_query)
                total_rows = cursor.fetchone()[0]

                # Get data using parameterized query
                cursor.execute(data_query, (page_size, offset))
                results = cursor.fetchall()
                column_names = [desc[0] for desc in cursor.description]

                total_pages = (total_rows + page_size - 1) // page_size

                return {
                    "table_name": table_name,
                    "page": page,
                    "page_size": page_size,
                    "total_rows": total_rows,
                    "total_pages": total_pages,
                    "columns": column_names,
                    "data": results,
                    "has_next": page < total_pages,
                    "has_previous": page > 1
                }

        except Exception as e:
            logger.error(f"Error getting paginated data from {database_name}.{table_name}: {e}")
            raise

    def _is_where_clause_safe(self, where_clause: str) -> bool:
        """Basic safety check for WHERE clauses."""
        dangerous_patterns = ['--', ';', 'DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'CREATE']
        clause_upper = where_clause.upper()
        return not any(pattern in clause_upper for pattern in dangerous_patterns)

    def _is_order_by_safe(self, order_by: str) -> bool:
        """Basic safety check for ORDER BY clauses."""
        # Allow column names, ASC, DESC, and commas
        safe_pattern = r'^[\w\s,]+(\s+(ASC|DESC))?$'
        return re.match(safe_pattern, order_by, re.IGNORECASE) is not None