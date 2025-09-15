"""
Database API Endpoints for SQLite Database Management

This module provides FastAPI endpoints for secure database inspection, querying,
and export functionality with comprehensive security controls.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, Request, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field, validator
from sqlalchemy.orm import Session

from services.database_inspector import DatabaseInspector, DatabaseInfo, TableInfo, ColumnInfo
from services.export_service import ExportService
from services.security_middleware import (
    get_current_user, require_rate_limit, validate_database_access,
    security_manager, QueryValidator
)

logger = logging.getLogger(__name__)

# Initialize services
db_inspector = DatabaseInspector("/Users/willemvandenberg/Development/GoedUitje/Social_Analyses")
export_service = ExportService(db_inspector)

# Router configuration
router = APIRouter(prefix="/database", tags=["Database Management"])


# Pydantic Models
class AuthRequest(BaseModel):
    """Authentication request model"""
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=100)


class AuthResponse(BaseModel):
    """Authentication response model"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600


class QueryRequest(BaseModel):
    """SQL query request model"""
    query: str = Field(..., min_length=1, max_length=1000)
    parameters: List[Any] = Field(default_factory=list)

    @validator('query')
    def validate_query_safety(cls, v):
        """Validate query for security."""
        validation = QueryValidator.validate_query(v)
        if not validation["is_valid"]:
            raise ValueError(f"Invalid query: {'; '.join(validation['errors'])}")
        return v


class QueryResponse(BaseModel):
    """SQL query response model"""
    query: str
    execution_time_ms: float
    row_count: int
    columns: List[str]
    data: List[List[Any]]
    warnings: List[str] = Field(default_factory=list)


class DatabaseListResponse(BaseModel):
    """Database list response model"""
    databases: List[Dict[str, Any]]
    total_count: int


class TableDataRequest(BaseModel):
    """Table data request model"""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=1000)
    where_clause: Optional[str] = Field(default="", max_length=500)
    order_by: Optional[str] = Field(default="", max_length=100)

    @validator('where_clause')
    def validate_where_clause(cls, v):
        """Validate WHERE clause for safety."""
        if v and not db_inspector._is_where_clause_safe(v):
            raise ValueError("WHERE clause contains unsafe content")
        return v

    @validator('order_by')
    def validate_order_by(cls, v):
        """Validate ORDER BY clause for safety."""
        if v and not db_inspector._is_order_by_safe(v):
            raise ValueError("ORDER BY clause contains unsafe content")
        return v


class ExportRequest(BaseModel):
    """Export request model"""
    format: str = Field(..., pattern=r'^(csv|excel|pdf)$')
    where_clause: Optional[str] = Field(default="", max_length=500)
    include_headers: bool = Field(default=True)
    max_rows: int = Field(default=10000, ge=1, le=50000)

    @validator('where_clause')
    def validate_where_clause(cls, v):
        """Validate WHERE clause for safety."""
        if v and not db_inspector._is_where_clause_safe(v):
            raise ValueError("WHERE clause contains unsafe content")
        return v


# Authentication Endpoints
@router.post("/auth/login", response_model=AuthResponse)
async def login(auth_request: AuthRequest, request: Request):
    """
    Authenticate admin user and return JWT token.

    This endpoint provides authentication for database access.
    Only authenticated admin users can access database endpoints.
    """
    client_ip = request.client.host

    # Rate limiting for login attempts
    if not security_manager.rate_limiter.is_allowed(client_ip, max_requests=5, window_minutes=15):
        security_manager.audit_logger.log_access(
            event_type="login_blocked",
            user_id=auth_request.username,
            client_ip=client_ip,
            success=False,
            error_msg="Rate limit exceeded"
        )
        raise HTTPException(
            status_code=429,
            detail="Too many login attempts. Please try again later."
        )

    # Authenticate user
    token = security_manager.authenticate_admin(auth_request.username, auth_request.password)

    if not token:
        security_manager.audit_logger.log_access(
            event_type="login_failed",
            user_id=auth_request.username,
            client_ip=client_ip,
            success=False,
            error_msg="Invalid credentials"
        )
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Log successful authentication
    security_manager.audit_logger.log_access(
        event_type="login_success",
        user_id=auth_request.username,
        client_ip=client_ip,
        success=True
    )

    return AuthResponse(access_token=token)


@router.get("/auth/verify")
async def verify_token(current_user: Dict = Depends(get_current_user)):
    """
    Verify current authentication token.

    Returns user information if token is valid.
    """
    return {
        "valid": True,
        "user": current_user.get("sub"),
        "expires": current_user.get("exp"),
        "scope": current_user.get("scope")
    }


# Database Discovery Endpoints
@router.get("/list", response_model=DatabaseListResponse)
@validate_database_access("read")
async def list_databases(
    request: Request,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    List all available SQLite databases with metadata.

    Returns comprehensive information about each discovered database including:
    - Database name and file path
    - File size and last modification date
    - Table count and accessibility status
    """
    try:
        databases = db_inspector.list_databases()

        # Convert to dictionaries for JSON serialization
        db_list = []
        for db in databases:
            db_dict = {
                "name": db.name,
                "path": db.path,
                "size_bytes": db.size_bytes,
                "size_mb": round(db.size_bytes / (1024 * 1024), 2),
                "last_modified": db.last_modified.isoformat(),
                "is_readable": db.is_readable,
                "table_count": db.table_count
            }
            db_list.append(db_dict)

        security_manager.audit_logger.log_access(
            event_type="list_databases",
            user_id=current_user.get("sub"),
            client_ip=request.client.host,
            success=True
        )

        return DatabaseListResponse(
            databases=db_list,
            total_count=len(db_list)
        )

    except Exception as e:
        logger.error(f"Error listing databases: {e}")
        raise HTTPException(status_code=500, detail="Failed to list databases")


@router.get("/{database_name}/schema")
@validate_database_access("read")
async def get_database_schema(
    database_name: str,
    request: Request,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Get comprehensive schema information for a specific database.

    Returns detailed schema including:
    - All tables with row counts and metadata
    - Column definitions and data types
    - Primary keys and foreign key relationships
    - Index information
    """
    try:
        schema = db_inspector.get_database_schema(database_name)

        # Convert TableInfo objects to dictionaries
        for table_name, table_info in schema["tables"].items():
            if hasattr(table_info, '__dict__'):
                schema["tables"][table_name] = {
                    "name": table_info.name,
                    "row_count": table_info.row_count,
                    "column_count": table_info.column_count,
                    "has_primary_key": table_info.has_primary_key,
                    "indexes": table_info.indexes,
                    "foreign_keys": table_info.foreign_keys,
                    "estimated_size_kb": table_info.estimated_size_kb
                }

        security_manager.audit_logger.log_access(
            event_type="get_schema",
            user_id=current_user.get("sub"),
            client_ip=request.client.host,
            database_name=database_name,
            success=True
        )

        return schema

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting schema for {database_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get database schema")


@router.get("/{database_name}/tables")
@validate_database_access("read")
async def list_tables(
    database_name: str,
    request: Request,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    List all tables in a specific database with basic metadata.
    """
    try:
        schema = db_inspector.get_database_schema(database_name)

        tables = []
        for table_name, table_info in schema["tables"].items():
            table_data = {
                "name": table_name,
                "row_count": table_info.row_count,
                "column_count": table_info.column_count,
                "has_primary_key": table_info.has_primary_key,
                "has_foreign_keys": len(table_info.foreign_keys) > 0,
                "index_count": len(table_info.indexes)
            }
            tables.append(table_data)

        return {
            "database_name": database_name,
            "table_count": len(tables),
            "tables": tables
        }

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error listing tables for {database_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to list tables")


@router.get("/{database_name}/tables/{table_name}/columns")
@validate_database_access("read")
async def get_table_columns(
    database_name: str,
    table_name: str,
    request: Request,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Get detailed column information for a specific table.
    """
    try:
        columns = db_inspector.get_table_columns(database_name, table_name)

        # Convert ColumnInfo objects to dictionaries
        column_list = []
        for col in columns:
            column_data = {
                "name": col.name,
                "data_type": col.data_type,
                "is_nullable": col.is_nullable,
                "default_value": col.default_value,
                "is_primary_key": col.is_primary_key,
                "is_foreign_key": col.is_foreign_key,
                "foreign_table": col.foreign_table,
                "foreign_column": col.foreign_column
            }
            column_list.append(column_data)

        return {
            "database_name": database_name,
            "table_name": table_name,
            "column_count": len(column_list),
            "columns": column_list
        }

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting columns for {database_name}.{table_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get table columns")


# Data Access Endpoints
@router.post("/{database_name}/tables/{table_name}/data")
@validate_database_access("read")
async def get_table_data(
    database_name: str,
    table_name: str,
    data_request: TableDataRequest,
    request: Request,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Get paginated table data with filtering and sorting options.
    """
    try:
        data = db_inspector.get_table_data_paginated(
            database_name=database_name,
            table_name=table_name,
            page=data_request.page,
            page_size=data_request.page_size,
            where_clause=data_request.where_clause,
            order_by=data_request.order_by
        )

        security_manager.audit_logger.log_access(
            event_type="get_table_data",
            user_id=current_user.get("sub"),
            client_ip=request.client.host,
            database_name=database_name,
            table_name=table_name,
            success=True
        )

        return data

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting data from {database_name}.{table_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get table data")


@router.post("/{database_name}/query", response_model=QueryResponse)
@validate_database_access("read")
async def execute_query(
    database_name: str,
    query_request: QueryRequest,
    request: Request,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Execute a safe, read-only SQL query on the specified database.

    Only SELECT and PRAGMA queries are allowed for security.
    Query validation and sanitization is performed automatically.
    """
    try:
        start_time = datetime.now()

        # Execute query
        result = db_inspector.execute_safe_query(
            database_name=database_name,
            query=query_request.query,
            params=tuple(query_request.parameters)
        )

        execution_time = (datetime.now() - start_time).total_seconds() * 1000

        # Validate query for warnings
        validation = QueryValidator.validate_query(query_request.query)

        security_manager.audit_logger.log_access(
            event_type="execute_query",
            user_id=current_user.get("sub"),
            client_ip=request.client.host,
            database_name=database_name,
            query=query_request.query,
            success=True
        )

        return QueryResponse(
            query=result["query"],
            execution_time_ms=execution_time,
            row_count=result["row_count"],
            columns=result["columns"],
            data=result["data"],
            warnings=validation.get("warnings", [])
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error executing query on {database_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to execute query")


# Platform Discovery Endpoints
@router.get("/{database_name}/platforms")
@validate_database_access("read")
async def list_platforms(
    database_name: str,
    request: Request,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    List available social media platforms and their data counts.

    Returns information about available social media platforms in the database
    including row counts and table metadata for export planning.
    """
    try:
        if database_name not in db_inspector.databases:
            raise ValueError(f"Database '{database_name}' not found")

        schema = db_inspector.get_database_schema(database_name)
        platforms = []

        # Define platform table mappings
        platform_mappings = {
            "instagram": ["instagram_posts", "instagram_data"],
            "linkedin": ["linkedin_posts", "linkedin_data"],
            "facebook": ["facebook_posts", "facebook_data"],
            "twitter": ["twitter_posts", "twitter_data"],
            "tiktok": ["tiktok_posts", "tiktok_data"]
        }

        for platform, possible_tables in platform_mappings.items():
            platform_tables = []
            total_rows = 0

            for table_name in possible_tables:
                if table_name in schema["tables"]:
                    table_info = schema["tables"][table_name]
                    platform_tables.append({
                        "table_name": table_name,
                        "row_count": table_info.row_count,
                        "column_count": table_info.column_count,
                        "estimated_size_kb": table_info.estimated_size_kb
                    })
                    total_rows += table_info.row_count

            if platform_tables:  # Only include platforms with data
                platforms.append({
                    "platform": platform,
                    "total_rows": total_rows,
                    "tables": platform_tables,
                    "export_ready": total_rows > 0
                })

        # Add any unrecognized tables that might contain social media data
        other_tables = []
        for table_name, table_info in schema["tables"].items():
            # Skip known platform tables
            is_known = any(table_name in tables for tables in platform_mappings.values())
            if not is_known and "post" in table_name.lower():
                other_tables.append({
                    "table_name": table_name,
                    "row_count": table_info.row_count,
                    "column_count": table_info.column_count,
                    "estimated_size_kb": table_info.estimated_size_kb
                })

        if other_tables:
            platforms.append({
                "platform": "other",
                "total_rows": sum(t["row_count"] for t in other_tables),
                "tables": other_tables,
                "export_ready": True
            })

        security_manager.audit_logger.log_access(
            event_type="list_platforms",
            user_id=current_user.get("sub"),
            client_ip=request.client.host,
            database_name=database_name,
            success=True
        )

        return {
            "database_name": database_name,
            "platforms": platforms,
            "total_platforms": len(platforms)
        }

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error listing platforms for {database_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to list platforms")


@router.get("/{database_name}/export/preview")
@validate_database_access("read")
async def get_export_preview(
    database_name: str,
    table_name: Optional[str] = Query(default=None),
    platform: Optional[str] = Query(default=None),
    where_clause: Optional[str] = Query(default=""),
    request: Request = None,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Get export preview metadata including row counts and estimated file sizes.

    Helps frontend estimate download times and file sizes before actual export.
    """
    try:
        if database_name not in db_inspector.databases:
            raise ValueError(f"Database '{database_name}' not found")

        preview_data = export_service.get_export_preview(
            database_name=database_name,
            table_name=table_name,
            platform=platform,
            where_clause=where_clause
        )

        security_manager.audit_logger.log_access(
            event_type="export_preview",
            user_id=current_user.get("sub"),
            client_ip=request.client.host if request else "unknown",
            database_name=database_name,
            success=True
        )

        return preview_data

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting export preview for {database_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get export preview")


# Export Endpoints
@router.post("/{database_name}/export/platform/{platform}")
@validate_database_access("export")
async def export_platform_data(
    database_name: str,
    platform: str,
    format: str = Query(default="excel", pattern=r'^(csv|excel)$'),
    include_metadata: bool = Query(default=True),
    where_clause: Optional[str] = Query(default=""),
    request: Request = None,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Export platform-specific data with enhanced file naming and multi-sheet support.

    Creates properly named files following the pattern: {platform}_{datatype}_{timestamp}.xlsx
    Supports multi-sheet exports for platforms with multiple data tables.
    """
    try:
        if format == "excel":
            response = export_service.export_platform_excel(
                database_name=database_name,
                platform=platform,
                include_metadata=include_metadata,
                where_clause=where_clause
            )
        elif format == "csv":
            response = export_service.export_platform_csv(
                database_name=database_name,
                platform=platform,
                where_clause=where_clause
            )
        else:
            raise HTTPException(status_code=400, detail="Unsupported export format")

        security_manager.audit_logger.log_access(
            event_type=f"export_platform_{format}",
            user_id=current_user.get("sub"),
            client_ip=request.client.host if request else "unknown",
            database_name=database_name,
            platform=platform,
            success=True
        )

        return response

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error exporting {platform} data from {database_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to export platform data")


@router.post("/{database_name}/tables/{table_name}/export")
@validate_database_access("export")
async def export_table_data(
    database_name: str,
    table_name: str,
    export_request: ExportRequest,
    request: Request,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Export table data in various formats (CSV, Excel, PDF).

    Supports filtering and format-specific options.
    Large datasets are streamed for optimal performance.
    """
    try:
        if export_request.format == "csv":
            response = export_service.export_table_csv(
                database_name=database_name,
                table_name=table_name,
                where_clause=export_request.where_clause,
                include_headers=export_request.include_headers
            )
        elif export_request.format == "excel":
            response = export_service.export_table_excel(
                database_name=database_name,
                table_name=table_name,
                where_clause=export_request.where_clause
            )
        elif export_request.format == "pdf":
            response = export_service.export_table_pdf(
                database_name=database_name,
                table_name=table_name,
                where_clause=export_request.where_clause,
                max_rows=export_request.max_rows
            )
        else:
            raise HTTPException(status_code=400, detail="Unsupported export format")

        security_manager.audit_logger.log_access(
            event_type=f"export_{export_request.format}",
            user_id=current_user.get("sub"),
            client_ip=request.client.host,
            database_name=database_name,
            table_name=table_name,
            success=True
        )

        return response

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error exporting {database_name}.{table_name} as {export_request.format}: {e}")
        raise HTTPException(status_code=500, detail="Failed to export data")


@router.post("/{database_name}/export")
@validate_database_access("export")
async def export_database(
    database_name: str,
    table_names: Optional[List[str]] = Query(default=None),
    include_schema: bool = Query(default=True),
    request: Request = None,
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Export entire database or selected tables to Excel format.

    Creates a multi-sheet Excel workbook with one sheet per table.
    Optionally includes a schema information sheet.
    """
    try:
        response = export_service.export_database_excel(
            database_name=database_name,
            table_names=table_names,
            include_schema=include_schema
        )

        security_manager.audit_logger.log_access(
            event_type="export_database",
            user_id=current_user.get("sub"),
            client_ip=request.client.host if request else "unknown",
            database_name=database_name,
            success=True
        )

        return response

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error exporting database {database_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to export database")


# Admin and Monitoring Endpoints
@router.get("/admin/audit-log")
@validate_database_access("read")
async def get_audit_log(
    limit: int = Query(default=100, ge=1, le=1000),
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Get recent audit log entries (admin only).
    """
    try:
        audit_entries = security_manager.audit_logger.get_recent_activity(limit)
        return {
            "entries": audit_entries,
            "count": len(audit_entries)
        }
    except Exception as e:
        logger.error(f"Error getting audit log: {e}")
        raise HTTPException(status_code=500, detail="Failed to get audit log")


@router.get("/admin/stats")
@validate_database_access("read")
async def get_admin_stats(
    current_user: Dict = Depends(get_current_user),
    _: None = Depends(require_rate_limit)
):
    """
    Get administrative statistics (admin only).
    """
    try:
        databases = db_inspector.list_databases()
        audit_entries = security_manager.audit_logger.get_recent_activity(1000)

        # Calculate statistics
        total_size = sum(db.size_bytes for db in databases)
        readable_dbs = sum(1 for db in databases if db.is_readable)
        total_tables = sum(db.table_count for db in databases)

        # Recent activity stats
        recent_queries = len([e for e in audit_entries if e["event_type"] == "execute_query"])
        recent_exports = len([e for e in audit_entries if "export" in e["event_type"]])

        return {
            "database_stats": {
                "total_databases": len(databases),
                "readable_databases": readable_dbs,
                "total_tables": total_tables,
                "total_size_mb": round(total_size / (1024 * 1024), 2)
            },
            "activity_stats": {
                "recent_queries": recent_queries,
                "recent_exports": recent_exports,
                "total_audit_entries": len(audit_entries)
            },
            "system_info": {
                "rate_limit_requests": len(security_manager.rate_limiter.requests),
                "blocked_ips": len(security_manager.rate_limiter.blocked_ips)
            }
        }
    except Exception as e:
        logger.error(f"Error getting admin stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to get statistics")