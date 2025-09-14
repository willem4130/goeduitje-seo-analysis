"""
Models Package for Social Media Content Management System

This package provides a modular database schema supporting:
- Multi-platform content management (Facebook, Instagram, LinkedIn)
- Content pillar categorization with 8 thematic categories
- Platform-specific optimization and metadata
- Content versioning and approval workflows
- Engagement metrics and performance tracking
- AI-powered scheduling optimization

Architecture:
- content.py: Core content models (SocialPost, ContentPillar, ScheduledPost)
- platform.py: Platform-specific models (PlatformOptimization, PlatformConfig, EngagementMetrics)
- database.py: Database connection and configuration
"""

# Import all models and enums
from .content import (
    ContentPillar,
    SocialPost,
    ScheduledPost,
    PlatformType,
    PostStatus,
    PostType
)

from .platform import (
    PlatformOptimization,
    PlatformConfig,
    EngagementMetrics
)

# Import database components
from database import Base, engine, SessionLocal, get_database_session, init_database

# Export all models and database components
__all__ = [
    # Content models
    "ContentPillar",
    "SocialPost",
    "ScheduledPost",

    # Platform models
    "PlatformOptimization",
    "PlatformConfig",
    "EngagementMetrics",

    # Enums
    "PlatformType",
    "PostStatus",
    "PostType",

    # Database components
    "Base",
    "engine",
    "SessionLocal",
    "get_database_session",
    "init_database"
]


def create_all_tables():
    """
    Create all database tables.
    This function ensures all models are imported and registered with SQLAlchemy.
    """
    # Import all model modules to register them with Base
    from . import content  # noqa: F401
    from . import platform  # noqa: F401

    # Create tables
    Base.metadata.create_all(bind=engine)
    print("✅ All database tables created successfully")


def get_model_info():
    """
    Get information about all registered models.
    Useful for debugging and documentation.
    """
    models_info = {
        "content_models": [
            {
                "name": "ContentPillar",
                "table": "content_pillars",
                "description": "Thematic content categorization with 8 pillars"
            },
            {
                "name": "SocialPost",
                "table": "social_posts",
                "description": "Main content model with multi-platform support"
            },
            {
                "name": "ScheduledPost",
                "table": "scheduled_posts",
                "description": "Legacy scheduled post model for backward compatibility"
            }
        ],
        "platform_models": [
            {
                "name": "PlatformOptimization",
                "table": "platform_optimizations",
                "description": "AI-generated optimization recommendations per platform"
            },
            {
                "name": "PlatformConfig",
                "table": "platform_configs",
                "description": "Platform-specific configuration and constraints"
            },
            {
                "name": "EngagementMetrics",
                "table": "engagement_metrics",
                "description": "Detailed engagement tracking and performance analysis"
            }
        ],
        "supported_platforms": ["facebook", "instagram", "linkedin"],
        "content_pillars": [
            "Proef de wereld", "Kijkje in de keuken", "Behind the scenes",
            "Teamuitje tips", "Door onze ogen", "Stadsspel snapshot",
            "Aankondigingen", "Impressie van boekingen"
        ]
    }

    return models_info