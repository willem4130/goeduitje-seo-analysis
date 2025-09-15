/**
 * Database React Hooks
 *
 * Custom hooks for database data fetching with:
 * - Type-safe state management for viewer components
 * - Loading and error state handling
 * - Automatic caching and refetching
 * - Optimistic updates and mutations
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import {
  DatabaseSchema,
  TableSchema,
  TableDataResponse,
  DatabaseStats,
  DatabaseQueryParams,
  ExportConfig,
  ExportJob,
  PaginatedResponse,
  SocialPost,
  ContentPillar,
  PlatformOptimization,
  EngagementMetrics,
  DatabaseId,
  TableName,
  SchemaTableNames,
  ApiError,
} from '../types/database';

import {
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
  searchTableData,
  DatabaseApiError,
  NetworkError,
} from '../api/database-client';

// ===== HOOK STATE TYPES =====

/** Base loading state interface for all hooks */
interface LoadingState {
  readonly isLoading: boolean;
  readonly isError: boolean;
  readonly error: DatabaseApiError | NetworkError | null;
}

/** Extended loading state with success tracking */
interface AsyncState<T> extends LoadingState {
  readonly data: T | null;
  readonly isSuccess: boolean;
  readonly lastFetch: Date | null;
}

/** Mutation state for create/update/delete operations */
interface MutationState<T> extends LoadingState {
  readonly isIdle: boolean;
  readonly isSuccess: boolean;
  readonly data: T | null;
}

/** Pagination state for paginated queries */
interface PaginationState {
  readonly page: number;
  readonly per_page: number;
  readonly total: number;
  readonly total_pages: number;
  readonly has_next: boolean;
  readonly has_prev: boolean;
}

// ===== DATABASE SCHEMA HOOKS =====

/**
 * Hook to fetch complete database schema
 */
export function useDatabaseSchema(): AsyncState<DatabaseSchema> & {
  refetch: () => Promise<void>;
  isRefetching: boolean;
} {
  const [state, setState] = useState<AsyncState<DatabaseSchema>>({
    data: null,
    isLoading: true,
    isError: false,
    isSuccess: false,
    error: null,
    lastFetch: null,
  });
  const [isRefetching, setIsRefetching] = useState(false);

  const fetchSchema = useCallback(async (isRefetch = false) => {
    if (isRefetch) {
      setIsRefetching(true);
    } else {
      setState(prev => ({ ...prev, isLoading: true, isError: false, error: null }));
    }

    try {
      const schema = await getDatabaseSchema();
      setState({
        data: schema,
        isLoading: false,
        isError: false,
        isSuccess: true,
        error: null,
        lastFetch: new Date(),
      });
    } catch (error) {
      const apiError = error instanceof DatabaseApiError || error instanceof NetworkError ? error :
        new DatabaseApiError('Unknown error occurred', 'CONNECTION_ERROR');

      setState({
        data: null,
        isLoading: false,
        isError: true,
        isSuccess: false,
        error: apiError,
        lastFetch: null,
      });
    } finally {
      if (isRefetch) {
        setIsRefetching(false);
      }
    }
  }, []);

  const refetch = useCallback(() => fetchSchema(true), [fetchSchema]);

  useEffect(() => {
    fetchSchema();
  }, [fetchSchema]);

  return {
    ...state,
    refetch,
    isRefetching,
  };
}

/**
 * Hook to fetch schema for a specific table
 */
export function useTableSchema(tableName: TableName | null): AsyncState<TableSchema> & {
  refetch: () => Promise<void>;
} {
  const [state, setState] = useState<AsyncState<TableSchema>>({
    data: null,
    isLoading: false,
    isError: false,
    isSuccess: false,
    error: null,
    lastFetch: null,
  });

  const fetchTableSchema = useCallback(async () => {
    if (!tableName) {
      setState(prev => ({ ...prev, data: null, isLoading: false }));
      return;
    }

    setState(prev => ({ ...prev, isLoading: true, isError: false, error: null }));

    try {
      const schema = await getTableSchema(tableName);
      setState({
        data: schema,
        isLoading: false,
        isError: false,
        isSuccess: true,
        error: null,
        lastFetch: new Date(),
      });
    } catch (error) {
      const apiError = error instanceof DatabaseApiError || error instanceof NetworkError ? error :
        new DatabaseApiError('Failed to fetch table schema', 'TABLE_NOT_FOUND');

      setState({
        data: null,
        isLoading: false,
        isError: true,
        isSuccess: false,
        error: apiError,
        lastFetch: null,
      });
    }
  }, [tableName]);

  const refetch = useCallback(() => fetchTableSchema(), [fetchTableSchema]);

  useEffect(() => {
    fetchTableSchema();
  }, [fetchTableSchema]);

  return {
    ...state,
    refetch,
  };
}

// ===== TABLE DATA HOOKS =====

/**
 * Hook to query table data with pagination and filtering
 */
export function useTableData(
  params: DatabaseQueryParams | null,
  options?: {
    enabled?: boolean;
    refetchInterval?: number;
  }
): AsyncState<TableDataResponse> & {
  refetch: () => Promise<void>;
  isRefetching: boolean;
} {
  const [state, setState] = useState<AsyncState<TableDataResponse>>({
    data: null,
    isLoading: false,
    isError: false,
    isSuccess: false,
    error: null,
    lastFetch: null,
  });
  const [isRefetching, setIsRefetching] = useState(false);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  const fetchData = useCallback(async (isRefetch = false): Promise<void> => {
    if (!params || (options?.enabled === false)) {
      setState(prev => ({ ...prev, data: null, isLoading: false }));
      return Promise.resolve();
    }

    if (isRefetch) {
      setIsRefetching(true);
    } else {
      setState(prev => ({ ...prev, isLoading: true, isError: false, error: null }));
    }

    try {
      const data = await queryTableData(params);
      setState({
        data,
        isLoading: false,
        isError: false,
        isSuccess: true,
        error: null,
        lastFetch: new Date(),
      });
    } catch (error) {
      const apiError = error instanceof DatabaseApiError || error instanceof NetworkError ? error :
        new DatabaseApiError('Failed to query table data', 'INVALID_QUERY');

      setState({
        data: null,
        isLoading: false,
        isError: true,
        isSuccess: false,
        error: apiError,
        lastFetch: null,
      });
    } finally {
      if (isRefetch) {
        setIsRefetching(false);
      }
    }
  }, [params, options?.enabled]);

  const refetch = useCallback(() => fetchData(true), [fetchData]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // Set up refetch interval
  useEffect(() => {
    if (options?.refetchInterval && options.refetchInterval > 0) {
      intervalRef.current = setInterval(() => {
        refetch();
      }, options.refetchInterval);

      return () => {
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
        }
      };
    }
    return undefined;
  }, [options?.refetchInterval, refetch]);

  return {
    ...state,
    refetch,
    isRefetching,
  };
}

/**
 * Hook to get list of all table names
 */
export function useTableNames(): AsyncState<ReadonlyArray<TableName>> & {
  refetch: () => Promise<void>;
} {
  const [state, setState] = useState<AsyncState<ReadonlyArray<TableName>>>({
    data: null,
    isLoading: true,
    isError: false,
    isSuccess: false,
    error: null,
    lastFetch: null,
  });

  const fetchTableNames = useCallback(async () => {
    setState(prev => ({ ...prev, isLoading: true, isError: false, error: null }));

    try {
      const tables = await getTableNames();
      setState({
        data: tables,
        isLoading: false,
        isError: false,
        isSuccess: true,
        error: null,
        lastFetch: new Date(),
      });
    } catch (error) {
      const apiError = error instanceof DatabaseApiError || error instanceof NetworkError ? error :
        new DatabaseApiError('Failed to fetch table names', 'CONNECTION_ERROR');

      setState({
        data: null,
        isLoading: false,
        isError: true,
        isSuccess: false,
        error: apiError,
        lastFetch: null,
      });
    }
  }, []);

  const refetch = useCallback(() => fetchTableNames(), [fetchTableNames]);

  useEffect(() => {
    fetchTableNames();
  }, [fetchTableNames]);

  return {
    ...state,
    refetch,
  };
}

// ===== SPECIALIZED ENTITY HOOKS =====

/**
 * Hook to fetch social posts with filtering and pagination
 */
export function useSocialPosts(
  filters?: {
    platform?: string;
    status?: string;
    pillar_id?: DatabaseId;
    page?: number;
    per_page?: number;
  }
): AsyncState<PaginatedResponse<SocialPost>> &
   PaginationState & {
  refetch: () => Promise<void>;
  setPage: (page: number) => void;
} {
  const [state, setState] = useState<AsyncState<PaginatedResponse<SocialPost>>>({
    data: null,
    isLoading: true,
    isError: false,
    isSuccess: false,
    error: null,
    lastFetch: null,
  });

  const [currentPage, setCurrentPage] = useState(filters?.page || 1);

  const fetchPosts = useCallback(async () => {
    setState(prev => ({ ...prev, isLoading: true, isError: false, error: null }));

    try {
      const posts = await getSocialPosts({ ...filters, page: currentPage });
      setState({
        data: posts,
        isLoading: false,
        isError: false,
        isSuccess: true,
        error: null,
        lastFetch: new Date(),
      });
    } catch (error) {
      const apiError = error instanceof DatabaseApiError || error instanceof NetworkError ? error :
        new DatabaseApiError('Failed to fetch social posts', 'INVALID_QUERY');

      setState({
        data: null,
        isLoading: false,
        isError: true,
        isSuccess: false,
        error: apiError,
        lastFetch: null,
      });
    }
  }, [filters, currentPage]);

  const refetch = useCallback(() => fetchPosts(), [fetchPosts]);
  const setPage = useCallback((page: number) => setCurrentPage(page), []);

  useEffect(() => {
    fetchPosts();
  }, [fetchPosts]);

  // Extract pagination info from response
  const paginationState: PaginationState = state.data ? {
    page: state.data.page,
    per_page: state.data.per_page,
    total: state.data.total,
    total_pages: state.data.total_pages,
    has_next: state.data.has_next,
    has_prev: state.data.has_prev,
  } : {
    page: 1,
    per_page: 10,
    total: 0,
    total_pages: 0,
    has_next: false,
    has_prev: false,
  };

  return {
    ...state,
    ...paginationState,
    refetch,
    setPage,
  };
}

/**
 * Hook to fetch a single social post by ID
 */
export function useSocialPost(postId: DatabaseId | null): AsyncState<SocialPost> & {
  refetch: () => Promise<void>;
} {
  const [state, setState] = useState<AsyncState<SocialPost>>({
    data: null,
    isLoading: false,
    isError: false,
    isSuccess: false,
    error: null,
    lastFetch: null,
  });

  const fetchPost = useCallback(async () => {
    if (!postId) {
      setState(prev => ({ ...prev, data: null, isLoading: false }));
      return;
    }

    setState(prev => ({ ...prev, isLoading: true, isError: false, error: null }));

    try {
      const post = await getSocialPost(postId);
      setState({
        data: post,
        isLoading: false,
        isError: false,
        isSuccess: true,
        error: null,
        lastFetch: new Date(),
      });
    } catch (error) {
      const apiError = error instanceof DatabaseApiError || error instanceof NetworkError ? error :
        new DatabaseApiError('Failed to fetch social post', 'INVALID_QUERY');

      setState({
        data: null,
        isLoading: false,
        isError: true,
        isSuccess: false,
        error: apiError,
        lastFetch: null,
      });
    }
  }, [postId]);

  const refetch = useCallback(() => fetchPost(), [fetchPost]);

  useEffect(() => {
    fetchPost();
  }, [fetchPost]);

  return {
    ...state,
    refetch,
  };
}

/**
 * Hook to fetch content pillars
 */
export function useContentPillars(): AsyncState<ReadonlyArray<ContentPillar>> & {
  refetch: () => Promise<void>;
} {
  const [state, setState] = useState<AsyncState<ReadonlyArray<ContentPillar>>>({
    data: null,
    isLoading: true,
    isError: false,
    isSuccess: false,
    error: null,
    lastFetch: null,
  });

  const fetchPillars = useCallback(async () => {
    setState(prev => ({ ...prev, isLoading: true, isError: false, error: null }));

    try {
      const pillars = await getContentPillars();
      setState({
        data: pillars,
        isLoading: false,
        isError: false,
        isSuccess: true,
        error: null,
        lastFetch: new Date(),
      });
    } catch (error) {
      const apiError = error instanceof DatabaseApiError || error instanceof NetworkError ? error :
        new DatabaseApiError('Failed to fetch content pillars', 'INVALID_QUERY');

      setState({
        data: null,
        isLoading: false,
        isError: true,
        isSuccess: false,
        error: apiError,
        lastFetch: null,
      });
    }
  }, []);

  const refetch = useCallback(() => fetchPillars(), [fetchPillars]);

  useEffect(() => {
    fetchPillars();
  }, [fetchPillars]);

  return {
    ...state,
    refetch,
  };
}

// ===== DATABASE STATISTICS HOOK =====

/**
 * Hook to fetch database statistics
 */
export function useDatabaseStats(): AsyncState<DatabaseStats> & {
  refetch: () => Promise<void>;
} {
  const [state, setState] = useState<AsyncState<DatabaseStats>>({
    data: null,
    isLoading: true,
    isError: false,
    isSuccess: false,
    error: null,
    lastFetch: null,
  });

  const fetchStats = useCallback(async () => {
    setState(prev => ({ ...prev, isLoading: true, isError: false, error: null }));

    try {
      const stats = await getDatabaseStats();
      setState({
        data: stats,
        isLoading: false,
        isError: false,
        isSuccess: true,
        error: null,
        lastFetch: new Date(),
      });
    } catch (error) {
      const apiError = error instanceof DatabaseApiError || error instanceof NetworkError ? error :
        new DatabaseApiError('Failed to fetch database stats', 'CONNECTION_ERROR');

      setState({
        data: null,
        isLoading: false,
        isError: true,
        isSuccess: false,
        error: apiError,
        lastFetch: null,
      });
    }
  }, []);

  const refetch = useCallback(() => fetchStats(), [fetchStats]);

  useEffect(() => {
    fetchStats();
  }, [fetchStats]);

  return {
    ...state,
    refetch,
  };
}

// ===== EXPORT HOOKS =====

/**
 * Hook to create and manage export jobs
 */
export function useExportJob(): {
  createExport: (config: ExportConfig) => Promise<void>;
  jobStatus: ExportJob | null;
  isCreating: boolean;
  isPolling: boolean;
  error: DatabaseApiError | NetworkError | null;
  downloadUrl: string | null;
} {
  const [jobStatus, setJobStatus] = useState<ExportJob | null>(null);
  const [isCreating, setIsCreating] = useState(false);
  const [isPolling, setIsPolling] = useState(false);
  const [error, setError] = useState<DatabaseApiError | NetworkError | null>(null);
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null);
  const pollingRef = useRef<NodeJS.Timeout | null>(null);

  const createExport = useCallback(async (config: ExportConfig) => {
    setIsCreating(true);
    setError(null);

    try {
      const job = await createExportJob(config);
      setJobStatus(job);

      // Start polling for job status
      setIsPolling(true);
      pollingRef.current = setInterval(async () => {
        try {
          const updatedJob = await getExportJobStatus(job.id);
          setJobStatus(updatedJob);

          if (updatedJob.status === 'completed') {
            setDownloadUrl(updatedJob.file_url);
            setIsPolling(false);
            if (pollingRef.current) {
              clearInterval(pollingRef.current);
            }
          } else if (updatedJob.status === 'failed') {
            setError(new DatabaseApiError(
              updatedJob.error_message || 'Export failed',
              'EXPORT_FAILED'
            ));
            setIsPolling(false);
            if (pollingRef.current) {
              clearInterval(pollingRef.current);
            }
          }
        } catch (pollError) {
          setError(pollError instanceof DatabaseApiError || pollError instanceof NetworkError ? pollError :
            new DatabaseApiError('Failed to check export status', 'CONNECTION_ERROR'));
          setIsPolling(false);
          if (pollingRef.current) {
            clearInterval(pollingRef.current);
          }
        }
      }, 2000); // Poll every 2 seconds

    } catch (exportError) {
      setError(exportError instanceof DatabaseApiError || exportError instanceof NetworkError ? exportError :
        new DatabaseApiError('Failed to create export', 'EXPORT_FAILED'));
    } finally {
      setIsCreating(false);
    }
  }, []);

  // Cleanup polling on unmount
  useEffect(() => {
    return () => {
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
      }
    };
  }, []);

  return {
    createExport,
    jobStatus,
    isCreating,
    isPolling,
    error,
    downloadUrl,
  };
}

// ===== SEARCH HOOK =====

/**
 * Hook for searching table data with debouncing
 */
export function useTableSearch(
  initialQuery: string = '',
  tables?: ReadonlyArray<SchemaTableNames>,
  debounceMs: number = 300
): {
  query: string;
  setQuery: (query: string) => void;
  results: ReadonlyArray<{
    table: TableName;
    column: string;
    row_id: DatabaseId;
    match: string;
    context: string;
  }>;
  totalResults: number;
  isSearching: boolean;
  error: DatabaseApiError | NetworkError | null;
  searchTime: number;
} {
  const [query, setQuery] = useState(initialQuery);
  const [debouncedQuery, setDebouncedQuery] = useState(initialQuery);
  const [results, setResults] = useState<ReadonlyArray<{
    table: TableName;
    column: string;
    row_id: DatabaseId;
    match: string;
    context: string;
  }>>([]);
  const [totalResults, setTotalResults] = useState(0);
  const [isSearching, setIsSearching] = useState(false);
  const [error, setError] = useState<DatabaseApiError | NetworkError | null>(null);
  const [searchTime, setSearchTime] = useState(0);
  const debounceRef = useRef<NodeJS.Timeout | null>(null);

  // Debounce query
  useEffect(() => {
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
    }

    debounceRef.current = setTimeout(() => {
      setDebouncedQuery(query);
    }, debounceMs);

    return () => {
      if (debounceRef.current) {
        clearTimeout(debounceRef.current);
      }
    };
  }, [query, debounceMs]);

  // Perform search
  useEffect(() => {
    const performSearch = async () => {
      if (!debouncedQuery.trim()) {
        setResults([]);
        setTotalResults(0);
        setSearchTime(0);
        setError(null);
        return;
      }

      setIsSearching(true);
      setError(null);

      try {
        const searchResults = await searchTableData(debouncedQuery, tables);
        setResults(searchResults.results);
        setTotalResults(searchResults.total);
        setSearchTime(searchResults.query_time_ms);
      } catch (searchError) {
        setError(searchError instanceof DatabaseApiError || searchError instanceof NetworkError ? searchError :
          new DatabaseApiError('Search failed', 'INVALID_QUERY'));
        setResults([]);
        setTotalResults(0);
        setSearchTime(0);
      } finally {
        setIsSearching(false);
      }
    };

    performSearch();
  }, [debouncedQuery, tables]);

  return {
    query,
    setQuery,
    results,
    totalResults,
    isSearching,
    error,
    searchTime,
  };
}

export default {
  useDatabaseSchema,
  useTableSchema,
  useTableData,
  useTableNames,
  useSocialPosts,
  useSocialPost,
  useContentPillars,
  useDatabaseStats,
  useExportJob,
  useTableSearch,
};