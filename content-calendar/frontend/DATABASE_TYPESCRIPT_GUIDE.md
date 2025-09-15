# SQLite Database Viewer - TypeScript Support Guide

## Overview

This guide provides comprehensive documentation for the complete TypeScript support system for the SQLite database viewer. The system includes:

- **Strict type definitions** for all database operations
- **Type-safe API client** with error handling
- **React hooks** for data fetching and state management
- **Utility functions** for data processing and validation
- **Comprehensive error boundaries** and loading states

## 🏗️ Architecture

```
src/
├── types/
│   └── database.ts          # Core type definitions and schemas
├── api/
│   └── database-client.ts   # API client with error handling
├── hooks/
│   └── use-database.ts      # React hooks for data fetching
├── utils/
│   └── database-utils.ts    # Data processing utilities
└── components/
    └── DatabaseViewer.tsx   # Example implementation
```

## 📋 Type System Features

### Branded Types for Enhanced Safety

```typescript
// Prevents mixing regular numbers with database IDs
type DatabaseId = number & { readonly __brand: 'DatabaseId' };

// Score validation with branded types
type PredictionScore = number & { readonly __brand: 'PredictionScore' };

// Type-safe table names
type TableName = string & { readonly __brand: 'TableName' };
```

### Comprehensive Schema Types

```typescript
// Full database schema with relationships
interface SocialPost {
  readonly id: DatabaseId;
  readonly content: string;
  readonly platform: PlatformType;
  readonly predicted_score: PredictionScore;
  readonly pillar?: ContentPillar; // Optional joined relation
  // ... other fields
}

// Enum-based validation
enum PlatformType {
  FACEBOOK = 'facebook',
  INSTAGRAM = 'instagram',
  LINKEDIN = 'linkedin',
}
```

### Advanced Type Guards

```typescript
// Runtime type validation
function isDatabaseId(value: unknown): value is DatabaseId {
  return typeof value === 'number' && value > 0 && Number.isInteger(value);
}

function isPlatformType(value: unknown): value is PlatformType {
  return typeof value === 'string' && Object.values(PlatformType).includes(value as PlatformType);
}
```

## 🌐 API Client Features

### Type-Safe Request/Response Handling

```typescript
// Automatic response parsing with type validation
async function getSocialPosts(params?: {
  platform?: string;
  status?: string;
  page?: number;
}): Promise<PaginatedResponse<SocialPost>> {
  const response = await safeFetch(url);
  return parseJsonResponse<PaginatedResponse<SocialPost>>(response);
}
```

### Enhanced Error Handling

```typescript
// Structured error types with context
export class DatabaseApiError extends Error {
  public readonly code: DatabaseErrorCode;
  public readonly statusCode: number;
  public readonly details?: Record<string, unknown>;
  public readonly requestId?: string;
}

// Automatic retry with exponential backoff
async function safeFetch(url: string, options: RequestInit & {
  timeout?: number;
  retries?: number;
}): Promise<Response>
```

### Export Functionality

```typescript
// Type-safe export configuration
interface ExportConfig {
  readonly table: TableName;
  readonly format: ExportFormat; // 'json' | 'csv' | 'xlsx' | 'sql'
  readonly columns?: ReadonlyArray<string>;
  readonly where_clause?: string;
  readonly include_headers: boolean;
}

// Polling export job status
const { createExport, jobStatus, downloadUrl } = useExportJob();
```

## 🪝 React Hooks Usage

### Database Schema Hook

```typescript
const DatabaseSchemaComponent = () => {
  const {
    data: schema,
    isLoading,
    error,
    refetch,
    isRefetching
  } = useDatabaseSchema();

  if (isLoading) return <LoadingSpinner />;
  if (error) return <ErrorBoundary error={error} retry={refetch} />;

  return (
    <div>
      <h2>Database: {schema.tables.length} tables</h2>
      <button onClick={() => refetch()} disabled={isRefetching}>
        {isRefetching ? 'Refreshing...' : 'Refresh'}
      </button>
    </div>
  );
};
```

### Table Data with Pagination

```typescript
const TableDataComponent = ({ tableName }: { tableName: TableName }) => {
  const [page, setPage] = useState(1);

  const queryParams: DatabaseQueryParams = {
    table: tableName,
    limit: 25,
    offset: (page - 1) * 25,
    order_by: 'created_at',
    order_direction: 'DESC',
  };

  const {
    data,
    isLoading,
    error,
    refetch
  } = useTableData(queryParams, {
    enabled: !!tableName,
    refetchInterval: 30000, // Auto-refresh every 30 seconds
  });

  return (
    <div>
      {data && (
        <DataTable
          columns={data.columns}
          rows={data.rows}
          onPageChange={setPage}
          currentPage={page}
        />
      )}
    </div>
  );
};
```

### Social Posts with Filtering

```typescript
const SocialPostsList = () => {
  const [filters, setFilters] = useState({
    platform: 'instagram' as PlatformType,
    status: 'published' as PostStatus,
  });

  const {
    data: postsResponse,
    isLoading,
    error,
    page,
    total_pages,
    setPage,
    refetch,
  } = useSocialPosts({
    platform: filters.platform,
    status: filters.status,
    per_page: 20,
  });

  const posts = postsResponse?.data || [];

  return (
    <div>
      <FilterControls filters={filters} onChange={setFilters} />
      <PostsList posts={posts} />
      <Pagination
        currentPage={page}
        totalPages={total_pages}
        onPageChange={setPage}
      />
    </div>
  );
};
```

### Real-time Search

```typescript
const SearchComponent = () => {
  const {
    query,
    setQuery,
    results,
    totalResults,
    isSearching,
    searchTime,
  } = useTableSearch('', undefined, 300); // 300ms debounce

  return (
    <div>
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Search database..."
      />

      {isSearching && <LoadingIndicator />}

      {totalResults > 0 && (
        <div>
          Found {totalResults} results in {searchTime}ms
          <SearchResults results={results} />
        </div>
      )}
    </div>
  );
};
```

## 🛠️ Utility Functions

### Data Transformation

```typescript
// Transform raw API data to typed objects
const rawData = await api.getRawTableData('social_posts');
const typedPosts = transformToSocialPosts(rawData);

// Safe ID creation with validation
const postId = createDatabaseId(42); // DatabaseId type
const score = createPredictionScore(85.5); // PredictionScore type
```

### Export Configuration Builders

```typescript
// Quick export config creation
const csvConfig = createCsvExportConfig('social_posts', {
  columns: ['id', 'content', 'platform', 'predicted_score'],
  whereClause: "platform = 'instagram'",
  maxRows: 1000,
});

const jsonConfig = createJsonExportConfig('content_pillars');
```

### Data Analysis

```typescript
// Calculate performance metrics
const metrics = calculatePostMetrics(posts);
console.log(`Average score: ${metrics.averageScore}`);
console.log(`High performers: ${metrics.highPerformers}`);

// Generate insights
const insights = generatePerformanceInsights(posts);
insights.forEach(insight => {
  console.log(`${insight.type}: ${insight.message}`);
});

// Advanced filtering
const filteredPosts = filterSocialPosts(posts, {
  platform: PlatformType.INSTAGRAM,
  minScore: 50,
  dateFrom: new Date('2024-01-01'),
  searchTerm: 'workshop',
});

// Sorting with type safety
const sortedPosts = sortSocialPosts(posts, 'score', 'desc');
```

## 📊 Complete Usage Example

```typescript
import React, { useState } from 'react';
import {
  useSocialPosts,
  useContentPillars,
  useExportJob
} from '../hooks/use-database';
import {
  createExportConfig,
  filterSocialPosts,
  calculatePostMetrics
} from '../utils/database-utils';
import { PlatformType, PostStatus } from '../types/database';

const ComprehensiveExample: React.FC = () => {
  const [platformFilter, setPlatformFilter] = useState<PlatformType | 'all'>('all');
  const [statusFilter, setStatusFilter] = useState<PostStatus | 'all'>('all');

  // Fetch data with hooks
  const {
    data: postsResponse,
    isLoading: postsLoading,
    error: postsError,
    refetch: refetchPosts,
  } = useSocialPosts({
    platform: platformFilter !== 'all' ? platformFilter : undefined,
    status: statusFilter !== 'all' ? statusFilter : undefined,
    per_page: 50,
  });

  const {
    data: pillars,
    isLoading: pillarsLoading
  } = useContentPillars();

  const {
    createExport,
    jobStatus,
    isCreating,
    downloadUrl
  } = useExportJob();

  const posts = postsResponse?.data || [];

  // Calculate metrics
  const metrics = calculatePostMetrics(posts);

  // Handle export
  const handleExport = async () => {
    const config = createExportConfig({
      table: 'social_posts',
      format: 'csv',
      includeHeaders: true,
      whereClause: platformFilter !== 'all' ? `platform = '${platformFilter}'` : undefined,
    });

    await createExport(config);
  };

  // Loading states
  if (postsLoading || pillarsLoading) {
    return <div>Loading...</div>;
  }

  // Error handling
  if (postsError) {
    return (
      <div>
        <h3>Error: {postsError.message}</h3>
        <button onClick={() => refetchPosts()}>Retry</button>
      </div>
    );
  }

  return (
    <div className="comprehensive-example">
      {/* Filters */}
      <div className="filters">
        <select
          value={platformFilter}
          onChange={(e) => setPlatformFilter(e.target.value as PlatformType | 'all')}
        >
          <option value="all">All Platforms</option>
          <option value={PlatformType.INSTAGRAM}>Instagram</option>
          <option value={PlatformType.LINKEDIN}>LinkedIn</option>
          <option value={PlatformType.FACEBOOK}>Facebook</option>
        </select>

        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value as PostStatus | 'all')}
        >
          <option value="all">All Statuses</option>
          <option value={PostStatus.DRAFT}>Draft</option>
          <option value={PostStatus.SCHEDULED}>Scheduled</option>
          <option value={PostStatus.PUBLISHED}>Published</option>
        </select>
      </div>

      {/* Metrics Dashboard */}
      <div className="metrics">
        <div>Total Posts: {metrics.totalPosts}</div>
        <div>Average Score: {metrics.averageScore.toFixed(1)}</div>
        <div>High Performers: {metrics.highPerformers}</div>
      </div>

      {/* Export Controls */}
      <div className="export-controls">
        <button
          onClick={handleExport}
          disabled={isCreating}
        >
          {isCreating ? 'Creating Export...' : 'Export CSV'}
        </button>

        {downloadUrl && (
          <a href={downloadUrl} download>
            Download Ready
          </a>
        )}

        {jobStatus && (
          <div>Status: {jobStatus.status}</div>
        )}
      </div>

      {/* Posts List */}
      <div className="posts-list">
        {posts.map((post) => (
          <div key={post.id} className="post-item">
            <h4>{post.platform} - Score: {post.predicted_score}</h4>
            <p>{post.content.substring(0, 100)}...</p>
            <small>
              Status: {post.status} |
              Created: {post.created_at.toLocaleDateString()}
            </small>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ComprehensiveExample;
```

## 🚨 Error Handling Best Practices

### 1. Use Type Guards for Runtime Validation

```typescript
// Validate data at boundaries
function processApiResponse(data: unknown): SocialPost[] {
  if (!Array.isArray(data)) {
    throw new DatabaseApiError('Invalid response format', 'VALIDATION_ERROR');
  }

  return data.map(item => {
    if (!isDatabaseId(item.id)) {
      throw new DatabaseApiError('Invalid post ID', 'VALIDATION_ERROR');
    }
    if (!isPlatformType(item.platform)) {
      throw new DatabaseApiError('Invalid platform type', 'VALIDATION_ERROR');
    }

    return transformToSocialPost(item);
  });
}
```

### 2. Comprehensive Error Boundaries

```typescript
const ErrorBoundary: React.FC<{
  error: DatabaseApiError | NetworkError;
  retry: () => void;
}> = ({ error, retry }) => (
  <div className="error-boundary">
    <h3>🚨 {error.name}</h3>
    <p>{error.message}</p>

    {error instanceof DatabaseApiError && (
      <div className="error-details">
        <p><strong>Code:</strong> {error.code}</p>
        <p><strong>Status:</strong> {error.statusCode}</p>
        {error.requestId && (
          <p><strong>Request ID:</strong> {error.requestId}</p>
        )}
      </div>
    )}

    <button onClick={retry} className="retry-button">
      🔄 Retry
    </button>
  </div>
);
```

### 3. Loading State Management

```typescript
const LoadingStateExample: React.FC = () => {
  const { data, isLoading, error, isRefetching } = useDatabaseSchema();

  // Multiple loading states
  if (isLoading) return <InitialLoadingSpinner />;
  if (isRefetching) return <RefetchingIndicator />;
  if (error) return <ErrorBoundary error={error} />;

  return <DatabaseContent data={data} />;
};
```

## 🔧 Configuration and Setup

### 1. Environment Variables

```bash
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8888
```

### 2. TypeScript Configuration

The system requires strict TypeScript configuration (already set up in `tsconfig.json`):

```json
{
  "compilerOptions": {
    "strict": true,
    "noImplicitAny": true,
    "noImplicitReturns": true,
    "exactOptionalPropertyTypes": true,
    "strictFunctionTypes": true
  }
}
```

### 3. Integration Example

```typescript
// pages/database.tsx
import { DatabaseViewer } from '../src/components/DatabaseViewer';

export default function DatabasePage() {
  return (
    <div className="page-container">
      <DatabaseViewer
        className="full-height"
        showExportFeatures={true}
        showSearchFeatures={true}
        maxRowsPerPage={50}
      />
    </div>
  );
}
```

## 🎯 Benefits

### Type Safety
- **100% type coverage** for all database operations
- **Compile-time validation** prevents runtime errors
- **IntelliSense support** for better developer experience

### Error Resilience
- **Structured error handling** with context information
- **Automatic retries** with exponential backoff
- **Graceful degradation** for network issues

### Developer Experience
- **Comprehensive documentation** with JSDoc comments
- **Consistent API patterns** across all functions
- **Easy testing** with type-safe mocks

### Performance
- **Optimized queries** with pagination and filtering
- **Automatic caching** and smart refetching
- **Lazy loading** and suspense support

This TypeScript support system provides a robust, type-safe foundation for building database viewer applications with excellent developer experience and runtime reliability.