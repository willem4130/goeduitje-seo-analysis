# GoedUitje AI Agents - Troubleshooting Guide

## Quick Diagnostic Checklist

When experiencing issues, run through this checklist first:

```bash
# 1. Check system health
python demo_agent_pipeline.py --health-check

# 2. Verify environment variables
python -c "import os; print('OPENROUTER_API_KEY:', 'SET' if os.getenv('OPENROUTER_API_KEY') else 'MISSING')"

# 3. Test database connection
python -c "import sqlite3; sqlite3.connect('content_calendar.db').execute('SELECT 1').fetchone(); print('Database: OK')"

# 4. Run basic functionality test
python cli_tools/generate_content.py --topic "test" --platform instagram --pillar "General" --debug

# 5. Check learning system status
python cli_tools/learning_system_cli.py status
```

## Common Issues and Solutions

### Installation and Setup Issues

#### Issue: ImportError or ModuleNotFoundError

**Symptoms:**
```bash
ImportError: No module named 'openai'
ModuleNotFoundError: No module named 'agents'
```

**Solutions:**

1. **Verify Virtual Environment**
   ```bash
   # Check if venv is activated
   which python
   # Should show path with /venv/bin/python

   # Activate if needed
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate     # Windows
   ```

2. **Reinstall Dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt

   # If issues persist, clear cache
   pip cache purge
   pip install --no-cache-dir -r requirements.txt
   ```

3. **Python Path Issues**
   ```bash
   # Add current directory to Python path
   export PYTHONPATH="${PYTHONPATH}:$(pwd)"

   # Or run with module syntax
   python -m cli_tools.generate_content --help
   ```

#### Issue: Permission Denied Errors

**Symptoms:**
```bash
PermissionError: [Errno 13] Permission denied: 'data/insights_cache'
```

**Solutions:**

1. **Fix Directory Permissions**
   ```bash
   # Create directories with correct permissions
   mkdir -p data/insights_cache data/performance_feedback logs
   chmod 755 data/ data/insights_cache/ data/performance_feedback/ logs/

   # Fix file permissions
   find . -name "*.py" -exec chmod +x {} \;
   ```

2. **User Permissions (Linux/Mac)**
   ```bash
   # Change ownership if needed
   sudo chown -R $USER:$USER .

   # Or run with proper user
   sudo -u yourusername python cli_tools/generate_content.py ...
   ```

### API and Authentication Issues

#### Issue: OpenRouter API Key Problems

**Symptoms:**
```bash
OpenAI API Error: 401 Unauthorized
Authentication failed
Invalid API key provided
```

**Solutions:**

1. **Verify API Key Setup**
   ```bash
   # Check if .env file exists and has correct format
   cat .env | grep OPENROUTER_API_KEY

   # Key should start with 'sk-or-'
   # Example: OPENROUTER_API_KEY=sk-or-v1-1234567890abcdef...
   ```

2. **Test API Key Validity**
   ```bash
   # Test API key with curl
   curl -H "Authorization: Bearer $OPENROUTER_API_KEY" \
        -H "Content-Type: application/json" \
        https://openrouter.ai/api/v1/models
   ```

3. **Environment Variable Loading**
   ```python
   # Test in Python
   import os
   from dotenv import load_dotenv

   load_dotenv()
   api_key = os.getenv('OPENROUTER_API_KEY')
   print(f"API Key loaded: {'Yes' if api_key else 'No'}")
   print(f"Key starts correctly: {api_key.startswith('sk-or-') if api_key else 'N/A'}")
   ```

4. **API Key Renewal**
   ```bash
   # If key is expired or invalid
   # 1. Go to https://openrouter.ai/keys
   # 2. Generate new API key
   # 3. Update .env file
   # 4. Restart application
   ```

#### Issue: Rate Limiting

**Symptoms:**
```bash
OpenAI API Error: 429 Too Many Requests
Rate limit exceeded
```

**Solutions:**

1. **Implement Retry Logic**
   ```python
   import time
   import random

   def retry_with_backoff(func, max_retries=3):
       for attempt in range(max_retries):
           try:
               return func()
           except Exception as e:
               if "429" in str(e) and attempt < max_retries - 1:
                   wait_time = (2 ** attempt) + random.uniform(0, 1)
                   time.sleep(wait_time)
                   continue
               raise
   ```

2. **Adjust Rate Limits**
   ```bash
   # Add to .env
   MAX_REQUESTS_PER_MINUTE=10
   REQUEST_TIMEOUT=60

   # Use batch processing for multiple requests
   python cli_tools/generate_content.py --batch batch_file.json --delay 6
   ```

3. **Use Alternative Models**
   ```bash
   # Try different model if specific one is rate-limited
   export MODEL_NAME="anthropic/claude-3-sonnet"
   # or
   export MODEL_NAME="openai/gpt-3.5-turbo"
   ```

### Database Issues

#### Issue: Database Connection Failures

**Symptoms:**
```bash
sqlite3.OperationalError: no such table: social_posts
sqlite3.OperationalError: database is locked
OperationalError: (sqlite3.OperationalError) disk I/O error
```

**Solutions:**

1. **Database File Issues**
   ```bash
   # Check if database file exists and is readable
   ls -la *.db *.sqlite

   # Check database integrity
   sqlite3 content_calendar.db "PRAGMA integrity_check;"

   # Create database if missing
   python scripts/setup_database.py
   ```

2. **Database Lock Issues**
   ```bash
   # Kill processes using database
   lsof content_calendar.db
   kill -9 [PID]

   # Or restart system services
   sudo systemctl restart goeduitje-api
   ```

3. **Database Corruption**
   ```bash
   # Backup and repair database
   cp content_calendar.db content_calendar.db.backup
   sqlite3 content_calendar.db ".backup content_calendar_repaired.db"
   mv content_calendar_repaired.db content_calendar.db
   ```

4. **Disk Space Issues**
   ```bash
   # Check disk space
   df -h .

   # Clean up old files if needed
   find . -name "*.log" -mtime +7 -delete
   find data/insights_cache/ -name "*.json" -mtime +30 -delete
   ```

#### Issue: PostgreSQL Connection Problems (Production)

**Symptoms:**
```bash
psycopg2.OperationalError: could not connect to server
FATAL: password authentication failed
connection to server ... failed
```

**Solutions:**

1. **Check PostgreSQL Service**
   ```bash
   sudo systemctl status postgresql
   sudo systemctl start postgresql

   # Check if PostgreSQL is listening
   netstat -ln | grep 5432
   ```

2. **Verify Database Credentials**
   ```bash
   # Test connection manually
   psql -h localhost -U goeduitje_user -d goeduitje_prod

   # Check database exists
   sudo -u postgres psql -c "\l" | grep goeduitje
   ```

3. **Fix Authentication**
   ```bash
   # Edit pg_hba.conf for local connections
   sudo nano /etc/postgresql/*/main/pg_hba.conf

   # Add or modify line:
   local   goeduitje_prod    goeduitje_user                md5

   # Restart PostgreSQL
   sudo systemctl restart postgresql
   ```

### Content Generation Issues

#### Issue: Poor Content Quality

**Symptoms:**
- Low cultural authenticity scores
- Content doesn't match Dutch cultural expectations
- Brand voice compliance failures

**Solutions:**

1. **Review Brand Voice Rules**
   ```bash
   # Check brand voice configuration
   cat data/brand_voice_rules.json

   # Validate configuration
   python -c "import json; json.load(open('data/brand_voice_rules.json')); print('Config OK')"
   ```

2. **Adjust Cultural Parameters**
   ```json
   {
     "cultural_authenticity": {
       "dutch_directness": 0.9,
       "cultural_sensitivity": 0.95,
       "seasonal_awareness": 0.8
     },
     "language_patterns": {
       "formality_level": "casual_professional",
       "regional_preferences": "netherlands"
     }
   }
   ```

3. **Content Debugging**
   ```bash
   # Generate with debug mode
   python cli_tools/generate_content.py \
       --topic "test content" \
       --platform instagram \
       --pillar "Cultural Education" \
       --debug \
       --verbose
   ```

4. **Manual Content Review**
   ```bash
   # Enable human validation
   python cli_tools/validate_content.py \
       --content-file generated_content.json \
       --require-human-approval \
       --cultural-expert-review
   ```

#### Issue: Content Generation Timeouts

**Symptoms:**
```bash
TimeoutError: Content generation exceeded 30 seconds
OpenAI API Error: Request timeout
```

**Solutions:**

1. **Increase Timeout Settings**
   ```bash
   # Add to .env
   GENERATION_TIMEOUT=60
   REQUEST_TIMEOUT=90

   # Restart application
   ```

2. **Simplify Content Brief**
   ```python
   # Use simpler, more focused briefs
   brief = ContentBrief(
       topic="Simple workshop topic",
       platform="instagram",
       content_pillar="General",
       target_audience="general",
       key_message="Short, clear message"
   )
   ```

3. **Batch Processing**
   ```bash
   # Process content in smaller batches
   python cli_tools/generate_content.py \
       --batch small_batch.json \
       --timeout 45 \
       --retry-failed
   ```

### Learning System Issues

#### Issue: Learning Cycles Failing

**Symptoms:**
```bash
LearningCycleError: Insufficient data for learning
ModelRefinementError: Unable to update weights
```

**Solutions:**

1. **Check Data Availability**
   ```bash
   # Verify sufficient performance data
   python cli_tools/learning_system_cli.py analyze-performance --days 30

   # Should show minimum 10-20 data points for learning
   ```

2. **Force Learning Cycle**
   ```bash
   # Force learning even with limited data
   python cli_tools/learning_system_cli.py run-cycle --force --min-samples 5
   ```

3. **Reset Learning System**
   ```bash
   # Reset learning system if corrupted
   rm -rf data/performance_feedback/learning_history/
   python cli_tools/learning_system_cli.py initialize --fresh
   ```

4. **Debug Learning Process**
   ```bash
   # Run with detailed logging
   export LOG_LEVEL=DEBUG
   python cli_tools/learning_system_cli.py run-cycle --debug --trace
   ```

#### Issue: Accuracy Not Improving

**Symptoms:**
- Learning cycles complete but accuracy remains low
- Cultural authenticity scores don't improve
- Engagement predictions remain poor

**Solutions:**

1. **Adjust Learning Parameters**
   ```json
   {
     "learning_parameters": {
       "learning_rate": 0.05,
       "minimum_samples_for_refinement": 5,
       "accuracy_threshold": 0.2,
       "confidence_threshold": 0.6
     }
   }
   ```

2. **Review Performance Data Quality**
   ```bash
   # Check data quality
   python cli_tools/analyze_data.py --data-quality-check

   # Look for:
   # - Sufficient variety in content types
   # - Balanced platform distribution
   # - Complete engagement metrics
   ```

3. **Manual Model Tuning**
   ```python
   # Manually adjust weights if needed
   from agents.model_refinement import ModelRefinementAgent

   agent = ModelRefinementAgent(...)
   agent.manual_weight_adjustment({
       'cultural_context': 1.2,
       'dutch_directness': 0.9,
       'engagement_factors': 1.1
   })
   ```

### Performance Issues

#### Issue: High Memory Usage

**Symptoms:**
```bash
MemoryError: Unable to allocate memory
System becomes unresponsive
OOM killer activated
```

**Solutions:**

1. **Monitor Memory Usage**
   ```bash
   # Check current memory usage
   python -c "import psutil; print(f'Memory: {psutil.virtual_memory().percent}%')"

   # Monitor during operation
   watch -n 5 'ps aux --sort=-%mem | grep python'
   ```

2. **Optimize Memory Settings**
   ```bash
   # Add to .env
   CACHE_EXPIRY_HOURS=1
   MAX_CACHE_SIZE_MB=100
   BATCH_SIZE=5

   # Clear cache periodically
   python -c "
   import shutil
   shutil.rmtree('data/insights_cache', ignore_errors=True)
   "
   ```

3. **Process Management**
   ```bash
   # Reduce worker processes
   # In systemd service file or .env:
   WORKERS=2

   # Restart with new settings
   sudo systemctl restart goeduitje-api
   ```

#### Issue: Slow Response Times

**Symptoms:**
- API requests taking > 30 seconds
- Content generation very slow
- Database queries timing out

**Solutions:**

1. **Database Optimization**
   ```sql
   -- Add indexes for better performance
   CREATE INDEX IF NOT EXISTS idx_social_posts_platform ON social_posts(platform);
   CREATE INDEX IF NOT EXISTS idx_social_posts_created_at ON social_posts(created_at);

   -- Analyze query performance
   EXPLAIN ANALYZE SELECT * FROM social_posts WHERE platform='instagram';
   ```

2. **Enable Caching**
   ```python
   # Add Redis caching if available
   import redis

   # Or use file-based caching
   from functools import lru_cache

   @lru_cache(maxsize=100)
   def expensive_analysis(platform: str, days: int):
       # Analysis code here
       pass
   ```

3. **Async Processing**
   ```bash
   # Use background processing for heavy tasks
   python cli_tools/generate_content.py \
       --batch large_batch.json \
       --async \
       --background
   ```

## Testing and Validation

### Running Diagnostic Tests

```bash
# Complete system test
python cli_tools/run_tests.py --comprehensive

# Specific component tests
python -m pytest tests/test_content_generation.py -v
python -m pytest tests/test_analysis_agent.py -v
python -m pytest tests/test_learning_system.py -v

# Performance benchmarks
python cli_tools/run_tests.py --performance-only

# Cultural authenticity validation
python -m pytest tests/test_content_generation_brand_voice.py -v
```

### Health Check Commands

```bash
# System health overview
python demo_agent_pipeline.py --health-check

# Detailed component health
python -c "
from agents.analysis_agent import AnalysisAgent
from agents.content_generation_agent import ContentGenerationAgent
from agents.quality_validator import QualityValidator

print('Testing components...')
try:
    agent = AnalysisAgent('content_calendar.db')
    print('✅ Analysis Agent: OK')
except Exception as e:
    print(f'❌ Analysis Agent: {e}')

try:
    gen_agent = ContentGenerationAgent('data/brand_voice_rules.json', 'data/platform_optimization/')
    print('✅ Content Generation Agent: OK')
except Exception as e:
    print(f'❌ Content Generation Agent: {e}')
"
```

### Log Analysis

```bash
# Check application logs
tail -f logs/application.log

# Filter for errors
grep -i error logs/application.log | tail -20

# Check system logs
sudo journalctl -u goeduitje-api -f

# Performance analysis
grep "generation_duration" logs/application.log | awk '{print $NF}' | sort -n
```

## Environment-Specific Issues

### Development Environment

**Common Issues:**
- Missing development dependencies
- Port conflicts
- Database path issues

**Solutions:**
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Check for port conflicts
netstat -ln | grep 8000
lsof -i :8000

# Use development database
export DATABASE_PATH="./dev_database.db"
```

### Production Environment

**Common Issues:**
- Service startup failures
- Nginx configuration errors
- SSL certificate problems

**Solutions:**
```bash
# Check service status
sudo systemctl status goeduitje-api
sudo journalctl -u goeduitje-api --since="1 hour ago"

# Test Nginx configuration
sudo nginx -t

# Renew SSL certificates
sudo certbot renew --dry-run
```

### Docker Environment

**Common Issues:**
- Container startup failures
- Volume mounting problems
- Network connectivity

**Solutions:**
```bash
# Check container logs
docker logs goeduitje-api

# Verify volume mounts
docker inspect goeduitje-api | grep Mounts -A 10

# Test network connectivity
docker exec goeduitje-api ping api.openrouter.ai
```

## Getting Additional Help

### Debug Information Collection

When reporting issues, collect this information:

```bash
#!/bin/bash
# Debug information collection script

echo "=== GoedUitje AI Agents Debug Information ===" > debug_info.txt
echo "Timestamp: $(date)" >> debug_info.txt
echo "" >> debug_info.txt

echo "=== System Information ===" >> debug_info.txt
uname -a >> debug_info.txt
python --version >> debug_info.txt
pip list | grep -E "(openai|anthropic|fastapi|pandas)" >> debug_info.txt
echo "" >> debug_info.txt

echo "=== Environment Variables ===" >> debug_info.txt
env | grep -E "(OPENROUTER|DATABASE|LOG_LEVEL)" >> debug_info.txt
echo "" >> debug_info.txt

echo "=== File Permissions ===" >> debug_info.txt
ls -la . >> debug_info.txt
ls -la data/ >> debug_info.txt
echo "" >> debug_info.txt

echo "=== Recent Logs ===" >> debug_info.txt
tail -50 logs/application.log >> debug_info.txt 2>/dev/null
echo "" >> debug_info.txt

echo "=== Health Check ===" >> debug_info.txt
python demo_agent_pipeline.py --health-check >> debug_info.txt 2>&1

echo "Debug information collected in debug_info.txt"
```

### Support Channels

1. **Check Documentation First**
   - [README.md](../README.md) - Project overview
   - [AGENT_GUIDE.md](AGENT_GUIDE.md) - Detailed usage
   - [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - API reference
   - [DEPLOYMENT.md](DEPLOYMENT.md) - Production deployment

2. **Common Solutions**
   - Search this troubleshooting guide
   - Check GitHub issues
   - Review test files for examples

3. **Create Support Ticket**
   Include:
   - Complete error messages
   - Debug information (use script above)
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (dev/staging/prod)

### Community Resources

- **GitHub Repository**: [Link to repo] - Issues and discussions
- **Documentation Wiki**: [Link] - Extended examples and guides
- **Developer Chat**: [Link] - Real-time support and discussions

## Prevention and Best Practices

### Regular Maintenance

```bash
#!/bin/bash
# Weekly maintenance script

# Update dependencies
pip list --outdated
pip install --upgrade pip

# Clean cache
find data/insights_cache -name "*.json" -mtime +30 -delete
find logs/ -name "*.log" -mtime +7 -delete

# Database maintenance
sqlite3 content_calendar.db "VACUUM; ANALYZE;"

# Check disk space
df -h | grep -E "(/$|/var|/opt)"

# Test basic functionality
python cli_tools/generate_content.py --topic "maintenance test" --platform instagram --pillar "General"

echo "Maintenance completed: $(date)"
```

### Monitoring Setup

```bash
# Add monitoring checks
# Add to crontab: crontab -e

# Health check every 15 minutes
*/15 * * * * curl -f http://localhost:8000/api/health || echo "API down: $(date)" >> /var/log/goeduitje/health.log

# Performance check every hour
0 * * * * python /opt/goeduitje-ai-agents/scripts/performance_check.py

# Disk space check daily
0 6 * * * df -h | grep -E "/(opt|var)" | awk '$5 ~ /^[89][0-9]%/ {print "High disk usage: " $0}' | mail -s "Disk Space Alert" admin@yourdomain.com
```

This troubleshooting guide covers the most common issues and their solutions. For complex problems not covered here, refer to the specific component documentation or create a support ticket with detailed information.