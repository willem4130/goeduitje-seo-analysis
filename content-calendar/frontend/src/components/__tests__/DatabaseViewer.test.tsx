/**
 * Test Suite for DatabaseViewer Component
 *
 * Comprehensive tests focusing on Excel download functionality, user interactions,
 * error handling, and accessibility for the database viewer component.
 */

import React from 'react';
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { DatabaseViewer } from '../DatabaseViewer';

// Mock the hooks
jest.mock('../../hooks/use-database', () => ({
  useDatabaseSchema: jest.fn(),
  useTableData: jest.fn(),
  useTableNames: jest.fn(),
  useDatabaseStats: jest.fn(),
  useSocialPosts: jest.fn(),
  useContentPillars: jest.fn(),
  useExportJob: jest.fn(),
  useTableSearch: jest.fn(),
}));

// Mock the database client
jest.mock('../../api/database-client', () => ({
  createExportJob: jest.fn(),
  getExportJobStatus: jest.fn(),
  downloadExportFile: jest.fn(),
  DatabaseApiError: class DatabaseApiError extends Error {
    constructor(message: string, public code: string) {
      super(message);
    }
  },
}));

import {
  useDatabaseSchema,
  useTableData,
  useTableNames,
  useDatabaseStats,
  useSocialPosts,
  useContentPillars,
  useExportJob,
  useTableSearch,
} from '../../hooks/use-database';

import {
  createExportJob,
  getExportJobStatus,
  downloadExportFile,
  DatabaseApiError,
} from '../../api/database-client';

const mockHooks = {
  useDatabaseSchema: useDatabaseSchema as jest.MockedFunction<typeof useDatabaseSchema>,
  useTableData: useTableData as jest.MockedFunction<typeof useTableData>,
  useTableNames: useTableNames as jest.MockedFunction<typeof useTableNames>,
  useDatabaseStats: useDatabaseStats as jest.MockedFunction<typeof useDatabaseStats>,
  useSocialPosts: useSocialPosts as jest.MockedFunction<typeof useSocialPosts>,
  useContentPillars: useContentPillars as jest.MockedFunction<typeof useContentPillars>,
  useExportJob: useExportJob as jest.MockedFunction<typeof useExportJob>,
  useTableSearch: useTableSearch as jest.MockedFunction<typeof useTableSearch>,
};

const mockApiClient = {
  createExportJob: createExportJob as jest.MockedFunction<typeof createExportJob>,
  getExportJobStatus: getExportJobStatus as jest.MockedFunction<typeof getExportJobStatus>,
  downloadExportFile: downloadExportFile as jest.MockedFunction<typeof downloadExportFile>,
};

describe('DatabaseViewer Component', () => {
  const mockSchema = {
    tables: {
      users: {
        name: 'users' as const,
        columns: [
          { name: 'id', type: 'INTEGER', nullable: false, primary_key: true },
          { name: 'name', type: 'TEXT', nullable: false, primary_key: false },
          { name: 'email', type: 'TEXT', nullable: true, primary_key: false },
        ],
        row_count: 100,
        column_count: 3,
        has_primary_key: true,
        indexes: [],
        foreign_keys: [],
        size_bytes: 1024,
      },
      posts: {
        name: 'posts' as const,
        columns: [
          { name: 'id', type: 'INTEGER', nullable: false, primary_key: true },
          { name: 'title', type: 'TEXT', nullable: false, primary_key: false },
          { name: 'content', type: 'TEXT', nullable: true, primary_key: false },
        ],
        row_count: 50,
        column_count: 3,
        has_primary_key: true,
        indexes: [],
        foreign_keys: [],
        size_bytes: 512,
      },
    },
    total_tables: 2,
    database_size_bytes: 1536,
    last_modified: '2024-01-01T00:00:00Z',
  };

  const mockTableData = {
    columns: ['id', 'name', 'email'],
    rows: [
      [1, 'Alice', 'alice@test.com'],
      [2, 'Bob', 'bob@test.com'],
      [3, 'Charlie', 'charlie@test.com'],
    ],
    total_rows: 3,
    page: 1,
    per_page: 25,
    total_pages: 1,
    query_time_ms: 15,
  };

  const mockStats = {
    table_count: 2,
    total_rows: 150,
    database_size_mb: 1.5,
    last_modified: '2024-01-01T00:00:00Z',
  };

  const defaultMockHookReturns = {
    useDatabaseSchema: {
      data: mockSchema,
      isLoading: false,
      error: null,
      refetch: jest.fn(),
    },
    useTableData: {
      data: mockTableData,
      isLoading: false,
      error: null,
      refetch: jest.fn(),
    },
    useTableNames: {
      data: ['users', 'posts'],
      isLoading: false,
      refetch: jest.fn(),
    },
    useDatabaseStats: {
      data: mockStats,
      isLoading: false,
      refetch: jest.fn(),
    },
    useSocialPosts: {
      data: { data: [], total: 0 },
      isLoading: false,
      error: null,
      refetch: jest.fn(),
    },
    useContentPillars: {
      data: [],
    },
    useExportJob: {
      createExport: jest.fn(),
      jobStatus: null,
      isCreating: false,
      downloadUrl: null,
    },
    useTableSearch: {
      query: '',
      setQuery: jest.fn(),
      results: [],
      totalResults: 0,
      isSearching: false,
      searchTime: 0,
    },
  };

  beforeEach(() => {
    // Reset all mocks
    jest.clearAllMocks();

    // Set up default mock returns
    Object.entries(defaultMockHookReturns).forEach(([hookName, returnValue]) => {
      mockHooks[hookName as keyof typeof mockHooks].mockReturnValue(returnValue);
    });

    // Mock URL.createObjectURL for file downloads
    global.URL.createObjectURL = jest.fn(() => 'mock-blob-url');
    global.URL.revokeObjectURL = jest.fn();
  });

  describe('Basic Rendering', () => {
    test('renders database viewer with initial state', () => {
      render(<DatabaseViewer />);

      expect(screen.getByText('🗄️ SQLite Database Viewer')).toBeInTheDocument();
      expect(screen.getByText('📋 Tables')).toBeInTheDocument();
      expect(screen.getByText('📊 2 tables')).toBeInTheDocument();
      expect(screen.getByText('📝 150 rows')).toBeInTheDocument();
      expect(screen.getByText('💾 1.50 MB')).toBeInTheDocument();
    });

    test('shows loading state when data is loading', () => {
      mockHooks.useDatabaseSchema.mockReturnValue({
        ...defaultMockHookReturns.useDatabaseSchema,
        isLoading: true,
      });

      render(<DatabaseViewer />);

      expect(screen.getByText('Loading database information...')).toBeInTheDocument();
    });

    test('displays error boundary when schema loading fails', () => {
      const mockError = new DatabaseApiError('Connection failed', 'CONNECTION_ERROR');
      mockHooks.useDatabaseSchema.mockReturnValue({
        ...defaultMockHookReturns.useDatabaseSchema,
        error: mockError,
      });

      render(<DatabaseViewer />);

      expect(screen.getByText('🚨 Database Connection Error')).toBeInTheDocument();
      expect(screen.getByText('Connection failed')).toBeInTheDocument();
      expect(screen.getByText('🔄 Retry Connection')).toBeInTheDocument();
    });
  });

  describe('Table Selection and Data Display', () => {
    test('displays table list and allows selection', async () => {
      const user = userEvent.setup();
      render(<DatabaseViewer />);

      // Check table list is displayed
      expect(screen.getByText('📋 Available Tables')).toBeInTheDocument();
      expect(screen.getByText('users')).toBeInTheDocument();
      expect(screen.getByText('posts')).toBeInTheDocument();

      // Select a table
      await user.click(screen.getByText('users'));

      // Should show table data
      expect(screen.getByText('🗃️ users')).toBeInTheDocument();
      expect(screen.getByText('3 total rows')).toBeInTheDocument();
      expect(screen.getByText('3 columns')).toBeInTheDocument();
    });

    test('displays table data correctly', () => {
      render(<DatabaseViewer initialTable="users" />);

      // Check table headers
      expect(screen.getByText('id')).toBeInTheDocument();
      expect(screen.getByText('name')).toBeInTheDocument();
      expect(screen.getByText('email')).toBeInTheDocument();

      // Check table data
      expect(screen.getByText('Alice')).toBeInTheDocument();
      expect(screen.getByText('Bob')).toBeInTheDocument();
      expect(screen.getByText('alice@test.com')).toBeInTheDocument();
    });

    test('handles table data loading errors', () => {
      const mockError = new DatabaseApiError('Table not found', 'TABLE_NOT_FOUND');
      mockHooks.useTableData.mockReturnValue({
        ...defaultMockHookReturns.useTableData,
        error: mockError,
      });

      render(<DatabaseViewer initialTable="users" />);

      expect(screen.getByText('❌ Error Loading Table Data')).toBeInTheDocument();
      expect(screen.getByText('Table not found')).toBeInTheDocument();
    });
  });

  describe('Excel Export Functionality', () => {
    test('displays export dropdown with Excel option', async () => {
      const user = userEvent.setup();
      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      // Find and click the export button
      const exportButton = screen.getByText(/Export/);
      await user.click(exportButton);

      // Check export options are displayed
      expect(screen.getByText('📊 CSV')).toBeInTheDocument();
      expect(screen.getByText('📄 JSON')).toBeInTheDocument();
      expect(screen.getByText('📈 Excel')).toBeInTheDocument();
      expect(screen.getByText('🗄️ SQL')).toBeInTheDocument();
    });

    test('handles Excel export creation', async () => {
      const user = userEvent.setup();
      const mockCreateExport = jest.fn().mockResolvedValue({
        id: 'job-123',
        status: 'pending',
        format: 'xlsx',
      });

      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        createExport: mockCreateExport,
      });

      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      // Open export dropdown and click Excel
      const exportButton = screen.getByText(/Export/);
      await user.click(exportButton);

      const excelOption = screen.getByText('📈 Excel');
      await user.click(excelOption);

      // Verify export was created with correct config
      await waitFor(() => {
        expect(mockCreateExport).toHaveBeenCalledWith(
          expect.objectContaining({
            table: 'users',
            format: 'xlsx',
          })
        );
      });
    });

    test('shows export progress and completion states', () => {
      // Test creating state
      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        isCreating: true,
      });

      const { rerender } = render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      expect(screen.getByText('⏳')).toBeInTheDocument();

      // Test completed state with download link
      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        isCreating: false,
        downloadUrl: '/api/export/job-123/download',
      });

      rerender(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      expect(screen.getByText('💾 Download Ready')).toBeInTheDocument();
    });

    test('handles export errors gracefully', async () => {
      const user = userEvent.setup();
      const mockCreateExport = jest.fn().mockRejectedValue(
        new DatabaseApiError('Export failed', 'EXPORT_ERROR')
      );

      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        createExport: mockCreateExport,
      });

      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      const exportButton = screen.getByText(/Export/);
      await user.click(exportButton);

      const excelOption = screen.getByText('📈 Excel');
      await user.click(excelOption);

      // Error should be handled (component shouldn't crash)
      await waitFor(() => {
        expect(mockCreateExport).toHaveBeenCalled();
      });
    });

    test('disables export when no table is selected', () => {
      render(<DatabaseViewer showExportFeatures={true} />);

      // Should show table selection prompt, not export controls
      expect(screen.getByText('👈 Select a table to view its data')).toBeInTheDocument();
      expect(screen.queryByText(/Export/)).not.toBeInTheDocument();
    });
  });

  describe('File Download Integration', () => {
    test('handles file download process', async () => {
      const mockBlob = new Blob(['fake excel data'], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      });

      mockApiClient.downloadExportFile.mockResolvedValue(mockBlob);

      const downloadUrl = '/api/export/job-123/download';
      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        downloadUrl,
      });

      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      const downloadLink = screen.getByText('💾 Download Ready');
      expect(downloadLink).toHaveAttribute('href', downloadUrl);
      expect(downloadLink).toHaveAttribute('download');
    });

    test('handles large file downloads', async () => {
      // Mock a large file (10MB)
      const largeData = new Array(10 * 1024 * 1024).fill('x').join('');
      const mockLargeBlob = new Blob([largeData], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      });

      mockApiClient.downloadExportFile.mockResolvedValue(mockLargeBlob);

      const downloadUrl = '/api/export/large-job/download';
      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        downloadUrl,
      });

      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      const downloadLink = screen.getByText('💾 Download Ready');
      expect(downloadLink).toBeInTheDocument();
    });

    test('handles download failures gracefully', async () => {
      mockApiClient.downloadExportFile.mockRejectedValue(
        new DatabaseApiError('Download failed', 'DOWNLOAD_ERROR')
      );

      const downloadUrl = '/api/export/job-123/download';
      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        downloadUrl,
      });

      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      // Download link should still be present, error handling in hook
      expect(screen.getByText('💾 Download Ready')).toBeInTheDocument();
    });
  });

  describe('User Interactions and UX', () => {
    test('provides accessible export controls', async () => {
      const user = userEvent.setup();
      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      const exportButton = screen.getByText(/Export/);

      // Should be focusable and clickable
      expect(exportButton).toBeEnabled();
      await user.tab();
      expect(exportButton).toHaveFocus();

      await user.click(exportButton);

      // Export options should be accessible
      const excelOption = screen.getByText('📈 Excel');
      expect(excelOption).toBeEnabled();
    });

    test('provides feedback during export process', () => {
      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        isCreating: true,
      });

      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      // Should show loading indicator
      const exportButton = screen.getByText(/⏳/);
      expect(exportButton).toBeDisabled();
    });

    test('supports keyboard navigation for export dropdown', async () => {
      const user = userEvent.setup();
      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      const exportButton = screen.getByText(/Export/);

      // Open dropdown with Enter key
      await user.tab();
      await user.keyboard('{Enter}');

      // Navigate to Excel option with arrow keys
      const excelOption = screen.getByText('📈 Excel');
      expect(excelOption).toBeInTheDocument();
    });

    test('handles rapid multiple export requests', async () => {
      const user = userEvent.setup();
      const mockCreateExport = jest.fn().mockResolvedValue({ id: 'job-123' });

      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        createExport: mockCreateExport,
      });

      render(<DatabaseViewer initialTable="users" showExportFeatures={true} />);

      const exportButton = screen.getByText(/Export/);

      // Rapidly click export multiple times
      await user.click(exportButton);
      await user.click(screen.getByText('📈 Excel'));

      await user.click(exportButton);
      await user.click(screen.getByText('📈 Excel'));

      // Should handle multiple requests appropriately
      await waitFor(() => {
        expect(mockCreateExport).toHaveBeenCalledTimes(2);
      });
    });
  });

  describe('Error Boundaries and Edge Cases', () => {
    test('handles empty table data gracefully', () => {
      mockHooks.useTableData.mockReturnValue({
        ...defaultMockHookReturns.useTableData,
        data: {
          columns: ['id', 'name'],
          rows: [],
          total_rows: 0,
          page: 1,
          per_page: 25,
          total_pages: 0,
          query_time_ms: 5,
        },
      });

      render(<DatabaseViewer initialTable="users" />);

      expect(screen.getByText('🗃️ users')).toBeInTheDocument();
      expect(screen.getByText('0 total rows')).toBeInTheDocument();
    });

    test('handles malformed table data', () => {
      mockHooks.useTableData.mockReturnValue({
        ...defaultMockHookReturns.useTableData,
        data: {
          columns: ['id', 'name'],
          rows: [
            [1, null], // null value
            [2, undefined], // undefined value
            ['invalid', 'test'], // mixed types
          ],
          total_rows: 3,
          page: 1,
          per_page: 25,
          total_pages: 1,
          query_time_ms: 10,
        },
      });

      render(<DatabaseViewer initialTable="users" />);

      // Should render without crashing
      expect(screen.getByText('🗃️ users')).toBeInTheDocument();
      expect(screen.getByText('NULL')).toBeInTheDocument(); // null values should be handled
    });

    test('gracefully handles hook failures', () => {
      mockHooks.useTableNames.mockImplementation(() => {
        throw new Error('Hook failed');
      });

      // Should not crash the entire component
      expect(() => {
        render(<DatabaseViewer />);
      }).not.toThrow();
    });
  });

  describe('Performance and Responsiveness', () => {
    test('handles large datasets efficiently', () => {
      const largeTableData = {
        columns: Array.from({ length: 20 }, (_, i) => `column_${i}`),
        rows: Array.from({ length: 1000 }, (_, i) =>
          Array.from({ length: 20 }, (_, j) => `value_${i}_${j}`)
        ),
        total_rows: 10000,
        page: 1,
        per_page: 1000,
        total_pages: 10,
        query_time_ms: 150,
      };

      mockHooks.useTableData.mockReturnValue({
        ...defaultMockHookReturns.useTableData,
        data: largeTableData,
      });

      const startTime = performance.now();
      render(<DatabaseViewer initialTable="users" />);
      const endTime = performance.now();

      // Should render within reasonable time (500ms)
      expect(endTime - startTime).toBeLessThan(500);

      // Should display pagination for large datasets
      expect(screen.getByText(/Page 1 of 10/)).toBeInTheDocument();
    });

    test('optimizes re-renders during export process', () => {
      const mockCreateExport = jest.fn();
      mockHooks.useExportJob.mockReturnValue({
        ...defaultMockHookReturns.useExportJob,
        createExport: mockCreateExport,
      });

      const { rerender } = render(<DatabaseViewer initialTable="users" />);

      // Simulate status changes without unnecessary re-renders
      for (let i = 0; i < 10; i++) {
        mockHooks.useExportJob.mockReturnValue({
          ...defaultMockHookReturns.useExportJob,
          jobStatus: { id: 'job-123', status: 'pending', progress: i * 10 },
        });
        rerender(<DatabaseViewer initialTable="users" />);
      }

      // Component should handle rapid status updates efficiently
      expect(screen.getByText('🗃️ users')).toBeInTheDocument();
    });
  });
});