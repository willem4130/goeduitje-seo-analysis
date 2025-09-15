# SQLite Database Management API

## Overview

This FastAPI backend provides secure, comprehensive SQLite database viewing and export functionality. The API offers read-only access to SQLite databases with advanced security controls, query validation, and multi-format export capabilities.

## 🔐 Security Features

- **JWT-based Authentication**: Admin-only access with token-based authentication
- **Rate Limiting**: Configurable request limits per IP address
- **Query Sanitization**: SQL injection prevention with whitelisted patterns
- **Audit Logging**: Comprehensive access logging and monitoring
- **Read-Only Access**: Database connections are strictly read-only

## 🚀 API Endpoints

### Authentication

#### `POST /api/database/auth/login`
Authenticate and receive JWT token
```json
{
  "username": "admin",
  "password": "change_me_in_production"
}
```

#### `GET /api/database/auth/verify`
Verify current JWT token (requires authentication)

### Database Discovery

#### `GET /api/database/list`
List all available SQLite databases with metadata
- Database name, path, size, table count
- Last modified date and accessibility status

#### `GET /api/database/{database_name}/schema`
Get comprehensive schema information
- All tables with row counts and metadata
- Column definitions and data types
- Primary keys and foreign key relationships
- Index information

#### `GET /api/database/{database_name}/tables`
List all tables in a specific database

#### `GET /api/database/{database_name}/tables/{table_name}/columns`
Get detailed column information for a table

### Data Access

#### `POST /api/database/{database_name}/tables/{table_name}/data`
Get paginated table data with filtering and sorting
```json
{
  "page": 1,
  "page_size": 50,
  "where_clause": "id > 100",
  "order_by": "created_at DESC"
}
```

#### `POST /api/database/{database_name}/query`
Execute safe, read-only SQL queries
```json
{
  "query": "SELECT COUNT(*) FROM users WHERE active = 1",
  "parameters": []
}
```

### Export Functions

#### `POST /api/database/{database_name}/tables/{table_name}/export`
Export table data in multiple formats
```json
{
  "format": "csv|excel|pdf",
  "where_clause": "status = 'active'",
  "include_headers": true,
  "max_rows": 10000
}
```

#### `POST /api/database/{database_name}/export`
Export entire database to Excel with multiple sheets

### Administrative

#### `GET /api/database/admin/stats`
Get administrative statistics (admin only)

#### `GET /api/database/admin/audit-log`
Get recent audit log entries (admin only)

## 📊 Export Formats

### CSV Export
- Streaming support for large datasets
- Configurable delimiters and headers
- Memory-efficient processing

### Excel Export
- Professional formatting with headers
- Multiple sheets for database export
- Auto-adjusted column widths
- Schema information sheet option

### PDF Export
- Formatted table output with pagination
- Metadata and statistics included
- Optimized for printing and sharing

## 🛡️ Security Configuration

### Default Credentials
```
Username: admin
Password: change_me_in_production
```

**⚠️ IMPORTANT**: Change default credentials in production!

### Rate Limiting
- 100 requests per 15-minute window (configurable)
- Automatic IP blocking for abuse
- Temporary blocks with automatic expiration

### Query Validation
- Only SELECT and PRAGMA statements allowed
- Dangerous keywords blocked (DROP, DELETE, INSERT, etc.)
- Query length limits and complexity analysis
- Parameter binding for safe query execution

## 🔧 Configuration

### Environment Variables
```bash
NODE_ENV=production  # Enable production security
DB_ADMIN_PASSWORD=your_secure_password  # Custom admin password
```

### Security Settings
Located in `services/security_middleware.py`:
- `RATE_LIMIT_REQUESTS`: Request limit per window
- `RATE_LIMIT_WINDOW_MINUTES`: Time window for rate limiting
- `MAX_QUERY_LENGTH`: Maximum SQL query length
- `MAX_RESULT_ROWS`: Maximum rows returned per query

## 🚀 Getting Started

### 1. Install Dependencies
```bash
pip install pandas openpyxl reportlab 'passlib[bcrypt]' PyJWT 'python-jose[cryptography]' bcrypt
```

### 2. Start the Server
```bash
python main.py
```
Server runs on `http://localhost:8888`

### 3. Access API Documentation
- Interactive docs: `http://localhost:8888/docs`
- ReDoc: `http://localhost:8888/redoc`

### 4. Authenticate
```bash
curl -X POST "http://localhost:8888/api/database/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"change_me_in_production"}'
```

### 5. Use the Token
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:8888/api/database/list"
```

## 🧪 Testing

### Run Demo Script
```bash
python demo_database_api.py
```

### Run Test Suite
```bash
pytest tests/test_database_api.py -v
```

## 📁 Project Structure

```
backend/
├── api/
│   └── database.py          # Main database API endpoints
├── services/
│   ├── database_inspector.py # Database inspection and safe querying
│   ├── export_service.py     # Multi-format export functionality
│   └── security_middleware.py # Authentication and security controls
├── tests/
│   └── test_database_api.py  # Comprehensive test suite
├── demo_database_api.py      # Interactive demo script
└── DATABASE_API_README.md    # This documentation
```

## 🔍 Discovered Databases

The API automatically discovers SQLite databases in the project directory:
- `content_calendar.db` - Main content management database
- `step0_original_data.sqlite` - Original social media data
- `.daddy/daddy-validation.db` - Validation and tracking data

## 📈 Usage Examples

### List Available Databases
```python
import requests

# Authenticate
auth = requests.post("http://localhost:8888/api/database/auth/login",
                    json={"username": "admin", "password": "change_me_in_production"})
token = auth.json()["access_token"]

# List databases
headers = {"Authorization": f"Bearer {token}"}
response = requests.get("http://localhost:8888/api/database/list", headers=headers)
databases = response.json()
```

### Query Database
```python
# Execute safe query
query_response = requests.post(
    "http://localhost:8888/api/database/content_calendar/query",
    headers=headers,
    json={"query": "SELECT COUNT(*) FROM social_posts", "parameters": []}
)
result = query_response.json()
```

### Export Data
```python
# Export table as CSV
export_response = requests.post(
    "http://localhost:8888/api/database/content_calendar/tables/social_posts/export",
    headers=headers,
    json={"format": "csv", "include_headers": True, "max_rows": 1000}
)

# Save exported file
with open("social_posts_export.csv", "wb") as f:
    f.write(export_response.content)
```

## 🔒 Production Deployment

### Security Checklist
- [ ] Change default admin password
- [ ] Configure environment variables
- [ ] Enable HTTPS
- [ ] Set up proper logging
- [ ] Configure firewall rules
- [ ] Regular security updates

### Environment Setup
```bash
export NODE_ENV=production
export DB_ADMIN_PASSWORD=your_secure_password
export JWT_SECRET=your_jwt_secret_key
```

## 🆘 Troubleshooting

### Common Issues

#### Authentication Failed
- Verify username/password
- Check token expiration
- Ensure proper header format: `Authorization: Bearer TOKEN`

#### Database Not Found
- Check database file exists and is readable
- Verify file permissions
- Ensure SQLite format is valid

#### Rate Limit Exceeded
- Wait for rate limit window to reset
- Check IP address blocking status
- Consider increasing limits for legitimate use

#### Query Rejected
- Verify query uses only SELECT or PRAGMA statements
- Check for dangerous keywords
- Ensure query length is within limits

## 📚 API Documentation

Full interactive API documentation is available at:
- **Swagger UI**: `http://localhost:8888/docs`
- **ReDoc**: `http://localhost:8888/redoc`

## 🤝 Support

For issues, questions, or feature requests, please check:
1. This documentation
2. API error responses
3. Application logs
4. Test suite examples

---

**Built with FastAPI, SQLAlchemy, Pandas, and comprehensive security controls.**