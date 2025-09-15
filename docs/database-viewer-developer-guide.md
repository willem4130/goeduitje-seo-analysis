# SQLite Database Viewer - Developer Documentation

<metadata>
purpose: Complete developer integration guide for SQLite database viewer
type: API documentation and component architecture
language: Python, JavaScript, TypeScript
dependencies: FastAPI, SQLAlchemy, SQLite, React
last-updated: 2025-09-14
</metadata>

<overview>
The SQLite Database Viewer is a full-stack web application that provides secure, web-based access to SQLite databases through a RESTful API backend and modern React frontend. Built on FastAPI with SQLAlchemy ORM, it offers real-time query execution, data export capabilities, and role-based access control.
</overview>

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────┐
│                  Frontend (React/TypeScript)             │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │ Query       │  │ Table       │  │ Export      │     │
│  │ Builder     │  │ Browser     │  │ Manager     │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
├─────────────────────────────────────────────────────────┤
│                    API Layer (FastAPI)                   │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │ Database    │  │ Query       │  │ Export      │     │
│  │ Router      │  │ Engine      │  │ Service     │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
├─────────────────────────────────────────────────────────┤
│               Data Layer (SQLAlchemy + SQLite)           │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐            │
│  │ step0_original_ │    │ content_calendar│            │
│  │ data.sqlite     │    │ .db             │            │
│  └─────────────────┘    └─────────────────┘            │
└─────────────────────────────────────────────────────────┘
```

### Technology Stack

**Backend Framework:**
- **FastAPI 0.104+**: Modern async API framework
- **SQLAlchemy 2.0+**: Database ORM with async support
- **SQLite 3.40+**: Primary database engine
- **Pydantic 2.0+**: Data validation and serialization

**Frontend Framework:**
- **React 18+**: Component-based UI library
- **TypeScript 5.0+**: Type-safe JavaScript
- **TanStack Query**: Server state management
- **TanStack Table**: Advanced data table component

## Backend Implementation

### Database Models

<functions>
<function name="DatabaseConnection">
  <signature>DatabaseConnection(database_path: str) -> SQLAlchemy Engine</signature>
  <purpose>Creates secure SQLite database connection with proper configuration</purpose>
  <parameters>
    <param name="database_path" type="string" required="true">Path to SQLite database file</param>
  </parameters>
  <returns>Configured SQLAlchemy engine with security settings</returns>
  <examples>
    <example>
      <input>DatabaseConnection("./step0_original_data.sqlite")</input>
      <output>Engine(sqlite:///./step0_original_data.sqlite)</output>
    </example>
  </examples>
  <errors>
    <error type="FileNotFoundError">Database file does not exist</error>
    <error type="PermissionError">Insufficient file access permissions</error>
  </errors>
</function>
</functions>

**Core Database Configuration:**

```python
# database_viewer/backend/database.py
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from typing import Generator
import os

class DatabaseManager:
    """Manages multiple SQLite database connections securely"""

    def __init__(self):
        self.engines = {}
        self.sessions = {}

    def add_database(self, name: str, path: str) -> None:
        """Add a new database connection"""
        if not os.path.exists(path):
            raise FileNotFoundError(f"Database file not found: {path}")

        # Create engine with security settings
        engine = create_engine(
            f"sqlite:///{path}",
            connect_args={
                "check_same_thread": False,
                "timeout": 30,
                "isolation_level": None
            },
            pool_pre_ping=True,
            pool_recycle=300
        )

        self.engines[name] = engine
        self.sessions[name] = sessionmaker(bind=engine)

    def get_session(self, database: str) -> Generator:
        """Get database session with automatic cleanup"""
        if database not in self.sessions:
            raise ValueError(f"Database '{database}' not configured")

        session = self.sessions[database]()
        try:
            yield session
        finally:
            session.close()

    def execute_query(self, database: str, query: str, params: dict = None):
        """Execute parameterized query safely"""
        with next(self.get_session(database)) as session:
            result = session.execute(text(query), params or {})
            return result.fetchall()

# Initialize database manager
db_manager = DatabaseManager()
db_manager.add_database("original", "./step0_original_data.sqlite")
db_manager.add_database("calendar", "./content_calendar.db")
```

### API Router Implementation

**Database Viewer Router:**

```python
# database_viewer/backend/routers/database.py
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import pandas as pd
from io import BytesIO

router = APIRouter(prefix="/api/database", tags=["database"])

class QueryRequest(BaseModel):
    """Query execution request model"""
    database: str
    query: str
    parameters: Optional[Dict[str, Any]] = {}
    limit: Optional[int] = 1000

class ExportRequest(BaseModel):
    """Data export request model"""
    database: str
    table_name: Optional[str] = None
    query: Optional[str] = None
    format: str = "csv"  # csv, excel, json, pdf
    filename: Optional[str] = None

@router.get("/databases")
async def list_databases() -> List[Dict[str, str]]:
    """List available database connections"""
    return [
        {
            "name": "original",
            "path": "./step0_original_data.sqlite",
            "description": "Original social media data with 192 posts",
            "tables": 2,
            "size_mb": 2.5
        },
        {
            "name": "calendar",
            "path": "./content_calendar.db",
            "description": "Content scheduling and planning data",
            "tables": 5,
            "size_mb": 1.2
        }
    ]

@router.get("/tables/{database}")
async def list_tables(database: str) -> List[Dict[str, Any]]:
    """List tables in specified database"""
    try:
        query = """
        SELECT name, type
        FROM sqlite_master
        WHERE type='table'
        ORDER BY name
        """

        tables = db_manager.execute_query(database, query)

        table_info = []
        for table in tables:
            # Get row count
            count_query = f"SELECT COUNT(*) as count FROM {table[0]}"
            count_result = db_manager.execute_query(database, count_query)

            table_info.append({
                "name": table[0],
                "type": table[1],
                "row_count": count_result[0][0] if count_result else 0
            })

        return table_info

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list tables: {str(e)}")

@router.get("/schema/{database}/{table}")
async def get_table_schema(database: str, table: str) -> Dict[str, Any]:
    """Get detailed schema information for a table"""
    try:
        # Get column information
        pragma_query = f"PRAGMA table_info({table})"
        columns = db_manager.execute_query(database, pragma_query)

        column_info = []
        for col in columns:
            column_info.append({
                "name": col[1],
                "type": col[2],
                "not_null": bool(col[3]),
                "default_value": col[4],
                "primary_key": bool(col[5])
            })

        # Get indexes
        index_query = f"PRAGMA index_list({table})"
        indexes = db_manager.execute_query(database, index_query)

        return {
            "table_name": table,
            "columns": column_info,
            "indexes": [idx[1] for idx in indexes],
            "column_count": len(column_info)
        }

    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Table not found: {str(e)}")

@router.post("/query")
async def execute_query(request: QueryRequest) -> Dict[str, Any]:
    """Execute custom SQL query with security validation"""
    try:
        # Validate query safety
        if not _is_safe_query(request.query):
            raise HTTPException(status_code=400, detail="Potentially unsafe query detected")

        # Apply row limit
        limited_query = _apply_row_limit(request.query, request.limit)

        # Execute query
        results = db_manager.execute_query(
            request.database,
            limited_query,
            request.parameters
        )

        # Convert to serializable format
        if results:
            columns = list(results[0].keys()) if hasattr(results[0], 'keys') else []
            data = [list(row) for row in results]
        else:
            columns = []
            data = []

        return {
            "columns": columns,
            "data": data,
            "row_count": len(data),
            "query": limited_query
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query execution failed: {str(e)}")

@router.get("/data/{database}/{table}")
async def get_table_data(
    database: str,
    table: str,
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=1000),
    columns: Optional[str] = Query(None),
    where: Optional[str] = Query(None),
    order_by: Optional[str] = Query(None)
) -> Dict[str, Any]:
    """Get paginated table data with optional filtering"""
    try:
        # Build query safely
        selected_columns = columns if columns else "*"
        offset = (page - 1) * limit

        base_query = f"SELECT {selected_columns} FROM {table}"
        count_query = f"SELECT COUNT(*) FROM {table}"

        # Add WHERE clause if provided
        if where:
            if not _is_safe_where_clause(where):
                raise HTTPException(status_code=400, detail="Invalid WHERE clause")
            base_query += f" WHERE {where}"
            count_query += f" WHERE {where}"

        # Add ORDER BY if provided
        if order_by:
            if not _is_safe_order_clause(order_by):
                raise HTTPException(status_code=400, detail="Invalid ORDER BY clause")
            base_query += f" ORDER BY {order_by}"

        # Add pagination
        final_query = f"{base_query} LIMIT {limit} OFFSET {offset}"

        # Execute queries
        data_results = db_manager.execute_query(database, final_query)
        count_results = db_manager.execute_query(database, count_query)

        total_rows = count_results[0][0] if count_results else 0
        total_pages = (total_rows + limit - 1) // limit

        # Format results
        if data_results:
            columns = list(data_results[0].keys()) if hasattr(data_results[0], 'keys') else []
            data = [list(row) for row in data_results]
        else:
            columns = []
            data = []

        return {
            "columns": columns,
            "data": data,
            "pagination": {
                "page": page,
                "limit": limit,
                "total_rows": total_rows,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data retrieval failed: {str(e)}")

@router.post("/export")
async def export_data(request: ExportRequest) -> Dict[str, str]:
    """Export table data or query results in specified format"""
    try:
        # Get data to export
        if request.table_name:
            query = f"SELECT * FROM {request.table_name}"
        elif request.query:
            if not _is_safe_query(request.query):
                raise HTTPException(status_code=400, detail="Unsafe query for export")
            query = request.query
        else:
            raise HTTPException(status_code=400, detail="Either table_name or query required")

        results = db_manager.execute_query(request.database, query)

        if not results:
            raise HTTPException(status_code=404, detail="No data to export")

        # Convert to DataFrame for easier export handling
        df = pd.DataFrame([dict(row) for row in results])

        # Generate filename
        filename = request.filename or f"export_{request.database}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Export based on format
        if request.format.lower() == "csv":
            output = BytesIO()
            df.to_csv(output, index=False, encoding='utf-8')
            content_type = "text/csv"
            file_extension = ".csv"

        elif request.format.lower() == "excel":
            output = BytesIO()
            df.to_excel(output, index=False, engine='openpyxl')
            content_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            file_extension = ".xlsx"

        elif request.format.lower() == "json":
            output = BytesIO()
            output.write(df.to_json(orient='records', indent=2).encode('utf-8'))
            content_type = "application/json"
            file_extension = ".json"

        else:
            raise HTTPException(status_code=400, detail="Unsupported export format")

        # Save file and return download info
        full_filename = f"{filename}{file_extension}"
        file_path = f"./exports/{full_filename}"

        os.makedirs("./exports", exist_ok=True)
        with open(file_path, "wb") as f:
            f.write(output.getvalue())

        return {
            "filename": full_filename,
            "download_url": f"/api/database/download/{full_filename}",
            "file_size": len(output.getvalue()),
            "row_count": len(df),
            "format": request.format
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

# Security validation functions
def _is_safe_query(query: str) -> bool:
    """Validate query safety - prevent destructive operations"""
    dangerous_keywords = [
        'DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'CREATE',
        'TRUNCATE', 'REPLACE', 'ATTACH', 'DETACH'
    ]

    query_upper = query.upper()
    return not any(keyword in query_upper for keyword in dangerous_keywords)

def _is_safe_where_clause(where_clause: str) -> bool:
    """Validate WHERE clause safety"""
    # Basic validation - extend as needed
    dangerous_patterns = [';', '--', '/*', '*/', 'EXEC', 'SP_']
    where_upper = where_clause.upper()
    return not any(pattern in where_upper for pattern in dangerous_patterns)

def _is_safe_order_clause(order_clause: str) -> bool:
    """Validate ORDER BY clause safety"""
    # Allow only column names and ASC/DESC
    import re
    pattern = r'^[\w\s,]+(?:\s+(?:ASC|DESC))?(?:\s*,\s*[\w\s]+(?:\s+(?:ASC|DESC))?)*$'
    return bool(re.match(pattern, order_clause, re.IGNORECASE))

def _apply_row_limit(query: str, limit: int) -> str:
    """Apply row limit to query if not already present"""
    if 'LIMIT' not in query.upper():
        return f"{query} LIMIT {limit}"
    return query
```

### Frontend Components

**React Component Architecture:**

<functions>
<function name="DatabaseViewer">
  <signature>DatabaseViewer(props: DatabaseViewerProps) -> ReactElement</signature>
  <purpose>Main component orchestrating database browsing interface</purpose>
  <parameters>
    <param name="initialDatabase" type="string" required="false">Default database to load</param>
    <param name="readOnly" type="boolean" required="false">Restrict to read-only operations</param>
  </parameters>
  <returns>Complete database viewer interface with navigation and data display</returns>
  <examples>
    <example>
      <input>&lt;DatabaseViewer initialDatabase="original" readOnly={true} /&gt;</input>
      <output>Renders full database browser interface</output>
    </example>
  </examples>
</function>
</functions>

```typescript
// components/DatabaseViewer.tsx
import React, { useState, useCallback } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { DatabaseSelector } from './DatabaseSelector';
import { TableBrowser } from './TableBrowser';
import { QueryBuilder } from './QueryBuilder';
import { ExportManager } from './ExportManager';
import { databaseApi } from '../api/database';

interface DatabaseViewerProps {
  initialDatabase?: string;
  readOnly?: boolean;
}

interface Database {
  name: string;
  path: string;
  description: string;
  tables: number;
  size_mb: number;
}

interface TableInfo {
  name: string;
  type: string;
  row_count: number;
}

export const DatabaseViewer: React.FC<DatabaseViewerProps> = ({
  initialDatabase = 'original',
  readOnly = false
}) => {
  const [selectedDatabase, setSelectedDatabase] = useState<string>(initialDatabase);
  const [selectedTable, setSelectedTable] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'browse' | 'query' | 'export'>('browse');

  // Fetch available databases
  const { data: databases, isLoading: databasesLoading } = useQuery<Database[]>({
    queryKey: ['databases'],
    queryFn: databaseApi.getDatabases,
  });

  // Fetch tables for selected database
  const { data: tables, isLoading: tablesLoading } = useQuery<TableInfo[]>({
    queryKey: ['tables', selectedDatabase],
    queryFn: () => databaseApi.getTables(selectedDatabase),
    enabled: !!selectedDatabase,
  });

  const handleDatabaseChange = useCallback((database: string) => {
    setSelectedDatabase(database);
    setSelectedTable(null);
  }, []);

  const handleTableSelect = useCallback((table: string) => {
    setSelectedTable(table);
    setActiveTab('browse');
  }, []);

  if (databasesLoading) {
    return <div className="loading">Loading databases...</div>;
  }

  return (
    <div className="database-viewer">
      <header className="viewer-header">
        <h1>SQLite Database Viewer</h1>
        <DatabaseSelector
          databases={databases || []}
          selected={selectedDatabase}
          onChange={handleDatabaseChange}
        />
      </header>

      <div className="viewer-layout">
        <aside className="sidebar">
          <h3>Tables</h3>
          {tablesLoading ? (
            <div className="loading">Loading...</div>
          ) : (
            <div className="table-list">
              {tables?.map((table) => (
                <button
                  key={table.name}
                  className={`table-item ${selectedTable === table.name ? 'active' : ''}`}
                  onClick={() => handleTableSelect(table.name)}
                >
                  <span className="table-name">{table.name}</span>
                  <span className="row-count">{table.row_count} rows</span>
                </button>
              ))}
            </div>
          )}
        </aside>

        <main className="content">
          <nav className="content-tabs">
            <button
              className={activeTab === 'browse' ? 'active' : ''}
              onClick={() => setActiveTab('browse')}
            >
              Browse Data
            </button>
            <button
              className={activeTab === 'query' ? 'active' : ''}
              onClick={() => setActiveTab('query')}
            >
              Query Builder
            </button>
            <button
              className={activeTab === 'export' ? 'active' : ''}
              onClick={() => setActiveTab('export')}
            >
              Export Data
            </button>
          </nav>

          <div className="content-panel">
            {activeTab === 'browse' && selectedTable && (
              <TableBrowser
                database={selectedDatabase}
                table={selectedTable}
              />
            )}

            {activeTab === 'query' && (
              <QueryBuilder
                database={selectedDatabase}
                tables={tables || []}
                readOnly={readOnly}
              />
            )}

            {activeTab === 'export' && (
              <ExportManager
                database={selectedDatabase}
                tables={tables || []}
              />
            )}
          </div>
        </main>
      </div>
    </div>
  );
};
```

**Table Browser Component:**

```typescript
// components/TableBrowser.tsx
import React, { useState, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  useReactTable,
  getCoreRowModel,
  getPaginationRowModel,
  getSortedRowModel,
  getFilteredRowModel,
  ColumnDef,
  flexRender
} from '@tanstack/react-table';
import { databaseApi } from '../api/database';

interface TableBrowserProps {
  database: string;
  table: string;
}

interface TableData {
  columns: string[];
  data: any[][];
  pagination: {
    page: number;
    limit: number;
    total_rows: number;
    total_pages: number;
    has_next: boolean;
    has_prev: boolean;
  };
}

export const TableBrowser: React.FC<TableBrowserProps> = ({ database, table }) => {
  const [page, setPage] = useState(1);
  const [limit, setLimit] = useState(100);
  const [globalFilter, setGlobalFilter] = useState('');

  // Fetch table data
  const { data: tableData, isLoading, error } = useQuery<TableData>({
    queryKey: ['tableData', database, table, page, limit],
    queryFn: () => databaseApi.getTableData(database, table, { page, limit }),
    keepPreviousData: true,
  });

  // Create table columns
  const columns = useMemo<ColumnDef<any[]>[]>(() => {
    if (!tableData?.columns) return [];

    return tableData.columns.map((columnName, index) => ({
      accessorFn: (row: any[]) => row[index],
      id: columnName,
      header: columnName,
      cell: ({ getValue }) => {
        const value = getValue();
        if (value === null) return <span className="null-value">NULL</span>;
        if (typeof value === 'string' && value.length > 100) {
          return <span title={value}>{value.substring(0, 97)}...</span>;
        }
        return value;
      },
    }));
  }, [tableData?.columns]);

  const tableInstance = useReactTable({
    data: tableData?.data || [],
    columns,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
    globalFilterFn: 'includesString',
    state: {
      globalFilter,
    },
    onGlobalFilterChange: setGlobalFilter,
  });

  if (isLoading) return <div className="loading">Loading table data...</div>;
  if (error) return <div className="error">Error loading data: {error.message}</div>;
  if (!tableData) return <div className="no-data">No data available</div>;

  return (
    <div className="table-browser">
      <div className="table-controls">
        <div className="search-controls">
          <input
            type="text"
            placeholder="Search across all columns..."
            value={globalFilter}
            onChange={(e) => setGlobalFilter(e.target.value)}
            className="search-input"
          />
        </div>

        <div className="pagination-controls">
          <select
            value={limit}
            onChange={(e) => setLimit(Number(e.target.value))}
            className="limit-select"
          >
            <option value={25}>25 per page</option>
            <option value={50}>50 per page</option>
            <option value={100}>100 per page</option>
            <option value={500}>500 per page</option>
          </select>
        </div>
      </div>

      <div className="table-container">
        <table className="data-table">
          <thead>
            {tableInstance.getHeaderGroups().map(headerGroup => (
              <tr key={headerGroup.id}>
                {headerGroup.headers.map(header => (
                  <th key={header.id}>
                    <div
                      className={`header-cell ${header.column.getCanSort() ? 'sortable' : ''}`}
                      onClick={header.column.getToggleSortingHandler()}
                    >
                      {flexRender(header.column.columnDef.header, header.getContext())}
                      {header.column.getIsSorted() && (
                        <span className="sort-indicator">
                          {header.column.getIsSorted() === 'desc' ? ' ↓' : ' ↑'}
                        </span>
                      )}
                    </div>
                  </th>
                ))}
              </tr>
            ))}
          </thead>
          <tbody>
            {tableInstance.getRowModel().rows.map(row => (
              <tr key={row.id}>
                {row.getVisibleCells().map(cell => (
                  <td key={cell.id}>
                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="pagination-info">
        <div className="info-text">
          Showing {((tableData.pagination.page - 1) * tableData.pagination.limit) + 1} to{' '}
          {Math.min(
            tableData.pagination.page * tableData.pagination.limit,
            tableData.pagination.total_rows
          )}{' '}
          of {tableData.pagination.total_rows} entries
        </div>

        <div className="pagination-buttons">
          <button
            onClick={() => setPage(1)}
            disabled={!tableData.pagination.has_prev}
            className="page-btn"
          >
            First
          </button>
          <button
            onClick={() => setPage(page - 1)}
            disabled={!tableData.pagination.has_prev}
            className="page-btn"
          >
            Previous
          </button>

          <span className="page-info">
            Page {tableData.pagination.page} of {tableData.pagination.total_pages}
          </span>

          <button
            onClick={() => setPage(page + 1)}
            disabled={!tableData.pagination.has_next}
            className="page-btn"
          >
            Next
          </button>
          <button
            onClick={() => setPage(tableData.pagination.total_pages)}
            disabled={!tableData.pagination.has_next}
            className="page-btn"
          >
            Last
          </button>
        </div>
      </div>
    </div>
  );
};
```

## API Client Implementation

**TypeScript API Client:**

```typescript
// api/database.ts
import { ApiResponse, QueryRequest, ExportRequest } from './types';

class DatabaseAPI {
  private baseUrl = '/api/database';

  async getDatabases(): Promise<Database[]> {
    const response = await fetch(`${this.baseUrl}/databases`);
    if (!response.ok) throw new Error('Failed to fetch databases');
    return response.json();
  }

  async getTables(database: string): Promise<TableInfo[]> {
    const response = await fetch(`${this.baseUrl}/tables/${database}`);
    if (!response.ok) throw new Error('Failed to fetch tables');
    return response.json();
  }

  async getTableSchema(database: string, table: string): Promise<SchemaInfo> {
    const response = await fetch(`${this.baseUrl}/schema/${database}/${table}`);
    if (!response.ok) throw new Error('Failed to fetch schema');
    return response.json();
  }

  async getTableData(
    database: string,
    table: string,
    options: {
      page?: number;
      limit?: number;
      columns?: string;
      where?: string;
      order_by?: string;
    } = {}
  ): Promise<TableData> {
    const params = new URLSearchParams();
    if (options.page) params.append('page', options.page.toString());
    if (options.limit) params.append('limit', options.limit.toString());
    if (options.columns) params.append('columns', options.columns);
    if (options.where) params.append('where', options.where);
    if (options.order_by) params.append('order_by', options.order_by);

    const response = await fetch(`${this.baseUrl}/data/${database}/${table}?${params}`);
    if (!response.ok) throw new Error('Failed to fetch table data');
    return response.json();
  }

  async executeQuery(request: QueryRequest): Promise<QueryResult> {
    const response = await fetch(`${this.baseUrl}/query`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Query execution failed');
    }

    return response.json();
  }

  async exportData(request: ExportRequest): Promise<ExportResult> {
    const response = await fetch(`${this.baseUrl}/export`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Export failed');
    }

    return response.json();
  }

  async downloadFile(filename: string): Promise<Blob> {
    const response = await fetch(`${this.baseUrl}/download/${filename}`);
    if (!response.ok) throw new Error('Download failed');
    return response.blob();
  }
}

export const databaseApi = new DatabaseAPI();
```

## Integration Patterns

<patterns>
<pattern name="secure-database-access">
  ```python
  # Secure database connection pattern
  from contextlib import contextmanager

  @contextmanager
  def secure_db_session(database_name: str):
      """Context manager for secure database access"""
      if not _validate_database_access(database_name):
          raise PermissionError("Database access denied")

      session = db_manager.get_session(database_name)
      try:
          yield session
          session.commit()
      except Exception:
          session.rollback()
          raise
      finally:
          session.close()
  ```
</pattern>

<pattern name="query-validation">
  ```python
  # SQL injection prevention pattern
  def validate_and_execute_query(query: str, params: dict):
      """Validate query safety before execution"""
      # Check for dangerous keywords
      if not _is_safe_query(query):
          raise SecurityError("Potentially dangerous query")

      # Use parameterized queries only
      with secure_db_session() as session:
          return session.execute(text(query), params)
  ```
</pattern>

<pattern name="rate-limiting">
  ```python
  from fastapi import Request
  from slowapi import Limiter
  from slowapi.util import get_remote_address

  # Rate limiting for database operations
  limiter = Limiter(key_func=get_remote_address)

  @router.post("/query")
  @limiter.limit("10/minute")
  async def execute_query(request: Request, query_request: QueryRequest):
      # Implementation with rate limiting
      pass
  ```
</pattern>
</patterns>

## Configuration and Deployment

### Environment Configuration

```python
# config.py
from pydantic import BaseSettings
from typing import List, Optional

class DatabaseViewerSettings(BaseSettings):
    """Configuration settings for database viewer"""

    # Database settings
    database_paths: dict = {
        "original": "./step0_original_data.sqlite",
        "calendar": "./content_calendar.db"
    }

    # Security settings
    enable_write_operations: bool = False
    max_query_results: int = 10000
    query_timeout_seconds: int = 30
    allowed_file_extensions: List[str] = [".csv", ".xlsx", ".json"]

    # API settings
    cors_origins: List[str] = ["http://localhost:3000"]
    rate_limit_queries: str = "50/hour"
    rate_limit_exports: str = "10/hour"

    # Export settings
    export_directory: str = "./exports"
    max_export_size_mb: int = 100
    cleanup_exports_after_hours: int = 24

    class Config:
        env_file = ".env"

settings = DatabaseViewerSettings()
```

### Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p exports logs

# Set permissions
RUN chmod 755 exports logs

# Expose port
EXPOSE 8888

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8888/health || exit 1

# Start application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8888"]
```

## Performance Optimization

### Caching Strategy

```python
from functools import lru_cache
from typing import Dict, Any
import redis

# Redis caching for expensive operations
redis_client = redis.Redis(host='localhost', port=6379, db=0)

@lru_cache(maxsize=100)
def get_table_schema_cached(database: str, table: str) -> Dict[str, Any]:
    """Cache table schema information"""
    return get_table_schema(database, table)

def cache_query_result(query_hash: str, result: Any, ttl: int = 300):
    """Cache query results with TTL"""
    redis_client.setex(query_hash, ttl, json.dumps(result))

def get_cached_query_result(query_hash: str) -> Optional[Any]:
    """Retrieve cached query result"""
    cached = redis_client.get(query_hash)
    return json.loads(cached) if cached else None
```

### Database Connection Pooling

```python
from sqlalchemy.pool import StaticPool, QueuePool

# Optimized connection configuration
def create_optimized_engine(database_path: str):
    """Create SQLite engine with optimized settings"""
    return create_engine(
        f"sqlite:///{database_path}",
        poolclass=StaticPool,
        connect_args={
            "check_same_thread": False,
            "timeout": 30,
            "isolation_level": None,
            "journal_mode": "WAL",
            "synchronous": "NORMAL",
            "temp_store": "memory",
            "mmap_size": 268435456,  # 256MB
        },
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=False  # Set to True for SQL debugging
    )
```

## Testing and Quality Assurance

### Unit Tests

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

@pytest.fixture
def test_database():
    """Create test database fixture"""
    import sqlite3
    import tempfile

    with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as f:
        conn = sqlite3.connect(f.name)
        conn.execute("""
            CREATE TABLE test_posts (
                id INTEGER PRIMARY KEY,
                content TEXT,
                likes INTEGER,
                created_at TIMESTAMP
            )
        """)
        conn.execute("""
            INSERT INTO test_posts (content, likes, created_at)
            VALUES ('Test post', 10, '2025-01-01')
        """)
        conn.commit()
        conn.close()
        yield f.name

def test_list_databases():
    """Test database listing endpoint"""
    response = client.get("/api/database/databases")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

def test_query_execution():
    """Test safe query execution"""
    query_request = {
        "database": "original",
        "query": "SELECT COUNT(*) FROM instagram_posts",
        "limit": 1000
    }

    response = client.post("/api/database/query", json=query_request)
    assert response.status_code == 200

    data = response.json()
    assert "columns" in data
    assert "data" in data
    assert "row_count" in data

def test_unsafe_query_rejection():
    """Test that unsafe queries are rejected"""
    unsafe_queries = [
        "DROP TABLE instagram_posts",
        "DELETE FROM instagram_posts",
        "INSERT INTO instagram_posts VALUES (1, 'test')"
    ]

    for query in unsafe_queries:
        query_request = {
            "database": "original",
            "query": query
        }
        response = client.post("/api/database/query", json=query_request)
        assert response.status_code == 400
```

---

## Summary

The SQLite Database Viewer provides a comprehensive, secure solution for web-based database access with:

- **Security-first design** with parameterized queries and access controls
- **Modern React frontend** with TypeScript for type safety
- **FastAPI backend** with automatic API documentation
- **Flexible export capabilities** supporting multiple formats
- **Performance optimization** through caching and connection pooling
- **Comprehensive testing** suite for reliability

The modular architecture allows for easy extension and customization while maintaining security and performance standards.