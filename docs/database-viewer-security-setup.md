# SQLite Database Viewer - Security & Setup Guide

## Security Configuration

### Access Control Framework

The SQLite Database Viewer implements a multi-layered security approach designed to protect sensitive data while maintaining usability.

### Authentication Methods

**1. API Key Authentication (Production)**
```python
# config/auth.py
import secrets
import hashlib
from datetime import datetime, timedelta
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer

security = HTTPBearer()

class APIKeyManager:
    def __init__(self):
        self.active_keys = {}
        self.key_permissions = {}

    def generate_api_key(self, user_id: str, permissions: list) -> str:
        """Generate secure API key with permissions"""
        key_data = f"{user_id}:{datetime.utcnow().isoformat()}:{secrets.token_hex(16)}"
        api_key = f"sk_live_{hashlib.sha256(key_data.encode()).hexdigest()[:32]}"

        self.active_keys[api_key] = {
            "user_id": user_id,
            "created_at": datetime.utcnow(),
            "last_used": None,
            "usage_count": 0
        }

        self.key_permissions[api_key] = permissions
        return api_key

    def validate_api_key(self, api_key: str) -> dict:
        """Validate API key and return user info"""
        if api_key not in self.active_keys:
            raise HTTPException(status_code=401, detail="Invalid API key")

        key_info = self.active_keys[api_key]
        key_info["last_used"] = datetime.utcnow()
        key_info["usage_count"] += 1

        return {
            "user_id": key_info["user_id"],
            "permissions": self.key_permissions[api_key]
        }
```

**2. Session-Based Authentication (Development)**
```python
# config/session.py
from fastapi import Request, HTTPException
import jwt
from datetime import datetime, timedelta

class SessionManager:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.algorithm = "HS256"

    def create_session(self, user_id: str, permissions: list) -> str:
        """Create encrypted session token"""
        payload = {
            "user_id": user_id,
            "permissions": permissions,
            "exp": datetime.utcnow() + timedelta(hours=8),
            "iat": datetime.utcnow()
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def validate_session(self, token: str) -> dict:
        """Validate and decode session token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Session expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid session token")
```

### Permission-Based Access Control

**Role Definitions:**
```python
# config/permissions.py
from enum import Enum
from typing import List, Set

class Permission(Enum):
    READ_SCHEMA = "read:schema"
    READ_DATA = "read:data"
    EXECUTE_QUERY = "execute:query"
    EXPORT_DATA = "export:data"
    MODIFY_DATA = "modify:data"
    MANAGE_DATABASE = "manage:database"
    ADMIN_ACCESS = "admin:all"

class Role(Enum):
    VIEWER = "viewer"
    ANALYST = "analyst"
    DEVELOPER = "developer"
    ADMIN = "admin"

ROLE_PERMISSIONS = {
    Role.VIEWER: {
        Permission.READ_SCHEMA,
        Permission.READ_DATA
    },
    Role.ANALYST: {
        Permission.READ_SCHEMA,
        Permission.READ_DATA,
        Permission.EXECUTE_QUERY,
        Permission.EXPORT_DATA
    },
    Role.DEVELOPER: {
        Permission.READ_SCHEMA,
        Permission.READ_DATA,
        Permission.EXECUTE_QUERY,
        Permission.EXPORT_DATA,
        Permission.MODIFY_DATA
    },
    Role.ADMIN: {
        Permission.ADMIN_ACCESS
    }
}

def check_permission(user_permissions: Set[Permission], required: Permission) -> bool:
    """Check if user has required permission"""
    return (
        required in user_permissions or
        Permission.ADMIN_ACCESS in user_permissions
    )
```

### Database Security Configuration

**1. File System Permissions**
```bash
# Secure database file permissions
chmod 640 step0_original_data.sqlite    # Owner read/write, group read
chmod 640 content_calendar.db
chown webapp:webapp *.sqlite *.db

# Secure directory structure
mkdir -p /var/lib/database-viewer/{databases,exports,logs,backups}
chmod 750 /var/lib/database-viewer/
chmod 700 /var/lib/database-viewer/backups/
chmod 755 /var/lib/database-viewer/exports/

# Set up secure export cleanup
cat > /etc/cron.d/database-viewer-cleanup << 'EOF'
# Clean up old exports every hour
0 * * * * webapp find /var/lib/database-viewer/exports -name "*.xlsx" -mtime +1 -delete
0 * * * * webapp find /var/lib/database-viewer/exports -name "*.csv" -mtime +1 -delete
0 * * * * webapp find /var/lib/database-viewer/exports -name "*.json" -mtime +1 -delete
EOF
```

**2. SQLite Security Settings**
```python
# config/database_security.py
import sqlite3
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine

def secure_sqlite_engine(database_path: str) -> Engine:
    """Create SQLite engine with security optimizations"""
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={
            "check_same_thread": False,
            "timeout": 30,
            "isolation_level": None,
            # Security settings
            "uri": True,
            "cache": "shared",
            "mode": "ro",  # Read-only by default
        },
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=False  # Never log SQL in production
    )

    # Apply security pragmas
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()

        # Security pragmas
        cursor.execute("PRAGMA query_only = ON")           # Read-only mode
        cursor.execute("PRAGMA trusted_schema = OFF")      # Disable trusted schema
        cursor.execute("PRAGMA cell_size_check = ON")     # Enable cell size validation
        cursor.execute("PRAGMA integrity_check")          # Validate database integrity

        # Performance and safety pragmas
        cursor.execute("PRAGMA journal_mode = WAL")       # WAL mode for better concurrency
        cursor.execute("PRAGMA synchronous = NORMAL")     # Balanced safety/performance
        cursor.execute("PRAGMA temp_store = MEMORY")      # Use memory for temp tables
        cursor.execute("PRAGMA mmap_size = 268435456")    # 256MB memory mapping
        cursor.execute("PRAGMA cache_size = 10000")       # 10MB cache

        cursor.close()

    return engine
```

### SQL Injection Prevention

**Query Validation System:**
```python
# security/query_validator.py
import re
import sqlparse
from typing import List, Set
from sqlparse.sql import Statement
from sqlparse.tokens import Keyword, DML

class QueryValidator:
    """Advanced SQL query validation for security"""

    ALLOWED_KEYWORDS = {
        'SELECT', 'FROM', 'WHERE', 'ORDER', 'BY', 'GROUP', 'HAVING',
        'LIMIT', 'OFFSET', 'AS', 'DISTINCT', 'COUNT', 'SUM', 'AVG',
        'MIN', 'MAX', 'CASE', 'WHEN', 'THEN', 'ELSE', 'END', 'AND',
        'OR', 'NOT', 'IN', 'LIKE', 'BETWEEN', 'IS', 'NULL', 'JOIN',
        'LEFT', 'RIGHT', 'INNER', 'OUTER', 'ON', 'UNION', 'EXCEPT',
        'INTERSECT'
    }

    DANGEROUS_KEYWORDS = {
        'DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'CREATE',
        'TRUNCATE', 'REPLACE', 'ATTACH', 'DETACH', 'PRAGMA',
        'ANALYZE', 'VACUUM', 'REINDEX'
    }

    DANGEROUS_FUNCTIONS = {
        'LOAD_EXTENSION', 'PRINTF', 'CHAR', 'GLOB', 'SOUNDEX',
        'RANDOMBLOB', 'HEX', 'ZEROBLOB'
    }

    def __init__(self):
        self.max_query_length = 5000
        self.max_parameters = 50
        self.max_tables_in_query = 10

    def validate_query(self, query: str, parameters: dict = None) -> tuple[bool, str]:
        """Comprehensive query validation"""

        # Basic length check
        if len(query) > self.max_query_length:
            return False, f"Query too long (max {self.max_query_length} characters)"

        # Parameter count check
        if parameters and len(parameters) > self.max_parameters:
            return False, f"Too many parameters (max {self.max_parameters})"

        # Parse SQL
        try:
            parsed = sqlparse.parse(query)
            if not parsed:
                return False, "Unable to parse SQL query"

            statement = parsed[0]
        except Exception as e:
            return False, f"SQL parsing error: {str(e)}"

        # Check statement type
        if not self._is_select_statement(statement):
            return False, "Only SELECT statements are allowed"

        # Check for dangerous keywords
        dangerous_found = self._find_dangerous_keywords(query.upper())
        if dangerous_found:
            return False, f"Dangerous keyword found: {dangerous_found}"

        # Check for dangerous functions
        dangerous_func = self._find_dangerous_functions(query.upper())
        if dangerous_func:
            return False, f"Dangerous function found: {dangerous_func}"

        # Check for SQL injection patterns
        injection_risk = self._check_injection_patterns(query)
        if injection_risk:
            return False, f"Potential SQL injection detected: {injection_risk}"

        # Table count validation
        table_count = self._count_tables(statement)
        if table_count > self.max_tables_in_query:
            return False, f"Too many tables in query (max {self.max_tables_in_query})"

        return True, "Query validation passed"

    def _is_select_statement(self, statement: Statement) -> bool:
        """Check if statement is a SELECT query"""
        for token in statement.flatten():
            if token.ttype is Keyword and token.value.upper() == 'SELECT':
                return True
            elif token.ttype in (Keyword, DML) and token.value.upper() in self.DANGEROUS_KEYWORDS:
                return False
        return False

    def _find_dangerous_keywords(self, query: str) -> str:
        """Find dangerous SQL keywords"""
        words = re.findall(r'\b\w+\b', query)
        for word in words:
            if word in self.DANGEROUS_KEYWORDS:
                return word
        return None

    def _find_dangerous_functions(self, query: str) -> str:
        """Find dangerous SQL functions"""
        for func in self.DANGEROUS_FUNCTIONS:
            if func in query:
                return func
        return None

    def _check_injection_patterns(self, query: str) -> str:
        """Check for common SQL injection patterns"""
        injection_patterns = [
            r"';.*--",           # Comment injection
            r"'.*\|\|.*'",       # String concatenation
            r"'.*\+.*'",         # String concatenation (alternate)
            r"union.*select",    # UNION-based injection
            r"'.*or.*'.*=.*'",   # OR-based injection
            r"'.*and.*'.*=.*'",  # AND-based injection
            r"benchmark\s*\(",   # Time-based injection
            r"sleep\s*\(",       # Time-based injection
            r"waitfor.*delay",   # Time-based injection
        ]

        query_lower = query.lower()
        for pattern in injection_patterns:
            if re.search(pattern, query_lower):
                return f"Pattern: {pattern}"

        return None

    def _count_tables(self, statement: Statement) -> int:
        """Count number of tables referenced in query"""
        table_count = 0
        tokens = list(statement.flatten())

        for i, token in enumerate(tokens):
            if (token.ttype is Keyword and
                token.value.upper() in ('FROM', 'JOIN', 'UPDATE', 'INTO')):
                # Look ahead for table name
                for j in range(i+1, min(i+3, len(tokens))):
                    if tokens[j].ttype is None and tokens[j].value.strip():
                        table_count += 1
                        break

        return table_count

# Initialize validator
query_validator = QueryValidator()
```

### Rate Limiting and DDoS Protection

**Advanced Rate Limiting:**
```python
# security/rate_limiter.py
import time
import redis
from typing import Optional
from fastapi import HTTPException, Request
from functools import wraps

class AdvancedRateLimiter:
    """Multi-tier rate limiting system"""

    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.rate_limits = {
            'query': {'requests': 50, 'window': 3600, 'burst': 10},
            'export': {'requests': 10, 'window': 3600, 'burst': 2},
            'download': {'requests': 20, 'window': 3600, 'burst': 5},
            'schema': {'requests': 100, 'window': 3600, 'burst': 20}
        }

    def check_rate_limit(self, user_id: str, operation: str, request_size: int = 1) -> bool:
        """Check if request is within rate limits"""
        limits = self.rate_limits.get(operation, {'requests': 60, 'window': 3600, 'burst': 10})

        current_time = int(time.time())
        window_start = current_time - limits['window']

        # Sliding window rate limiting
        pipe = self.redis.pipeline()
        key = f"rate_limit:{user_id}:{operation}"

        # Remove old entries
        pipe.zremrangebyscore(key, 0, window_start)

        # Count current requests
        pipe.zcard(key)

        # Add current request
        pipe.zadd(key, {str(current_time): current_time})

        # Set expiry
        pipe.expire(key, limits['window'])

        results = pipe.execute()
        current_count = results[1]

        # Check limits
        if current_count >= limits['requests']:
            return False

        # Check burst limiting (last minute)
        burst_key = f"burst:{user_id}:{operation}"
        burst_count = self.redis.zcard(burst_key)
        self.redis.zadd(burst_key, {str(current_time): current_time})
        self.redis.zremrangebyscore(burst_key, 0, current_time - 60)
        self.redis.expire(burst_key, 60)

        if burst_count >= limits['burst']:
            return False

        return True

    def get_rate_limit_info(self, user_id: str, operation: str) -> dict:
        """Get current rate limit status"""
        limits = self.rate_limits.get(operation)
        if not limits:
            return {}

        current_time = int(time.time())
        window_start = current_time - limits['window']

        key = f"rate_limit:{user_id}:{operation}"
        current_count = self.redis.zcount(key, window_start, current_time)

        return {
            'limit': limits['requests'],
            'remaining': max(0, limits['requests'] - current_count),
            'reset_time': window_start + limits['window'],
            'window': limits['window']
        }

def rate_limit(operation: str):
    """Decorator for rate limiting endpoints"""
    def decorator(func):
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            user_id = getattr(request.state, 'user_id', 'anonymous')

            if not rate_limiter.check_rate_limit(user_id, operation):
                limit_info = rate_limiter.get_rate_limit_info(user_id, operation)
                raise HTTPException(
                    status_code=429,
                    detail="Rate limit exceeded",
                    headers={
                        'X-RateLimit-Limit': str(limit_info['limit']),
                        'X-RateLimit-Remaining': '0',
                        'X-RateLimit-Reset': str(limit_info['reset_time']),
                        'Retry-After': str(limit_info['window'])
                    }
                )

            return await func(request, *args, **kwargs)
        return wrapper
    return decorator
```

### Data Encryption and Privacy

**Sensitive Data Handling:**
```python
# security/encryption.py
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

class DataEncryption:
    """Handle sensitive data encryption"""

    def __init__(self, password: str = None):
        if password:
            self.key = self._derive_key(password.encode())
        else:
            self.key = os.environ.get('ENCRYPTION_KEY', Fernet.generate_key())

        self.cipher_suite = Fernet(self.key)

    def _derive_key(self, password: bytes) -> bytes:
        """Derive encryption key from password"""
        salt = b'database_viewer_salt_2025'  # Use unique salt per deployment
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password))
        return key

    def encrypt_sensitive_data(self, data: str) -> str:
        """Encrypt sensitive data for storage"""
        encrypted = self.cipher_suite.encrypt(data.encode())
        return base64.b64encode(encrypted).decode()

    def decrypt_sensitive_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        encrypted = base64.b64decode(encrypted_data.encode())
        decrypted = self.cipher_suite.decrypt(encrypted)
        return decrypted.decode()

    def hash_api_key(self, api_key: str) -> str:
        """Create non-reversible hash of API key for storage"""
        import hashlib
        return hashlib.sha256(api_key.encode()).hexdigest()

# PII Detection and Masking
class PIIProtection:
    """Detect and mask personally identifiable information"""

    def __init__(self):
        self.pii_patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b\d{3}-\d{3}-\d{4}\b|\b\d{10}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_card': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b'
        }

    def detect_pii(self, text: str) -> list:
        """Detect PII in text"""
        import re
        detected = []

        for pii_type, pattern in self.pii_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                detected.append({
                    'type': pii_type,
                    'count': len(matches),
                    'samples': matches[:3]  # First 3 matches
                })

        return detected

    def mask_pii(self, text: str) -> str:
        """Mask PII in text for safe display"""
        import re

        for pii_type, pattern in self.pii_patterns.items():
            if pii_type == 'email':
                text = re.sub(pattern, '***@***.***', text)
            elif pii_type == 'phone':
                text = re.sub(pattern, '***-***-****', text)
            elif pii_type == 'ssn':
                text = re.sub(pattern, '***-**-****', text)
            elif pii_type == 'credit_card':
                text = re.sub(pattern, '**** **** **** ****', text)

        return text
```

## Installation and Setup Guide

### System Requirements

**Minimum Requirements:**
- Python 3.9+
- SQLite 3.35+
- 2GB RAM
- 10GB disk space
- Linux/macOS/Windows

**Recommended Requirements:**
- Python 3.11+
- SQLite 3.40+
- 8GB RAM
- 50GB disk space
- Ubuntu 20.04+ / CentOS 8+

### Step 1: Environment Preparation

**1. Create Virtual Environment:**
```bash
# Create project directory
mkdir -p /opt/database-viewer
cd /opt/database-viewer

# Python virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip setuptools wheel
```

**2. System Dependencies:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y \
    python3.11-dev \
    sqlite3 \
    libsqlite3-dev \
    redis-server \
    nginx \
    supervisor \
    curl \
    git

# CentOS/RHEL
sudo dnf install -y \
    python311-devel \
    sqlite-devel \
    redis \
    nginx \
    supervisor \
    curl \
    git
```

### Step 2: Application Installation

**1. Clone and Install:**
```bash
# Clone repository
git clone https://github.com/goeduitje/database-viewer.git .

# Install Python dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install -r requirements-dev.txt
```

**2. Configuration Files:**
```bash
# Create configuration directory
mkdir -p config/

# Environment configuration
cat > config/.env << 'EOF'
# Database paths
DATABASE_ORIGINAL_PATH=/var/lib/database-viewer/databases/step0_original_data.sqlite
DATABASE_CALENDAR_PATH=/var/lib/database-viewer/databases/content_calendar.db

# Security
SECRET_KEY=your-super-secret-key-here-change-this-in-production
ENCRYPTION_KEY=your-encryption-key-here
API_KEY_SALT=your-api-key-salt-here

# Redis
REDIS_URL=redis://localhost:6379/0

# Application settings
DEBUG=false
LOG_LEVEL=info
MAX_QUERY_RESULTS=10000
QUERY_TIMEOUT=30
EXPORT_MAX_SIZE_MB=100

# CORS settings
CORS_ORIGINS=["https://your-frontend-domain.com"]

# Rate limiting
RATE_LIMIT_QUERIES=50/hour
RATE_LIMIT_EXPORTS=10/hour

# File paths
EXPORT_DIRECTORY=/var/lib/database-viewer/exports
LOG_DIRECTORY=/var/log/database-viewer
BACKUP_DIRECTORY=/var/lib/database-viewer/backups
EOF

# Production configuration
cat > config/production.yaml << 'EOF'
database:
  pool_size: 10
  pool_timeout: 30
  pool_recycle: 3600

security:
  enable_https: true
  ssl_cert_path: /etc/ssl/certs/database-viewer.crt
  ssl_key_path: /etc/ssl/private/database-viewer.key
  session_timeout: 28800  # 8 hours

logging:
  level: info
  format: json
  rotate: true
  max_size: "100MB"
  backup_count: 5

monitoring:
  health_check_interval: 30
  metrics_enabled: true
  prometheus_port: 9090
EOF
```

### Step 3: Database Setup

**1. Secure Database Installation:**
```bash
# Create database directories
sudo mkdir -p /var/lib/database-viewer/{databases,exports,logs,backups}

# Set ownership and permissions
sudo chown -R $USER:www-data /var/lib/database-viewer/
sudo chmod -R 750 /var/lib/database-viewer/
sudo chmod -R 755 /var/lib/database-viewer/exports/

# Copy database files
cp step0_original_data.sqlite /var/lib/database-viewer/databases/
cp content_calendar.db /var/lib/database-viewer/databases/

# Set database file permissions
chmod 640 /var/lib/database-viewer/databases/*.sqlite
chmod 640 /var/lib/database-viewer/databases/*.db
```

**2. Database Validation:**
```bash
# Validate database integrity
sqlite3 /var/lib/database-viewer/databases/step0_original_data.sqlite "PRAGMA integrity_check;"
sqlite3 /var/lib/database-viewer/databases/content_calendar.db "PRAGMA integrity_check;"

# Create database backup
python scripts/create_backup.py
```

### Step 4: Security Hardening

**1. SSL/TLS Configuration:**
```bash
# Generate self-signed certificate (development)
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/ssl/private/database-viewer.key \
  -out /etc/ssl/certs/database-viewer.crt \
  -subj "/C=NL/ST=Noord-Holland/L=Amsterdam/O=GoedUitje/CN=database-viewer.local"

# Set certificate permissions
sudo chmod 644 /etc/ssl/certs/database-viewer.crt
sudo chmod 600 /etc/ssl/private/database-viewer.key
```

**2. Firewall Configuration:**
```bash
# UFW firewall rules
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 8888/tcp  # Application port
sudo ufw --force enable

# iptables rules (alternative)
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 8888 -j ACCEPT
sudo iptables -A INPUT -j DROP
sudo iptables-save > /etc/iptables/rules.v4
```

**3. Application Security:**
```bash
# Create application user
sudo useradd -r -s /bin/false -d /opt/database-viewer database-viewer
sudo chown -R database-viewer:database-viewer /opt/database-viewer

# Secure sensitive files
chmod 600 config/.env
chmod 600 config/production.yaml
chown database-viewer:database-viewer config/.env config/production.yaml
```

### Step 5: Web Server Configuration

**1. Nginx Configuration:**
```nginx
# /etc/nginx/sites-available/database-viewer
server {
    listen 80;
    server_name database-viewer.local;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name database-viewer.local;

    # SSL configuration
    ssl_certificate /etc/ssl/certs/database-viewer.crt;
    ssl_certificate_key /etc/ssl/private/database-viewer.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self';" always;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=exports:10m rate=2r/s;

    # Main application
    location / {
        limit_req zone=api burst=20 nodelay;

        proxy_pass http://127.0.0.1:8888;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 300s;
    }

    # Export endpoints with stricter limits
    location /api/database/export {
        limit_req zone=exports burst=5 nodelay;
        proxy_pass http://127.0.0.1:8888;
        proxy_read_timeout 600s;  # 10 minutes for large exports
    }

    # Static file serving (if needed)
    location /static/ {
        alias /opt/database-viewer/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Health check endpoint
    location /health {
        access_log off;
        proxy_pass http://127.0.0.1:8888/health;
    }
}
```

**2. Enable Nginx Site:**
```bash
sudo ln -s /etc/nginx/sites-available/database-viewer /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Step 6: Process Management

**1. Supervisor Configuration:**
```ini
# /etc/supervisor/conf.d/database-viewer.conf
[program:database-viewer]
command=/opt/database-viewer/venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8888 --workers 4
directory=/opt/database-viewer
user=database-viewer
group=database-viewer
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/database-viewer/application.log
stdout_logfile_maxbytes=100MB
stdout_logfile_backups=5
environment=PATH="/opt/database-viewer/venv/bin",PYTHONPATH="/opt/database-viewer"

[program:database-viewer-worker]
command=/opt/database-viewer/venv/bin/python -m celery worker -A tasks.celery --loglevel=info
directory=/opt/database-viewer
user=database-viewer
group=database-viewer
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/database-viewer/worker.log
stdout_logfile_maxbytes=100MB
stdout_logfile_backups=5
```

**2. Start Services:**
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start database-viewer
sudo supervisorctl start database-viewer-worker
```

### Step 7: Monitoring and Logging

**1. Log Configuration:**
```python
# config/logging.py
import logging
import logging.handlers
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }

        # Add exception info if present
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)

        # Add custom fields
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        if hasattr(record, 'query_hash'):
            log_entry['query_hash'] = record.query_hash
        if hasattr(record, 'execution_time'):
            log_entry['execution_time_ms'] = record.execution_time

        return json.dumps(log_entry)

def setup_logging():
    # Create logger
    logger = logging.getLogger('database_viewer')
    logger.setLevel(logging.INFO)

    # Create file handler with rotation
    handler = logging.handlers.RotatingFileHandler(
        '/var/log/database-viewer/app.log',
        maxBytes=100*1024*1024,  # 100MB
        backupCount=5
    )

    # Set formatter
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)

    # Security audit logger
    security_logger = logging.getLogger('security')
    security_handler = logging.handlers.RotatingFileHandler(
        '/var/log/database-viewer/security.log',
        maxBytes=50*1024*1024,  # 50MB
        backupCount=10
    )
    security_handler.setFormatter(JSONFormatter())
    security_logger.addHandler(security_handler)

    return logger, security_logger
```

**2. Health Monitoring:**
```python
# monitoring/health.py
from fastapi import APIRouter
from typing import Dict, Any
import psutil
import sqlite3
from datetime import datetime

router = APIRouter()

@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """Comprehensive health check endpoint"""

    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {}
    }

    # Database connectivity
    try:
        conn = sqlite3.connect("/var/lib/database-viewer/databases/step0_original_data.sqlite")
        conn.execute("SELECT 1")
        conn.close()
        health_status["checks"]["database"] = {"status": "healthy", "response_time_ms": 5}
    except Exception as e:
        health_status["checks"]["database"] = {"status": "unhealthy", "error": str(e)}
        health_status["status"] = "unhealthy"

    # Redis connectivity
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        health_status["checks"]["redis"] = {"status": "healthy"}
    except Exception as e:
        health_status["checks"]["redis"] = {"status": "unhealthy", "error": str(e)}

    # System resources
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')

    health_status["checks"]["system"] = {
        "cpu_percent": cpu_percent,
        "memory_percent": memory.percent,
        "disk_percent": disk.percent,
        "status": "healthy" if all([cpu_percent < 90, memory.percent < 90, disk.percent < 90]) else "warning"
    }

    # Application metrics
    health_status["metrics"] = {
        "active_connections": 0,  # Would be populated from connection pool
        "queries_last_hour": 0,   # Would be populated from Redis
        "cache_hit_rate": 0.85    # Would be populated from cache metrics
    }

    return health_status

@router.get("/metrics")
async def prometheus_metrics():
    """Prometheus-compatible metrics endpoint"""
    # Implementation would depend on prometheus_client library
    pass
```

### Step 8: Backup and Recovery

**1. Automated Backup Script:**
```bash
#!/bin/bash
# /opt/database-viewer/scripts/backup.sh

set -euo pipefail

BACKUP_DIR="/var/lib/database-viewer/backups"
DATABASE_DIR="/var/lib/database-viewer/databases"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

# Create backup directory
mkdir -p "$BACKUP_DIR/$TIMESTAMP"

# Backup databases
for db in "$DATABASE_DIR"/*.sqlite "$DATABASE_DIR"/*.db; do
    if [ -f "$db" ]; then
        filename=$(basename "$db")
        echo "Backing up $filename..."

        # Create WAL checkpoint and backup
        sqlite3 "$db" "PRAGMA wal_checkpoint(TRUNCATE);"
        cp "$db" "$BACKUP_DIR/$TIMESTAMP/$filename"

        # Verify backup integrity
        sqlite3 "$BACKUP_DIR/$TIMESTAMP/$filename" "PRAGMA integrity_check;" > /dev/null

        # Compress backup
        gzip "$BACKUP_DIR/$TIMESTAMP/$filename"

        echo "✓ Backup completed: $filename.gz"
    fi
done

# Backup configuration
tar -czf "$BACKUP_DIR/$TIMESTAMP/config.tar.gz" -C /opt/database-viewer config/

# Clean old backups
find "$BACKUP_DIR" -type d -name "20*" -mtime +$RETENTION_DAYS -exec rm -rf {} \;

echo "🎉 Backup completed successfully: $TIMESTAMP"

# Send notification (optional)
curl -X POST -H 'Content-type: application/json' \
    --data "{\"text\":\"Database backup completed: $TIMESTAMP\"}" \
    "$SLACK_WEBHOOK_URL" 2>/dev/null || true
```

**2. Backup Cron Job:**
```bash
# Add to crontab
crontab -e

# Daily backup at 2 AM
0 2 * * * /opt/database-viewer/scripts/backup.sh >> /var/log/database-viewer/backup.log 2>&1

# Weekly full system backup (Sundays at 1 AM)
0 1 * * 0 /opt/database-viewer/scripts/full-backup.sh >> /var/log/database-viewer/backup.log 2>&1
```

### Step 9: Testing and Validation

**1. Security Testing:**
```bash
# Run security tests
python -m pytest tests/security/ -v

# SQL injection tests
python tests/security/test_sql_injection.py

# Authentication tests
python tests/security/test_auth.py

# Rate limiting tests
python tests/security/test_rate_limits.py
```

**2. Performance Testing:**
```bash
# Load testing with Locust
pip install locust
locust -f tests/performance/locustfile.py --host=https://database-viewer.local
```

**3. Penetration Testing:**
```bash
# OWASP ZAP automated scan
docker run -t owasp/zap2docker-stable zap-baseline.py \
    -t https://database-viewer.local \
    -J zap-report.json

# Nmap port scan
nmap -sS -O database-viewer.local
```

### Step 10: Go-Live Checklist

**Security Checklist:**
- [ ] SSL/TLS certificate installed and configured
- [ ] All default passwords changed
- [ ] File permissions set correctly (640 for databases, 600 for config)
- [ ] Firewall rules configured and enabled
- [ ] Rate limiting enabled and tested
- [ ] SQL injection protection active
- [ ] Authentication system configured
- [ ] Audit logging enabled
- [ ] Backup system operational
- [ ] Security headers configured in Nginx

**Performance Checklist:**
- [ ] Database optimization applied (WAL mode, proper indexes)
- [ ] Connection pooling configured
- [ ] Caching enabled (Redis)
- [ ] Query timeout limits set
- [ ] Export size limits configured
- [ ] Nginx proxy buffering optimized
- [ ] Log rotation configured
- [ ] Monitoring and alerting setup

**Operational Checklist:**
- [ ] Health check endpoint responding
- [ ] Metrics collection working
- [ ] Backup schedule tested
- [ ] Recovery procedure documented and tested
- [ ] Error handling and logging verified
- [ ] Documentation updated
- [ ] Team training completed
- [ ] Incident response plan in place

---

**Security Contact**: security@goeduitje.com
**Emergency Support**: +31-20-1234567
**Documentation**: https://docs.database-viewer.com
**Status Page**: https://status.database-viewer.com