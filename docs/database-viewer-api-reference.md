# SQLite Database Viewer - API Reference

<metadata>
purpose: Complete API reference documentation with endpoints, examples, and error handling
type: API reference
language: HTTP REST API
dependencies: FastAPI, SQLAlchemy, SQLite
last-updated: 2025-09-14
</metadata>

<overview>
The Database Viewer API provides RESTful endpoints for secure SQLite database access, query execution, data export, and schema introspection. Built on FastAPI with automatic OpenAPI documentation, rate limiting, and comprehensive error handling.
</overview>

## Base Configuration

### API Base URL
```
Development: http://localhost:8888/api/database
Production:  https://api.goeduitje.com/api/database
```

### Authentication
```http
# API Key Authentication (Production)
Authorization: Bearer YOUR_API_KEY

# Session-based Authentication (Development)
Cookie: session_id=abc123...
```

### Content Types
```http
Content-Type: application/json
Accept: application/json, text/csv, application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
```

## Database Management Endpoints

### List Available Databases

<functions>
<function name="GET /databases">
  <signature>GET /api/database/databases</signature>
  <purpose>Retrieve list of available database connections with metadata</purpose>
  <parameters>
    <param name="include_stats" type="boolean" required="false">Include database statistics</param>
  </parameters>
  <returns>Array of database objects with connection details and metadata</returns>
  <examples>
    <example>
      <input>GET /api/database/databases</input>
      <output>
        [
          {
            "name": "original",
            "path": "./step0_original_data.sqlite",
            "description": "Original social media data with 192 posts",
            "tables": 2,
            "size_mb": 2.5,
            "last_modified": "2025-09-14T10:30:00Z",
            "permissions": ["read"]
          }
        ]
      </output>
    </example>
  </examples>
  <errors>
    <error type="401">Unauthorized - Invalid or missing authentication</error>
    <error type="500">Internal server error - Database connection failure</error>
  </errors>
</function>
</functions>

**Request:**
```http
GET /api/database/databases HTTP/1.1
Host: localhost:8888
Authorization: Bearer your_api_key
Accept: application/json
```

**Response:**
```json
{
  "databases": [
    {
      "name": "original",
      "path": "./step0_original_data.sqlite",
      "description": "Original social media data with 192 posts",
      "tables": 2,
      "size_mb": 2.5,
      "last_modified": "2025-09-14T10:30:00Z",
      "permissions": ["read"],
      "connection_status": "active",
      "schema_version": "1.0"
    },
    {
      "name": "calendar",
      "path": "./content_calendar.db",
      "description": "Content scheduling and planning data",
      "tables": 5,
      "size_mb": 1.2,
      "last_modified": "2025-09-14T12:15:00Z",
      "permissions": ["read", "write"],
      "connection_status": "active",
      "schema_version": "2.1"
    }
  ],
  "total_databases": 2,
  "total_size_mb": 3.7
}
```

### Get Database Health Status

**Request:**
```http
GET /api/database/health/{database_name} HTTP/1.1
```

**Response:**
```json
{
  "database": "original",
  "status": "healthy",
  "connection_pool": {
    "active_connections": 2,
    "idle_connections": 3,
    "max_connections": 10
  },
  "performance_metrics": {
    "avg_query_time_ms": 45.2,
    "total_queries_today": 1247,
    "cache_hit_rate": 0.85
  },
  "last_backup": "2025-09-14T02:00:00Z",
  "integrity_check": "passed"
}
```

## Table Management Endpoints

### List Tables in Database

<functions>
<function name="GET /tables/{database}">
  <signature>GET /api/database/tables/{database}</signature>
  <purpose>List all tables in specified database with metadata</purpose>
  <parameters>
    <param name="database" type="string" required="true">Database name identifier</param>
    <param name="include_views" type="boolean" required="false">Include database views in results</param>
  </parameters>
  <returns>Array of table objects with names, types, and row counts</returns>
  <examples>
    <example>
      <input>GET /api/database/tables/original</input>
      <output>
        [
          {
            "name": "instagram_posts",
            "type": "table",
            "row_count": 99,
            "columns": 28,
            "size_kb": 156.4
          }
        ]
      </output>
    </example>
  </examples>
  <errors>
    <error type="404">Database not found or inaccessible</error>
    <error type="403">Insufficient permissions for database access</error>
  </errors>
</function>
</functions>

**Request:**
```http
GET /api/database/tables/original HTTP/1.1
Host: localhost:8888
Authorization: Bearer your_api_key
```

**Response:**
```json
{
  "tables": [
    {
      "name": "instagram_posts",
      "type": "table",
      "row_count": 99,
      "columns": 28,
      "size_kb": 156.4,
      "created_date": "2025-09-04T13:39:02Z",
      "last_modified": "2025-09-14T08:22:15Z",
      "has_primary_key": true,
      "has_indexes": true,
      "estimated_query_time": "< 10ms"
    },
    {
      "name": "linkedin_posts",
      "type": "table",
      "row_count": 93,
      "columns": 24,
      "size_kb": 134.7,
      "created_date": "2025-09-04T13:39:39Z",
      "last_modified": "2025-09-14T08:22:15Z",
      "has_primary_key": true,
      "has_indexes": false,
      "estimated_query_time": "< 15ms"
    }
  ],
  "total_tables": 2,
  "total_rows": 192,
  "database_size_mb": 2.5
}
```

### Get Table Schema Information

<functions>
<function name="GET /schema/{database}/{table}">
  <signature>GET /api/database/schema/{database}/{table}</signature>
  <purpose>Retrieve detailed schema information for specific table</purpose>
  <parameters>
    <param name="database" type="string" required="true">Database name</param>
    <param name="table" type="string" required="true">Table name</param>
    <param name="include_samples" type="boolean" required="false">Include sample data values</param>
  </parameters>
  <returns>Complete table schema with columns, types, constraints, and indexes</returns>
  <examples>
    <example>
      <input>GET /api/database/schema/original/instagram_posts</input>
      <output>
        {
          "table_name": "instagram_posts",
          "columns": [
            {
              "name": "id",
              "type": "INTEGER",
              "not_null": true,
              "primary_key": true
            }
          ]
        }
      </output>
    </example>
  </examples>
  <errors>
    <error type="404">Table not found in specified database</error>
    <error type="403">Insufficient permissions to access schema</error>
  </errors>
</function>
</functions>

**Request:**
```http
GET /api/database/schema/original/instagram_posts HTTP/1.1
Host: localhost:8888
Authorization: Bearer your_api_key
```

**Response:**
```json
{
  "table_name": "instagram_posts",
  "database": "original",
  "columns": [
    {
      "name": "id",
      "type": "INTEGER",
      "not_null": true,
      "default_value": null,
      "primary_key": true,
      "foreign_key": false,
      "unique": true,
      "description": "Auto-incrementing primary key"
    },
    {
      "name": "shortcode",
      "type": "TEXT",
      "not_null": true,
      "default_value": null,
      "primary_key": false,
      "foreign_key": false,
      "unique": true,
      "description": "Instagram post shortcode identifier"
    },
    {
      "name": "likes",
      "type": "INTEGER",
      "not_null": false,
      "default_value": 0,
      "primary_key": false,
      "foreign_key": false,
      "unique": false,
      "description": "Number of likes received"
    },
    {
      "name": "engagement_rate",
      "type": "REAL",
      "not_null": false,
      "default_value": 0.0,
      "primary_key": false,
      "foreign_key": false,
      "unique": false,
      "description": "Calculated engagement rate (0.0-1.0)"
    }
  ],
  "indexes": [
    {
      "name": "idx_instagram_shortcode",
      "columns": ["shortcode"],
      "unique": true,
      "type": "btree"
    },
    {
      "name": "idx_instagram_engagement",
      "columns": ["engagement_rate"],
      "unique": false,
      "type": "btree"
    }
  ],
  "constraints": [
    {
      "name": "check_engagement_rate",
      "type": "check",
      "expression": "engagement_rate >= 0 AND engagement_rate <= 1"
    }
  ],
  "statistics": {
    "row_count": 99,
    "avg_row_size_bytes": 1024,
    "null_counts": {
      "likes": 0,
      "engagement_rate": 2
    },
    "value_ranges": {
      "likes": {"min": 0, "max": 342},
      "engagement_rate": {"min": 0.0, "max": 0.089}
    }
  }
}
```

## Data Querying Endpoints

### Get Table Data with Pagination

<functions>
<function name="GET /data/{database}/{table}">
  <signature>GET /api/database/data/{database}/{table}</signature>
  <purpose>Retrieve paginated table data with optional filtering and sorting</purpose>
  <parameters>
    <param name="database" type="string" required="true">Database name</param>
    <param name="table" type="string" required="true">Table name</param>
    <param name="page" type="integer" required="false">Page number (default: 1)</param>
    <param name="limit" type="integer" required="false">Records per page (default: 100, max: 1000)</param>
    <param name="columns" type="string" required="false">Comma-separated column names to select</param>
    <param name="where" type="string" required="false">WHERE clause conditions</param>
    <param name="order_by" type="string" required="false">ORDER BY clause</param>
  </parameters>
  <returns>Paginated data results with column information and navigation metadata</returns>
  <examples>
    <example>
      <input>GET /api/database/data/original/instagram_posts?page=1&limit=5&order_by=likes DESC</input>
      <output>
        {
          "columns": ["id", "shortcode", "likes"],
          "data": [[1, "ABC123", 342]],
          "pagination": {"page": 1, "total_rows": 99}
        }
      </output>
    </example>
  </examples>
  <errors>
    <error type="400">Invalid pagination parameters or WHERE clause</error>
    <error type="404">Table not found</error>
    <error type="429">Rate limit exceeded</error>
  </errors>
</function>
</functions>

**Request:**
```http
GET /api/database/data/original/instagram_posts?page=1&limit=5&order_by=likes%20DESC HTTP/1.1
Host: localhost:8888
Authorization: Bearer your_api_key
```

**Response:**
```json
{
  "columns": [
    "id", "shortcode", "caption", "likes", "comments",
    "video_views", "engagement_rate", "created_at"
  ],
  "data": [
    [1, "ABC123DEF", "Behind the scenes workshop prep! 👨‍🍳", 342, 28, 1240, 0.089, "2025-03-15T14:22:00Z"],
    [15, "GHI789JKL", "Team building at its finest! 🎯", 298, 31, 0, 0.076, "2025-03-20T16:45:00Z"],
    [33, "MNO456PQR", "Cultural cuisine masterclass", 276, 19, 890, 0.071, "2025-04-02T12:30:00Z"],
    [42, "STU123VWX", "City game highlights reel", 254, 22, 1560, 0.068, "2025-04-10T18:15:00Z"],
    [7, "YZA789BCD", "Proef de wereld experience", 231, 17, 0, 0.064, "2025-03-18T11:00:00Z"]
  ],
  "pagination": {
    "page": 1,
    "limit": 5,
    "total_rows": 99,
    "total_pages": 20,
    "has_next": true,
    "has_prev": false,
    "next_page": 2,
    "prev_page": null
  },
  "query_metadata": {
    "execution_time_ms": 12.4,
    "cache_hit": false,
    "query_hash": "sha256:abc123...",
    "applied_filters": ["ORDER BY likes DESC", "LIMIT 5 OFFSET 0"]
  }
}
```

### Execute Custom SQL Query

<functions>
<function name="POST /query">
  <signature>POST /api/database/query</signature>
  <purpose>Execute custom SQL query with parameter binding and safety validation</purpose>
  <parameters>
    <param name="database" type="string" required="true">Target database name</param>
    <param name="query" type="string" required="true">SQL query string (SELECT only)</param>
    <param name="parameters" type="object" required="false">Named parameters for query binding</param>
    <param name="limit" type="integer" required="false">Maximum result rows (default: 1000)</param>
    <param name="cache_ttl" type="integer" required="false">Cache TTL in seconds</param>
  </parameters>
  <returns>Query results with column names, data rows, and execution metadata</returns>
  <examples>
    <example>
      <input>
        {
          "database": "original",
          "query": "SELECT platform, AVG(engagement_rate) as avg_engagement FROM posts WHERE likes > :min_likes GROUP BY platform",
          "parameters": {"min_likes": 50}
        }
      </input>
      <output>
        {
          "columns": ["platform", "avg_engagement"],
          "data": [["instagram", 0.067]],
          "row_count": 1
        }
      </output>
    </example>
  </examples>
  <errors>
    <error type="400">Invalid or unsafe query detected</error>
    <error type="500">Query execution error or timeout</error>
    <error type="429">Query rate limit exceeded</error>
  </errors>
</function>
</functions>

**Request:**
```http
POST /api/database/query HTTP/1.1
Host: localhost:8888
Authorization: Bearer your_api_key
Content-Type: application/json

{
  "database": "original",
  "query": "SELECT shortcode, likes, comments, engagement_rate FROM instagram_posts WHERE engagement_rate > :threshold ORDER BY engagement_rate DESC LIMIT 10",
  "parameters": {
    "threshold": 0.05
  },
  "limit": 10,
  "cache_ttl": 300
}
```

**Response:**
```json
{
  "columns": ["shortcode", "likes", "comments", "engagement_rate"],
  "data": [
    ["ABC123DEF", 342, 28, 0.089],
    ["GHI789JKL", 298, 31, 0.076],
    ["MNO456PQR", 276, 19, 0.071],
    ["STU123VWX", 254, 22, 0.068],
    ["YZA789BCD", 231, 17, 0.064],
    ["EFG456HIJ", 198, 25, 0.058],
    ["KLM123NOP", 187, 18, 0.055],
    ["QRS789TUV", 165, 21, 0.052],
    ["WXY456ZAB", 156, 16, 0.051],
    ["CDE123FGH", 142, 19, 0.050]
  ],
  "row_count": 10,
  "query_metadata": {
    "execution_time_ms": 8.7,
    "query_plan": "SCAN TABLE instagram_posts USING INDEX idx_instagram_engagement",
    "cache_hit": false,
    "affected_rows": 0,
    "query_hash": "sha256:def456...",
    "parameter_count": 1,
    "warning_count": 0
  },
  "statistics": {
    "rows_examined": 99,
    "rows_filtered": 10,
    "filter_efficiency": 0.101,
    "index_usage": "optimal"
  }
}
```

## Data Export Endpoints

### Export Table or Query Results

<functions>
<function name="POST /export">
  <signature>POST /api/database/export</signature>
  <purpose>Export table data or query results in multiple formats with customization options</purpose>
  <parameters>
    <param name="database" type="string" required="true">Source database name</param>
    <param name="table_name" type="string" required="false">Table to export (mutually exclusive with query)</param>
    <param name="query" type="string" required="false">Custom SQL query for export</param>
    <param name="format" type="string" required="true">Export format: csv, excel, json, pdf</param>
    <param name="filename" type="string" required="false">Custom filename (without extension)</param>
    <param name="options" type="object" required="false">Format-specific export options</param>
  </parameters>
  <returns>Export metadata with download URL and file information</returns>
  <examples>
    <example>
      <input>
        POST /api/database/export
        {
          "database": "social_data",
          "table_name": "instagram_posts",
          "format": "excel",
          "options": {"include_formatting": true, "include_headers": true}
        }
      </input>
      <output>
        {
          "export_id": "exp_20250915_143022_abc123",
          "filename": "social_data_instagram_posts_20250915_143022.xlsx",
          "download_url": "/api/database/download/social_data_instagram_posts_20250915_143022.xlsx",
          "file_size": 156743,
          "format": "excel",
          "row_count": 99
        }
      </output>
    </example>
  </examples>
  <errors>
    <error type="ValidationError">When export parameters are invalid or conflicting</error>
    <error type="DatabaseError">When database or table cannot be accessed</error>
    <error type="QueryError">When custom SQL query is malformed or unsafe</error>
    <error type="FileSizeError">When export would exceed maximum file size limits</error>
  </errors>
</function>

<function name="POST /{database}/table/{table}/export">
  <signature>POST /api/database/{database}/table/{table}/export</signature>
  <purpose>Export specific table with streaming progress updates and advanced filtering</purpose>
  <parameters>
    <param name="database" type="string" required="true">Database name (social_data, content_calendar, daddy_validation)</param>
    <param name="table" type="string" required="true">Table name to export</param>
    <param name="format" type="ExportFormat" required="true">Export format: csv, xlsx, pdf, json</param>
    <param name="selectedColumns" type="array" required="true">Array of column names to include</param>
    <param name="filters" type="array" required="false">Array of filter conditions</param>
    <param name="includeHeaders" type="boolean" required="false">Include column headers (default: true)</param>
    <param name="maxRows" type="number" required="false">Maximum rows to export (default: 10000)</param>
  </parameters>
  <returns>Streaming response with progress updates and final download URL</returns>
  <examples>
    <example>
      <input>
        POST /api/database/social_data/table/instagram_posts/export
        {
          "format": "xlsx",
          "selectedColumns": ["content", "platform", "engagement_score", "created_at"],
          "filters": [
            {"column": "platform", "operator": "equals", "value": "instagram"},
            {"column": "engagement_score", "operator": "greater_than", "value": 0.05}
          ],
          "includeHeaders": true
        }
      </input>
      <output>
        Stream of progress updates followed by:
        {
          "progress": 100,
          "message": "Export completed!",
          "downloadUrl": "/exports/social_data_instagram_posts_1694771402.xlsx"
        }
      </output>
    </example>
  </examples>
  <errors>
    <error type="ValidationError">When database name is not in allowed list</error>
    <error type="SecurityError">When filters contain SQL injection attempts</error>
    <error type="TimeoutError">When export exceeds maximum processing time</error>
  </errors>
</function>

<function name="POST /{database}/export-complete">
  <signature>POST /api/database/{database}/export-complete</signature>
  <purpose>Export entire database as multi-sheet Excel workbook with schema information</purpose>
  <parameters>
    <param name="database" type="string" required="true">Database name to export completely</param>
    <param name="table_names" type="array" required="false">Specific tables to include (default: all tables)</param>
    <param name="include_schema" type="boolean" required="false">Include database schema sheet (default: true)</param>
    <param name="max_rows_per_table" type="number" required="false">Row limit per table (default: 10000)</param>
  </parameters>
  <returns>Excel workbook with multiple sheets containing all selected data and metadata</returns>
  <examples>
    <example>
      <input>
        POST /api/database/social_data/export-complete
        {
          "table_names": ["instagram_posts", "content_pillars", "platform_config"],
          "include_schema": true,
          "max_rows_per_table": 5000
        }
      </input>
      <output>
        {
          "export_id": "exp_20250915_145500_xyz789",
          "filename": "social_data_complete_20250915_145500.xlsx",
          "download_url": "/api/database/download/social_data_complete_20250915_145500.xlsx",
          "file_size": 1024768,
          "sheets": ["instagram_posts", "content_pillars", "platform_config", "Database_Schema"],
          "total_rows": 12543
        }
      </output>
    </example>
  </examples>
  <errors>
    <error type="LimitError">When total export size would exceed system limits</error>
    <error type="PermissionError">When user lacks access to requested tables</error>
  </errors>
</function>
</functions>
  <examples>
    <example>
      <input>
        {
          "database": "original",
          "table_name": "instagram_posts",
          "format": "excel",
          "filename": "instagram_analysis_2025"
        }
      </input>
      <output>
        {
          "filename": "instagram_analysis_2025.xlsx",
          "download_url": "/api/database/download/instagram_analysis_2025.xlsx",
          "file_size": 45632,
          "row_count": 99
        }
      </output>
    </example>
  </examples>
  <errors>
    <error type="400">Invalid export parameters or format</error>
    <error type="413">Export size exceeds maximum limit</error>
    <error type="500">Export generation failed</error>
  </errors>
</function>
</functions>

**Request - Table Export:**
```http
POST /api/database/export HTTP/1.1
Host: localhost:8888
Authorization: Bearer your_api_key
Content-Type: application/json

{
  "database": "original",
  "table_name": "instagram_posts",
  "format": "excel",
  "filename": "instagram_performance_analysis",
  "options": {
    "include_charts": true,
    "sheet_name": "Instagram Data",
    "freeze_panes": "A2",
    "auto_filter": true,
    "conditional_formatting": {
      "engagement_rate": {
        "type": "color_scale",
        "min_color": "red",
        "max_color": "green"
      }
    }
  }
}
```

**Request - Query Export:**
```http
POST /api/database/export HTTP/1.1
Content-Type: application/json

{
  "database": "original",
  "query": "SELECT shortcode, likes, comments, ROUND(engagement_rate * 100, 2) as engagement_pct FROM instagram_posts WHERE engagement_rate > 0.05 ORDER BY engagement_rate DESC",
  "format": "csv",
  "filename": "high_engagement_posts",
  "options": {
    "delimiter": ",",
    "quote_char": "\"",
    "include_headers": true,
    "encoding": "utf-8-sig"
  }
}
```

**Response:**
```json
{
  "export_id": "exp_20250914_143022_abc123",
  "filename": "instagram_performance_analysis.xlsx",
  "download_url": "/api/database/download/instagram_performance_analysis.xlsx",
  "file_size": 156743,
  "format": "excel",
  "row_count": 99,
  "column_count": 28,
  "created_at": "2025-09-14T14:30:22Z",
  "expires_at": "2025-09-15T14:30:22Z",
  "processing_time_ms": 1247,
  "options_applied": {
    "charts_included": true,
    "conditional_formatting": true,
    "auto_filter": true
  },
  "metadata": {
    "title": "Instagram Performance Analysis",
    "description": "Export of instagram_posts table with performance metrics",
    "generated_by": "Database Viewer API v1.0",
    "export_timestamp": "2025-09-14T14:30:22Z",
    "data_source": "step0_original_data.sqlite"
  }
}
```

### Download Exported File

**Request:**
```http
GET /api/database/download/instagram_performance_analysis.xlsx HTTP/1.1
Host: localhost:8888
Authorization: Bearer your_api_key
Accept: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
```

**Response:**
```http
HTTP/1.1 200 OK
Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
Content-Disposition: attachment; filename="instagram_performance_analysis.xlsx"
Content-Length: 156743
Cache-Control: private, max-age=3600
X-Export-ID: exp_20250914_143022_abc123
X-Row-Count: 99
X-Generated-At: 2025-09-14T14:30:22Z

[Binary Excel file content]
```

## Analytics and Statistics Endpoints

### Database Statistics

**Request:**
```http
GET /api/database/stats/original HTTP/1.1
```

**Response:**
```json
{
  "database_name": "original",
  "file_size_mb": 2.5,
  "total_tables": 2,
  "total_rows": 192,
  "tables": [
    {
      "name": "instagram_posts",
      "rows": 99,
      "columns": 28,
      "size_kb": 156.4,
      "growth_rate_daily": 0.02,
      "last_insert": "2025-09-04T13:39:02Z",
      "query_frequency": "high"
    },
    {
      "name": "linkedin_posts",
      "rows": 93,
      "columns": 24,
      "size_kb": 134.7,
      "growth_rate_daily": 0.01,
      "last_insert": "2025-09-04T13:39:39Z",
      "query_frequency": "medium"
    }
  ],
  "performance_metrics": {
    "avg_query_time_ms": 45.2,
    "queries_per_hour": 124,
    "cache_hit_rate": 0.85,
    "concurrent_connections": 3,
    "index_efficiency": 0.92
  },
  "storage_analysis": {
    "data_size_mb": 2.1,
    "index_size_mb": 0.3,
    "wal_size_mb": 0.1,
    "fragmentation_pct": 5.2,
    "compression_ratio": 0.73
  }
}
```

### Query Performance Analysis

**Request:**
```http
POST /api/database/analyze-query HTTP/1.1
Content-Type: application/json

{
  "database": "original",
  "query": "SELECT * FROM instagram_posts WHERE engagement_rate > 0.05 ORDER BY likes DESC"
}
```

**Response:**
```json
{
  "query": "SELECT * FROM instagram_posts WHERE engagement_rate > 0.05 ORDER BY likes DESC",
  "execution_plan": {
    "steps": [
      {
        "step": 1,
        "operation": "SCAN TABLE",
        "table": "instagram_posts",
        "using": "INDEX idx_instagram_engagement",
        "rows_examined": 15,
        "cost": 2.5
      },
      {
        "step": 2,
        "operation": "USE TEMP B-TREE",
        "purpose": "ORDER BY",
        "rows_processed": 15,
        "cost": 1.2
      }
    ],
    "total_cost": 3.7,
    "estimated_rows": 15,
    "index_usage": "optimal"
  },
  "performance_metrics": {
    "estimated_time_ms": 8.5,
    "memory_usage_kb": 64,
    "io_operations": 3,
    "cpu_cost": 0.02
  },
  "optimization_suggestions": [
    {
      "type": "index",
      "message": "Consider adding composite index on (engagement_rate, likes) for better ORDER BY performance",
      "impact": "medium",
      "sql": "CREATE INDEX idx_engagement_likes ON instagram_posts(engagement_rate, likes)"
    }
  ],
  "warnings": [],
  "complexity_score": "low"
}
```

## Error Handling

### Error Response Format

All API endpoints return errors in a consistent JSON format:

```json
{
  "error": {
    "code": "QUERY_EXECUTION_ERROR",
    "message": "Column 'invalid_column' not found in table 'instagram_posts'",
    "details": {
      "query": "SELECT invalid_column FROM instagram_posts",
      "line": 1,
      "column": 8,
      "suggestion": "Available columns: id, shortcode, caption, likes, comments, engagement_rate"
    },
    "timestamp": "2025-09-14T14:45:32Z",
    "request_id": "req_abc123def456"
  }
}
```

### HTTP Status Codes

<configuration>
<setting name="200" type="success" default="OK">
  Successful request with data response
</setting>

<setting name="201" type="success" default="Created">
  Resource created successfully (exports, cached queries)
</setting>

<setting name="400" type="client_error" default="Bad Request">
  Invalid request parameters, unsafe query, or malformed JSON
</setting>

<setting name="401" type="client_error" default="Unauthorized">
  Missing or invalid authentication credentials
</setting>

<setting name="403" type="client_error" default="Forbidden">
  Insufficient permissions for requested operation
</setting>

<setting name="404" type="client_error" default="Not Found">
  Database, table, or export file not found
</setting>

<setting name="413" type="client_error" default="Payload Too Large">
  Export size exceeds maximum allowed limit (100MB)
</setting>

<setting name="429" type="client_error" default="Too Many Requests">
  Rate limit exceeded - wait before retrying
</setting>

<setting name="500" type="server_error" default="Internal Server Error">
  Database connection failure or query execution error
</setting>

<setting name="503" type="server_error" default="Service Unavailable">
  Database maintenance mode or temporary unavailability
</setting>
</configuration>

### Detailed Error Codes

| Error Code | HTTP Status | Description | Resolution |
|------------|-------------|-------------|------------|
| `DATABASE_NOT_FOUND` | 404 | Specified database does not exist | Verify database name from /databases endpoint |
| `TABLE_NOT_FOUND` | 404 | Table not found in database | Check table name from /tables/{database} endpoint |
| `UNSAFE_QUERY` | 400 | Query contains potentially dangerous operations | Use SELECT statements only, avoid DDL/DML |
| `QUERY_TIMEOUT` | 500 | Query execution exceeded timeout limit | Optimize query or add LIMIT clause |
| `EXPORT_TOO_LARGE` | 413 | Export file size exceeds limit | Add WHERE clause to reduce dataset |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests in time window | Wait and retry, implement exponential backoff |
| `INVALID_PARAMETERS` | 400 | Request parameters validation failed | Check parameter types and required fields |
| `AUTHENTICATION_REQUIRED` | 401 | Missing or invalid API key | Include valid Authorization header |
| `PERMISSION_DENIED` | 403 | Insufficient access rights | Contact administrator for elevated permissions |
| `CONNECTION_ERROR` | 500 | Database connection failure | Check database file existence and permissions |

## Rate Limits and Quotas

### Default Rate Limits

| Endpoint Category | Limit | Time Window | Burst Allowance |
|------------------|-------|-------------|-----------------|
| Query Execution | 50 requests | 1 hour | 10 requests |
| Data Export | 10 exports | 1 hour | 2 exports |
| Schema Access | 100 requests | 1 hour | 20 requests |
| File Download | 20 downloads | 1 hour | 5 downloads |

### Rate Limit Headers

```http
X-RateLimit-Limit: 50
X-RateLimit-Remaining: 47
X-RateLimit-Reset: 1726315200
X-RateLimit-Retry-After: 3600
```

### Quota Information

**Request:**
```http
GET /api/database/quota HTTP/1.1
Authorization: Bearer your_api_key
```

**Response:**
```json
{
  "user_id": "user_123",
  "current_usage": {
    "queries_today": 124,
    "exports_today": 3,
    "storage_used_mb": 45.7
  },
  "limits": {
    "queries_per_day": 1000,
    "exports_per_day": 50,
    "storage_limit_mb": 500
  },
  "reset_time": "2025-09-15T00:00:00Z",
  "overage_policy": "throttle"
}
```

## Authentication and Security

### API Key Authentication

**Header Format:**
```http
Authorization: Bearer your_api_key_here
```

### Session Authentication (Development)

**Cookie Format:**
```http
Cookie: session_id=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...; Path=/; HttpOnly; SameSite=Strict
```

### Permission Levels

| Level | Capabilities | Restrictions |
|-------|-------------|--------------|
| `read` | Query data, view schema, export results | No write operations |
| `write` | All read capabilities plus data modification | Cannot modify schema |
| `admin` | Full database access including schema changes | All operations allowed |

### Security Headers

```http
# Required security headers in responses
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Strict-Transport-Security: max-age=31536000; includeSubDomains
Content-Security-Policy: default-src 'self'
```

## SDK and Client Libraries

### Python Client Example

```python
from database_viewer_client import DatabaseViewer

client = DatabaseViewer(
    base_url="https://api.goeduitje.com",
    api_key="your_api_key"
)

# List databases
databases = client.get_databases()

# Execute query
results = client.query(
    database="original",
    query="SELECT * FROM instagram_posts WHERE likes > ?",
    parameters=[100]
)

# Export data
export = client.export(
    database="original",
    table="instagram_posts",
    format="excel",
    filename="export_2025"
)

# Download file
client.download(export.filename, "~/Downloads/")
```

### JavaScript Client Example

```javascript
import { DatabaseViewerClient } from '@goeduitje/database-viewer-client';

const client = new DatabaseViewerClient({
  baseURL: 'https://api.goeduitje.com',
  apiKey: 'your_api_key'
});

// Get table data with pagination
const tableData = await client.getTableData('original', 'instagram_posts', {
  page: 1,
  limit: 50,
  orderBy: 'engagement_rate DESC'
});

// Execute custom query
const queryResults = await client.executeQuery({
  database: 'original',
  query: 'SELECT platform, COUNT(*) as posts FROM posts GROUP BY platform',
  limit: 1000
});

// Export and download
const exportResult = await client.exportData({
  database: 'original',
  tableName: 'instagram_posts',
  format: 'csv'
});

// Get download URL
const downloadUrl = client.getDownloadUrl(exportResult.filename);
```

## Webhooks and Events

### Event Types

| Event | Trigger | Payload |
|-------|---------|---------|
| `query.executed` | Custom query completed | Query, results metadata, performance |
| `export.completed` | Data export finished | Export details, file info, download URL |
| `export.failed` | Export generation failed | Error details, retry suggestions |
| `rate_limit.exceeded` | User hits rate limit | User, endpoint, limit details |
| `database.connected` | Database connection established | Database name, connection status |
| `database.error` | Database connection issues | Error details, affected operations |

### Webhook Configuration

**Request:**
```http
POST /api/database/webhooks HTTP/1.1
Content-Type: application/json

{
  "url": "https://your-app.com/webhooks/database",
  "events": ["export.completed", "query.executed"],
  "secret": "webhook_secret_key",
  "active": true
}
```

**Example Webhook Payload:**
```json
{
  "event": "export.completed",
  "timestamp": "2025-09-14T15:30:45Z",
  "data": {
    "export_id": "exp_20250914_153045_xyz789",
    "filename": "data_export.xlsx",
    "database": "original",
    "row_count": 99,
    "file_size": 156743,
    "download_url": "/api/database/download/data_export.xlsx",
    "expires_at": "2025-09-15T15:30:45Z"
  },
  "signature": "sha256=abc123def456..."
}
```

---

## Interactive API Documentation

### OpenAPI/Swagger Documentation

Access interactive API documentation at:
- **Swagger UI**: `http://localhost:8888/docs`
- **ReDoc**: `http://localhost:8888/redoc`
- **OpenAPI JSON**: `http://localhost:8888/openapi.json`

### Postman Collection

Download the complete Postman collection:
```http
GET /api/database/postman-collection HTTP/1.1
```

This returns a JSON file that can be imported into Postman with all endpoints, examples, and authentication pre-configured.

---

**Last Updated**: September 14, 2025
**API Version**: 1.0.0
**OpenAPI Version**: 3.0.0