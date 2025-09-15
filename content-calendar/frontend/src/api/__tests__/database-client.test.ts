/**
 * Test Suite for Database API Client
 *
 * Tests the database API client with focus on Excel export functionality,
 * error handling, type safety, and network resilience.
 */

import {
  getDatabaseSchema,
  getTableSchema,
  queryTableData,
  createExportJob,
  getExportJobStatus,
  downloadExportFile,
  buildWhereClause,
  isValidTableName,
  formatTableDataForDisplay,
  calculateTableStats,
  DatabaseApiError,
  NetworkError,
} from '../database-client';

import type {
  DatabaseSchema,
  TableSchema,
  TableDataResponse,
  ExportConfig,
  ExportJob,
  DatabaseQueryParams,
  TableName,
  ExportFormat,
} from '../../types/database';

// Mock fetch globally
const mockFetch = jest.fn();
global.fetch = mockFetch;

describe('Database API Client', () => {
  beforeEach(() => {
    mockFetch.mockClear();
    // Reset console.error mock
    jest.clearAllMocks();
  });

  afterEach(() => {
    jest.resetAllMocks();
  });

  describe('Basic API Functions', () => {
    test('getDatabaseSchema makes correct API call', async () => {
      const mockSchema: DatabaseSchema = {
        tables: {
          users: {
            name: 'users' as TableName,
            columns: [
              { name: 'id', type: 'INTEGER', nullable: false, primary_key: true },
              { name: 'name', type: 'TEXT', nullable: false, primary_key: false },
            ],
            row_count: 100,
            column_count: 2,
            has_primary_key: true,
            indexes: [],
            foreign_keys: [],
            size_bytes: 1024,
          },
        },
        total_tables: 1,
        database_size_bytes: 1024,
        last_modified: '2024-01-01T00:00:00Z',
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(mockSchema),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockSchema)),
      });

      const result = await getDatabaseSchema();

      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8888/api/database/schema',
        expect.objectContaining({
          headers: expect.objectContaining({
            'Content-Type': 'application/json',
          }),
        })
      );
      expect(result).toEqual(mockSchema);
    });

    test('getTableSchema handles valid table name', async () => {
      const mockTableSchema: TableSchema = {
        name: 'users' as TableName,
        columns: [
          { name: 'id', type: 'INTEGER', nullable: false, primary_key: true },
          { name: 'name', type: 'TEXT', nullable: false, primary_key: false },
        ],
        row_count: 100,
        column_count: 2,
        has_primary_key: true,
        indexes: [],
        foreign_keys: [],
        size_bytes: 1024,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(mockTableSchema),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockTableSchema)),
      });

      const result = await getTableSchema('users' as TableName);

      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8888/api/database/tables/users/schema',
        expect.any(Object)
      );
      expect(result).toEqual(mockTableSchema);
    });

    test('queryTableData sends POST request with correct parameters', async () => {
      const mockResponse: TableDataResponse = {
        columns: ['id', 'name', 'email'],
        rows: [
          [1, 'Alice', 'alice@test.com'],
          [2, 'Bob', 'bob@test.com'],
        ],
        total_rows: 2,
        page: 1,
        per_page: 10,
        total_pages: 1,
      };

      const queryParams: DatabaseQueryParams = {
        table: 'users' as TableName,
        where: { id: 1 },
        page: 1,
        per_page: 10,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(mockResponse),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockResponse)),
      });

      const result = await queryTableData(queryParams);

      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8888/api/database/query',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify(queryParams),
          headers: expect.objectContaining({
            'Content-Type': 'application/json',
          }),
        })
      );
      expect(result).toEqual(mockResponse);
    });
  });

  describe('Excel Export Functionality', () => {
    test('createExportJob creates Excel export request', async () => {
      const exportConfig: ExportConfig = {
        table: 'users' as TableName,
        format: 'xlsx' as ExportFormat,
        where_clause: 'id > 0',
        include_formatting: true,
        max_rows: 5000,
      };

      const mockExportJob: ExportJob = {
        id: 'job-123',
        status: 'pending',
        format: 'xlsx',
        table: 'users' as TableName,
        progress: 0,
        created_at: '2024-01-01T00:00:00Z',
        estimated_completion: '2024-01-01T00:01:00Z',
        file_size_bytes: null,
        download_url: null,
        error_message: null,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(mockExportJob),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockExportJob)),
      });

      const result = await createExportJob(exportConfig);

      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8888/api/database/export',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify(exportConfig),
        })
      );
      expect(result).toEqual(mockExportJob);
    });

    test('createExportJob validates export format', async () => {
      const invalidConfig = {
        table: 'users' as TableName,
        format: 'invalid_format' as ExportFormat,
        where_clause: '',
        include_formatting: true,
        max_rows: 1000,
      };

      await expect(createExportJob(invalidConfig)).rejects.toThrow(
        DatabaseApiError
      );
    });

    test('getExportJobStatus checks job progress', async () => {
      const mockJob: ExportJob = {
        id: 'job-123',
        status: 'completed',
        format: 'xlsx',
        table: 'users' as TableName,
        progress: 100,
        created_at: '2024-01-01T00:00:00Z',
        estimated_completion: '2024-01-01T00:01:00Z',
        file_size_bytes: 2048,
        download_url: '/api/database/export/job-123/download',
        error_message: null,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(mockJob),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockJob)),
      });

      const result = await getExportJobStatus('job-123');

      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8888/api/database/export/job-123',
        expect.any(Object)
      );
      expect(result).toEqual(mockJob);
    });

    test('downloadExportFile downloads blob data', async () => {
      const mockBlob = new Blob(['fake excel data'], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      });

      mockFetch.mockResolvedValueOnce({
        ok: true,
        blob: jest.fn().mockResolvedValueOnce(mockBlob),
      });

      const result = await downloadExportFile('job-123');

      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8888/api/database/export/job-123/download',
        expect.any(Object)
      );
      expect(result).toEqual(mockBlob);
    });

    test('downloadExportFile handles large files', async () => {
      // Mock a large Excel file (10MB)
      const largeData = new Array(10 * 1024 * 1024).fill('x').join('');
      const mockBlob = new Blob([largeData], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      });

      mockFetch.mockResolvedValueOnce({
        ok: true,
        blob: jest.fn().mockResolvedValueOnce(mockBlob),
      });

      const result = await downloadExportFile('job-large');

      expect(result.size).toBeGreaterThan(10 * 1024 * 1024);
      expect(result.type).toBe('application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
    });
  });

  describe('Error Handling', () => {
    test('handles network errors gracefully', async () => {
      mockFetch.mockRejectedValueOnce(new Error('Network error'));

      await expect(getDatabaseSchema()).rejects.toThrow(NetworkError);
    });

    test('handles API error responses', async () => {
      const apiError = {
        error: {
          message: 'Table not found',
          code: 'TABLE_NOT_FOUND',
          details: { table: 'nonexistent' },
        },
        request_id: 'req-123',
      };

      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 404,
        statusText: 'Not Found',
        json: jest.fn().mockResolvedValueOnce(apiError),
      });

      await expect(getTableSchema('nonexistent' as TableName)).rejects.toThrow(
        DatabaseApiError
      );
    });

    test('handles timeout errors', async () => {
      // Mock AbortError (timeout)
      const abortError = new DOMException('The operation was aborted', 'AbortError');
      mockFetch.mockRejectedValueOnce(abortError);

      await expect(getDatabaseSchema()).rejects.toThrow(NetworkError);
    });

    test('handles malformed JSON responses', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        text: jest.fn().mockResolvedValueOnce('invalid json {'),
      });

      await expect(getDatabaseSchema()).rejects.toThrow(DatabaseApiError);
    });

    test('handles empty response bodies', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        text: jest.fn().mockResolvedValueOnce(''),
      });

      await expect(getDatabaseSchema()).rejects.toThrow(DatabaseApiError);
    });
  });

  describe('Retry Logic', () => {
    test('retries failed requests up to 3 times', async () => {
      // First two calls fail, third succeeds
      mockFetch
        .mockRejectedValueOnce(new Error('Network error'))
        .mockRejectedValueOnce(new Error('Network error'))
        .mockResolvedValueOnce({
          ok: true,
          json: jest.fn().mockResolvedValueOnce({ success: true }),
          text: jest.fn().mockResolvedValueOnce('{"success": true}'),
        });

      const result = await getDatabaseSchema();

      expect(mockFetch).toHaveBeenCalledTimes(3);
      expect(result).toEqual({ success: true });
    });

    test('gives up after max retries exceeded', async () => {
      // All calls fail
      mockFetch.mockRejectedValue(new Error('Persistent network error'));

      await expect(getDatabaseSchema()).rejects.toThrow(NetworkError);
      expect(mockFetch).toHaveBeenCalledTimes(4); // Initial + 3 retries
    });
  });

  describe('Utility Functions', () => {
    test('buildWhereClause constructs valid SQL', () => {
      const conditions = {
        id: 1,
        name: 'Alice',
        active: true,
        score: 95.5,
        undefined_field: undefined,
        null_field: null,
      };

      const result = buildWhereClause(conditions);

      expect(result).toBe("id = 1 AND name = 'Alice' AND active = 1 AND score = 95.5");
    });

    test('buildWhereClause handles SQL injection prevention', () => {
      const conditions = {
        name: "'; DROP TABLE users; --",
        description: "O'Reilly",
      };

      const result = buildWhereClause(conditions);

      expect(result).toBe("name = '''; DROP TABLE users; --' AND description = 'O''Reilly'");
    });

    test('isValidTableName validates table names', () => {
      expect(isValidTableName('social_posts')).toBe(true);
      expect(isValidTableName('content_pillars')).toBe(true);
      expect(isValidTableName('invalid_table')).toBe(false);
      expect(isValidTableName('')).toBe(false);
    });

    test('formatTableDataForDisplay converts rows to objects', () => {
      const response: TableDataResponse = {
        columns: ['id', 'name', 'email'],
        rows: [
          [1, 'Alice', 'alice@test.com'],
          [2, 'Bob', 'bob@test.com'],
        ],
        total_rows: 2,
        page: 1,
        per_page: 10,
        total_pages: 1,
      };

      const result = formatTableDataForDisplay(response);

      expect(result).toEqual([
        { id: 1, name: 'Alice', email: 'alice@test.com' },
        { id: 2, name: 'Bob', email: 'bob@test.com' },
      ]);
    });

    test('calculateTableStats computes data statistics', () => {
      const response: TableDataResponse = {
        columns: ['id', 'name', 'score'],
        rows: [
          [1, 'Alice', 95.5],
          [2, null, 87.2],
          [3, 'Charlie', null],
        ],
        total_rows: 3,
        page: 1,
        per_page: 10,
        total_pages: 1,
      };

      const stats = calculateTableStats(response);

      expect(stats.row_count).toBe(3);
      expect(stats.column_count).toBe(3);
      expect(stats.null_values).toEqual({
        id: 0,
        name: 1,
        score: 1,
      });
      expect(stats.data_types.id).toBe('number');
      expect(stats.data_types.name).toBe('string');
      expect(stats.data_types.score).toBe('number');
    });
  });

  describe('Type Safety', () => {
    test('enforces correct types for export formats', () => {
      const validFormats: ExportFormat[] = ['json', 'csv', 'xlsx', 'sql'];

      validFormats.forEach(format => {
        const config: ExportConfig = {
          table: 'users' as TableName,
          format,
          where_clause: '',
          max_rows: 1000,
        };
        expect(config.format).toBe(format);
      });
    });

    test('enforces correct table name types', () => {
      const validTableName: TableName = 'social_posts';
      const config: DatabaseQueryParams = {
        table: validTableName,
        where: {},
      };

      expect(config.table).toBe('social_posts');
    });
  });
});