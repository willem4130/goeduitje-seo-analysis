/**
 * ExportDropdown Component
 *
 * Standalone dropdown interface for exporting table data in multiple formats.
 * Features real-time progress tracking and automatic download initiation.
 *
 * Supported export formats:
 * - CSV: For data analysis and Excel import
 * - JSON: For API consumption and data exchange
 * - XLSX: For advanced Excel analysis with formatting
 * - SQL: For database migration and backup
 */

'use client';

import React, { useState } from 'react';
import {
  TableName,
  ExportFormat,
} from '../types/database';
import {
  createExportConfig,
} from '../utils/database-utils';
import { useExportJob } from '../hooks/use-database';

// ===== COMPONENT INTERFACES =====

interface ExportDropdownProps {
  tableName: TableName;
  className?: string;
  onExportStart?: () => void;
  onExportComplete?: (downloadUrl: string) => void;
  onExportError?: (error: Error) => void;
  disabled?: boolean;
  showProgress?: boolean;
  maxRows?: number;
}

// ===== MAIN COMPONENT =====

export const ExportDropdown: React.FC<ExportDropdownProps> = ({
  tableName,
  className = '',
  onExportStart,
  onExportComplete,
  onExportError,
  disabled = false,
  showProgress = true,
  maxRows = 10000,
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const { createExport, jobStatus, isCreating, downloadUrl, error } = useExportJob();

  // Handle export initiation for a specific format
  const handleExport = async (format: ExportFormat) => {
    try {
      onExportStart?.();

      // Create type-safe export configuration with sensible defaults
      const config = createExportConfig({
        table: tableName,
        format,
        includeHeaders: true, // Always include headers for data context
        maxRows, // Configurable limit for performance and security
      });

      await createExport(config);
      setIsOpen(false); // Close dropdown after initiating export
    } catch (exportError) {
      const error = exportError instanceof Error ? exportError : new Error('Export failed');
      onExportError?.(error);
    }
  };

  // Handle successful download
  React.useEffect(() => {
    if (downloadUrl) {
      onExportComplete?.(downloadUrl);
    }
  }, [downloadUrl, onExportComplete]);

  // Handle export errors
  React.useEffect(() => {
    if (error) {
      onExportError?.(error);
    }
  }, [error, onExportError]);

  return (
    <div className={`export-dropdown relative ${className}`}>
      {/* Main export trigger button with loading state */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={`
          export-trigger flex items-center space-x-2 px-4 py-2 rounded-lg
          bg-blue-600 hover:bg-blue-700 text-white font-medium
          transition-colors duration-200 disabled:opacity-50 disabled:cursor-not-allowed
          ${isCreating ? 'animate-pulse' : ''}
        `}
        disabled={disabled || isCreating}
        aria-expanded={isOpen}
        aria-haspopup="menu"
      >
        <span>{isCreating ? '⏳' : '📥'}</span>
        <span>Export</span>
        {!isCreating && (
          <svg
            className={`w-4 h-4 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        )}
      </button>

      {/* Export format selection menu */}
      {isOpen && !isCreating && (
        <div
          className="export-menu absolute top-full left-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-2 z-50"
          role="menu"
        >
          <button
            onClick={() => handleExport('csv')}
            className="export-option w-full text-left px-4 py-2 hover:bg-gray-50 flex items-center space-x-2"
            role="menuitem"
            title="Export as CSV for spreadsheet analysis"
          >
            <span>📊</span>
            <span>CSV</span>
          </button>
          <button
            onClick={() => handleExport('json')}
            className="export-option w-full text-left px-4 py-2 hover:bg-gray-50 flex items-center space-x-2"
            role="menuitem"
            title="Export as JSON for API integration"
          >
            <span>📄</span>
            <span>JSON</span>
          </button>
          <button
            onClick={() => handleExport('xlsx')}
            className="export-option w-full text-left px-4 py-2 hover:bg-gray-50 flex items-center space-x-2"
            role="menuitem"
            title="Export as Excel with formatting and charts"
          >
            <span>📈</span>
            <span>Excel</span>
          </button>
          <button
            onClick={() => handleExport('sql')}
            className="export-option w-full text-left px-4 py-2 hover:bg-gray-50 flex items-center space-x-2"
            role="menuitem"
            title="Export as SQL for database operations"
          >
            <span>🗄️</span>
            <span>SQL</span>
          </button>
        </div>
      )}

      {/* Progress indicator */}
      {showProgress && isCreating && (
        <div className="export-progress mt-2 p-2 bg-blue-50 rounded border text-sm text-blue-700">
          <div className="flex items-center space-x-2">
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
            <span>Creating export...</span>
          </div>
          {jobStatus && (
            <div className="mt-1 text-xs text-blue-600">
              Status: {jobStatus.status}
            </div>
          )}
        </div>
      )}

      {/* Download link appears when export is complete */}
      {downloadUrl && (
        <div className="export-ready mt-2 p-2 bg-green-50 rounded border">
          <a
            href={downloadUrl}
            download
            className="download-link flex items-center space-x-2 text-green-700 hover:text-green-800 font-medium"
            title="Click to download your exported data"
          >
            <span>💾</span>
            <span>Download Ready</span>
          </a>
        </div>
      )}

      {/* Error display */}
      {error && (
        <div className="export-error mt-2 p-2 bg-red-50 rounded border text-sm text-red-700">
          <div className="flex items-center space-x-2">
            <span>❌</span>
            <span>Export failed: {error.message}</span>
          </div>
        </div>
      )}
    </div>
  );
};

// ===== EXPORT VARIANTS =====

/**
 * Quick CSV export button
 */
export const CsvExportButton: React.FC<{
  tableName: TableName;
  className?: string;
  onComplete?: (url: string) => void;
}> = ({ tableName, className, onComplete }) => (
  <ExportDropdown
    tableName={tableName}
    className={className}
    onExportComplete={onComplete}
    maxRows={50000} // Higher limit for CSV
  />
);

/**
 * Excel-focused export button
 */
export const ExcelExportButton: React.FC<{
  tableName: TableName;
  className?: string;
  onComplete?: (url: string) => void;
}> = ({ tableName, className, onComplete }) => {
  const [isExporting, setIsExporting] = useState(false);
  const { createExport, downloadUrl, isCreating, error } = useExportJob();

  const handleExcelExport = async () => {
    setIsExporting(true);
    try {
      const config = createExportConfig({
        table: tableName,
        format: 'xlsx',
        includeHeaders: true,
        maxRows: 25000,
      });
      await createExport(config);
    } catch (err) {
      console.error('Excel export failed:', err);
    } finally {
      setIsExporting(false);
    }
  };

  React.useEffect(() => {
    if (downloadUrl) {
      onComplete?.(downloadUrl);
    }
  }, [downloadUrl, onComplete]);

  return (
    <button
      onClick={handleExcelExport}
      disabled={isExporting || isCreating}
      className={`
        flex items-center space-x-2 px-4 py-2 rounded-lg
        bg-green-600 hover:bg-green-700 text-white font-medium
        transition-colors duration-200 disabled:opacity-50 disabled:cursor-not-allowed
        ${className}
      `}
    >
      <span>{isExporting || isCreating ? '⏳' : '📈'}</span>
      <span>Export to Excel</span>
    </button>
  );
};

export default ExportDropdown;