"""
Services Package for Content Calendar AI Optimization and Database Management

This package provides advanced AI-powered services for content optimization,
analysis, scheduling intelligence, and comprehensive database management.

Services:
- ai_optimizer: Advanced scheduling optimization and performance prediction
- content_analysis: Content quality analysis and pattern recognition
- database_inspector: SQLite database inspection and safe query execution
- export_service: Multi-format data export with streaming support
- security_middleware: Authentication, authorization, and audit logging
"""

from .ai_optimizer import AIOptimizer, OptimizationStrategy, ScheduleSuggestion, OptimizationResult
from .content_analysis import (
    ContentAnalyzer, ContentQuality, ContentScore,
    ContentPattern, PillarAnalysis
)

# Database management services
from .database_inspector import DatabaseInspector, DatabaseInfo, TableInfo, ColumnInfo
from .export_service import ExportService
from .security_middleware import (
    DatabaseSecurityManager, QueryValidator, RateLimiter, AuditLogger,
    security_manager, get_current_user, require_rate_limit, validate_database_access
)

__all__ = [
    # AI Optimizer
    "AIOptimizer",
    "OptimizationStrategy",
    "ScheduleSuggestion",
    "OptimizationResult",

    # Content Analysis
    "ContentAnalyzer",
    "ContentQuality",
    "ContentScore",
    "ContentPattern",
    "PillarAnalysis",

    # Database Management
    "DatabaseInspector",
    "DatabaseInfo",
    "TableInfo",
    "ColumnInfo",
    "ExportService",

    # Security Components
    "DatabaseSecurityManager",
    "QueryValidator",
    "RateLimiter",
    "AuditLogger",
    "security_manager",

    # FastAPI Dependencies
    "get_current_user",
    "require_rate_limit",
    "validate_database_access"
]