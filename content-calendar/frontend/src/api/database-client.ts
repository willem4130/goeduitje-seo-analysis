/**
 * Database API Client
 *
 * Type-safe API client for all database operations including:
 * - Schema introspection and metadata
 * - Table data querying with pagination
 * - Export functionality with format validation
 * - Error handling with proper type guards
 */

import {
  DatabaseSchema,
  TableSchema,
  TableDataResponse,
  DatabaseStats,
  DatabaseQueryParams,
  ExportConfig,
  ExportJob,
  PaginatedResponse,
  ApiError,
  DatabaseErrorCode,
  isApiError,
  isDatabaseId,
  TableName,
  DatabaseId,
  SchemaTableNames,
  EntityByTable,
  SocialPost,
  ContentPillar,
  PlatformOptimization,
  EngagementMetrics,
  ExportFormat,
} from '../types/database';

// ===== CONFIGURATION =====

/** API configuration with environment-based URLs */
interface ApiConfig {
  readonly baseUrl: string;
  readonly timeout: number;
  readonly retryAttempts: number;
  readonly retryDelay: number;
}

const DEFAULT_CONFIG: ApiConfig = {
  baseUrl: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8888',
  timeout: 30000, // 30 seconds
  retryAttempts: 3,
  retryDelay: 1000, // 1 second
};

// ===== CUSTOM ERROR CLASSES =====

/** Database-specific API error with enhanced error information */
export class DatabaseApiError extends Error {
  public readonly code: DatabaseErrorCode;
  public readonly statusCode: number;
  public readonly details?: Record<string, unknown>;
  public readonly requestId?: string;

  constructor(
    message: string,
    code: DatabaseErrorCode,
    statusCode: number = 500,
    details?: Record<string, unknown>,
    requestId?: string
  ) {
    super(message);
    this.name = 'DatabaseApiError';
    this.code = code;
    this.statusCode = statusCode;
    this.details = details;
    this.requestId = requestId;
  }
}

/** Network error for connectivity issues */
export class NetworkError extends Error {
  public readonly isNetworkError = true as const;

  constructor(message: string, public readonly originalError?: Error) {
    super(message);
    this.name = 'NetworkError';
  }
}

// ===== REQUEST UTILITIES =====

/** Enhanced fetch with timeout, retries, and error handling */
async function safeFetch(
  url: string,
  options: RequestInit & { timeout?: number; retries?: number } = {}
): Promise<Response> {
  const { timeout = DEFAULT_CONFIG.timeout, retries = DEFAULT_CONFIG.retryAttempts, ...fetchOptions } = options;

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);

  try {
    for (let attempt = 0; attempt <= retries; attempt++) {
      try {
        const response = await fetch(url, {
          ...fetchOptions,
          signal: controller.signal,
          headers: {
            'Content-Type': 'application/json',
            ...fetchOptions.headers,
          },
        });

        clearTimeout(timeoutId);

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}));
          if (isApiError(errorData)) {
            throw new DatabaseApiError(
              errorData.error.message,
              (errorData.error.code as DatabaseErrorCode) || 'INVALID_QUERY',
              response.status,
              errorData.error.details,
              errorData.request_id
            );
          }
          throw new DatabaseApiError(
            `HTTP ${response.status}: ${response.statusText}`,
            'CONNECTION_ERROR',
            response.status
          );
        }

        return response;
      } catch (error) {
        if (attempt === retries) {
          if (error instanceof DatabaseApiError) throw error;
          if (error instanceof DOMException && error.name === 'AbortError') {
            throw new NetworkError('Request timeout');
          }
          throw new NetworkError('Network request failed', error as Error);
        }
        // Wait before retry
        await new Promise(resolve => setTimeout(resolve, DEFAULT_CONFIG.retryDelay * (attempt + 1)));
      }
    }
    throw new NetworkError('Max retries exceeded');
  } finally {
    clearTimeout(timeoutId);
  }
}

/** Type-safe JSON parser with error handling */
async function parseJsonResponse<T>(response: Response): Promise<T> {
  try {
    const text = await response.text();
    if (!text.trim()) {
      throw new DatabaseApiError('Empty response body', 'INVALID_QUERY');
    }
    return JSON.parse(text) as T;
  } catch (error) {
    if (error instanceof DatabaseApiError) throw error;
    throw new DatabaseApiError('Invalid JSON response', 'INVALID_QUERY');
  }
}

// ===== CORE API FUNCTIONS =====

/**
 * Get complete database schema with table metadata
 *
 * @returns Promise resolving to complete database schema
 * @throws {DatabaseApiError} When schema cannot be retrieved
 */
export async function getDatabaseSchema(): Promise<DatabaseSchema> {
  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/schema`;
  const response = await safeFetch(url);
  return parseJsonResponse<DatabaseSchema>(response);
}

/**
 * Get schema information for a specific table
 *
 * @param tableName - Name of the table to inspect
 * @returns Promise resolving to table schema
 * @throws {DatabaseApiError} When table is not found or inaccessible
 */
export async function getTableSchema(tableName: TableName): Promise<TableSchema> {
  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/tables/${encodeURIComponent(tableName)}/schema`;
  const response = await safeFetch(url);
  return parseJsonResponse<TableSchema>(response);
}

/**
 * Query table data with type-safe parameters and pagination
 *
 * @param params - Query parameters with filters and pagination
 * @returns Promise resolving to paginated table data
 * @throws {DatabaseApiError} When query is invalid or fails
 */
export async function queryTableData(params: DatabaseQueryParams): Promise<TableDataResponse> {
  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/query`;
  const response = await safeFetch(url, {
    method: 'POST',
    body: JSON.stringify(params),
  });
  return parseJsonResponse<TableDataResponse>(response);
}

/**
 * Get all available table names in the database
 *
 * @returns Promise resolving to array of table names
 */
export async function getTableNames(): Promise<ReadonlyArray<TableName>> {
  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/tables`;
  const response = await safeFetch(url);
  const data = await parseJsonResponse<{ tables: string[] }>(response);
  return data.tables as TableName[];
}

/**
 * Get database statistics and metadata
 *
 * @returns Promise resolving to database statistics
 */
export async function getDatabaseStats(): Promise<DatabaseStats> {
  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/stats`;
  const response = await safeFetch(url);
  return parseJsonResponse<DatabaseStats>(response);
}

// ===== SPECIALIZED ENTITY QUERIES =====

/**
 * Get paginated social posts with optional filtering
 *
 * @param params - Query parameters for filtering posts
 * @returns Promise resolving to paginated social posts
 */
export async function getSocialPosts(params?: {
  platform?: string;
  status?: string;
  pillar_id?: DatabaseId;
  page?: number;
  per_page?: number;
}): Promise<PaginatedResponse<SocialPost>> {
  const searchParams = new URLSearchParams();
  if (params?.platform) searchParams.append('platform', params.platform);
  if (params?.status) searchParams.append('status', params.status);
  if (params?.pillar_id && isDatabaseId(params.pillar_id)) {
    searchParams.append('pillar_id', params.pillar_id.toString());
  }
  if (params?.page) searchParams.append('page', params.page.toString());
  if (params?.per_page) searchParams.append('per_page', params.per_page.toString());

  const url = `${DEFAULT_CONFIG.baseUrl}/posts?${searchParams}`;
  const response = await safeFetch(url);
  return parseJsonResponse<PaginatedResponse<SocialPost>>(response);
}

/**
 * Get specific social post by ID
 *
 * @param postId - Database ID of the post
 * @returns Promise resolving to social post
 */
export async function getSocialPost(postId: DatabaseId): Promise<SocialPost> {
  if (!isDatabaseId(postId)) {
    throw new DatabaseApiError('Invalid post ID', 'VALIDATION_ERROR');
  }

  const url = `${DEFAULT_CONFIG.baseUrl}/posts/${postId}`;
  const response = await safeFetch(url);
  return parseJsonResponse<SocialPost>(response);
}

/**
 * Get all content pillars
 *
 * @returns Promise resolving to array of content pillars
 */
export async function getContentPillars(): Promise<ReadonlyArray<ContentPillar>> {
  const url = `${DEFAULT_CONFIG.baseUrl}/pillars`;
  const response = await safeFetch(url);
  return parseJsonResponse<ContentPillar[]>(response);
}

/**
 * Get platform optimizations for a specific post
 *
 * @param postId - Database ID of the post
 * @returns Promise resolving to platform optimizations
 */
export async function getPlatformOptimizations(postId: DatabaseId): Promise<ReadonlyArray<PlatformOptimization>> {
  if (!isDatabaseId(postId)) {
    throw new DatabaseApiError('Invalid post ID', 'VALIDATION_ERROR');
  }

  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/query`;
  const response = await safeFetch(url, {
    method: 'POST',
    body: JSON.stringify({
      table: 'platform_optimizations' as TableName,
      where: { post_id: postId },
    } satisfies DatabaseQueryParams),
  });

  const data = await parseJsonResponse<TableDataResponse>(response);
  // Transform raw rows to typed objects
  return data.rows.map(row => ({
    id: row[0] as DatabaseId,
    post_id: row[1] as DatabaseId,
    platform: row[2] as PlatformOptimization['platform'],
    optimal_time: row[3] ? new Date(row[3] as string) : null,
    character_count: row[4] as number | null,
    hashtag_suggestions: row[5] as string | null,
    engagement_prediction: row[6] as PlatformOptimization['engagement_prediction'],
    confidence_score: row[7] as number,
    created_at: new Date(row[8] as string),
  }));
}

/**
 * Get engagement metrics for a specific post
 *
 * @param postId - Database ID of the post
 * @returns Promise resolving to engagement metrics
 */
export async function getEngagementMetrics(postId: DatabaseId): Promise<ReadonlyArray<EngagementMetrics>> {
  if (!isDatabaseId(postId)) {
    throw new DatabaseApiError('Invalid post ID', 'VALIDATION_ERROR');
  }

  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/query`;
  const response = await safeFetch(url, {
    method: 'POST',
    body: JSON.stringify({
      table: 'engagement_metrics' as TableName,
      where: { post_id: postId },
    } satisfies DatabaseQueryParams),
  });

  return parseJsonResponse<EngagementMetrics[]>(response);
}

// ===== EXPORT FUNCTIONALITY =====

/**
 * Create an export job for table data
 *
 * @param config - Export configuration with format and filters
 * @returns Promise resolving to export job details
 */
export async function createExportJob(config: ExportConfig): Promise<ExportJob> {
  // Validate export format
  const validFormats: ReadonlyArray<ExportFormat> = ['json', 'csv', 'xlsx', 'sql'];
  if (!validFormats.includes(config.format)) {
    throw new DatabaseApiError(
      `Invalid export format: ${config.format}`,
      'VALIDATION_ERROR'
    );
  }

  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/export`;
  const response = await safeFetch(url, {
    method: 'POST',
    body: JSON.stringify(config),
  });

  return parseJsonResponse<ExportJob>(response);
}

/**
 * Get status of an export job
 *
 * @param jobId - Export job ID
 * @returns Promise resolving to export job status
 */
export async function getExportJobStatus(jobId: string): Promise<ExportJob> {
  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/export/${encodeURIComponent(jobId)}`;
  const response = await safeFetch(url);
  return parseJsonResponse<ExportJob>(response);
}

/**
 * Download export file when job is completed
 *
 * @param jobId - Export job ID
 * @returns Promise resolving to blob data
 */
export async function downloadExportFile(jobId: string): Promise<Blob> {
  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/export/${encodeURIComponent(jobId)}/download`;
  const response = await safeFetch(url);
  return response.blob();
}

// ===== SEARCH AND FILTERING =====

/**
 * Search across table data with full-text search
 *
 * @param query - Search query string
 * @param tables - Optional array of tables to search in
 * @param limit - Maximum number of results
 * @returns Promise resolving to search results
 */
export async function searchTableData(
  query: string,
  tables?: ReadonlyArray<SchemaTableNames>,
  limit: number = 50
): Promise<{
  results: ReadonlyArray<{
    table: TableName;
    column: string;
    row_id: DatabaseId;
    match: string;
    context: string;
  }>;
  total: number;
  query_time_ms: number;
}> {
  const url = `${DEFAULT_CONFIG.baseUrl}/api/database/search`;
  const response = await safeFetch(url, {
    method: 'POST',
    body: JSON.stringify({
      query,
      tables: tables || [],
      limit,
    }),
  });

  return parseJsonResponse<{
    results: ReadonlyArray<{
      table: TableName;
      column: string;
      row_id: DatabaseId;
      match: string;
      context: string;
    }>;
    total: number;
    query_time_ms: number;
  }>(response);
}

// ===== UTILITY FUNCTIONS =====

/**
 * Build WHERE clause from object parameters
 *
 * @param conditions - Object with column-value pairs
 * @returns SQL WHERE clause string
 */
export function buildWhereClause(conditions: Record<string, unknown>): string {
  const clauses = Object.entries(conditions)
    .filter(([_, value]) => value !== undefined && value !== null)
    .map(([column, value]) => {
      if (typeof value === 'string') {
        return `${column} = '${value.replace(/'/g, "''")}'`;
      }
      if (typeof value === 'number') {
        return `${column} = ${value}`;
      }
      if (typeof value === 'boolean') {
        return `${column} = ${value ? 1 : 0}`;
      }
      return `${column} = '${String(value)}'`;
    });

  return clauses.length > 0 ? clauses.join(' AND ') : '';
}

/**
 * Validate table name against known schema
 *
 * @param tableName - Table name to validate
 * @returns True if table name is valid
 */
export function isValidTableName(tableName: string): tableName is SchemaTableNames {
  const validTables: ReadonlyArray<SchemaTableNames> = [
    'content_pillars',
    'social_posts',
    'platform_optimizations',
    'platform_configs',
    'engagement_metrics',
    'scheduled_posts',
  ];
  return validTables.includes(tableName as SchemaTableNames);
}

/**
 * Format table data response for display
 *
 * @param response - Raw table data response
 * @returns Formatted data with proper types
 */
export function formatTableDataForDisplay(response: TableDataResponse): ReadonlyArray<Record<string, unknown>> {
  return response.rows.map(row => {
    const record: Record<string, unknown> = {};
    response.columns.forEach((column, index) => {
      record[column] = row[index];
    });
    return record;
  });
}

/**
 * Calculate table data statistics
 *
 * @param response - Table data response
 * @returns Statistics about the data
 */
export function calculateTableStats(response: TableDataResponse): {
  row_count: number;
  column_count: number;
  null_values: Record<string, number>;
  data_types: Record<string, string>;
} {
  const stats = {
    row_count: response.rows.length,
    column_count: response.columns.length,
    null_values: {} as Record<string, number>,
    data_types: {} as Record<string, string>,
  };

  // Calculate null values and data types for each column
  response.columns.forEach((column, colIndex) => {
    let nullCount = 0;
    const types = new Set<string>();

    response.rows.forEach(row => {
      const value = row[colIndex];
      if (value === null || value === undefined) {
        nullCount++;
      } else {
        types.add(typeof value);
      }
    });

    stats.null_values[column] = nullCount;
    stats.data_types[column] = Array.from(types).join(', ') || 'null';
  });

  return stats;
}

// Error types are exported with their class definitions above

export default {
  getDatabaseSchema,
  getTableSchema,
  queryTableData,
  getTableNames,
  getDatabaseStats,
  getSocialPosts,
  getSocialPost,
  getContentPillars,
  getPlatformOptimizations,
  getEngagementMetrics,
  createExportJob,
  getExportJobStatus,
  downloadExportFile,
  searchTableData,
  buildWhereClause,
  isValidTableName,
  formatTableDataForDisplay,
  calculateTableStats,
};