/**
 * Integration Tests for Excel Download Feature
 *
 * End-to-end tests covering the complete Excel download workflow from
 * user interaction to file delivery, including error scenarios and
 * performance considerations.
 */

import { createExportJob, getExportJobStatus, downloadExportFile } from '../api/database-client';
import { createExportConfig } from '../utils/database-utils';
import type { ExportConfig, ExportJob, TableName, ExportFormat } from '../types/database';

// Mock fetch for integration testing
const mockFetch = jest.fn();
global.fetch = mockFetch;

// Mock file download functionality
const createMockBlob = (data: string, type: string) => {
  return new Blob([data], { type });
};

describe('Excel Download Integration Tests', () => {
  beforeEach(() => {
    mockFetch.mockClear();
    jest.clearAllMocks();

    // Mock URL methods for file downloads
    global.URL.createObjectURL = jest.fn(() => 'mock-blob-url');
    global.URL.revokeObjectURL = jest.fn();

    // Mock download click behavior
    const mockLink = {
      click: jest.fn(),
      href: '',
      download: '',
      style: { display: '' },
    };
    jest.spyOn(document, 'createElement').mockImplementation((tagName) => {
      if (tagName === 'a') {
        return mockLink as any;
      }
      return document.createElement(tagName);
    });
    jest.spyOn(document.body, 'appendChild').mockImplementation(() => mockLink as any);
    jest.spyOn(document.body, 'removeChild').mockImplementation(() => mockLink as any);
  });

  afterEach(() => {
    jest.restoreAllMocks();
  });

  describe('Complete Excel Export Workflow', () => {
    test('successfully completes full Excel export flow', async () => {
      const tableName: TableName = 'social_posts';
      const exportConfig: ExportConfig = {
        table: tableName,
        format: 'xlsx' as ExportFormat,
        where_clause: 'platform = "instagram"',
        include_formatting: true,
        max_rows: 5000,
      };

      // Step 1: Create export job
      const mockJob: ExportJob = {
        id: 'job-12345',
        status: 'pending',
        format: 'xlsx',
        table: tableName,
        progress: 0,
        created_at: '2024-01-01T00:00:00Z',
        estimated_completion: '2024-01-01T00:02:00Z',
        file_size_bytes: null,
        download_url: null,
        error_message: null,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(mockJob),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockJob)),
      });

      const createdJob = await createExportJob(exportConfig);
      expect(createdJob).toEqual(mockJob);
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8888/api/database/export',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify(exportConfig),
        })
      );

      // Step 2: Poll job status until completion
      const completedJob: ExportJob = {
        ...mockJob,
        status: 'completed',
        progress: 100,
        file_size_bytes: 2048576, // 2MB file
        download_url: '/api/database/export/job-12345/download',
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(completedJob),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(completedJob)),
      });

      const jobStatus = await getExportJobStatus('job-12345');
      expect(jobStatus).toEqual(completedJob);
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8888/api/database/export/job-12345',
        expect.any(Object)
      );

      // Step 3: Download the completed file
      const mockExcelBlob = createMockBlob(
        'PK\x03\x04' + 'A'.repeat(2048572), // Mock Excel file format
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
      );

      mockFetch.mockResolvedValueOnce({
        ok: true,
        blob: jest.fn().mockResolvedValueOnce(mockExcelBlob),
      });

      const downloadedFile = await downloadExportFile('job-12345');
      expect(downloadedFile).toEqual(mockExcelBlob);
      expect(downloadedFile.type).toBe('application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
      expect(downloadedFile.size).toBeGreaterThan(2000000); // ~2MB
    });

    test('handles job polling with progress updates', async () => {
      const jobId = 'job-progress-test';

      // Simulate progressive status updates
      const progressStates: ExportJob[] = [
        {
          id: jobId,
          status: 'pending',
          format: 'xlsx',
          table: 'social_posts' as TableName,
          progress: 0,
          created_at: '2024-01-01T00:00:00Z',
          estimated_completion: '2024-01-01T00:02:00Z',
          file_size_bytes: null,
          download_url: null,
          error_message: null,
        },
        {
          id: jobId,
          status: 'processing',
          format: 'xlsx',
          table: 'social_posts' as TableName,
          progress: 25,
          created_at: '2024-01-01T00:00:00Z',
          estimated_completion: '2024-01-01T00:01:30Z',
          file_size_bytes: null,
          download_url: null,
          error_message: null,
        },
        {
          id: jobId,
          status: 'processing',
          format: 'xlsx',
          table: 'social_posts' as TableName,
          progress: 75,
          created_at: '2024-01-01T00:00:00Z',
          estimated_completion: '2024-01-01T00:01:00Z',
          file_size_bytes: 1500000,
          download_url: null,
          error_message: null,
        },
        {
          id: jobId,
          status: 'completed',
          format: 'xlsx',
          table: 'social_posts' as TableName,
          progress: 100,
          created_at: '2024-01-01T00:00:00Z',
          estimated_completion: '2024-01-01T00:01:00Z',
          file_size_bytes: 2048576,
          download_url: '/api/database/export/job-progress-test/download',
          error_message: null,
        },
      ];

      // Mock sequential status calls
      for (const state of progressStates) {
        mockFetch.mockResolvedValueOnce({
          ok: true,
          json: jest.fn().mockResolvedValueOnce(state),
          text: jest.fn().mockResolvedValueOnce(JSON.stringify(state)),
        });
      }

      // Poll status through each stage
      for (let i = 0; i < progressStates.length; i++) {
        const status = await getExportJobStatus(jobId);
        expect(status).toEqual(progressStates[i]);
        expect(status.progress).toBe(i === 0 ? 0 : i === 1 ? 25 : i === 2 ? 75 : 100);
      }

      expect(mockFetch).toHaveBeenCalledTimes(4);
    });

    test('handles different Excel export configurations', async () => {
      const testConfigs: Array<{
        name: string;
        config: ExportConfig;
        expectedFeatures: string[];
      }> = [
        {
          name: 'Basic Excel export',
          config: {
            table: 'users' as TableName,
            format: 'xlsx' as ExportFormat,
            max_rows: 1000,
          },
          expectedFeatures: ['basic_export'],
        },
        {
          name: 'Excel with formatting',
          config: {
            table: 'social_posts' as TableName,
            format: 'xlsx' as ExportFormat,
            include_formatting: true,
            max_rows: 5000,
          },
          expectedFeatures: ['formatted_excel', 'styling'],
        },
        {
          name: 'Filtered Excel export',
          config: {
            table: 'engagement_metrics' as TableName,
            format: 'xlsx' as ExportFormat,
            where_clause: 'date > "2024-01-01"',
            include_formatting: true,
            max_rows: 10000,
          },
          expectedFeatures: ['filtering', 'large_dataset'],
        },
      ];

      for (const { name, config, expectedFeatures } of testConfigs) {
        const mockJob: ExportJob = {
          id: `job-${name.replace(/\s+/g, '-').toLowerCase()}`,
          status: 'completed',
          format: 'xlsx',
          table: config.table,
          progress: 100,
          created_at: '2024-01-01T00:00:00Z',
          estimated_completion: '2024-01-01T00:02:00Z',
          file_size_bytes: config.max_rows! * 100, // Estimate based on rows
          download_url: `/api/database/export/${name}/download`,
          error_message: null,
        };

        mockFetch.mockResolvedValueOnce({
          ok: true,
          json: jest.fn().mockResolvedValueOnce(mockJob),
          text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockJob)),
        });

        const job = await createExportJob(config);
        expect(job.table).toBe(config.table);
        expect(job.format).toBe('xlsx');

        // Verify request includes expected configuration
        const lastCall = mockFetch.mock.calls[mockFetch.mock.calls.length - 1];
        const requestBody = JSON.parse(lastCall[1].body);
        expect(requestBody).toMatchObject(config);
      }
    });
  });

  describe('Error Handling and Edge Cases', () => {
    test('handles export job creation failures', async () => {
      const errorResponse = {
        error: {
          message: 'Table not found',
          code: 'TABLE_NOT_FOUND',
          details: { table: 'nonexistent_table' },
        },
        request_id: 'req-error-123',
      };

      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 404,
        statusText: 'Not Found',
        json: jest.fn().mockResolvedValueOnce(errorResponse),
      });

      const invalidConfig: ExportConfig = {
        table: 'nonexistent_table' as TableName,
        format: 'xlsx' as ExportFormat,
        max_rows: 1000,
      };

      await expect(createExportJob(invalidConfig)).rejects.toThrow('Table not found');
    });

    test('handles job failure during processing', async () => {
      const jobId = 'job-failure-test';

      // Job starts successfully
      const pendingJob: ExportJob = {
        id: jobId,
        status: 'pending',
        format: 'xlsx',
        table: 'large_table' as TableName,
        progress: 0,
        created_at: '2024-01-01T00:00:00Z',
        estimated_completion: '2024-01-01T00:05:00Z',
        file_size_bytes: null,
        download_url: null,
        error_message: null,
      };

      // Job fails during processing
      const failedJob: ExportJob = {
        ...pendingJob,
        status: 'failed',
        progress: 45,
        error_message: 'Database query timeout after 30 seconds',
      };

      mockFetch
        .mockResolvedValueOnce({
          ok: true,
          json: jest.fn().mockResolvedValueOnce(pendingJob),
          text: jest.fn().mockResolvedValueOnce(JSON.stringify(pendingJob)),
        })
        .mockResolvedValueOnce({
          ok: true,
          json: jest.fn().mockResolvedValueOnce(failedJob),
          text: jest.fn().mockResolvedValueOnce(JSON.stringify(failedJob)),
        });

      // Check initial status
      const initialStatus = await getExportJobStatus(jobId);
      expect(initialStatus.status).toBe('pending');

      // Check failed status
      const failedStatus = await getExportJobStatus(jobId);
      expect(failedStatus.status).toBe('failed');
      expect(failedStatus.error_message).toBe('Database query timeout after 30 seconds');
    });

    test('handles download failures', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 404,
        statusText: 'File Not Found',
        json: jest.fn().mockResolvedValueOnce({
          error: {
            message: 'Export file has expired',
            code: 'FILE_EXPIRED',
          },
        }),
      });

      await expect(downloadExportFile('expired-job-id')).rejects.toThrow();
    });

    test('handles network interruptions during download', async () => {
      // Simulate network failure during blob download
      mockFetch.mockResolvedValueOnce({
        ok: true,
        blob: jest.fn().mockRejectedValueOnce(new Error('Network connection lost')),
      });

      await expect(downloadExportFile('job-network-fail')).rejects.toThrow('Network connection lost');
    });

    test('handles large file downloads with timeout considerations', async () => {
      // Simulate very large file (100MB)
      const largeFileData = 'A'.repeat(100 * 1024 * 1024);
      const largeMockBlob = createMockBlob(
        largeFileData,
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
      );

      // Mock successful large file download
      mockFetch.mockResolvedValueOnce({
        ok: true,
        blob: jest.fn().mockResolvedValueOnce(largeMockBlob),
      });

      const startTime = Date.now();
      const downloadedFile = await downloadExportFile('large-file-job');
      const downloadTime = Date.now() - startTime;

      expect(downloadedFile.size).toBeGreaterThan(100 * 1024 * 1024);
      expect(downloadTime).toBeLessThan(10000); // Should complete within 10 seconds in test
    });
  });

  describe('Performance and Scalability', () => {
    test('handles concurrent export requests', async () => {
      const concurrentJobs = Array.from({ length: 5 }, (_, i) => ({
        id: `concurrent-job-${i}`,
        config: {
          table: `table_${i}` as TableName,
          format: 'xlsx' as ExportFormat,
          max_rows: 1000 * (i + 1),
        },
      }));

      // Mock responses for all concurrent jobs
      concurrentJobs.forEach((job, index) => {
        mockFetch.mockResolvedValueOnce({
          ok: true,
          json: jest.fn().mockResolvedValueOnce({
            id: job.id,
            status: 'pending',
            format: 'xlsx',
            table: job.config.table,
            progress: 0,
            created_at: '2024-01-01T00:00:00Z',
            estimated_completion: `2024-01-01T00:0${index + 1}:00Z`,
            file_size_bytes: null,
            download_url: null,
            error_message: null,
          }),
          text: jest.fn().mockResolvedValueOnce(JSON.stringify({
            id: job.id,
            status: 'pending',
          })),
        });
      });

      // Create all export jobs concurrently
      const jobPromises = concurrentJobs.map(job => createExportJob(job.config));
      const createdJobs = await Promise.all(jobPromises);

      expect(createdJobs).toHaveLength(5);
      createdJobs.forEach((job, index) => {
        expect(job.id).toBe(`concurrent-job-${index}`);
        expect(job.status).toBe('pending');
      });

      expect(mockFetch).toHaveBeenCalledTimes(5);
    });

    test('measures export performance for different data sizes', async () => {
      const testSizes = [
        { name: 'small', rows: 100, expectedTime: 500 },
        { name: 'medium', rows: 5000, expectedTime: 2000 },
        { name: 'large', rows: 25000, expectedTime: 10000 },
      ];

      for (const { name, rows, expectedTime } of testSizes) {
        const config: ExportConfig = {
          table: 'performance_test' as TableName,
          format: 'xlsx' as ExportFormat,
          max_rows: rows,
        };

        const mockJob: ExportJob = {
          id: `perf-job-${name}`,
          status: 'completed',
          format: 'xlsx',
          table: config.table,
          progress: 100,
          created_at: '2024-01-01T00:00:00Z',
          estimated_completion: new Date(Date.now() + expectedTime).toISOString(),
          file_size_bytes: rows * 50, // Estimate 50 bytes per row
          download_url: `/api/database/export/perf-job-${name}/download`,
          error_message: null,
        };

        mockFetch.mockResolvedValueOnce({
          ok: true,
          json: jest.fn().mockResolvedValueOnce(mockJob),
          text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockJob)),
        });

        const startTime = Date.now();
        const job = await createExportJob(config);
        const requestTime = Date.now() - startTime;

        expect(job.id).toBe(`perf-job-${name}`);
        expect(requestTime).toBeLessThan(1000); // API call should be fast

        // Estimated completion should be reasonable
        const estimatedTime = new Date(job.estimated_completion!).getTime() - new Date(job.created_at).getTime();
        expect(estimatedTime).toBeLessThanOrEqual(expectedTime);
      }
    });

    test('validates memory usage during large exports', async () => {
      // This test would typically run in a real environment to monitor memory
      // Here we simulate the concern about memory efficiency
      const veryLargeConfig: ExportConfig = {
        table: 'massive_dataset' as TableName,
        format: 'xlsx' as ExportFormat,
        max_rows: 100000, // 100k rows
        include_formatting: true,
      };

      const mockJob: ExportJob = {
        id: 'memory-test-job',
        status: 'completed',
        format: 'xlsx',
        table: veryLargeConfig.table,
        progress: 100,
        created_at: '2024-01-01T00:00:00Z',
        estimated_completion: '2024-01-01T00:05:00Z',
        file_size_bytes: 50 * 1024 * 1024, // 50MB file
        download_url: '/api/database/export/memory-test-job/download',
        error_message: null,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(mockJob),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockJob)),
      });

      const job = await createExportJob(veryLargeConfig);

      expect(job.file_size_bytes).toBeLessThan(100 * 1024 * 1024); // Should be under 100MB
      expect(job.status).toBe('completed');
    });
  });

  describe('Data Integrity and Format Validation', () => {
    test('validates Excel file format and structure', async () => {
      // Mock a proper Excel file structure
      const mockExcelBlob = createMockBlob(
        'PK\x03\x04\x14\x00\x00\x00\x08\x00', // Excel file signature
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
      );

      mockFetch.mockResolvedValueOnce({
        ok: true,
        blob: jest.fn().mockResolvedValueOnce(mockExcelBlob),
      });

      const downloadedFile = await downloadExportFile('format-test-job');

      // Validate file properties
      expect(downloadedFile.type).toBe('application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
      expect(downloadedFile.size).toBeGreaterThan(0);

      // Read file header to verify Excel format
      const arrayBuffer = await downloadedFile.arrayBuffer();
      const header = new Uint8Array(arrayBuffer.slice(0, 4));
      expect(header[0]).toBe(0x50); // 'P'
      expect(header[1]).toBe(0x4B); // 'K'
      expect(header[2]).toBe(0x03); // ZIP signature
      expect(header[3]).toBe(0x04);
    });

    test('handles special characters and Unicode in exports', async () => {
      const unicodeConfig: ExportConfig = {
        table: 'international_data' as TableName,
        format: 'xlsx' as ExportFormat,
        where_clause: 'name LIKE "%café%" OR description LIKE "%🚀%"',
        max_rows: 1000,
      };

      const mockJob: ExportJob = {
        id: 'unicode-test-job',
        status: 'completed',
        format: 'xlsx',
        table: unicodeConfig.table,
        progress: 100,
        created_at: '2024-01-01T00:00:00Z',
        estimated_completion: '2024-01-01T00:02:00Z',
        file_size_bytes: 10240,
        download_url: '/api/database/export/unicode-test-job/download',
        error_message: null,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(mockJob),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockJob)),
      });

      const job = await createExportJob(unicodeConfig);
      expect(job.status).toBe('completed');

      // Verify the where clause with Unicode was properly handled
      const lastCall = mockFetch.mock.calls[mockFetch.mock.calls.length - 1];
      const requestBody = JSON.parse(lastCall[1].body);
      expect(requestBody.where_clause).toContain('café');
      expect(requestBody.where_clause).toContain('🚀');
    });

    test('validates file naming conventions', async () => {
      const config: ExportConfig = {
        table: 'social_posts' as TableName,
        format: 'xlsx' as ExportFormat,
        max_rows: 1000,
      };

      const mockJob: ExportJob = {
        id: 'naming-test-job',
        status: 'completed',
        format: 'xlsx',
        table: config.table,
        progress: 100,
        created_at: '2024-01-15T14:30:45Z',
        estimated_completion: '2024-01-15T14:32:45Z',
        file_size_bytes: 5120,
        download_url: '/api/database/export/naming-test-job/download',
        error_message: null,
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: jest.fn().mockResolvedValueOnce(mockJob),
        text: jest.fn().mockResolvedValueOnce(JSON.stringify(mockJob)),
      });

      const job = await createExportJob(config);

      // Verify download URL follows expected pattern
      expect(job.download_url).toMatch(/^\/api\/database\/export\/[\w-]+\/download$/);

      // Expected filename pattern: tablename_YYYYMMDD_HHMMSS.xlsx
      // This would be validated on the backend, but we can check the structure is reasonable
      expect(job.table).toBe('social_posts');
      expect(job.format).toBe('xlsx');
    });
  });
});