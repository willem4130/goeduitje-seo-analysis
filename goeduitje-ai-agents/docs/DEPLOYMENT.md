# GoedUitje AI Agents - Production Deployment Guide

## Deployment Overview

The GoedUitje AI Agents system can be deployed in multiple configurations:

- **Standalone Server**: Single machine deployment for small-medium scale
- **Containerized**: Docker-based deployment for scalability
- **Cloud Native**: Kubernetes deployment for enterprise scale
- **Serverless**: AWS Lambda/Azure Functions for cost optimization

## Prerequisites

### System Requirements

**Minimum Requirements:**
- CPU: 4 cores, 2.4GHz
- RAM: 8GB
- Storage: 50GB SSD
- Python: 3.11+
- Network: Stable internet connection for AI APIs

**Recommended Production:**
- CPU: 8 cores, 3.0GHz
- RAM: 16GB
- Storage: 100GB SSD
- Load Balancer: Nginx/HAProxy
- Database: PostgreSQL (for high volume)

### Dependencies

**Core Services:**
- OpenRouter API access (for LLM models)
- SQLite/PostgreSQL database
- Redis (optional, for caching)
- Nginx (for reverse proxy)

**External APIs:**
- Social Media APIs (optional, for publishing)
- Analytics services (optional, for tracking)

## Environment Configuration

### 1. Environment Variables

Create production `.env` file:

```bash
# Copy example configuration
cp .env.example .env

# Edit production values
nano .env
```

**Production Environment Variables:**

```env
# AI Service Configuration
OPENROUTER_API_KEY=your_production_openrouter_key
OPENAI_API_KEY=your_openai_key  # Fallback
ANTHROPIC_API_KEY=your_anthropic_key  # Fallback

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/goeduitje_prod
CACHE_DATABASE_PATH=/var/lib/goeduitje/cache.db

# Application Configuration
DEBUG=False
LOG_LEVEL=INFO
WEB_HOST=127.0.0.1  # Bind to localhost (behind proxy)
WEB_PORT=8000
SECRET_KEY=your_32_character_secret_key_here

# Content Generation Settings
GENERATION_TIMEOUT=45  # Increased for production
QUALITY_THRESHOLD=0.85  # Higher threshold for production
MAX_RETRIES=5

# Performance Settings
WORKERS=4  # Number of worker processes
CACHE_EXPIRY_HOURS=6  # More frequent cache refresh
MAX_CACHE_SIZE_MB=500  # Larger cache for production

# Security Settings
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com

# Monitoring
SENTRY_DSN=your_sentry_dsn_for_error_tracking
LOG_FILE=/var/log/goeduitje/app.log
```

### 2. Database Setup

#### PostgreSQL Setup (Recommended for Production)

```bash
# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# Create database and user
sudo -u postgres createdb goeduitje_prod
sudo -u postgres createuser goeduitje_user
sudo -u postgres psql -c "ALTER USER goeduitje_user WITH ENCRYPTED PASSWORD 'your_secure_password';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE goeduitje_prod TO goeduitje_user;"
```

#### Database Migration

```bash
# Run database migrations
python scripts/setup_database.py --production

# Create initial data
python scripts/seed_production_data.py
```

### 3. Directory Structure

Create production directory structure:

```bash
# Application directories
sudo mkdir -p /opt/goeduitje-ai-agents
sudo mkdir -p /var/lib/goeduitje/{data,cache,logs}
sudo mkdir -p /var/log/goeduitje

# Set permissions
sudo chown -R goeduitje:goeduitje /opt/goeduitje-ai-agents
sudo chown -R goeduitje:goeduitje /var/lib/goeduitje
sudo chown -R goeduitje:goeduitje /var/log/goeduitje

# Copy application files
sudo cp -r * /opt/goeduitje-ai-agents/
```

## Deployment Methods

### Method 1: Standalone Server Deployment

#### 1. System Setup

```bash
# Create system user
sudo useradd -r -s /bin/false goeduitje

# Install system dependencies
sudo apt-get update
sudo apt-get install python3.11 python3.11-venv nginx postgresql redis-server

# Create virtual environment
cd /opt/goeduitje-ai-agents
sudo -u goeduitje python3.11 -m venv venv
sudo -u goeduitje venv/bin/pip install -r requirements.txt
```

#### 2. Systemd Service

Create `/etc/systemd/system/goeduitje-api.service`:

```ini
[Unit]
Description=GoedUitje AI Agents API Server
After=network.target postgresql.service

[Service]
Type=notify
User=goeduitje
Group=goeduitje
WorkingDirectory=/opt/goeduitje-ai-agents
Environment=PATH=/opt/goeduitje-ai-agents/venv/bin
EnvironmentFile=/opt/goeduitje-ai-agents/.env
ExecStart=/opt/goeduitje-ai-agents/venv/bin/uvicorn web_interface.app:app --host 127.0.0.1 --port 8000 --workers 4
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always
RestartSec=10

# Security settings
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=/var/lib/goeduitje /var/log/goeduitje

[Install]
WantedBy=multi-user.target
```

#### 3. Background Services

Create learning system service `/etc/systemd/system/goeduitje-learning.service`:

```ini
[Unit]
Description=GoedUitje AI Learning System
After=network.target postgresql.service

[Service]
Type=simple
User=goeduitje
Group=goeduitje
WorkingDirectory=/opt/goeduitje-ai-agents
Environment=PATH=/opt/goeduitje-ai-agents/venv/bin
EnvironmentFile=/opt/goeduitje-ai-agents/.env
ExecStart=/opt/goeduitje-ai-agents/venv/bin/python cli_tools/learning_system_cli.py start-continuous
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
```

#### 4. Start Services

```bash
# Enable and start services
sudo systemctl enable goeduitje-api goeduitje-learning
sudo systemctl start goeduitje-api goeduitje-learning

# Check status
sudo systemctl status goeduitje-api
sudo systemctl status goeduitje-learning
```

#### 5. Nginx Configuration

Create `/etc/nginx/sites-available/goeduitje`:

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;

    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/api.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/m;
    limit_req_zone $binary_remote_addr zone=generate:10m rate=2r/m;

    # Main API endpoints
    location /api/ {
        limit_req zone=api burst=20 nodelay;
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeout settings
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Content generation (stricter rate limiting)
    location /api/generate {
        limit_req zone=generate burst=3 nodelay;
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Extended timeout for content generation
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
    }

    # Health check endpoint (no rate limiting)
    location /api/health {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        access_log off;
    }

    # Static files (if any)
    location /static/ {
        alias /opt/goeduitje-ai-agents/web_interface/static/;
        expires 30d;
        add_header Cache-Control "public, no-transform";
    }
}
```

Enable the site:

```bash
sudo ln -s /etc/nginx/sites-available/goeduitje /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Method 2: Docker Deployment

#### 1. Dockerfile

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN groupadd -r goeduitje && useradd -r -g goeduitje goeduitje

# Set work directory
WORKDIR /app

# Copy requirements first (for better caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories and set permissions
RUN mkdir -p /app/data/insights_cache /app/logs \
    && chown -R goeduitje:goeduitje /app

# Switch to non-root user
USER goeduitje

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

# Start command
CMD ["uvicorn", "web_interface.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

#### 2. Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  goeduitje-api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://goeduitje:${DB_PASSWORD}@postgres:5432/goeduitje
      - REDIS_URL=redis://redis:6379
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    depends_on:
      - postgres
      - redis
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  goeduitje-learning:
    build: .
    command: python cli_tools/learning_system_cli.py start-continuous
    environment:
      - DATABASE_URL=postgresql://goeduitje:${DB_PASSWORD}@postgres:5432/goeduitje
      - REDIS_URL=redis://redis:6379
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=goeduitje
      - POSTGRES_USER=goeduitje
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl/certs
    depends_on:
      - goeduitje-api
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

#### 3. Deploy with Docker Compose

```bash
# Set environment variables
echo "DB_PASSWORD=your_secure_password" > .env

# Build and start services
docker-compose up --build -d

# Check status
docker-compose ps
docker-compose logs goeduitje-api
```

### Method 3: Kubernetes Deployment

#### 1. ConfigMap

Create `k8s/configmap.yaml`:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: goeduitje-config
data:
  DEBUG: "False"
  LOG_LEVEL: "INFO"
  WEB_HOST: "0.0.0.0"
  WEB_PORT: "8000"
  GENERATION_TIMEOUT: "45"
  QUALITY_THRESHOLD: "0.85"
  MAX_RETRIES: "5"
  WORKERS: "4"
```

#### 2. Secret

Create `k8s/secret.yaml`:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: goeduitje-secrets
type: Opaque
stringData:
  OPENROUTER_API_KEY: your_openrouter_api_key
  DATABASE_URL: postgresql://user:password@postgres:5432/goeduitje
  SECRET_KEY: your_32_character_secret_key
```

#### 3. Deployment

Create `k8s/deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: goeduitje-api
  labels:
    app: goeduitje-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: goeduitje-api
  template:
    metadata:
      labels:
        app: goeduitje-api
    spec:
      containers:
      - name: goeduitje-api
        image: goeduitje/ai-agents:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: goeduitje-config
        - secretRef:
            name: goeduitje-secrets
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 60
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
        volumeMounts:
        - name: data-volume
          mountPath: /app/data
      volumes:
      - name: data-volume
        persistentVolumeClaim:
          claimName: goeduitje-data-pvc
```

#### 4. Service and Ingress

Create `k8s/service.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: goeduitje-api-service
spec:
  selector:
    app: goeduitje-api
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: goeduitje-ingress
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/rate-limit: "10"
    nginx.ingress.kubernetes.io/rate-limit-window: "1m"
spec:
  tls:
  - hosts:
    - api.yourdomain.com
    secretName: goeduitje-tls
  rules:
  - host: api.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: goeduitje-api-service
            port:
              number: 80
```

#### 5. Deploy to Kubernetes

```bash
# Apply configurations
kubectl apply -f k8s/

# Check deployment status
kubectl get pods
kubectl get services
kubectl get ingress

# View logs
kubectl logs -f deployment/goeduitje-api
```

## Monitoring and Observability

### 1. Application Monitoring

#### Prometheus Metrics

Add to your application (add to requirements.txt):

```txt
prometheus-client>=0.17.0
```

Create metrics endpoint:

```python
from prometheus_client import Counter, Histogram, Gauge, generate_latest

# Metrics
content_generated_total = Counter('content_generated_total', 'Total content generated', ['platform', 'status'])
generation_duration = Histogram('content_generation_duration_seconds', 'Content generation time')
cultural_score_gauge = Gauge('cultural_authenticity_score', 'Cultural authenticity score', ['content_id'])

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

#### Log Configuration

Create `logging.conf`:

```ini
[loggers]
keys=root,goeduitje

[handlers]
keys=consoleHandler,fileHandler

[formatters]
keys=simpleFormatter,detailedFormatter

[logger_root]
level=INFO
handlers=consoleHandler,fileHandler

[logger_goeduitje]
level=DEBUG
handlers=consoleHandler,fileHandler
qualname=goeduitje
propagate=0

[handler_consoleHandler]
class=StreamHandler
level=INFO
formatter=simpleFormatter
args=(sys.stdout,)

[handler_fileHandler]
class=handlers.RotatingFileHandler
level=DEBUG
formatter=detailedFormatter
args=('/var/log/goeduitje/app.log', 'midnight', 1, 30)

[formatter_simpleFormatter]
format=%(asctime)s - %(name)s - %(levelname)s - %(message)s

[formatter_detailedFormatter]
format=%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s - %(message)s
```

### 2. Health Checks

Enhanced health check endpoint:

```python
@app.get("/api/health/detailed")
async def detailed_health():
    checks = {
        "database": await check_database_connection(),
        "ai_api": await check_ai_api_availability(),
        "learning_system": check_learning_system_status(),
        "disk_space": check_disk_space(),
        "memory_usage": check_memory_usage()
    }

    overall_status = "healthy" if all(checks.values()) else "unhealthy"

    return {
        "status": overall_status,
        "timestamp": datetime.now().isoformat(),
        "checks": checks,
        "version": "1.0.0"
    }
```

### 3. Performance Monitoring

#### Database Query Monitoring

```python
import time
from functools import wraps

def monitor_db_query(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            db_query_duration.observe(duration)
            return result
        except Exception as e:
            db_errors_total.inc()
            raise
    return wrapper
```

#### Content Generation Monitoring

```python
def monitor_content_generation(platform: str):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time

                # Record metrics
                content_generated_total.labels(platform=platform, status='success').inc()
                generation_duration.observe(duration)

                # Record cultural score if available
                if hasattr(result, 'cultural_authenticity_score'):
                    cultural_score_gauge.labels(content_id=result.id).set(
                        result.cultural_authenticity_score
                    )

                return result
            except Exception as e:
                content_generated_total.labels(platform=platform, status='error').inc()
                raise
        return wrapper
    return decorator
```

## Security Configuration

### 1. API Security

```python
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware

# Add security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["yourdomain.com", "*.yourdomain.com"]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)
```

### 2. Rate Limiting

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/generate")
@limiter.limit("10/minute")
async def generate_content(request: Request, brief: ContentBriefRequest):
    # Implementation
    pass
```

### 3. Input Validation

```python
from pydantic import validator, Field

class ContentBriefRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=200)
    platform: str = Field(..., regex="^(instagram|facebook|linkedin|twitter)$")
    content_pillar: str = Field(..., min_length=3, max_length=100)

    @validator('topic')
    def validate_topic(cls, v):
        # Check for inappropriate content
        inappropriate_keywords = ['spam', 'hate', 'violence']
        if any(keyword in v.lower() for keyword in inappropriate_keywords):
            raise ValueError('Topic contains inappropriate content')
        return v
```

## Backup and Recovery

### 1. Database Backup

Create backup script `scripts/backup_database.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/var/backups/goeduitje"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DB_HOST="localhost"
DB_NAME="goeduitje_prod"
DB_USER="goeduitje_user"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# PostgreSQL backup
pg_dump -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" | gzip > "$BACKUP_DIR/goeduitje_${TIMESTAMP}.sql.gz"

# Keep only last 30 days of backups
find "$BACKUP_DIR" -name "goeduitje_*.sql.gz" -mtime +30 -delete

echo "Database backup completed: goeduitje_${TIMESTAMP}.sql.gz"
```

### 2. Application Data Backup

```bash
#!/bin/bash

# Backup application data
tar -czf "/var/backups/goeduitje/data_${TIMESTAMP}.tar.gz" \
    /var/lib/goeduitje/data \
    /var/lib/goeduitje/cache \
    /opt/goeduitje-ai-agents/data

# Backup configuration
tar -czf "/var/backups/goeduitje/config_${TIMESTAMP}.tar.gz" \
    /opt/goeduitje-ai-agents/.env \
    /opt/goeduitje-ai-agents/data/*.json
```

### 3. Automated Backup with Cron

```bash
# Edit crontab
sudo crontab -e

# Add backup jobs
0 2 * * * /opt/goeduitje-ai-agents/scripts/backup_database.sh
30 2 * * * /opt/goeduitje-ai-agents/scripts/backup_data.sh
```

### 4. Recovery Procedures

```bash
# Database recovery
gunzip -c /var/backups/goeduitje/goeduitje_YYYYMMDD_HHMMSS.sql.gz | \
    psql -h localhost -U goeduitje_user -d goeduitje_prod

# Data recovery
cd /
tar -xzf /var/backups/goeduitje/data_YYYYMMDD_HHMMSS.tar.gz

# Restart services
sudo systemctl restart goeduitje-api goeduitje-learning
```

## Performance Optimization

### 1. Database Optimization

```sql
-- Create indexes for better performance
CREATE INDEX CONCURRENTLY idx_social_posts_platform ON social_posts(platform);
CREATE INDEX CONCURRENTLY idx_social_posts_created_at ON social_posts(created_at);
CREATE INDEX CONCURRENTLY idx_engagement_metrics_post_id ON engagement_metrics(post_id);

-- Analyze tables
ANALYZE social_posts;
ANALYZE engagement_metrics;
```

### 2. Caching Strategy

```python
import redis
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_result(expiry=3600):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            cached_result = redis_client.get(cache_key)

            if cached_result:
                return json.loads(cached_result)

            result = func(*args, **kwargs)
            redis_client.setex(cache_key, expiry, json.dumps(result))
            return result
        return wrapper
    return decorator

@cache_result(expiry=1800)  # Cache for 30 minutes
def analyze_content_performance(platform: str, days: int):
    # Expensive analysis operation
    pass
```

### 3. Connection Pooling

```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600
)
```

## Troubleshooting

### Common Deployment Issues

1. **Permission Errors**
   ```bash
   sudo chown -R goeduitje:goeduitje /opt/goeduitje-ai-agents
   sudo chmod +x /opt/goeduitje-ai-agents/scripts/*.py
   ```

2. **Database Connection Issues**
   ```bash
   # Test database connection
   sudo -u goeduitje psql -h localhost -U goeduitje_user -d goeduitje_prod -c "SELECT 1;"

   # Check PostgreSQL status
   sudo systemctl status postgresql
   ```

3. **API Key Issues**
   ```bash
   # Verify environment variables
   sudo -u goeduitje env | grep OPENROUTER_API_KEY

   # Test API connectivity
   curl -H "Authorization: Bearer $OPENROUTER_API_KEY" https://openrouter.ai/api/v1/models
   ```

4. **Service Startup Issues**
   ```bash
   # Check service logs
   sudo journalctl -u goeduitje-api -f

   # Verify configuration
   sudo -u goeduitje /opt/goeduitje-ai-agents/venv/bin/python -c "from web_interface.app import app; print('Config OK')"
   ```

### Performance Troubleshooting

1. **High Memory Usage**
   ```bash
   # Monitor memory usage
   ps aux --sort=-%mem | grep goeduitje

   # Adjust worker count
   # Edit /etc/systemd/system/goeduitje-api.service
   # Change --workers parameter
   ```

2. **Slow Response Times**
   ```bash
   # Check database performance
   sudo -u postgres psql -d goeduitje_prod -c "SELECT * FROM pg_stat_activity WHERE state = 'active';"

   # Monitor API response times
   curl -w "@curl-format.txt" -o /dev/null -s "http://localhost:8000/api/health"
   ```

3. **AI API Timeouts**
   ```bash
   # Increase timeout in .env
   GENERATION_TIMEOUT=60

   # Restart services
   sudo systemctl restart goeduitje-api
   ```

This deployment guide covers comprehensive production deployment scenarios. The system is now ready for enterprise-scale deployment with proper monitoring, security, and performance optimization.