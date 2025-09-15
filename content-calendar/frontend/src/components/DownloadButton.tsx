/**
 * DownloadButton Component
 *
 * Dedicated download button for triggering file downloads with progress tracking.
 * Supports platform-specific downloads and multiple file formats.
 *
 * Features:
 * - Real-time download progress tracking
 * - Platform-specific styling and naming
 * - Error handling and retry functionality
 * - Automatic file naming based on data type and timestamp
 */

'use client';

import React, { useState, useCallback } from 'react';
import {
  TableName,
  ExportFormat,
  PlatformType,
} from '../types/database';
import {
  createExportConfig,
} from '../utils/database-utils';
import { useExportJob } from '../hooks/use-database';

// ===== COMPONENT INTERFACES =====

interface DownloadButtonProps {
  tableName: TableName;
  format: ExportFormat;
  platform?: PlatformType;
  filename?: string;
  className?: string;
  variant?: 'primary' | 'secondary' | 'platform';
  size?: 'sm' | 'md' | 'lg';
  showProgress?: boolean;
  maxRows?: number;
  disabled?: boolean;
  onDownloadStart?: () => void;
  onDownloadComplete?: (filename: string, url: string) => void;
  onDownloadError?: (error: Error) => void;
  children?: React.ReactNode;
}

interface PlatformDownloadButtonProps {
  platform: PlatformType;
  format?: ExportFormat;
  className?: string;
  onComplete?: (filename: string, url: string) => void;
}

// ===== UTILITY FUNCTIONS =====

const generateFilename = (
  tableName: TableName,
  format: ExportFormat,
  platform?: PlatformType
): string => {
  const timestamp = new Date().toISOString().slice(0, 19).replace(/[:.]/g, '-');
  const platformPrefix = platform ? `${platform}_` : '';
  const dataType = tableName.replace(/[_-]/g, '');

  return `${platformPrefix}${dataType}_${timestamp}.${format}`;
};

const getPlatformConfig = (platform: PlatformType) => {
  const configs = {
    [PlatformType.INSTAGRAM]: {
      icon: '📸',
      color: 'bg-gradient-to-r from-purple-500 to-pink-500',
      hoverColor: 'hover:from-purple-600 hover:to-pink-600',
      name: 'Instagram',
    },
    [PlatformType.LINKEDIN]: {
      icon: '💼',
      color: 'bg-blue-600',
      hoverColor: 'hover:bg-blue-700',
      name: 'LinkedIn',
    },
    [PlatformType.FACEBOOK]: {
      icon: '📘',
      color: 'bg-blue-800',
      hoverColor: 'hover:bg-blue-900',
      name: 'Facebook',
    },
  };

  return configs[platform];
};

const getFormatIcon = (format: ExportFormat): string => {
  const icons = {
    csv: '📊',
    json: '📄',
    xlsx: '📈',
    sql: '🗄️',
    pdf: '📋',
  };
  return icons[format] || '📥';
};

// ===== MAIN COMPONENT =====

export const DownloadButton: React.FC<DownloadButtonProps> = ({
  tableName,
  format,
  platform,
  filename,
  className = '',
  variant = 'primary',
  size = 'md',
  showProgress = true,
  maxRows = 10000,
  disabled = false,
  onDownloadStart,
  onDownloadComplete,
  onDownloadError,
  children,
}) => {
  const [isDownloading, setIsDownloading] = useState(false);
  const { createExport, jobStatus, isCreating, downloadUrl, error } = useExportJob();

  // Generate appropriate filename
  const generatedFilename = filename || generateFilename(tableName, format, platform);

  // Handle download initiation
  const handleDownload = useCallback(async () => {
    if (disabled || isDownloading || isCreating) return;

    setIsDownloading(true);
    onDownloadStart?.();

    try {
      const config = createExportConfig({
        table: tableName,
        format,
        includeHeaders: true,
        maxRows,
      });

      await createExport(config);
    } catch (exportError) {
      const error = exportError instanceof Error ? exportError : new Error('Download failed');
      onDownloadError?.(error);
      setIsDownloading(false);
    }
  }, [tableName, format, maxRows, disabled, isDownloading, isCreating, createExport, onDownloadStart, onDownloadError]);

  // Handle successful download
  React.useEffect(() => {
    if (downloadUrl && isDownloading) {
      onDownloadComplete?.(generatedFilename, downloadUrl);
      setIsDownloading(false);
    }
  }, [downloadUrl, isDownloading, generatedFilename, onDownloadComplete]);

  // Handle download errors
  React.useEffect(() => {
    if (error && isDownloading) {
      onDownloadError?.(error);
      setIsDownloading(false);
    }
  }, [error, isDownloading, onDownloadError]);

  // Variant styles
  const getVariantStyles = () => {
    if (variant === 'platform' && platform) {
      const config = getPlatformConfig(platform);
      return `${config.color} ${config.hoverColor} text-white`;
    }

    const variants = {
      primary: 'bg-blue-600 hover:bg-blue-700 text-white',
      secondary: 'bg-gray-600 hover:bg-gray-700 text-white',
      platform: 'bg-purple-600 hover:bg-purple-700 text-white',
    };

    return variants[variant];
  };

  // Size styles
  const getSizeStyles = () => {
    const sizes = {
      sm: 'px-3 py-1.5 text-sm',
      md: 'px-4 py-2 text-base',
      lg: 'px-6 py-3 text-lg',
    };

    return sizes[size];
  };

  const isLoading = isDownloading || isCreating;

  return (
    <div className="download-button-container">
      <button
        onClick={handleDownload}
        disabled={disabled || isLoading}
        className={`
          download-button flex items-center space-x-2 rounded-lg font-medium
          transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed
          ${getVariantStyles()} ${getSizeStyles()} ${className}
          ${isLoading ? 'animate-pulse' : ''}
        `}
        title={`Download ${tableName} as ${format.toUpperCase()}`}
      >
        <span className="download-icon">
          {isLoading ? '⏳' : getFormatIcon(format)}
        </span>

        {children || (
          <span className="download-text">
            {isLoading
              ? 'Preparing...'
              : `Download ${format.toUpperCase()}`
            }
          </span>
        )}
      </button>

      {/* Progress indicator */}
      {showProgress && isLoading && (
        <div className="download-progress mt-2 p-2 bg-blue-50 rounded border text-sm text-blue-700">
          <div className="flex items-center space-x-2">
            <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-blue-600"></div>
            <span>
              {jobStatus?.status === 'processing'
                ? 'Processing data...'
                : 'Initializing download...'
              }
            </span>
          </div>
          {jobStatus?.row_count && (
            <div className="mt-1 text-xs text-blue-600">
              Rows: {jobStatus.row_count.toLocaleString()}
            </div>
          )}
        </div>
      )}

      {/* Download ready state */}
      {downloadUrl && !isLoading && (
        <div className="download-ready mt-2">
          <a
            href={downloadUrl}
            download={generatedFilename}
            className="inline-flex items-center space-x-2 text-green-700 hover:text-green-800 font-medium"
            title="Click to download your file"
          >
            <span>💾</span>
            <span>Download {generatedFilename}</span>
          </a>
        </div>
      )}

      {/* Error display */}
      {error && (
        <div className="download-error mt-2 p-2 bg-red-50 rounded border text-sm text-red-700">
          <div className="flex items-center space-x-2">
            <span>❌</span>
            <span>Download failed: {error.message}</span>
          </div>
          <button
            onClick={handleDownload}
            className="mt-1 text-red-600 hover:text-red-800 underline text-xs"
          >
            Try again
          </button>
        </div>
      )}
    </div>
  );
};

// ===== PLATFORM-SPECIFIC VARIANTS =====

/**
 * Platform-specific download button with branding
 */
export const PlatformDownloadButton: React.FC<PlatformDownloadButtonProps> = ({
  platform,
  format = 'xlsx',
  className,
  onComplete,
}) => {
  const config = getPlatformConfig(platform);
  const tableName = `${platform}_posts` as TableName;

  return (
    <DownloadButton
      tableName={tableName}
      format={format}
      platform={platform}
      variant="platform"
      className={className}
      onDownloadComplete={onComplete}
    >
      <span>{config.icon}</span>
      <span>Download {config.name} Data</span>
    </DownloadButton>
  );
};

/**
 * Quick Excel download button
 */
export const ExcelDownloadButton: React.FC<{
  tableName: TableName;
  className?: string;
  onComplete?: (filename: string, url: string) => void;
}> = ({ tableName, className, onComplete }) => (
  <DownloadButton
    tableName={tableName}
    format="xlsx"
    variant="primary"
    className={className}
    onDownloadComplete={onComplete}
  >
    <span>📈</span>
    <span>Excel</span>
  </DownloadButton>
);

/**
 * Quick CSV download button
 */
export const CsvDownloadButton: React.FC<{
  tableName: TableName;
  className?: string;
  onComplete?: (filename: string, url: string) => void;
}> = ({ tableName, className, onComplete }) => (
  <DownloadButton
    tableName={tableName}
    format="csv"
    variant="secondary"
    className={className}
    onDownloadComplete={onComplete}
    maxRows={50000} // Higher limit for CSV
  >
    <span>📊</span>
    <span>CSV</span>
  </DownloadButton>
);

/**
 * Bulk download component for multiple platforms
 */
export const BulkDownloadButtons: React.FC<{
  platforms: ReadonlyArray<PlatformType>;
  format?: ExportFormat;
  className?: string;
  onComplete?: (platform: PlatformType, filename: string, url: string) => void;
}> = ({ platforms, format = 'xlsx', className, onComplete }) => (
  <div className={`bulk-download-buttons flex flex-wrap gap-3 ${className}`}>
    {platforms.map(platform => (
      <PlatformDownloadButton
        key={platform}
        platform={platform}
        format={format}
        onComplete={(filename, url) => onComplete?.(platform, filename, url)}
      />
    ))}
  </div>
);

export default DownloadButton;