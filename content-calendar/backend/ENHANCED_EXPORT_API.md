# Enhanced Database Export API - Platform-Specific Features

## Overview

The FastAPI backend has been enhanced with platform-specific export capabilities to support advanced social media data analysis and export workflows. These enhancements build upon the existing robust security and export infrastructure.

## New Endpoints

### 1. Platform Discovery
```
GET /api/database/{database_name}/platforms
```

**Purpose**: List available social media platforms and their data statistics.

**Response Example**:
```json
{
  "database_name": "step0_original_data.sqlite",
  "platforms": [
    {
      "platform": "instagram",
      "total_rows": 99,
      "tables": [
        {
          "table_name": "instagram_posts",
          "row_count": 99,
          "column_count": 15,
          "estimated_size_kb": 250
        }
      ],
      "export_ready": true
    },
    {
      "platform": "linkedin",
      "total_rows": 93,
      "tables": [
        {
          "table_name": "linkedin_posts",
          "row_count": 93,
          "column_count": 12,
          "estimated_size_kb": 180
        }
      ],
      "export_ready": true
    }
  ],
  "total_platforms": 2
}
```

### 2. Export Preview
```
GET /api/database/{database_name}/export/preview?platform={platform}
```

**Purpose**: Get export metadata including row counts and estimated file sizes.

**Query Parameters**:
- `platform` (optional): Filter by specific platform
- `table_name` (optional): Filter by specific table
- `where_clause` (optional): SQL WHERE clause filter

**Response Example**:
```json
{
  "database_name": "step0_original_data.sqlite",
  "estimated_file_sizes": {
    "instagram_posts": {
      "csv_mb": 0.25,
      "excel_mb": 0.30
    }
  },
  "row_counts": {
    "instagram_posts": 99
  },
  "column_info": {
    "instagram_posts": {
      "column_count": 15,
      "has_primary_key": true
    }
  },
  "total_estimated_size_mb": 0.30,
  "estimated_download_time_seconds": {
    "fast_connection": 1,
    "slow_connection": 1
  }
}
```

### 3. Platform-Specific Export
```
POST /api/database/{database_name}/export/platform/{platform}
```

**Purpose**: Export platform-specific data with enhanced formatting and naming.

**Query Parameters**:
- `format`: Export format (`excel` or `csv`)
- `include_metadata`: Include metadata sheet (Excel only)
- `where_clause`: Optional SQL WHERE clause filter

**Features**:
- Enhanced file naming: `{platform}_social_data_{timestamp}.xlsx`
- Multi-sheet Excel workbooks for platforms with multiple tables
- Automatic platform detection and table mapping
- Metadata sheet with export information
- Professional Excel formatting with headers and borders

## Platform Mappings

The system automatically maps platforms to their corresponding database tables:

```python
platform_mappings = {
    "instagram": ["instagram_posts", "instagram_data"],
    "linkedin": ["linkedin_posts", "linkedin_data"],
    "facebook": ["facebook_posts", "facebook_data"],
    "twitter": ["twitter_posts", "twitter_data"],
    "tiktok": ["tiktok_posts", "tiktok_data"]
}
```

## Enhanced File Naming

### Excel Exports
- **Platform-specific**: `instagram_social_data_20250115_143022.xlsx`
- **Individual tables**: `linkedin_posts_20250115_143022.xlsx`
- **Database complete**: `step0_original_data_complete_20250115_143022.xlsx`

### CSV Exports
- **Platform-specific**: `instagram_posts_20250115_143022.csv`
- **Individual tables**: `linkedin_posts_20250115_143022.csv`

## Excel Workbook Structure

### Platform Export Workbook
1. **Data Sheets**: One sheet per platform table
   - `instagram_posts`: Main Instagram post data
   - `instagram_data`: Additional Instagram metrics (if available)

2. **Metadata Sheet** (optional):
   - Platform information
   - Export timestamp
   - Row counts and table information
   - Applied filters

### Formatting Features
- **Headers**: Bold white text on blue background
- **Data**: Professional borders and alignment
- **Auto-sizing**: Columns automatically sized for content
- **Data types**: Proper formatting for dates, numbers, and text

## Security and Performance

### Security Features
- **JWT Authentication**: All endpoints require valid authentication
- **Rate Limiting**: Protection against abuse
- **Query Validation**: SQL injection prevention
- **Audit Logging**: All export activities logged
- **WHERE Clause Sanitization**: Safe filtering support

### Performance Optimizations
- **Streaming Responses**: Large datasets streamed for memory efficiency
- **Progress Tracking**: Export preview helps estimate completion times
- **Row Limits**: Configurable limits for large datasets
- **Connection Pooling**: Efficient database connections

## Integration Examples

### Frontend Integration
```typescript
// Discover platforms
const platforms = await fetch('/api/database/step0_original_data.sqlite/platforms', {
  headers: { 'Authorization': `Bearer ${token}` }
}).then(r => r.json());

// Get export preview
const preview = await fetch('/api/database/step0_original_data.sqlite/export/preview?platform=instagram', {
  headers: { 'Authorization': `Bearer ${token}` }
}).then(r => r.json());

// Export platform data
const response = await fetch('/api/database/step0_original_data.sqlite/export/platform/instagram?format=excel', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}` }
});

// Download the file
const blob = await response.blob();
const url = window.URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'instagram_social_data.xlsx';
a.click();
```

### Python Client Integration
```python
import requests

# Authentication
auth_response = requests.post('/api/database/auth/login', json={
    'username': 'admin',
    'password': 'password'
})
token = auth_response.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

# Platform discovery
platforms = requests.get('/api/database/step0_original_data.sqlite/platforms',
                        headers=headers).json()

# Export platform data
export_response = requests.post('/api/database/step0_original_data.sqlite/export/platform/instagram',
                               headers=headers,
                               params={'format': 'excel', 'include_metadata': True})

# Save file
with open('instagram_export.xlsx', 'wb') as f:
    f.write(export_response.content)
```

## Error Handling

### Common Error Responses
- **404**: Database or platform not found
- **400**: Invalid parameters or WHERE clause
- **401**: Authentication required
- **429**: Rate limit exceeded
- **500**: Internal server error

### Error Response Format
```json
{
  "detail": "Platform 'tiktok' not found in database",
  "error_code": "PLATFORM_NOT_FOUND",
  "timestamp": "2025-01-15T14:30:22Z"
}
```

## Migration Notes

### Backward Compatibility
- All existing export endpoints remain unchanged
- Legacy file naming still supported for table exports
- Existing authentication and security unchanged

### New Dependencies
- No additional dependencies required
- Uses existing openpyxl, pandas, and FastAPI infrastructure
- Leverages current security middleware

## Testing

### Demo Script
Run the comprehensive demo:
```bash
cd content-calendar/backend
python3 demo_enhanced_api.py
```

### Manual Testing
1. Start the FastAPI server: `uvicorn main:app --host 0.0.0.0 --port 8888`
2. Visit API docs: `http://localhost:8888/docs`
3. Authenticate and test the new endpoints

## Future Enhancements

### Planned Features
- **ZIP Export**: Multiple CSV files in ZIP format for multi-table platforms
- **Progress Tracking**: Real-time export progress for large datasets
- **Custom Filters**: Advanced filtering UI with date ranges and content filters
- **Scheduled Exports**: Automated export scheduling
- **Export Templates**: Predefined export configurations

### Performance Improvements
- **Async Processing**: Background export processing for very large datasets
- **Caching**: Export preview caching for frequently accessed data
- **Compression**: Optional file compression for large exports

This enhanced API provides a robust foundation for advanced social media data analysis and export workflows while maintaining the security and performance characteristics of the existing system.