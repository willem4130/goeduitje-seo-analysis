"""
Security Middleware for Database Access API

This module provides comprehensive security controls for database access,
including authentication, rate limiting, query validation, and audit logging.
"""

import time
import logging
import hashlib
import secrets
import os
from typing import Dict, List, Optional, Set
from datetime import datetime, timedelta
from functools import wraps
from collections import defaultdict
import re

from fastapi import HTTPException, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from passlib.context import CryptContext

logger = logging.getLogger(__name__)

# Security configuration
# JWT secret must be persistent - not generated at runtime
ADMIN_TOKEN_SECRET = os.getenv("JWT_SECRET_KEY")
if not ADMIN_TOKEN_SECRET:
    raise ValueError("JWT_SECRET_KEY environment variable is required for security")
TOKEN_ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = int(os.getenv("TOKEN_EXPIRE_MINUTES", "60"))

# Rate limiting configuration
RATE_LIMIT_REQUESTS = 100
RATE_LIMIT_WINDOW_MINUTES = 15
QUERY_TIMEOUT_SECONDS = 30

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class SecurityConfig:
    """Security configuration and settings."""

    def __init__(self):
        # Admin credentials must come from environment variables - no defaults
        self.DEFAULT_ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
        self.DEFAULT_ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

        if not self.DEFAULT_ADMIN_USERNAME:
            raise ValueError("ADMIN_USERNAME environment variable is required")
        if not self.DEFAULT_ADMIN_PASSWORD:
            raise ValueError("ADMIN_PASSWORD environment variable is required")

    # Allowed operations
    ALLOWED_OPERATIONS = {
        "read": ["SELECT", "PRAGMA"],
        "export": ["SELECT", "PRAGMA"],
    }

    # Query size limits
    MAX_QUERY_LENGTH = 1000
    MAX_RESULT_ROWS = 10000
    MAX_EXPORT_ROWS = 50000


class RateLimiter:
    """Rate limiting implementation using sliding window."""

    def __init__(self):
        self.requests: Dict[str, List[datetime]] = defaultdict(list)
        self.blocked_ips: Dict[str, datetime] = {}

    def is_allowed(self, client_ip: str, max_requests: int = RATE_LIMIT_REQUESTS,
                   window_minutes: int = RATE_LIMIT_WINDOW_MINUTES) -> bool:
        """
        Check if request is allowed based on rate limiting.

        Args:
            client_ip: Client IP address
            max_requests: Maximum requests allowed in window
            window_minutes: Time window in minutes

        Returns:
            True if request is allowed, False otherwise
        """
        now = datetime.now()
        window_start = now - timedelta(minutes=window_minutes)

        # Check if IP is temporarily blocked
        if client_ip in self.blocked_ips:
            block_time = self.blocked_ips[client_ip]
            if now - block_time < timedelta(minutes=window_minutes * 2):
                logger.warning(f"Blocked IP {client_ip} attempted access")
                return False
            else:
                # Unblock expired blocks
                del self.blocked_ips[client_ip]

        # Clean old requests
        self.requests[client_ip] = [
            req_time for req_time in self.requests[client_ip]
            if req_time > window_start
        ]

        # Check current request count
        if len(self.requests[client_ip]) >= max_requests:
            self.blocked_ips[client_ip] = now
            logger.warning(f"Rate limit exceeded for IP {client_ip}")
            return False

        # Record current request
        self.requests[client_ip].append(now)
        return True


class QueryValidator:
    """SQL query validation and sanitization."""

    # Dangerous SQL patterns
    DANGEROUS_PATTERNS = [
        r'\b(DROP|DELETE|INSERT|UPDATE|ALTER|CREATE|GRANT|REVOKE)\b',
        r'--\s*',  # SQL comments
        r'/\*.*?\*/',  # Multi-line comments
        r';\s*\w+',  # Multiple statements
        r'UNION\s+SELECT',  # Union-based injection
        r'EXEC\s*\(',  # Stored procedure execution
        r'xp_\w+',  # Extended procedures
    ]

    # Allowed SQL functions
    ALLOWED_FUNCTIONS = {
        'COUNT', 'SUM', 'AVG', 'MIN', 'MAX', 'LENGTH', 'UPPER', 'LOWER',
        'SUBSTR', 'TRIM', 'ROUND', 'ABS', 'DATETIME', 'DATE', 'TIME'
    }

    @classmethod
    def validate_query(cls, query: str) -> Dict[str, any]:
        """
        Validate SQL query for security and compliance.

        Args:
            query: SQL query to validate

        Returns:
            Dictionary with validation results
        """
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "query_type": None,
            "estimated_complexity": "low"
        }

        if not query or len(query.strip()) == 0:
            validation_result["is_valid"] = False
            validation_result["errors"].append("Empty query")
            return validation_result

        query_upper = query.upper().strip()

        # Check query length
        if len(query) > SecurityConfig.MAX_QUERY_LENGTH:
            validation_result["is_valid"] = False
            validation_result["errors"].append("Query too long")

        # Check for dangerous patterns
        for pattern in cls.DANGEROUS_PATTERNS:
            if re.search(pattern, query_upper, re.IGNORECASE):
                validation_result["is_valid"] = False
                validation_result["errors"].append(f"Dangerous pattern detected: {pattern}")

        # Determine query type
        if query_upper.startswith('SELECT'):
            validation_result["query_type"] = "SELECT"
        elif query_upper.startswith('PRAGMA'):
            validation_result["query_type"] = "PRAGMA"
        else:
            validation_result["is_valid"] = False
            validation_result["errors"].append("Only SELECT and PRAGMA queries allowed")

        # Check for potentially expensive operations
        expensive_patterns = [
            r'SELECT\s+\*\s+FROM\s+\w+\s*$',  # SELECT * without WHERE
            r'JOIN.*JOIN.*JOIN',  # Multiple JOINs
            r'GROUP\s+BY.*ORDER\s+BY',  # GROUP BY with ORDER BY
        ]

        for pattern in expensive_patterns:
            if re.search(pattern, query_upper):
                validation_result["warnings"].append("Potentially expensive query")
                validation_result["estimated_complexity"] = "high"

        # Check for suspicious functions
        used_functions = re.findall(r'\b(\w+)\s*\(', query_upper)
        for func in used_functions:
            if func not in cls.ALLOWED_FUNCTIONS and func not in ['SELECT', 'FROM', 'WHERE']:
                validation_result["warnings"].append(f"Unrecognized function: {func}")

        return validation_result


class AuditLogger:
    """Audit logging for database access."""

    def __init__(self):
        self.audit_log: List[Dict] = []
        # In production, use proper logging backend (database, file, etc.)

    def log_access(self, event_type: str, user_id: str, client_ip: str,
                   database_name: str = None, table_name: str = None,
                   query: str = None, success: bool = True, error_msg: str = None):
        """
        Log database access event.

        Args:
            event_type: Type of event (login, query, export, etc.)
            user_id: User identifier
            client_ip: Client IP address
            database_name: Database accessed
            table_name: Table accessed
            query: SQL query executed
            success: Whether operation was successful
            error_msg: Error message if failed
        """
        audit_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "client_ip": client_ip,
            "database_name": database_name,
            "table_name": table_name,
            "query": query[:200] if query else None,  # Truncate long queries
            "success": success,
            "error_msg": error_msg
        }

        self.audit_log.append(audit_entry)
        logger.info(f"Audit: {event_type} by {user_id} from {client_ip} - {'Success' if success else 'Failed'}")

        # Keep only recent entries in memory
        if len(self.audit_log) > 1000:
            self.audit_log = self.audit_log[-500:]

    def get_recent_activity(self, limit: int = 100) -> List[Dict]:
        """Get recent audit log entries."""
        return self.audit_log[-limit:] if self.audit_log else []


class DatabaseSecurityManager:
    """Main security manager for database access."""

    def __init__(self):
        self.rate_limiter = RateLimiter()
        self.query_validator = QueryValidator()
        self.audit_logger = AuditLogger()
        self.active_sessions: Dict[str, Dict] = {}

        # Initialize admin user with environment variables (required for security)
        config = SecurityConfig()
        self.admin_username = config.DEFAULT_ADMIN_USERNAME
        self.admin_password_hash = pwd_context.hash(config.DEFAULT_ADMIN_PASSWORD)

    def authenticate_admin(self, username: str, password: str) -> Optional[str]:
        """
        Authenticate admin user and return JWT token.

        Args:
            username: Admin username
            password: Admin password

        Returns:
            JWT token if authentication successful, None otherwise
        """
        if username != self.admin_username:
            return None

        if not pwd_context.verify(password, self.admin_password_hash):
            return None

        # Create JWT token
        payload = {
            "sub": username,
            "exp": datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
            "iat": datetime.utcnow(),
            "scope": "admin"
        }

        token = jwt.encode(payload, ADMIN_TOKEN_SECRET, algorithm=TOKEN_ALGORITHM)
        return token

    def verify_token(self, token: str) -> Optional[Dict]:
        """
        Verify JWT token and return payload.

        Args:
            token: JWT token to verify

        Returns:
            Token payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(token, ADMIN_TOKEN_SECRET, algorithms=[TOKEN_ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token expired")
            return None
        except jwt.InvalidTokenError:
            logger.warning("Invalid token")
            return None

    def check_permissions(self, user_payload: Dict, operation: str) -> bool:
        """
        Check if user has permissions for operation.

        Args:
            user_payload: Decoded JWT payload
            operation: Operation to check (read, export, etc.)

        Returns:
            True if permitted, False otherwise
        """
        user_scope = user_payload.get("scope", "")
        return user_scope == "admin"  # Simple admin-only access for now


# Global security manager instance
security_manager = DatabaseSecurityManager()

# FastAPI dependencies
security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    """
    FastAPI dependency to get current authenticated user.

    Args:
        credentials: HTTP Bearer credentials

    Returns:
        User payload from JWT token

    Raises:
        HTTPException: If authentication fails
    """
    payload = security_manager.verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return payload


def require_rate_limit(request: Request) -> None:
    """
    FastAPI dependency for rate limiting.

    Args:
        request: FastAPI request object

    Raises:
        HTTPException: If rate limit exceeded
    """
    client_ip = request.client.host
    if not security_manager.rate_limiter.is_allowed(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please try again later."
        )


def validate_database_access(operation: str):
    """
    Decorator for database access validation.

    Args:
        operation: Type of operation (read, export, etc.)
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract request and user from kwargs/args
            request = None
            user = None

            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                elif isinstance(arg, dict) and 'sub' in arg:
                    user = arg

            for key, value in kwargs.items():
                if key == 'request' and isinstance(value, Request):
                    request = value
                elif key == 'current_user' and isinstance(value, dict):
                    user = value

            if not user:
                raise HTTPException(status_code=401, detail="Authentication required")

            # Check permissions
            if not security_manager.check_permissions(user, operation):
                raise HTTPException(status_code=403, detail="Insufficient permissions")

            # Log access attempt
            client_ip = request.client.host if request else "unknown"
            security_manager.audit_logger.log_access(
                event_type=operation,
                user_id=user.get("sub", "unknown"),
                client_ip=client_ip
            )

            try:
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                # Log failed access
                security_manager.audit_logger.log_access(
                    event_type=operation,
                    user_id=user.get("sub", "unknown"),
                    client_ip=client_ip,
                    success=False,
                    error_msg=str(e)
                )
                raise

        return wrapper
    return decorator


def hash_password(password: str) -> str:
    """Hash password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash."""
    return pwd_context.verify(plain_password, hashed_password)