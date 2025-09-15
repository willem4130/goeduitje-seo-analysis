/**
 * Database Utilities
 *
 * Type-safe data processing utilities for database operations including:
 * - Data formatting and transformation
 * - Export configuration builders
 * - Table filtering and search utilities
 * - Validation and sanitization functions
 */

import {
  DatabaseId,
  PlatformType,
  PostStatus,
  PostType,
  SocialPost,
  ContentPillar,
  TableDataResponse,
  ExportConfig,
  ExportFormat,
  TableName,
  SchemaTableNames,
  PredictionScore,
  EngagementScore,
  isDatabaseId,
  isPlatformType,
  isPostStatus,
  isPostType,
} from '../types/database';

// ===== BRANDED TYPE CONSTRUCTORS =====

/**
 * Create a branded DatabaseId from a number with validation
 */
export function createDatabaseId(value: number): DatabaseId {
  if (!Number.isInteger(value) || value <= 0) {
    throw new Error(`Invalid database ID: ${value}. Must be a positive integer.`);
  }
  return value as DatabaseId;
}

/**
 * Create a branded PredictionScore with validation
 */
export function createPredictionScore(value: number): PredictionScore {
  if (typeof value !== 'number' || isNaN(value) || value < 0) {
    throw new Error(`Invalid prediction score: ${value}. Must be a non-negative number.`);
  }
  return value as PredictionScore;
}

/**
 * Create a branded EngagementScore with validation
 */
export function createEngagementScore(value: number): EngagementScore {
  if (typeof value !== 'number' || isNaN(value) || value < 0) {
    throw new Error(`Invalid engagement score: ${value}. Must be a non-negative number.`);
  }
  return value as EngagementScore;
}

/**
 * Create a branded TableName with validation
 */
export function createTableName(value: string): TableName {
  if (!value || typeof value !== 'string' || value.trim() === '') {
    throw new Error(`Invalid table name: ${value}. Must be a non-empty string.`);
  }
  return value.trim() as TableName;
}

// ===== DATA TRANSFORMATION UTILITIES =====

/**
 * Transform raw API response data to typed SocialPost objects
 */
export function transformToSocialPosts(data: ReadonlyArray<Record<string, unknown>>): ReadonlyArray<SocialPost> {
  return data.map(item => ({
    id: createDatabaseId(Number(item.id)),
    content: String(item.content || ''),
    platform: validatePlatformType(String(item.platform)),
    category: item.category ? String(item.category) : null,
    pillar_id: item.pillar_id ? createDatabaseId(Number(item.pillar_id)) : null,
    scheduled_date: item.scheduled_date ? new Date(String(item.scheduled_date)) : null,
    status: validatePostStatus(String(item.status)),
    post_type: validatePostType(String(item.post_type)),
    hashtags: item.hashtags ? String(item.hashtags) : null,
    media_url: item.media_url ? String(item.media_url) : null,
    predicted_score: createPredictionScore(Number(item.predicted_score || 0)),
    actual_score: item.actual_score ? createEngagementScore(Number(item.actual_score)) : null,
    created_at: new Date(String(item.created_at)),
    updated_at: new Date(String(item.updated_at)),
  }));
}

/**
 * Transform raw API response data to typed ContentPillar objects
 */
export function transformToContentPillars(data: ReadonlyArray<Record<string, unknown>>): ReadonlyArray<ContentPillar> {
  return data.map(item => ({
    id: createDatabaseId(Number(item.id)),
    name: String(item.name || ''),
    color: validateHexColor(String(item.color || '#000000')),
    description: item.description ? String(item.description) : null,
    created_at: new Date(String(item.created_at)),
  }));
}

/**
 * Format table data for CSV export
 */
export function formatForCsvExport(
  columns: ReadonlyArray<string>,
  rows: ReadonlyArray<ReadonlyArray<unknown>>
): string {
  // Escape CSV values
  const escapeValue = (value: unknown): string => {
    if (value === null || value === undefined) return '';
    const str = String(value);
    if (str.includes(',') || str.includes('"') || str.includes('\n')) {
      return `"${str.replace(/"/g, '""')}"`;
    }
    return str;
  };

  // Create CSV content
  const csvRows = [
    columns.map(escapeValue).join(','), // Header row
    ...rows.map(row => row.map(escapeValue).join(',')), // Data rows
  ];

  return csvRows.join('\n');
}

/**
 * Format table data for JSON export with proper typing
 */
export function formatForJsonExport(
  columns: ReadonlyArray<string>,
  rows: ReadonlyArray<ReadonlyArray<unknown>>
): string {
  const objects = rows.map(row => {
    const obj: Record<string, unknown> = {};
    columns.forEach((column, index) => {
      obj[column] = row[index];
    });
    return obj;
  });

  return JSON.stringify(objects, null, 2);
}

/**
 * Format table data for SQL INSERT statements
 */
export function formatForSqlExport(
  tableName: TableName,
  columns: ReadonlyArray<string>,
  rows: ReadonlyArray<ReadonlyArray<unknown>>
): string {
  const formatValue = (value: unknown): string => {
    if (value === null || value === undefined) return 'NULL';
    if (typeof value === 'string') return `'${value.replace(/'/g, "''")}'`;
    if (typeof value === 'number') return String(value);
    if (typeof value === 'boolean') return value ? '1' : '0';
    if (value instanceof Date) return `'${value.toISOString()}'`;
    return `'${String(value).replace(/'/g, "''")}'`;
  };

  const columnList = columns.join(', ');
  const insertStatements = rows.map(row => {
    const valueList = row.map(formatValue).join(', ');
    return `INSERT INTO ${tableName} (${columnList}) VALUES (${valueList});`;
  });

  return [
    `-- SQL Export for table: ${tableName}`,
    `-- Generated on: ${new Date().toISOString()}`,
    `-- Total rows: ${rows.length}`,
    '',
    ...insertStatements,
  ].join('\n');
}

// ===== EXPORT CONFIGURATION BUILDERS =====

/**
 * Create export configuration with validation
 */
export function createExportConfig(params: {
  table: string;
  format: string;
  columns?: ReadonlyArray<string>;
  whereClause?: string;
  includeHeaders?: boolean;
  maxRows?: number;
}): ExportConfig {
  // Validate format
  const validFormats: ReadonlyArray<ExportFormat> = ['json', 'csv', 'xlsx', 'sql'];
  if (!validFormats.includes(params.format as ExportFormat)) {
    throw new Error(`Invalid export format: ${params.format}. Valid formats: ${validFormats.join(', ')}`);
  }

  // Validate table name
  const tableName = createTableName(params.table);

  return {
    table: tableName,
    format: params.format as ExportFormat,
    columns: params.columns,
    where_clause: params.whereClause,
    include_headers: params.includeHeaders ?? true,
    max_rows: params.maxRows,
  };
}

/**
 * Build CSV export configuration with common options
 */
export function createCsvExportConfig(
  table: string,
  options?: {
    columns?: ReadonlyArray<string>;
    whereClause?: string;
    maxRows?: number;
  }
): ExportConfig {
  return createExportConfig({
    table,
    format: 'csv',
    ...options,
    includeHeaders: true,
  });
}

/**
 * Build JSON export configuration with common options
 */
export function createJsonExportConfig(
  table: string,
  options?: {
    columns?: ReadonlyArray<string>;
    whereClause?: string;
    maxRows?: number;
  }
): ExportConfig {
  return createExportConfig({
    table,
    format: 'json',
    ...options,
  });
}

// ===== SEARCH AND FILTERING UTILITIES =====

/**
 * Filter social posts by multiple criteria
 */
export function filterSocialPosts(
  posts: ReadonlyArray<SocialPost>,
  filters: {
    platform?: PlatformType;
    status?: PostStatus;
    pillarId?: DatabaseId;
    searchTerm?: string;
    dateFrom?: Date;
    dateTo?: Date;
    minScore?: number;
  }
): ReadonlyArray<SocialPost> {
  return posts.filter(post => {
    // Platform filter
    if (filters.platform && post.platform !== filters.platform) {
      return false;
    }

    // Status filter
    if (filters.status && post.status !== filters.status) {
      return false;
    }

    // Pillar filter
    if (filters.pillarId && post.pillar_id !== filters.pillarId) {
      return false;
    }

    // Search term in content or hashtags
    if (filters.searchTerm) {
      const searchLower = filters.searchTerm.toLowerCase();
      const contentMatch = post.content.toLowerCase().includes(searchLower);
      const hashtagMatch = post.hashtags?.toLowerCase().includes(searchLower) ?? false;
      if (!contentMatch && !hashtagMatch) {
        return false;
      }
    }

    // Date range filter
    if (filters.dateFrom && post.scheduled_date && post.scheduled_date < filters.dateFrom) {
      return false;
    }
    if (filters.dateTo && post.scheduled_date && post.scheduled_date > filters.dateTo) {
      return false;
    }

    // Minimum score filter
    if (filters.minScore !== undefined && post.predicted_score < filters.minScore) {
      return false;
    }

    return true;
  });
}

/**
 * Sort social posts by different criteria
 */
export function sortSocialPosts(
  posts: ReadonlyArray<SocialPost>,
  sortBy: 'date' | 'score' | 'platform' | 'status',
  direction: 'asc' | 'desc' = 'desc'
): ReadonlyArray<SocialPost> {
  const sorted = [...posts].sort((a, b) => {
    let comparison = 0;

    switch (sortBy) {
      case 'date':
        const dateA = a.scheduled_date?.getTime() ?? 0;
        const dateB = b.scheduled_date?.getTime() ?? 0;
        comparison = dateA - dateB;
        break;
      case 'score':
        comparison = a.predicted_score - b.predicted_score;
        break;
      case 'platform':
        comparison = a.platform.localeCompare(b.platform);
        break;
      case 'status':
        comparison = a.status.localeCompare(b.status);
        break;
      default:
        return 0;
    }

    return direction === 'asc' ? comparison : -comparison;
  });

  return sorted;
}

/**
 * Group social posts by a specific field
 */
export function groupSocialPostsBy<K extends keyof SocialPost>(
  posts: ReadonlyArray<SocialPost>,
  groupBy: K
): Map<SocialPost[K], ReadonlyArray<SocialPost>> {
  const groups = new Map<SocialPost[K], ReadonlyArray<SocialPost>>();

  posts.forEach(post => {
    const key = post[groupBy];
    const existing = groups.get(key) || [];
    groups.set(key, [...existing, post]);
  });

  return groups;
}

// ===== DATA VALIDATION UTILITIES =====

/**
 * Validate and ensure a value is a valid PlatformType
 */
export function validatePlatformType(value: string): PlatformType {
  if (!isPlatformType(value)) {
    throw new Error(`Invalid platform type: ${value}. Valid values: ${Object.values(PlatformType).join(', ')}`);
  }
  return value;
}

/**
 * Validate and ensure a value is a valid PostStatus
 */
export function validatePostStatus(value: string): PostStatus {
  if (!isPostStatus(value)) {
    throw new Error(`Invalid post status: ${value}. Valid values: ${Object.values(PostStatus).join(', ')}`);
  }
  return value;
}

/**
 * Validate and ensure a value is a valid PostType
 */
export function validatePostType(value: string): PostType {
  if (!isPostType(value)) {
    throw new Error(`Invalid post type: ${value}. Valid values: ${Object.values(PostType).join(', ')}`);
  }
  return value;
}

/**
 * Validate hex color code
 */
export function validateHexColor(value: string): string {
  const hexColorRegex = /^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$/;
  if (!hexColorRegex.test(value)) {
    throw new Error(`Invalid hex color: ${value}. Must be in format #RRGGBB or #RGB`);
  }
  return value;
}

/**
 * Sanitize string for safe database queries (basic SQL injection prevention)
 */
export function sanitizeString(value: string): string {
  return value.replace(/['"\\]/g, '\\$&').trim();
}

/**
 * Validate column names against SQL injection
 */
export function validateColumnName(columnName: string): boolean {
  // Only allow alphanumeric characters and underscores
  const validColumnRegex = /^[a-zA-Z_][a-zA-Z0-9_]*$/;
  return validColumnRegex.test(columnName);
}

// ===== DATA ANALYSIS UTILITIES =====

/**
 * Calculate performance metrics for social posts
 */
export function calculatePostMetrics(posts: ReadonlyArray<SocialPost>): {
  totalPosts: number;
  averageScore: number;
  platformDistribution: Record<PlatformType, number>;
  statusDistribution: Record<PostStatus, number>;
  highPerformers: number;
  scheduledThisMonth: number;
} {
  const now = new Date();
  const currentMonth = now.getMonth();
  const currentYear = now.getFullYear();

  const platformDistribution = {} as Record<PlatformType, number>;
  const statusDistribution = {} as Record<PostStatus, number>;

  // Initialize distributions
  Object.values(PlatformType).forEach(platform => {
    platformDistribution[platform] = 0;
  });
  Object.values(PostStatus).forEach(status => {
    statusDistribution[status] = 0;
  });

  let totalScore = 0;
  let highPerformers = 0;
  let scheduledThisMonth = 0;

  posts.forEach(post => {
    // Platform distribution
    platformDistribution[post.platform]++;

    // Status distribution
    statusDistribution[post.status]++;

    // Score calculations
    totalScore += post.predicted_score;
    if (post.predicted_score >= 100) {
      highPerformers++;
    }

    // Scheduled this month
    if (post.scheduled_date) {
      const postMonth = post.scheduled_date.getMonth();
      const postYear = post.scheduled_date.getFullYear();
      if (postMonth === currentMonth && postYear === currentYear) {
        scheduledThisMonth++;
      }
    }
  });

  return {
    totalPosts: posts.length,
    averageScore: posts.length > 0 ? totalScore / posts.length : 0,
    platformDistribution,
    statusDistribution,
    highPerformers,
    scheduledThisMonth,
  };
}

/**
 * Generate performance insights from post data
 */
export function generatePerformanceInsights(posts: ReadonlyArray<SocialPost>): ReadonlyArray<{
  type: 'info' | 'warning' | 'success';
  message: string;
  metric?: number;
}> {
  const insights: Array<{
    type: 'info' | 'warning' | 'success';
    message: string;
    metric?: number;
  }> = [];

  const metrics = calculatePostMetrics(posts);

  // High performers insight
  const highPerformerPercentage = (metrics.highPerformers / metrics.totalPosts) * 100;
  if (highPerformerPercentage > 20) {
    insights.push({
      type: 'success',
      message: `Excellent! ${highPerformerPercentage.toFixed(1)}% of posts are high performers (score ≥100)`,
      metric: highPerformerPercentage,
    });
  } else if (highPerformerPercentage < 10) {
    insights.push({
      type: 'warning',
      message: `Only ${highPerformerPercentage.toFixed(1)}% of posts are high performers. Consider optimizing content strategy.`,
      metric: highPerformerPercentage,
    });
  }

  // Platform distribution insight
  const mostUsedPlatform = Object.entries(metrics.platformDistribution)
    .reduce((a, b) => (metrics.platformDistribution[a[0] as PlatformType] > b[1] ? a : b))[0] as PlatformType;

  insights.push({
    type: 'info',
    message: `${mostUsedPlatform.charAt(0).toUpperCase() + mostUsedPlatform.slice(1)} is your most used platform with ${
      metrics.platformDistribution[mostUsedPlatform]
    } posts`,
    metric: metrics.platformDistribution[mostUsedPlatform],
  });

  // Scheduling insight
  if (metrics.scheduledThisMonth === 0) {
    insights.push({
      type: 'warning',
      message: 'No posts scheduled for this month. Consider planning your content calendar.',
    });
  } else {
    insights.push({
      type: 'info',
      message: `You have ${metrics.scheduledThisMonth} posts scheduled for this month`,
      metric: metrics.scheduledThisMonth,
    });
  }

  return insights;
}

// ===== DISPLAY FORMATTING UTILITIES =====

/**
 * Format table data for display in the UI
 */
export function formatTableDataForDisplay(tableData: TableDataResponse): ReadonlyArray<Record<string, unknown>> {
  if (!tableData || !tableData.rows) return [];

  return tableData.rows.map(row => {
    const formattedRow: Record<string, unknown> = {};
    tableData.columns.forEach((column, index) => {
      const value = row[index];
      formattedRow[column] = value;
    });
    return formattedRow;
  });
}

/**
 * Calculate basic statistics for table data
 */
export function calculateTableStats(tableData: TableDataResponse | null): {
  totalRows: number;
  totalColumns: number;
  hasData: boolean;
  columnNames: ReadonlyArray<string>;
} {
  if (!tableData) {
    return {
      totalRows: 0,
      totalColumns: 0,
      hasData: false,
      columnNames: [],
    };
  }

  return {
    totalRows: tableData.rows.length,
    totalColumns: tableData.columns.length,
    hasData: tableData.rows.length > 0,
    columnNames: tableData.columns,
  };
}

// ===== PAGINATION UTILITIES =====

/**
 * Calculate pagination metadata
 */
export function calculatePaginationInfo(
  totalItems: number,
  currentPage: number,
  itemsPerPage: number
): {
  totalPages: number;
  hasNext: boolean;
  hasPrev: boolean;
  startIndex: number;
  endIndex: number;
  showingFrom: number;
  showingTo: number;
} {
  const totalPages = Math.ceil(totalItems / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const endIndex = Math.min(startIndex + itemsPerPage - 1, totalItems - 1);

  return {
    totalPages,
    hasNext: currentPage < totalPages,
    hasPrev: currentPage > 1,
    startIndex,
    endIndex,
    showingFrom: Math.min(startIndex + 1, totalItems),
    showingTo: Math.min(startIndex + itemsPerPage, totalItems),
  };
}

/**
 * Create pagination URLs for navigation
 */
export function createPaginationUrls(
  baseUrl: string,
  currentPage: number,
  totalPages: number,
  searchParams?: URLSearchParams
): {
  first: string;
  prev: string | null;
  next: string | null;
  last: string;
} {
  const createUrl = (page: number): string => {
    const params = new URLSearchParams(searchParams);
    params.set('page', page.toString());
    return `${baseUrl}?${params}`;
  };

  return {
    first: createUrl(1),
    prev: currentPage > 1 ? createUrl(currentPage - 1) : null,
    next: currentPage < totalPages ? createUrl(currentPage + 1) : null,
    last: createUrl(totalPages),
  };
}

export default {
  createDatabaseId,
  createPredictionScore,
  createEngagementScore,
  createTableName,
  transformToSocialPosts,
  transformToContentPillars,
  formatForCsvExport,
  formatForJsonExport,
  formatForSqlExport,
  createExportConfig,
  createCsvExportConfig,
  createJsonExportConfig,
  filterSocialPosts,
  sortSocialPosts,
  groupSocialPostsBy,
  validatePlatformType,
  validatePostStatus,
  validatePostType,
  validateHexColor,
  sanitizeString,
  validateColumnName,
  calculatePostMetrics,
  generatePerformanceInsights,
  formatTableDataForDisplay,
  calculateTableStats,
  calculatePaginationInfo,
  createPaginationUrls,
};