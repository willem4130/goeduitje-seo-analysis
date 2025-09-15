'use client';

import { useState } from 'react';
import { ExportDropdown } from '@/components/ExportDropdown';

export default function ExportPage() {
  const [exportMessage, setExportMessage] = useState<string>('');

  const handleExportComplete = (downloadUrl: string) => {
    setExportMessage('Export completed successfully! Download will start automatically.');
  };

  const handleExportError = (error: Error) => {
    setExportMessage(`Export failed: ${error.message}`);
  };

  const handleExportStart = () => {
    setExportMessage('Starting export...');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Header */}
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold text-white mb-4">
              📥 Export Data
            </h1>
            <p className="text-gray-300 text-lg">
              Export your social media data in various formats for analysis and backup
            </p>
          </div>

          {/* Export Options */}
          <div className="bg-white rounded-xl shadow-lg p-8">
            <h2 className="text-2xl font-semibold text-gray-800 mb-6">Available Exports</h2>

            <div className="grid md:grid-cols-2 gap-6">
              {/* Posts Export */}
              <div className="p-6 bg-gray-50 rounded-lg">
                <h3 className="text-lg font-medium text-gray-800 mb-3">📝 Social Media Posts</h3>
                <p className="text-gray-600 mb-4">
                  Export all posts with performance metrics, scheduling data, and content analysis.
                </p>
                <ExportDropdown
                  tableName="posts"
                  onExportStart={handleExportStart}
                  onExportComplete={handleExportComplete}
                  onExportError={handleExportError}
                  className="w-full"
                />
              </div>

              {/* Analytics Export */}
              <div className="p-6 bg-gray-50 rounded-lg">
                <h3 className="text-lg font-medium text-gray-800 mb-3">📊 Analytics Data</h3>
                <p className="text-gray-600 mb-4">
                  Export performance analytics, engagement metrics, and trend analysis data.
                </p>
                <ExportDropdown
                  tableName="analytics"
                  onExportStart={handleExportStart}
                  onExportComplete={handleExportComplete}
                  onExportError={handleExportError}
                  className="w-full"
                />
              </div>

              {/* Scheduled Posts */}
              <div className="p-6 bg-gray-50 rounded-lg">
                <h3 className="text-lg font-medium text-gray-800 mb-3">🗓️ Scheduled Content</h3>
                <p className="text-gray-600 mb-4">
                  Export upcoming scheduled posts and calendar planning data.
                </p>
                <ExportDropdown
                  tableName="scheduled_posts"
                  onExportStart={handleExportStart}
                  onExportComplete={handleExportComplete}
                  onExportError={handleExportError}
                  className="w-full"
                />
              </div>

              {/* User Data */}
              <div className="p-6 bg-gray-50 rounded-lg">
                <h3 className="text-lg font-medium text-gray-800 mb-3">👥 User Data</h3>
                <p className="text-gray-600 mb-4">
                  Export user profiles, preferences, and account settings data.
                </p>
                <ExportDropdown
                  tableName="users"
                  onExportStart={handleExportStart}
                  onExportComplete={handleExportComplete}
                  onExportError={handleExportError}
                  className="w-full"
                />
              </div>
            </div>

            {/* Status Message */}
            {exportMessage && (
              <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
                <p className="text-blue-800">{exportMessage}</p>
              </div>
            )}
          </div>

          {/* Export Formats Info */}
          <div className="mt-8 bg-white rounded-xl shadow-lg p-8">
            <h2 className="text-2xl font-semibold text-gray-800 mb-6">Export Formats</h2>

            <div className="grid md:grid-cols-2 gap-6">
              <div>
                <h3 className="text-lg font-medium text-gray-800 mb-3">📊 CSV Format</h3>
                <ul className="text-gray-600 space-y-1">
                  <li>• Compatible with Excel and Google Sheets</li>
                  <li>• Easy data analysis and filtering</li>
                  <li>• Lightweight file size</li>
                  <li>• Best for numerical data analysis</li>
                </ul>
              </div>

              <div>
                <h3 className="text-lg font-medium text-gray-800 mb-3">📄 JSON Format</h3>
                <ul className="text-gray-600 space-y-1">
                  <li>• Perfect for API integration</li>
                  <li>• Preserves data structure</li>
                  <li>• Developer-friendly format</li>
                  <li>• Easy to import into databases</li>
                </ul>
              </div>

              <div>
                <h3 className="text-lg font-medium text-gray-800 mb-3">📈 Excel Format</h3>
                <ul className="text-gray-600 space-y-1">
                  <li>• Advanced formatting and styling</li>
                  <li>• Built-in charts and graphs</li>
                  <li>• Multiple worksheets</li>
                  <li>• Professional reporting ready</li>
                </ul>
              </div>

              <div>
                <h3 className="text-lg font-medium text-gray-800 mb-3">🗄️ SQL Format</h3>
                <ul className="text-gray-600 space-y-1">
                  <li>• Database backup and migration</li>
                  <li>• Complete table structure</li>
                  <li>• Ready-to-run insert statements</li>
                  <li>• Version control friendly</li>
                </ul>
              </div>
            </div>
          </div>

          {/* Usage Tips */}
          <div className="mt-8 bg-gradient-to-r from-blue-50 to-purple-50 rounded-xl p-8">
            <h2 className="text-2xl font-semibold text-gray-800 mb-4">💡 Export Tips</h2>
            <ul className="text-gray-700 space-y-2">
              <li><strong>Large datasets:</strong> CSV format is fastest for exports over 10,000 records</li>
              <li><strong>Data analysis:</strong> Excel format includes pre-built charts and pivot tables</li>
              <li><strong>API integration:</strong> JSON format maintains all data types and relationships</li>
              <li><strong>Database backup:</strong> SQL format creates complete backup with structure</li>
              <li><strong>Regular exports:</strong> Set up automated exports for continuous data backup</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}