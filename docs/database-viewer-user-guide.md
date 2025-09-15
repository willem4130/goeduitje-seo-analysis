# SQLite Database Viewer - User Guide

## Overview

The SQLite Database Viewer provides a web-based interface to browse, query, and export data from your social media analytics databases. This tool enables both technical and non-technical users to access comprehensive data insights with an intuitive, secure interface.

## Accessing the Database Viewer

### Quick Access

Navigate to the main dashboard and locate the **Database Viewer** section, or directly access:

```
http://localhost:3000/database-viewer
```

### Authentication Requirements

- **Admin Access**: Full read/write capabilities
- **Viewer Access**: Read-only access to approved datasets
- **Guest Access**: Limited to public analytics tables

## Navigation Guide

### Main Interface Components

```
┌─────────────────────────────────────────┐
│ Database Viewer                         │
├─────────────────────────────────────────┤
│ [Database] [Table] [Export] [Settings]  │
├─────────────────────────────────────────┤
│ Tables:                  │ Data View:   │
│ ├─ instagram_posts       │ ┌──────────┐ │
│ ├─ linkedin_posts        │ │ Table    │ │
│ ├─ content_pillars       │ │ Data     │ │
│ ├─ scheduled_posts       │ │ Preview  │ │
│ └─ platform_optimization │ └──────────┘ │
│                          │              │
│ Query Builder:           │ Results:     │
│ ┌──────────────────────┐ │ ┌──────────┐ │
│ │ SELECT * FROM        │ │ │ Paginated│ │
│ │ instagram_posts      │ │ │ Results  │ │
│ │ WHERE engagement > 10│ │ │ with     │ │
│ └──────────────────────┘ │ │ Controls │ │
│                          │ └──────────┘ │
└─────────────────────────────────────────┘
```

### Database Selection

1. **Current Database**: `step0_original_data.sqlite`
   - Contains 192 social media posts
   - Instagram posts: 99 entries
   - LinkedIn posts: 93 entries
   - Complete engagement metrics

2. **Content Calendar Database**: `content_calendar.db`
   - Scheduled posts and content planning
   - Content pillars and categorization
   - Performance predictions

### Table Browser

**Available Tables:**

| Table Name | Records | Description |
|------------|---------|-------------|
| `instagram_posts` | 99 | Instagram posts with engagement metrics |
| `linkedin_posts` | 93 | LinkedIn company posts and reactions |
| `content_pillars` | 8 | Content categorization system |
| `scheduled_posts` | Variable | Future scheduled content |
| `platform_optimization` | Variable | AI performance predictions |

**Column Information:**
- **Instagram**: 28 columns including likes, comments, video_views, engagement_rate
- **LinkedIn**: 24 columns including reactions, shares, professional metrics
- **Content Pillars**: Name, color, description, creation date

## Data Export Options

### Available Formats

1. **Excel (.xlsx)** - Recommended for analysis
   - Preserves data types and formatting
   - Multiple sheets supported
   - Chart-ready data structure

2. **CSV (.csv)** - Universal compatibility
   - Lightweight and fast
   - Compatible with all analytics tools
   - UTF-8 encoding for international content

3. **JSON (.json)** - Developer-friendly
   - Structured data format
   - API integration ready
   - Hierarchical data preservation

4. **PDF Report** - Executive summaries
   - Professional presentation format
   - Custom branding and headers
   - Summary statistics included

### Export Process

**Step 1: Select Data**
```
1. Choose database table
2. Apply filters (optional)
3. Select specific columns (or all)
4. Preview data selection
```

**Step 2: Configure Export**
```
1. Choose format (Excel, CSV, JSON, PDF)
2. Set filename and location
3. Configure formatting options
4. Add metadata (optional)
```

**Step 3: Download**
```
1. Process export request
2. Generate download link
3. Download file securely
4. Verify data integrity
```

### Advanced Export Features

**Filter Examples:**
```sql
-- High-performing Instagram posts
WHERE engagement_rate > 0.05

-- LinkedIn posts with high professional engagement
WHERE (shares + comments) > 10

-- Recent content within date range
WHERE created_date >= '2024-01-01'
```

**Custom Query Export:**
```sql
SELECT
    platform,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement,
    MAX(likes) as max_likes
FROM instagram_posts
GROUP BY platform
ORDER BY avg_engagement DESC
```

## Query Builder

### Visual Query Interface

**Basic Queries:**
1. **Table Selection**: Choose primary data source
2. **Column Selection**: Pick specific fields
3. **Filter Conditions**: Add WHERE clauses
4. **Sorting**: Order results by columns
5. **Limit Results**: Control output size

**Advanced Features:**
- **JOIN Operations**: Combine multiple tables
- **Aggregations**: SUM, COUNT, AVG, MAX, MIN
- **Date Functions**: Filter by time periods
- **Text Search**: LIKE operations for content

### Pre-built Query Templates

**Performance Analytics:**
```sql
-- Top performing posts by platform
SELECT platform, content, likes, comments, engagement_rate
FROM social_posts
ORDER BY engagement_rate DESC
LIMIT 20
```

**Content Audit:**
```sql
-- Posts by content pillar
SELECT cp.name, COUNT(sp.id) as post_count
FROM social_posts sp
JOIN content_pillars cp ON sp.pillar_id = cp.id
GROUP BY cp.name
```

**Time-based Analysis:**
```sql
-- Monthly posting frequency
SELECT
    strftime('%Y-%m', created_date) as month,
    COUNT(*) as posts,
    AVG(engagement_rate) as avg_engagement
FROM social_posts
GROUP BY month
ORDER BY month DESC
```

## Security and Access Control

### Data Protection Features

**Access Levels:**
- **Read-Only**: View and export capabilities
- **Query-Only**: Custom queries within limits
- **Full Access**: All database operations (admin only)

**Security Measures:**
- **SQL Injection Protection**: Parameterized queries only
- **Rate Limiting**: Prevents excessive database access
- **Audit Logging**: All queries and exports tracked
- **Session Management**: Automatic timeout for security

### Safe Usage Guidelines

**DO:**
- Use the visual query builder for complex queries
- Export reasonable data sizes (< 10,000 records)
- Log out after use
- Report any suspicious activity

**DON'T:**
- Share database access credentials
- Attempt direct SQL injection
- Export sensitive customer data unnecessarily
- Modify production data (read-only interface)

## Performance Optimization

### Query Performance Tips

**Fast Queries:**
- Use indexed columns for WHERE clauses
- Limit results with LIMIT clause
- Avoid SELECT * for large tables
- Use specific date ranges

**Slow Operations:**
- Complex JOINs across large tables
- Text search (LIKE '%text%') without indexes
- Large result sets without pagination
- Multiple aggregation functions

### Database Statistics

**Current Performance Metrics:**
- **Query Response Time**: < 200ms for typical queries
- **Export Generation**: 1-5 seconds for standard formats
- **Concurrent Users**: Support for 10 simultaneous users
- **Database Size**: 2.5MB (step0), 1.2MB (content_calendar)

## Troubleshooting

### Common Issues

**Problem**: "Table not found" error
**Solution**: Refresh database connection or select correct database

**Problem**: Export file is empty
**Solution**: Check query results first, verify filter conditions

**Problem**: Query timeout
**Solution**: Add LIMIT clause, use more specific filters

**Problem**: Permission denied
**Solution**: Contact administrator for access level upgrade

### Error Codes

| Code | Description | Action |
|------|-------------|---------|
| 404 | Table not found | Verify table name and database |
| 403 | Access denied | Check user permissions |
| 500 | Query failed | Review SQL syntax |
| 429 | Rate limit exceeded | Wait before retrying |

### Getting Help

**Support Channels:**
- **Documentation**: `/docs/database-viewer/`
- **API Reference**: `/api/docs`
- **Contact**: admin@goeduitje.com
- **Emergency**: Check system status page

## Advanced Features

### Data Visualization Integration

**Chart Generation:**
- Export data directly to chart-compatible formats
- Pre-configured dashboard templates
- Real-time data refresh capabilities

**Reporting Automation:**
- Schedule automated exports
- Email delivery of reports
- Custom report templates

### API Integration

**RESTful Endpoints:**
```
GET /api/database/tables          # List available tables
GET /api/database/query           # Execute custom queries
POST /api/database/export         # Generate exports
GET /api/database/schema/{table}  # Get table structure
```

## Best Practices

### Data Management
1. **Regular Exports**: Backup important analysis data
2. **Clean Queries**: Use clear, documented SQL for team sharing
3. **Version Control**: Track query evolution and results
4. **Performance Monitoring**: Watch query execution times

### Security Practices
1. **Principle of Least Privilege**: Request minimum required access
2. **Regular Access Review**: Update permissions as roles change
3. **Secure Export Handling**: Protect downloaded sensitive data
4. **Incident Reporting**: Report any security concerns immediately

### Collaboration
1. **Shared Query Library**: Document and share useful queries
2. **Export Standards**: Use consistent naming and formatting
3. **Knowledge Sharing**: Train team members on best practices
4. **Regular Reviews**: Assess usage patterns and optimization opportunities

---

**Last Updated**: September 14, 2025
**Version**: 1.0.0
**Compatibility**: SQLite 3.40+, Modern Web Browsers