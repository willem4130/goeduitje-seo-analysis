/**
 * Database Schema Types for SQLite Database Viewer
 *
 * Comprehensive type definitions for all database operations,
 * table metadata, and API responses for the social media content system.
 */

// ===== CORE ENUMS =====

/** Supported social media platforms */
export enum PlatformType {
  FACEBOOK = 'facebook',
  INSTAGRAM = 'instagram',
  LINKEDIN = 'linkedin',
}

/** Post status throughout lifecycle */
export enum PostStatus {
  DRAFT = 'draft',
  SCHEDULED = 'scheduled',
  PUBLISHED = 'published',
  CANCELLED = 'cancelled',
}

/** Types of social media posts */
export enum PostType {
  TEXT = 'text',
  IMAGE = 'image',
  VIDEO = 'video',
  CAROUSEL = 'carousel',
}

// ===== BRANDED TYPES =====

/** Branded type for database IDs to prevent mixing with regular numbers */
export type DatabaseId = number & { readonly __brand: 'DatabaseId' };

/** Branded type for predicted scores with validation */
export type PredictionScore = number & { readonly __brand: 'PredictionScore' };

/** Branded type for engagement scores */
export type EngagementScore = number & { readonly __brand: 'EngagementScore' };

/** Branded type for table names for type safety */
export type TableName = string & { readonly __brand: 'TableName' };

// ===== CORE DATABASE SCHEMA INTERFACES =====

/** Content Pillars - thematic categories for social media content */
export interface ContentPillar {
  readonly id: DatabaseId;
  readonly name: string;
  readonly color: string; // Hex color code like #28a745
  readonly description: string | null;
  readonly created_at: Date;
}

/** Main social media post model */
export interface SocialPost {
  readonly id: DatabaseId;
  readonly content: string;
  readonly platform: PlatformType;
  readonly category: string | null;
  readonly pillar_id: DatabaseId | null;
  readonly scheduled_date: Date | null;
  readonly status: PostStatus;
  readonly post_type: PostType;
  readonly hashtags: string | null;
  readonly media_url: string | null;
  readonly predicted_score: PredictionScore;
  readonly actual_score: EngagementScore | null;
  readonly created_at: Date;
  readonly updated_at: Date;
  readonly pillar?: ContentPillar; // Optional joined relation
}

/** Platform-specific optimization metadata */
export interface PlatformOptimization {
  readonly id: DatabaseId;
  readonly post_id: DatabaseId;
  readonly platform: PlatformType;
  readonly optimal_time: Date | null;
  readonly character_count: number | null;
  readonly hashtag_suggestions: string | null; // JSON string
  readonly engagement_prediction: PredictionScore;
  readonly confidence_score: number; // 0-1 range
  readonly created_at: Date;
}

/** Platform configuration and settings */
export interface PlatformConfig {
  readonly id: DatabaseId;
  readonly platform: PlatformType;
  readonly max_characters: number | null;
  readonly max_hashtags: number | null;
  readonly supports_video: boolean;
  readonly supports_carousel: boolean;
  readonly optimal_times: string | null; // JSON array
  readonly best_days: string | null; // JSON array
  readonly peak_hours: string | null; // JSON array
  readonly avg_engagement_rate: number;
  readonly top_performing_post_types: string | null; // JSON array
  readonly created_at: Date;
  readonly updated_at: Date;
}

/** Detailed engagement metrics for published posts */
export interface EngagementMetrics {
  readonly id: DatabaseId;
  readonly post_id: DatabaseId;
  readonly platform: PlatformType;
  readonly likes: number;
  readonly comments: number;
  readonly shares: number;
  readonly views: number;
  readonly platform_metrics: string | null; // JSON object
  readonly engagement_score: EngagementScore;
  readonly reach_score: number;
  readonly virality_score: number;
  readonly recorded_at: Date;
  readonly post_published_at: Date | null;
}

/** Legacy scheduled post model for backward compatibility */
export interface ScheduledPost {
  readonly id: DatabaseId;
  readonly title: string;
  readonly content: string;
  readonly platform: string;
  readonly post_type: string;
  readonly scheduled_date: Date;
  readonly predicted_score: PredictionScore;
  readonly actual_score: EngagementScore | null;
  readonly status: string;
  readonly hashtags: string | null;
  readonly media_url: string | null;
  readonly created_at: Date;
}

// ===== TABLE METADATA TYPES =====

/** Database table column information */
export interface TableColumn {
  readonly name: string;
  readonly type: 'INTEGER' | 'TEXT' | 'REAL' | 'BLOB' | 'NUMERIC' | 'DATETIME';
  readonly nullable: boolean;
  readonly primary_key: boolean;
  readonly default_value: string | null;
  readonly foreign_key: {
    readonly table: TableName;
    readonly column: string;
  } | null;
}

/** Complete table schema information */
export interface TableSchema {
  readonly name: TableName;
  readonly columns: ReadonlyArray<TableColumn>;
  readonly row_count: number;
  readonly indexes: ReadonlyArray<string>;
  readonly foreign_keys: ReadonlyArray<{
    readonly from_column: string;
    readonly to_table: TableName;
    readonly to_column: string;
  }>;
}

/** Database schema overview */
export interface DatabaseSchema {
  readonly tables: ReadonlyArray<TableSchema>;
  readonly version: string;
  readonly size_bytes: number;
  readonly created_at: Date;
  readonly last_modified: Date;
}

// ===== API REQUEST/RESPONSE TYPES =====

/** Generic paginated response wrapper */
export interface PaginatedResponse<T> {
  readonly data: ReadonlyArray<T>;
  readonly total: number;
  readonly page: number;
  readonly per_page: number;
  readonly total_pages: number;
  readonly has_next: boolean;
  readonly has_prev: boolean;
}

/** Database query parameters */
export interface DatabaseQueryParams {
  readonly table: TableName;
  readonly columns?: ReadonlyArray<string>;
  readonly where?: Record<string, unknown>;
  readonly order_by?: string;
  readonly order_direction?: 'ASC' | 'DESC';
  readonly limit?: number;
  readonly offset?: number;
}

/** Raw table data response */
export interface TableDataResponse {
  readonly columns: ReadonlyArray<string>;
  readonly rows: ReadonlyArray<ReadonlyArray<unknown>>;
  readonly total_rows: number;
  readonly query_time_ms: number;
}

/** Database statistics */
export interface DatabaseStats {
  readonly table_count: number;
  readonly total_rows: number;
  readonly database_size_mb: number;
  readonly largest_table: {
    readonly name: TableName;
    readonly rows: number;
  };
  readonly last_backup: Date | null;
}

// ===== EXPORT CONFIGURATION TYPES =====

/** Export format options */
export type ExportFormat = 'json' | 'csv' | 'xlsx' | 'sql' | 'pdf';

/** Export configuration for table data */
export interface ExportConfig {
  readonly table: TableName;
  readonly format: ExportFormat;
  readonly columns?: ReadonlyArray<string>;
  readonly where_clause?: string;
  readonly include_headers: boolean;
  readonly max_rows?: number;
}

/** Export job status */
export interface ExportJob {
  readonly id: string;
  readonly status: 'pending' | 'processing' | 'completed' | 'failed';
  readonly config: ExportConfig;
  readonly created_at: Date;
  readonly completed_at: Date | null;
  readonly file_url: string | null;
  readonly error_message: string | null;
  readonly row_count: number | null;
  readonly file_size_bytes: number | null;
}

// ===== API ERROR TYPES =====

/** Standardized API error response */
export interface ApiError {
  readonly error: {
    readonly code: string;
    readonly message: string;
    readonly details?: Record<string, unknown>;
  };
  readonly timestamp: Date;
  readonly request_id: string;
}

/** Database operation error types */
export type DatabaseErrorCode =
  | 'TABLE_NOT_FOUND'
  | 'COLUMN_NOT_FOUND'
  | 'INVALID_QUERY'
  | 'CONNECTION_ERROR'
  | 'PERMISSION_DENIED'
  | 'EXPORT_FAILED'
  | 'IMPORT_FAILED'
  | 'VALIDATION_ERROR';

// ===== TYPE GUARDS =====

/** Type guard for checking if a value is a DatabaseId */
export function isDatabaseId(value: unknown): value is DatabaseId {
  return typeof value === 'number' && value > 0 && Number.isInteger(value);
}

/** Type guard for checking if a value is a valid PlatformType */
export function isPlatformType(value: unknown): value is PlatformType {
  return typeof value === 'string' && Object.values(PlatformType).includes(value as PlatformType);
}

/** Type guard for checking if a value is a valid PostStatus */
export function isPostStatus(value: unknown): value is PostStatus {
  return typeof value === 'string' && Object.values(PostStatus).includes(value as PostStatus);
}

/** Type guard for checking if a value is a valid PostType */
export function isPostType(value: unknown): value is PostType {
  return typeof value === 'string' && Object.values(PostType).includes(value as PostType);
}

/** Type guard for API error responses */
export function isApiError(value: unknown): value is ApiError {
  return (
    typeof value === 'object' &&
    value !== null &&
    'error' in value &&
    typeof (value as ApiError).error === 'object' &&
    'message' in (value as ApiError).error
  );
}

// ===== API ROUTE TYPES =====

/** Filter criteria for table data queries */
export interface FilterCriteria {
  readonly column: string;
  readonly operator: 'equals' | 'contains' | 'starts_with' | 'ends_with' | 'greater_than' | 'less_than';
  readonly value: string | number;
}

/** Sort criteria for table data queries */
export interface SortCriteria {
  readonly column: string;
  readonly direction: 'asc' | 'desc';
}

/** Pagination information for API responses */
export interface PaginationInfo {
  readonly currentPage: number;
  readonly totalPages: number;
  readonly totalRows: number;
  readonly pageSize: number;
}

/** Export options for API route handlers */
export interface ExportOptions {
  readonly format: ExportFormat;
  readonly columns?: ReadonlyArray<string>;
  readonly filters?: ReadonlyArray<FilterCriteria>;
  readonly sort?: SortCriteria;
  readonly includeHeaders?: boolean;
  readonly maxRows?: number;
}

/** Table information for API responses */
export interface TableInfo {
  readonly name: string;
  readonly rowCount: number;
  readonly columnCount: number;
  readonly columns: ReadonlyArray<ColumnInfo>;
  readonly primaryKey?: string;
}

/** Column information for API responses */
export interface ColumnInfo {
  readonly name: string;
  readonly type: string;
  readonly nullable: boolean;
  readonly isPrimaryKey?: boolean;
  readonly defaultValue?: string | null;
}

/** Database information for API responses */
export interface DatabaseInfo {
  readonly name: string;
  readonly path: string;
  readonly size: number;
  readonly tables: number;
  readonly lastModified: string;
}

// ===== UTILITY TYPES =====

/** Extract table names from schema types */
export type SchemaTableNames =
  | 'content_pillars'
  | 'social_posts'
  | 'platform_optimizations'
  | 'platform_configs'
  | 'engagement_metrics'
  | 'scheduled_posts';

/** Union of all database entity types */
export type DatabaseEntity =
  | ContentPillar
  | SocialPost
  | PlatformOptimization
  | PlatformConfig
  | EngagementMetrics
  | ScheduledPost;

/** Mapped type for creating input versions of entities (omit readonly fields) */
export type CreateEntity<T> = Omit<T, 'id' | 'created_at' | 'updated_at'>;

/** Mapped type for updating entities (partial + omit readonly fields) */
export type UpdateEntity<T> = Partial<Omit<T, 'id' | 'created_at'>>;

/** Extract entity type by table name */
export type EntityByTable<T extends SchemaTableNames> =
  T extends 'content_pillars' ? ContentPillar :
  T extends 'social_posts' ? SocialPost :
  T extends 'platform_optimizations' ? PlatformOptimization :
  T extends 'platform_configs' ? PlatformConfig :
  T extends 'engagement_metrics' ? EngagementMetrics :
  T extends 'scheduled_posts' ? ScheduledPost :
  never;

// ===== CONDITIONAL TYPES FOR ADVANCED QUERIES =====

/** Conditional type for determining column types based on table schema */
export type ColumnType<T, K extends keyof T> = T[K] extends Date
  ? 'DATETIME'
  : T[K] extends number
    ? 'INTEGER' | 'REAL'
    : T[K] extends string
      ? 'TEXT'
      : T[K] extends boolean
        ? 'INTEGER'
        : 'BLOB';

/** Template literal type for building WHERE clauses */
export type WhereOperator = '=' | '!=' | '>' | '<' | '>=' | '<=' | 'LIKE' | 'IN' | 'NOT IN';

/** Template literal type for building ORDER BY clauses */
export type OrderByClause<T> = `${keyof T & string} ${'ASC' | 'DESC'}`;

export default {};