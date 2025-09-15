/**
 * Database Viewer Component
 *
 * Comprehensive SQLite database viewer demonstrating the complete
 * TypeScript support system with:
 * - Schema introspection and table browsing
 * - Type-safe data querying and display
 * - Export functionality with format validation
 * - Real-time search and filtering
 * - Error boundaries and loading states
 */

'use client';

import React, { useState, useMemo } from 'react';
import {
  useDatabaseSchema,
  useTableData,
  useTableNames,
  useDatabaseStats,
  useSocialPosts,
  useContentPillars,
  useExportJob,
  useTableSearch,
} from '../hooks/use-database';
import {
  DatabaseQueryParams,
  ExportConfig,
  ExportFormat,
  TableName,
  DatabaseId,
  PlatformType,
  PostStatus,
  SocialPost,
  ContentPillar,
  isDatabaseId,
} from '../types/database';
import {
  createExportConfig,
  createDatabaseId,
  filterSocialPosts,
  sortSocialPosts,
  calculatePostMetrics,
  generatePerformanceInsights,
  formatTableDataForDisplay,
  calculateTableStats,
} from '../utils/database-utils';
import { ExportDropdown } from './ExportDropdown';

// ===== COMPONENT INTERFACES =====

interface DatabaseViewerProps {
  className?: string;
  initialTable?: string;
  showExportFeatures?: boolean;
  showSearchFeatures?: boolean;
  maxRowsPerPage?: number;
}

interface TableViewProps {
  tableName: TableName;
  onTableChange: (table: TableName) => void;
}

interface SocialPostsViewProps {
  posts: ReadonlyArray<SocialPost>;
  pillars: ReadonlyArray<ContentPillar>;
  onRefresh: () => void;
}

interface ExportPanelProps {
  selectedTable: TableName | null;
  onExportComplete: (downloadUrl: string) => void;
}

// ===== MAIN COMPONENT =====

export const DatabaseViewer: React.FC<DatabaseViewerProps> = ({
  className = '',
  initialTable,
  showExportFeatures = true,
  showSearchFeatures = true,
  maxRowsPerPage = 25,
}) => {
  // Component state
  const [selectedTable, setSelectedTable] = useState<TableName | null>(
    initialTable ? (initialTable as TableName) : null
  );
  const [currentView, setCurrentView] = useState<'tables' | 'posts' | 'schema' | 'stats'>('tables');
  const [searchQuery, setSearchQuery] = useState('');

  // Database hooks
  const { data: schema, isLoading: schemaLoading, error: schemaError, refetch: refetchSchema } = useDatabaseSchema();
  const { data: tableNames, isLoading: tablesLoading, refetch: refetchTables } = useTableNames();
  const { data: stats, isLoading: statsLoading, refetch: refetchStats } = useDatabaseStats();

  // Search hook
  const {
    query,
    setQuery,
    results: searchResults,
    totalResults,
    isSearching,
    searchTime,
  } = useTableSearch('', undefined, 300);

  // Memoized loading state
  const isLoading = useMemo(
    () => schemaLoading || tablesLoading || statsLoading,
    [schemaLoading, tablesLoading, statsLoading]
  );

  // Error boundary
  if (schemaError) {
    return (
      <div className={`database-viewer ${className}`}>
        <div className="error-boundary">
          <div className="error-content">
            <h2>🚨 Database Connection Error</h2>
            <p className="error-message">{schemaError.message}</p>
            <div className="error-details">
              {'code' in schemaError && <p><strong>Error Code:</strong> {schemaError.code}</p>}
              {'details' in schemaError && schemaError.details && (
                <pre>{JSON.stringify(schemaError.details, null, 2)}</pre>
              )}
            </div>
            <button
              onClick={() => refetchSchema()}
              className="retry-button"
            >
              🔄 Retry Connection
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className={`database-viewer ${className}`}>
      {/* Header with navigation */}
      <header className="database-viewer-header">
        <div className="header-content">
          <h1 className="title">
            🗄️ SQLite Database Viewer
          </h1>
          <div className="stats-summary">
            {stats && (
              <>
                <span className="stat-item">
                  📊 {stats.table_count} tables
                </span>
                <span className="stat-item">
                  📝 {stats.total_rows.toLocaleString()} rows
                </span>
                <span className="stat-item">
                  💾 {stats.database_size_mb.toFixed(2)} MB
                </span>
              </>
            )}
          </div>
        </div>

        {/* Navigation tabs */}
        <nav className="navigation-tabs">
          <button
            className={currentView === 'tables' ? 'active' : ''}
            onClick={() => setCurrentView('tables')}
          >
            📋 Tables
          </button>
          <button
            className={currentView === 'posts' ? 'active' : ''}
            onClick={() => setCurrentView('posts')}
          >
            📱 Social Posts
          </button>
          <button
            className={currentView === 'schema' ? 'active' : ''}
            onClick={() => setCurrentView('schema')}
          >
            🏗️ Schema
          </button>
          <button
            className={currentView === 'stats' ? 'active' : ''}
            onClick={() => setCurrentView('stats')}
          >
            📈 Statistics
          </button>
        </nav>

        {/* Search bar */}
        {showSearchFeatures && (
          <div className="search-section">
            <div className="search-input-wrapper">
              <input
                type="text"
                placeholder="Search across all tables..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                className="search-input"
              />
              {isSearching && <div className="search-loading">🔍</div>}
            </div>
            {totalResults > 0 && (
              <div className="search-results-summary">
                Found {totalResults} results in {searchTime}ms
              </div>
            )}
          </div>
        )}
      </header>

      {/* Loading state */}
      {isLoading && (
        <div className="loading-container">
          <div className="loading-spinner">
            <div className="spinner"></div>
            <p>Loading database information...</p>
          </div>
        </div>
      )}

      {/* Main content */}
      {!isLoading && (
        <main className="database-viewer-content">
          {currentView === 'tables' && (
            <TablesView
              tableNames={tableNames}
              selectedTable={selectedTable}
              onTableSelect={setSelectedTable}
              showExportFeatures={showExportFeatures}
              maxRowsPerPage={maxRowsPerPage}
            />
          )}

          {currentView === 'posts' && (
            <SocialPostsView />
          )}

          {currentView === 'schema' && schema && (
            <SchemaView schema={schema} />
          )}

          {currentView === 'stats' && stats && (
            <StatsView stats={stats} onRefresh={refetchStats} />
          )}

          {/* Search results overlay */}
          {query && searchResults.length > 0 && (
            <SearchResultsOverlay
              results={searchResults}
              query={query}
              onResultClick={(tableName, rowId) => {
                setSelectedTable(tableName);
                setCurrentView('tables');
                setQuery('');
              }}
              onClose={() => setQuery('')}
            />
          )}
        </main>
      )}
    </div>
  );
};

// ===== TABLES VIEW COMPONENT =====

const TablesView: React.FC<{
  tableNames: ReadonlyArray<TableName> | null;
  selectedTable: TableName | null;
  onTableSelect: (table: TableName) => void;
  showExportFeatures: boolean;
  maxRowsPerPage: number;
}> = ({ tableNames, selectedTable, onTableSelect, showExportFeatures, maxRowsPerPage }) => {
  const [currentPage, setCurrentPage] = useState(1);

  // Table data hook
  const queryParams: DatabaseQueryParams | null = selectedTable ? {
    table: selectedTable,
    limit: maxRowsPerPage,
    offset: (currentPage - 1) * maxRowsPerPage,
  } : null;

  const {
    data: tableData,
    isLoading: dataLoading,
    error: dataError,
    refetch: refetchData,
  } = useTableData(queryParams, { enabled: !!selectedTable });

  // Format data for display
  const formattedData = useMemo(() => {
    if (!tableData) return [];
    return formatTableDataForDisplay(tableData);
  }, [tableData]);

  // Calculate table statistics
  const tableStats = useMemo(() => {
    if (!tableData) return null;
    return calculateTableStats(tableData);
  }, [tableData]);

  return (
    <div className="tables-view">
      <div className="tables-layout">
        {/* Table list sidebar */}
        <aside className="table-list-sidebar">
          <h3>📋 Available Tables</h3>
          {tableNames && (
            <ul className="table-list">
              {tableNames.map((tableName) => (
                <li key={tableName}>
                  <button
                    className={`table-item ${selectedTable === tableName ? 'active' : ''}`}
                    onClick={() => onTableSelect(tableName)}
                  >
                    <span className="table-icon">🗃️</span>
                    <span className="table-name">{tableName}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </aside>

        {/* Main content area */}
        <div className="table-content">
          {!selectedTable && (
            <div className="table-selection-prompt">
              <h3>👈 Select a table to view its data</h3>
              <p>Choose from the table list on the left to explore your database.</p>
            </div>
          )}

          {selectedTable && dataLoading && (
            <div className="table-loading">
              <div className="loading-spinner">
                <div className="spinner"></div>
                <p>Loading table data...</p>
              </div>
            </div>
          )}

          {selectedTable && dataError && (
            <div className="table-error">
              <h3>❌ Error Loading Table Data</h3>
              <p>{dataError.message}</p>
              <button onClick={() => refetchData()} className="retry-button">
                🔄 Retry
              </button>
            </div>
          )}

          {selectedTable && tableData && formattedData && (
            <div className="table-data-container">
              {/* Table header with stats and actions */}
              <div className="table-header">
                <div className="table-info">
                  <h3>🗃️ {selectedTable}</h3>
                  <div className="table-meta">
                    <span>{tableData.total_rows.toLocaleString()} total rows</span>
                    <span>{tableData.columns.length} columns</span>
                    <span>Query: {tableData.query_time_ms}ms</span>
                  </div>
                </div>

                <div className="table-actions">
                  <button onClick={() => refetchData()} className="refresh-button">
                    🔄 Refresh
                  </button>
                  {showExportFeatures && (
                    <ExportDropdown tableName={selectedTable} />
                  )}
                </div>
              </div>

              {/* Data table */}
              <div className="data-table-wrapper">
                <table className="data-table">
                  <thead>
                    <tr>
                      {tableData.columns.map((column) => (
                        <th key={column} className="table-header-cell">
                          {column}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {formattedData.map((row, index) => (
                      <tr key={index} className="table-row">
                        {tableData.columns.map((column) => (
                          <td key={column} className="table-cell">
                            <CellValue value={row[column]} />
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              {tableData.total_rows > maxRowsPerPage && (
                <TablePagination
                  currentPage={currentPage}
                  totalRows={tableData.total_rows}
                  rowsPerPage={maxRowsPerPage}
                  onPageChange={setCurrentPage}
                />
              )}

              {/* Table statistics */}
              {tableStats && (
                <div className="table-statistics">
                  <h4>📊 Table Statistics</h4>
                  <div className="stats-grid">
                    <div className="stat-item">
                      <span className="stat-label">Rows:</span>
                      <span className="stat-value">{tableStats.totalRows.toLocaleString()}</span>
                    </div>
                    <div className="stat-item">
                      <span className="stat-label">Columns:</span>
                      <span className="stat-value">{tableStats.totalColumns}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// ===== SOCIAL POSTS VIEW COMPONENT =====

const SocialPostsView: React.FC = () => {
  const [platformFilter, setPlatformFilter] = useState<PlatformType | 'all'>('all');
  const [statusFilter, setStatusFilter] = useState<PostStatus | 'all'>('all');
  const [sortBy, setSortBy] = useState<'date' | 'score' | 'platform'>('date');

  const { data: postsResponse, isLoading, error, refetch } = useSocialPosts({
    platform: platformFilter !== 'all' ? platformFilter : undefined,
    status: statusFilter !== 'all' ? statusFilter : undefined,
    per_page: 50,
  });

  const { data: pillars } = useContentPillars();

  const posts = postsResponse?.data || [];

  // Filter and sort posts
  const processedPosts = useMemo(() => {
    let filtered = posts;

    // Apply client-side sorting
    if (sortBy) {
      filtered = sortSocialPosts(filtered, sortBy, 'desc');
    }

    return filtered;
  }, [posts, sortBy]);

  // Calculate metrics
  const metrics = useMemo(() => {
    return calculatePostMetrics(processedPosts);
  }, [processedPosts]);

  // Generate insights
  const insights = useMemo(() => {
    return generatePerformanceInsights(processedPosts);
  }, [processedPosts]);

  if (isLoading) {
    return (
      <div className="social-posts-loading">
        <div className="loading-spinner">
          <div className="spinner"></div>
          <p>Loading social media posts...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="social-posts-error">
        <h3>❌ Error Loading Posts</h3>
        <p>{error.message}</p>
        <button onClick={() => refetch()} className="retry-button">
          🔄 Retry
        </button>
      </div>
    );
  }

  return (
    <div className="social-posts-view">
      {/* Filters and controls */}
      <div className="posts-controls">
        <div className="filter-group">
          <label>Platform:</label>
          <select
            value={platformFilter}
            onChange={(e) => setPlatformFilter(e.target.value as PlatformType | 'all')}
          >
            <option value="all">All Platforms</option>
            <option value={PlatformType.INSTAGRAM}>📸 Instagram</option>
            <option value={PlatformType.LINKEDIN}>💼 LinkedIn</option>
            <option value={PlatformType.FACEBOOK}>📘 Facebook</option>
          </select>
        </div>

        <div className="filter-group">
          <label>Status:</label>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as PostStatus | 'all')}
          >
            <option value="all">All Statuses</option>
            <option value={PostStatus.DRAFT}>📝 Draft</option>
            <option value={PostStatus.SCHEDULED}>⏰ Scheduled</option>
            <option value={PostStatus.PUBLISHED}>✅ Published</option>
            <option value={PostStatus.CANCELLED}>❌ Cancelled</option>
          </select>
        </div>

        <div className="filter-group">
          <label>Sort by:</label>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as 'date' | 'score' | 'platform')}
          >
            <option value="date">📅 Date</option>
            <option value="score">⭐ Score</option>
            <option value="platform">🌐 Platform</option>
          </select>
        </div>

        <button onClick={() => refetch()} className="refresh-button">
          🔄 Refresh
        </button>
      </div>

      {/* Performance metrics dashboard */}
      <div className="performance-dashboard">
        <div className="metrics-grid">
          <div className="metric-card">
            <h4>📊 Total Posts</h4>
            <div className="metric-value">{metrics.totalPosts}</div>
          </div>
          <div className="metric-card">
            <h4>⭐ Avg Score</h4>
            <div className="metric-value">{metrics.averageScore.toFixed(1)}</div>
          </div>
          <div className="metric-card">
            <h4>🚀 High Performers</h4>
            <div className="metric-value">{metrics.highPerformers}</div>
          </div>
          <div className="metric-card">
            <h4>📅 This Month</h4>
            <div className="metric-value">{metrics.scheduledThisMonth}</div>
          </div>
        </div>

        {/* Performance insights */}
        {insights.length > 0 && (
          <div className="insights-section">
            <h4>💡 Performance Insights</h4>
            <div className="insights-list">
              {insights.map((insight, index) => (
                <div key={index} className={`insight-item ${insight.type}`}>
                  <span className="insight-message">{insight.message}</span>
                  {insight.metric && (
                    <span className="insight-metric">{insight.metric}</span>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Posts list */}
      <div className="posts-list">
        {processedPosts.map((post) => (
          <PostCard key={post.id} post={post} pillars={pillars || []} />
        ))}
      </div>
    </div>
  );
};

// ===== HELPER COMPONENTS =====

const CellValue: React.FC<{ value: unknown }> = ({ value }) => {
  if (value === null || value === undefined) {
    return <span className="null-value">NULL</span>;
  }

  if (typeof value === 'boolean') {
    return <span className={`boolean-value ${value}`}>{value ? 'TRUE' : 'FALSE'}</span>;
  }

  if (typeof value === 'number') {
    return <span className="number-value">{value.toLocaleString()}</span>;
  }

  if (value instanceof Date) {
    return <span className="date-value">{value.toLocaleString()}</span>;
  }

  const stringValue = String(value);
  if (stringValue.length > 100) {
    return (
      <span className="long-text-value" title={stringValue}>
        {stringValue.substring(0, 100)}...
      </span>
    );
  }

  return <span className="text-value">{stringValue}</span>;
};

const PostCard: React.FC<{
  post: SocialPost;
  pillars: ReadonlyArray<ContentPillar>;
}> = ({ post, pillars }) => {
  const pillar = pillars.find(p => p.id === post.pillar_id);

  return (
    <div className="post-card">
      <div className="post-header">
        <div className="post-platform">
          {post.platform === PlatformType.INSTAGRAM && '📸'}
          {post.platform === PlatformType.LINKEDIN && '💼'}
          {post.platform === PlatformType.FACEBOOK && '📘'}
          <span>{post.platform}</span>
        </div>
        <div className="post-score">
          ⭐ {post.predicted_score.toFixed(1)}
        </div>
      </div>

      <div className="post-content">
        <p>{post.content.length > 200 ? `${post.content.substring(0, 200)}...` : post.content}</p>
      </div>

      <div className="post-meta">
        <span className="post-status">{post.status}</span>
        {post.scheduled_date && (
          <span className="post-date">📅 {post.scheduled_date.toLocaleDateString()}</span>
        )}
        {pillar && (
          <span className="post-pillar" style={{ backgroundColor: pillar.color }}>
            {pillar.name}
          </span>
        )}
      </div>
    </div>
  );
};


const TablePagination: React.FC<{
  currentPage: number;
  totalRows: number;
  rowsPerPage: number;
  onPageChange: (page: number) => void;
}> = ({ currentPage, totalRows, rowsPerPage, onPageChange }) => {
  const totalPages = Math.ceil(totalRows / rowsPerPage);
  const startRow = (currentPage - 1) * rowsPerPage + 1;
  const endRow = Math.min(currentPage * rowsPerPage, totalRows);

  return (
    <div className="table-pagination">
      <div className="pagination-info">
        Showing {startRow.toLocaleString()}-{endRow.toLocaleString()} of {totalRows.toLocaleString()} rows
      </div>

      <div className="pagination-controls">
        <button
          onClick={() => onPageChange(currentPage - 1)}
          disabled={currentPage === 1}
        >
          ← Previous
        </button>

        <span className="page-info">
          Page {currentPage} of {totalPages}
        </span>

        <button
          onClick={() => onPageChange(currentPage + 1)}
          disabled={currentPage === totalPages}
        >
          Next →
        </button>
      </div>
    </div>
  );
};

const SearchResultsOverlay: React.FC<{
  results: ReadonlyArray<{
    table: TableName;
    column: string;
    row_id: DatabaseId;
    match: string;
    context: string;
  }>;
  query: string;
  onResultClick: (tableName: TableName, rowId: DatabaseId) => void;
  onClose: () => void;
}> = ({ results, query, onResultClick, onClose }) => (
  <div className="search-results-overlay">
    <div className="search-results-container">
      <div className="search-results-header">
        <h3>🔍 Search Results for "{query}"</h3>
        <button onClick={onClose} className="close-button">✕</button>
      </div>

      <div className="search-results-list">
        {results.map((result, index) => (
          <div
            key={index}
            className="search-result-item"
            onClick={() => onResultClick(result.table, result.row_id)}
          >
            <div className="result-table">🗃️ {result.table}</div>
            <div className="result-column">📝 {result.column}</div>
            <div className="result-match">{result.match}</div>
            <div className="result-context">{result.context}</div>
          </div>
        ))}
      </div>
    </div>
  </div>
);

// Additional view components would go here (SchemaView, StatsView)
const SchemaView: React.FC<{ schema: any }> = ({ schema }) => (
  <div className="schema-view">
    <h3>🏗️ Database Schema</h3>
    <pre>{JSON.stringify(schema, null, 2)}</pre>
  </div>
);

const StatsView: React.FC<{ stats: any; onRefresh: () => void }> = ({ stats, onRefresh }) => (
  <div className="stats-view">
    <h3>📈 Database Statistics</h3>
    <button onClick={onRefresh}>🔄 Refresh</button>
    <pre>{JSON.stringify(stats, null, 2)}</pre>
  </div>
);

export default DatabaseViewer;