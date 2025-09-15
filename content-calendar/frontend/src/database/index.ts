/**
 * SQLite Database Viewer - TypeScript Support Index
 *
 * Central export point for all database-related TypeScript modules.
 * Provides a clean API for importing types, clients, hooks, and utilities.
 */

// ===== TYPE DEFINITIONS =====
export type {
  // Core Schema Types
  DatabaseSchema,
  TableSchema,
  TableColumn,
  DatabaseStats,
  TableDataResponse,
  DatabaseQueryParams,

  // Entity Types
  SocialPost,
  ContentPillar,
  PlatformOptimization,
  PlatformConfig,
  EngagementMetrics,
  ScheduledPost,

  // Branded Types
  DatabaseId,
  PredictionScore,
  EngagementScore,
  TableName,

  // Enum Types
  ExportFormat,
  SchemaTableNames,
  DatabaseErrorCode,

  // API Types
  PaginatedResponse,
  ExportConfig,
  ExportJob,
  ApiError,

  // Utility Types
  CreateEntity,
  UpdateEntity,
  EntityByTable,
  ColumnType,
  WhereOperator,
  OrderByClause,
} from '../types/database';

// Export enums as values (not just types)
export {
  PlatformType,
  PostStatus,
  PostType,
} from '../types/database';

// Export type guards
export {
  isDatabaseId,
  isPlatformType,
  isPostStatus,
  isPostType,
  isApiError,
} from '../types/database';

// ===== API CLIENT =====
export {
  // Core API Functions
  getDatabaseSchema,
  getTableSchema,
  queryTableData,
  getTableNames,
  getDatabaseStats,

  // Entity-Specific Functions
  getSocialPosts,
  getSocialPost,
  getContentPillars,
  getPlatformOptimizations,
  getEngagementMetrics,

  // Export Functions
  createExportJob,
  getExportJobStatus,
  downloadExportFile,

  // Search Functions
  searchTableData,

  // Utility Functions
  buildWhereClause,
  isValidTableName,
  formatTableDataForDisplay,
  calculateTableStats,

  // Error Classes - imported as types only to avoid conflicts
} from '../api/database-client';

// ===== REACT HOOKS =====
export {
  // Schema Hooks
  useDatabaseSchema,
  useTableSchema,
  useTableNames,
  useDatabaseStats,

  // Data Hooks
  useTableData,
  useSocialPosts,
  useSocialPost,
  useContentPillars,

  // Utility Hooks
  useExportJob,
  useTableSearch,
} from '../hooks/use-database';

// ===== UTILITIES =====
export {
  // Branded Type Constructors
  createDatabaseId,
  createPredictionScore,
  createEngagementScore,
  createTableName,

  // Data Transformation
  transformToSocialPosts,
  transformToContentPillars,

  // Export Formatting
  formatForCsvExport,
  formatForJsonExport,
  formatForSqlExport,

  // Export Configuration
  createExportConfig,
  createCsvExportConfig,
  createJsonExportConfig,

  // Filtering and Sorting
  filterSocialPosts,
  sortSocialPosts,
  groupSocialPostsBy,

  // Validation
  validatePlatformType,
  validatePostStatus,
  validatePostType,
  validateHexColor,
  sanitizeString,
  validateColumnName,

  // Analysis
  calculatePostMetrics,
  generatePerformanceInsights,

  // Pagination
  calculatePaginationInfo,
  createPaginationUrls,
} from '../utils/database-utils';

// ===== COMPONENTS =====
export { DatabaseViewer } from '../components/DatabaseViewer';

// ===== CONVENIENCE RE-EXPORTS =====

/**
 * Common database operations bundle
 * Note: Direct function references commented out to avoid build issues
 */
// export const DatabaseOperations = {
//   // Schema
//   getSchema: getDatabaseSchema,
//   getTableSchema,
//   getStats: getDatabaseStats,

//   // Data
//   queryTable: queryTableData,
//   searchData: searchTableData,

//   // Posts
//   getPosts: getSocialPosts,
//   getPost: getSocialPost,
//   getPillars: getContentPillars,
// } as const;

/**
 * Common utilities bundle
 * Note: Direct function references commented out to avoid build issues
 */
// export const DatabaseUtils = {
//   // Type Creation
//   createId: createDatabaseId,
//   createScore: createPredictionScore,
//   createTableName,

//   // Validation
//   isValidId: isDatabaseId,
//   isValidPlatform: isPlatformType,
//   isValidStatus: isPostStatus,

//   // Data Processing
//   transformPosts: transformToSocialPosts,
//   filterPosts: filterSocialPosts,
//   sortPosts: sortSocialPosts,
//   calculateMetrics: calculatePostMetrics,

//   // Export
//   createCsvConfig: createCsvExportConfig,
//   createJsonConfig: createJsonExportConfig,
//   formatCsv: formatForCsvExport,
//   formatJson: formatForJsonExport,
// } as const;

/**
 * Common hooks bundle
 * Note: Direct function references commented out to avoid build issues
 */
// export const DatabaseHooks = {
//   // Schema
//   useSchema: useDatabaseSchema,
//   useTableSchema,
//   useStats: useDatabaseStats,

//   // Data
//   useTableData,
//   usePosts: useSocialPosts,
//   usePost: useSocialPost,
//   usePillars: useContentPillars,

//   // Features
//   useExport: useExportJob,
//   useSearch: useTableSearch,
// } as const;

// ===== TYPE-ONLY IMPORTS FOR CONSUMERS =====

/**
 * Import this for type-only usage to avoid runtime dependencies
 * Note: Namespace commented out to avoid build issues
 *
 * @example
 * ```typescript
 * import type { DatabaseSchema, SocialPost } from '../types/database';
 *
 * function myFunction(post: SocialPost): DatabaseId {
 *   return post.id;
 * }
 * ```
 */
// export namespace DatabaseTypes {
//   export type {
//     DatabaseSchema,
//     TableSchema,
//     SocialPost,
//     ContentPillar,
//     DatabaseId,
//     PlatformType,
//     PostStatus,
//     PostType,
//     TableName,
//     ExportConfig,
//     PaginatedResponse,
//     ApiError
//   };
// }

/**
 * Hook types for component prop definitions
 * Note: Namespace commented out to avoid build issues
 *
 * @example
 * ```typescript
 * import type { ReturnType } from 'typescript';
 * // Use individual hook return types as needed
 * ```
 */
// export namespace HookReturnTypes {
//   export type DatabaseSchema = ReturnType<typeof useDatabaseSchema>;
//   export type TableData = ReturnType<typeof useTableData>;
//   export type SocialPosts = ReturnType<typeof useSocialPosts>;
//   export type SocialPost = ReturnType<typeof useSocialPost>;
//   export type ContentPillars = ReturnType<typeof useContentPillars>;
//   export type ExportJob = ReturnType<typeof useExportJob>;
//   export type TableSearch = ReturnType<typeof useTableSearch>;
// }

/**
 * Error types namespace for error handling
 * Import error classes directly from database-client to avoid conflicts
 *
 * @example
 * ```typescript
 * import { DatabaseApiError, NetworkError } from './api/database-client';
 *
 * function handleError(error: unknown) {
 *   if (error instanceof DatabaseApiError) {
 *     console.log(`API Error: ${error.code} - ${error.message}`);
 *   }
 * }
 * ```
 */

// ===== DEFAULT EXPORT =====

/**
 * Default export providing the most commonly used functionality
 *
 * @example
 * ```typescript
 * import Database from './database';
 *
 * // Use hooks
 * const posts = Database.hooks.usePosts();
 *
 * // Use operations
 * const schema = await Database.operations.getSchema();
 *
 * // Use utilities
 * const id = Database.utils.createId(42);
 * ```
 */
// Default export removed to avoid build issues
// Components and functions are exported individually above

/**
 * Version information for the database TypeScript support
 */
export const DATABASE_TS_VERSION = '1.0.0';
export const SUPPORTED_FEATURES = [
  'strict-typing',
  'branded-types',
  'error-boundaries',
  'pagination',
  'export-functionality',
  'real-time-search',
  'performance-metrics',
  'automatic-retries',
  'optimistic-updates',
] as const;

/**
 * Configuration constants
 */
export const DATABASE_CONFIG = {
  DEFAULT_PAGE_SIZE: 25,
  MAX_EXPORT_ROWS: 10000,
  SEARCH_DEBOUNCE_MS: 300,
  RETRY_ATTEMPTS: 3,
  RETRY_DELAY_MS: 1000,
  REQUEST_TIMEOUT_MS: 30000,
} as const;