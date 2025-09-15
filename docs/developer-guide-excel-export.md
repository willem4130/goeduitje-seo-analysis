# Excel Export Developer Guide

<metadata>
purpose: Technical documentation for Excel export system implementation
type: API|library
language: TypeScript|Python
dependencies: openpyxl, pandas, sqlite3, Next.js
last-updated: 2025-09-15
</metadata>

<overview>
Comprehensive technical guide for implementing, maintaining, and extending the Excel export functionality across frontend Next.js and backend Python components.
</overview>

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Excel Export System                     │
├─────────────────────┬───────────────────────────────────────┤
│     Frontend        │            Backend                    │
│   (Next.js/React)   │         (FastAPI/Python)             │
├─────────────────────┼───────────────────────────────────────┤
│ • Export UI         │ • ExportService Class                 │
│ • Progress Tracking │ • Excel Formatting                    │
│ • File Downloads    │ • Database Connections               │
│ • Type Safety       │ • Streaming Support                   │
└─────────────────────┴───────────────────────────────────────┘
         │                           │
         └───────────────┬───────────┘
                         │
              ┌─────────────────────┐
              │   SQLite Database   │
              │   • social_data     │
              │   • content_calendar│
              │   • daddy_validation│
              └─────────────────────┘
```

### Technology Stack

**Frontend Stack:**
- Next.js 14+ (App Router)
- TypeScript with strict mode
- React hooks for state management
- Streaming response handling

**Backend Stack:**
- FastAPI with async support
- SQLite3 with readonly connections
- openpyxl for Excel generation
- pandas for data processing
- reportlab for PDF exports

## Frontend Implementation

<functions>
<function name="exportTableToExcel">
  <signature>exportTableToExcel(config: ExportConfig): Promise&lt;ExportResult&gt;</signature>
  <purpose>Initiates Excel export with streaming progress updates</purpose>
  <parameters>
    <param name="config" type="ExportConfig" required="true">Export configuration object</param>
  </parameters>
  <returns>Promise resolving to export result with download URL</returns>
  <examples>
    <example>
      <input>
        {
          database: 'social_data',
          table: 'instagram_posts',
          format: 'xlsx',
          selectedColumns: ['content', 'engagement_score'],
          filters: [{column: 'platform', operator: 'equals', value: 'instagram'}]
        }
      </input>
      <output>
        {
          success: true,
          downloadUrl: '/exports/social_data_instagram_posts_1694771402.xlsx',
          fileSize: 45632,
          rowCount: 150
        }
      </output>
    </example>
  </examples>
  <errors>
    <error type="ValidationError">When export configuration is invalid</error>
    <error type="NetworkError">When backend service is unavailable</error>
    <error type="TimeoutError">When export takes longer than 5 minutes</error>
  </errors>
</function>

<function name="useExportJob">
  <signature>useExportJob(): ExportJobHook</signature>
  <purpose>React hook for managing export job state and progress</purpose>
  <parameters></parameters>
  <returns>Hook object with export state, progress, and control functions</returns>
  <examples>
    <example>
      <input>const { startExport, progress, isExporting, error } = useExportJob()</input>
      <output>Export hook with real-time progress updates</output>
    </example>
  </examples>
  <errors>
    <error type="StateError">When hook is used outside proper React context</error>
  </errors>
</function>
</functions>

### Frontend API Route Implementation

**File:** `/src/app/api/database/[dbName]/table/[tableName]/export/route.ts`

```typescript
import { NextResponse } from 'next/server';
import sqlite3 from 'sqlite3';
import { open } from 'sqlite';
import { ExportOptions } from '@/types/database';

export async function POST(
  request: Request,
  { params }: { params: { dbName: string; tableName: string } }
) {
  const exportOptions: ExportOptions = await request.json();

  // Database path resolution with security validation
  const dbPath = resolveDatabasePath(params.dbName);

  // Create streaming response for progress updates
  return new Response(
    new ReadableStream({
      async start(controller) {
        try {
          await processExcelExport(
            dbPath,
            params.tableName,
            exportOptions,
            controller
          );
        } catch (error) {
          controller.enqueue(
            encoder.encode(JSON.stringify({ error: error.message }))
          );
        } finally {
          controller.close();
        }
      }
    }),
    {
      headers: {
        'Content-Type': 'text/plain',
        'Cache-Control': 'no-cache',
      },
    }
  );
}
```

### Type Definitions

**Core Export Types:**

```typescript
interface ExportOptions {
  readonly format: ExportFormat;
  readonly selectedColumns: ReadonlyArray<string>;
  readonly filters?: ReadonlyArray<FilterCondition>;
  readonly includeHeaders: boolean;
  readonly maxRows?: number;
}

interface FilterCondition {
  readonly column: string;
  readonly operator: FilterOperator;
  readonly value: string | number | boolean;
}

type ExportFormat = 'csv' | 'xlsx' | 'pdf' | 'json';
type FilterOperator = 'equals' | 'contains' | 'starts_with' | 'ends_with' | 'greater_than' | 'less_than';
```

### Progress Tracking Implementation

```typescript
interface ExportProgress {
  readonly progress: number; // 0-100
  readonly message: string;
  readonly stage: ExportStage;
  readonly estimatedTimeRemaining?: number;
}

type ExportStage = 'initializing' | 'querying' | 'processing' | 'formatting' | 'finalizing' | 'complete';

// Usage in component
const { progress, isExporting } = useExportJob();

return (
  <div className="export-progress">
    {isExporting && (
      <>
        <ProgressBar value={progress.progress} max={100} />
        <span>{progress.message}</span>
      </>
    )}
  </div>
);
```

## Backend Implementation

<functions>
<function name="export_table_excel">
  <signature>export_table_excel(database_name: str, table_name: str, where_clause: str = "", include_formatting: bool = True) -&gt; Response</signature>
  <purpose>Export database table to Excel format with advanced formatting</purpose>
  <parameters>
    <param name="database_name" type="string" required="true">Target database identifier</param>
    <param name="table_name" type="string" required="true">Table name to export</param>
    <param name="where_clause" type="string" required="false">SQL WHERE clause for filtering</param>
    <param name="include_formatting" type="boolean" required="false">Apply Excel formatting styles</param>
  </parameters>
  <returns>FastAPI Response with Excel file content and proper headers</returns>
  <examples>
    <example>
      <input>export_table_excel("social_data", "instagram_posts", "engagement_score > 0.05", True)</input>
      <output>Response with .xlsx file containing formatted Instagram posts data</output>
    </example>
  </examples>
  <errors>
    <error type="DatabaseError">When database connection fails</error>
    <error type="SQLInjectionError">When WHERE clause contains unsafe content</error>
    <error type="MemoryError">When dataset is too large for processing</error>
  </errors>
</function>

<function name="export_database_excel">
  <signature>export_database_excel(database_name: str, table_names: Optional[List[str]] = None, include_schema: bool = True) -&gt; Response</signature>
  <purpose>Export entire database or selected tables to multi-sheet Excel workbook</purpose>
  <parameters>
    <param name="database_name" type="string" required="true">Database to export</param>
    <param name="table_names" type="List[string]" required="false">Specific tables to include</param>
    <param name="include_schema" type="boolean" required="false">Include database schema sheet</param>
  </parameters>
  <returns>Excel workbook with multiple sheets and schema information</returns>
  <examples>
    <example>
      <input>export_database_excel("social_data", ["instagram_posts", "content_pillars"], True)</input>
      <output>Multi-sheet Excel file with data and schema information</output>
    </example>
  </examples>
  <errors>
    <error type="ValidationError">When table names don't exist in database</error>
    <error type="PermissionError">When database access is restricted</error>
  </errors>
</function>
</functions>

### ExportService Class Structure

```python
class ExportService:
    """
    Database content export service with support for multiple formats.

    Supports:
    - CSV export with streaming for large datasets
    - Excel export with formatting and multiple sheets
    - PDF export with table formatting and pagination
    """

    def __init__(self, database_inspector):
        self.db_inspector = database_inspector

    def export_table_excel(self, database_name: str, table_name: str,
                          where_clause: str = "", include_formatting: bool = True) -> Response:
        """Export single table to Excel with formatting."""

    def export_database_excel(self, database_name: str,
                            table_names: Optional[List[str]] = None,
                            include_schema: bool = True) -> Response:
        """Export complete database to multi-sheet Excel."""

    def _apply_excel_formatting(self, worksheet, dataframe):
        """Apply professional Excel formatting."""

    def _prepare_schema_data(self, schema: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prepare database schema for Excel export."""
```

### Excel Formatting Implementation

```python
def _apply_excel_formatting(self, worksheet, dataframe):
    """Apply comprehensive Excel formatting for professional appearance."""

    # Header styling
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center")

    # Apply header formatting
    for cell in worksheet[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment

    # Data borders
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Apply borders to all cells
    for row in worksheet.iter_rows():
        for cell in row:
            cell.border = thin_border

    # Auto-adjust column widths with limits
    for column in worksheet.columns:
        max_length = 0
        column_letter = column[0].column_letter

        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass

        # Set width with reasonable limits
        adjusted_width = min(max(max_length, 10), 50)
        worksheet.column_dimensions[column_letter].width = adjusted_width
```

### Database Security Implementation

<configuration>
<setting name="readonly_connections" type="boolean" default="true">
  Always use readonly SQLite connections to prevent data modification during exports
</setting>
<setting name="where_clause_validation" type="boolean" default="true">
  Validate WHERE clauses for SQL injection protection before query execution
</setting>
<setting name="connection_timeout" type="number" default="30">
  Maximum seconds for database connection before timeout
</setting>
<setting name="max_export_rows" type="number" default="10000">
  Maximum number of rows allowed in single export operation
</setting>
</configuration>

```python
def _is_where_clause_safe(self, where_clause: str) -> bool:
    """Validate WHERE clause for security threats."""
    dangerous_keywords = [
        'DROP', 'DELETE', 'INSERT', 'UPDATE', 'CREATE', 'ALTER',
        'EXEC', 'EXECUTE', 'UNION', '--', '/*', '*/', ';'
    ]

    clause_upper = where_clause.upper()
    for keyword in dangerous_keywords:
        if keyword in clause_upper:
            return False
    return True

# Usage in export methods
if where_clause and not self._is_where_clause_safe(where_clause):
    raise ValueError("WHERE clause contains unsafe content")
```

## API Integration

### REST Endpoints

<patterns>
<pattern name="single-table-export">
  ```http
  POST /api/database/{database_name}/table/{table_name}/export
  Content-Type: application/json

  {
    "format": "excel",
    "selected_columns": ["content", "platform", "engagement_score"],
    "filters": [
      {
        "column": "platform",
        "operator": "equals",
        "value": "instagram"
      }
    ],
    "include_headers": true
  }
  ```
</pattern>

<pattern name="database-export">
  ```http
  POST /api/database/{database_name}/export
  Content-Type: application/json

  {
    "format": "excel",
    "table_names": ["instagram_posts", "content_pillars"],
    "include_schema": true
  }
  ```
</pattern>

<pattern name="streaming-progress">
  ```typescript
  // Frontend streaming response handling
  const response = await fetch(exportUrl, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(exportConfig)
  });

  const reader = response.body?.getReader();
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    const chunk = new TextDecoder().decode(value);
    const progress = JSON.parse(chunk);

    if (progress.downloadUrl) {
      // Export complete - trigger download
      window.location.href = progress.downloadUrl;
    }
  }
  ```
</pattern>
</patterns>

### Error Handling Patterns

```python
@router.post("/database/{database_name}/table/{table_name}/export")
async def export_table(
    database_name: str,
    table_name: str,
    export_request: ExportRequest
):
    try:
        # Validate request parameters
        if not export_request.format:
            raise ValueError("Export format is required")

        if export_request.format == "excel":
            response = export_service.export_table_excel(
                database_name=database_name,
                table_name=table_name,
                where_clause=export_request.where_clause
            )
            return response

    except ValueError as e:
        logger.error(f"Validation error in export: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except PermissionError as e:
        logger.error(f"Permission error in export: {e}")
        raise HTTPException(status_code=403, detail="Access denied")

    except Exception as e:
        logger.error(f"Unexpected error in export: {e}")
        raise HTTPException(status_code=500, detail="Export failed")
```

## Performance Optimization

### Memory Management

**Streaming Data Processing:**
```python
def generate_excel_stream(self, query: str, params: List[Any]):
    """Generate Excel content in chunks to manage memory usage."""

    chunk_size = 1000
    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)

        while True:
            rows = cursor.fetchmany(chunk_size)
            if not rows:
                break

            # Process chunk and yield Excel data
            yield self._process_excel_chunk(rows)
```

**Large Dataset Handling:**
```typescript
interface ExportLimits {
  readonly maxRows: number;
  readonly maxFileSize: number; // bytes
  readonly timeoutSeconds: number;
}

const EXPORT_LIMITS: ExportLimits = {
  maxRows: 10000,
  maxFileSize: 50 * 1024 * 1024, // 50MB
  timeoutSeconds: 300 // 5 minutes
};
```

### Caching Strategy

```python
from functools import lru_cache
from datetime import datetime, timedelta

class ExportCache:
    """Cache Excel exports for repeated requests."""

    @lru_cache(maxsize=100)
    def get_cached_export(self, cache_key: str):
        """Retrieve cached export if available and not expired."""
        pass

    def cache_export_result(self, cache_key: str, file_path: str):
        """Cache export result with TTL."""
        pass
```

## Testing Strategy

### Unit Tests

```python
import pytest
from unittest.mock import Mock, patch
from export_service import ExportService

class TestExportService:

    @pytest.fixture
    def export_service(self):
        mock_db_inspector = Mock()
        return ExportService(mock_db_inspector)

    def test_export_table_excel_success(self, export_service):
        """Test successful Excel table export."""
        # Mock database data
        mock_data = [
            {'id': 1, 'content': 'Test post', 'platform': 'instagram'},
            {'id': 2, 'content': 'Another post', 'platform': 'linkedin'}
        ]

        with patch('pandas.read_sql_query', return_value=Mock()):
            response = export_service.export_table_excel(
                database_name="test_db",
                table_name="test_table"
            )

            assert response.status_code == 200
            assert 'xlsx' in response.headers['Content-Disposition']

    def test_export_with_invalid_where_clause(self, export_service):
        """Test security validation of WHERE clauses."""
        with pytest.raises(ValueError, match="unsafe content"):
            export_service.export_table_excel(
                database_name="test_db",
                table_name="test_table",
                where_clause="1=1; DROP TABLE users;"
            )
```

### Integration Tests

```typescript
// Frontend integration tests
describe('Excel Export Integration', () => {
  test('should export table with progress updates', async () => {
    const mockExportConfig = {
      database: 'social_data',
      table: 'instagram_posts',
      format: 'xlsx' as const,
      selectedColumns: ['content', 'engagement_score'],
      includeHeaders: true
    };

    const { result } = renderHook(() => useExportJob());

    await act(async () => {
      await result.current.startExport(mockExportConfig);
    });

    expect(result.current.progress.progress).toBe(100);
    expect(result.current.downloadUrl).toContain('.xlsx');
  });
});
```

## Security Considerations

### Input Validation

```python
def validate_export_request(request: ExportRequest) -> None:
    """Comprehensive validation of export requests."""

    # Database name validation
    allowed_databases = ['social_data', 'content_calendar', 'daddy_validation']
    if request.database_name not in allowed_databases:
        raise ValueError(f"Database '{request.database_name}' not allowed")

    # Table name validation (prevent path traversal)
    if not re.match(r'^[a-zA-Z0-9_]+$', request.table_name):
        raise ValueError("Invalid table name format")

    # Column name validation
    for column in request.selected_columns:
        if not re.match(r'^[a-zA-Z0-9_]+$', column):
            raise ValueError(f"Invalid column name: {column}")

    # Row limit enforcement
    if request.max_rows and request.max_rows > EXPORT_LIMITS.maxRows:
        raise ValueError(f"Row limit exceeds maximum: {EXPORT_LIMITS.maxRows}")
```

### File System Security

```python
import tempfile
import os
from pathlib import Path

def create_secure_export_file(filename: str) -> str:
    """Create export file in secure temporary directory."""

    # Use secure temporary directory
    export_dir = Path(tempfile.gettempdir()) / "database_exports"
    export_dir.mkdir(exist_ok=True, mode=0o700)  # Owner only

    # Sanitize filename
    safe_filename = re.sub(r'[^a-zA-Z0-9_.-]', '', filename)
    file_path = export_dir / safe_filename

    # Ensure file doesn't exist (prevent overwrites)
    if file_path.exists():
        raise FileExistsError(f"Export file already exists: {safe_filename}")

    return str(file_path)
```

## Deployment Configuration

### Environment Variables

```bash
# Export service configuration
EXPORT_MAX_ROWS=10000
EXPORT_TIMEOUT_SECONDS=300
EXPORT_CACHE_TTL_HOURS=24
EXPORT_TEMP_DIR=/tmp/database_exports

# Database paths
SOCIAL_DATA_DB_PATH=/data/step0_original_data.sqlite
CONTENT_CALENDAR_DB_PATH=/app/content_calendar.db
DADDY_VALIDATION_DB_PATH=/app/.daddy/daddy-validation.db

# Security settings
EXPORT_ALLOWED_ORIGINS=http://localhost:3000,https://yourdomain.com
EXPORT_API_KEY_REQUIRED=true
```

### Docker Configuration

```dockerfile
# Install Python dependencies for Excel export
RUN pip install openpyxl pandas reportlab

# Create secure export directory
RUN mkdir -p /tmp/database_exports && \
    chmod 700 /tmp/database_exports

# Copy export service
COPY backend/services/export_service.py /app/services/

# Set environment variables
ENV EXPORT_MAX_ROWS=10000
ENV EXPORT_TIMEOUT_SECONDS=300
```

## Monitoring and Logging

### Performance Metrics

```python
import time
import logging
from contextlib import contextmanager

logger = logging.getLogger(__name__)

@contextmanager
def export_performance_tracking(operation: str, database: str, table: str):
    """Track export performance metrics."""
    start_time = time.time()

    try:
        logger.info(f"Starting {operation} for {database}.{table}")
        yield

    except Exception as e:
        logger.error(f"Export failed: {operation} {database}.{table} - {str(e)}")
        raise

    finally:
        duration = time.time() - start_time
        logger.info(f"Completed {operation} for {database}.{table} in {duration:.2f}s")

# Usage
with export_performance_tracking("excel_export", database_name, table_name):
    response = export_service.export_table_excel(database_name, table_name)
```

### Error Monitoring

```python
class ExportMetrics:
    """Collect and report export metrics."""

    def __init__(self):
        self.export_counts = defaultdict(int)
        self.error_counts = defaultdict(int)
        self.average_durations = defaultdict(list)

    def record_export(self, format_type: str, duration: float, success: bool):
        """Record export attempt."""
        self.export_counts[format_type] += 1
        self.average_durations[format_type].append(duration)

        if not success:
            self.error_counts[format_type] += 1

    def get_success_rate(self, format_type: str) -> float:
        """Calculate success rate for format type."""
        total = self.export_counts[format_type]
        errors = self.error_counts[format_type]
        return (total - errors) / total if total > 0 else 0.0
```

## Future Enhancements

### Planned Features

1. **Advanced Excel Features**
   - Pivot table generation
   - Chart creation with data
   - Conditional formatting rules
   - Formula injection for calculations

2. **Performance Improvements**
   - Async Excel generation
   - Background processing queue
   - Result caching with Redis
   - Parallel sheet processing

3. **User Experience**
   - Export templates and presets
   - Scheduled export jobs
   - Email delivery of exports
   - Real-time collaboration features

### Extension Points

```python
class ExportExtension:
    """Base class for export format extensions."""

    def supports_format(self, format_type: str) -> bool:
        """Check if extension supports format."""
        raise NotImplementedError

    def export_data(self, data: DataFrame, config: ExportConfig) -> bytes:
        """Export data in specific format."""
        raise NotImplementedError

# Example extension
class PowerBIExportExtension(ExportExtension):
    """Export data in Power BI compatible format."""

    def supports_format(self, format_type: str) -> bool:
        return format_type == 'powerbi'

    def export_data(self, data: DataFrame, config: ExportConfig) -> bytes:
        # Implement Power BI specific export logic
        pass
```

---

*This developer guide provides comprehensive technical documentation for implementing and maintaining the Excel export system. For user-facing documentation, see the [Excel Download User Guide](./user-guide-excel-downloads.md).*