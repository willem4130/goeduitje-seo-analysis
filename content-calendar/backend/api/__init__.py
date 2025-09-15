"""
FastAPI Content Calendar API Package

This package provides a modular REST API for content calendar management with:
- Multi-platform social media post management (Facebook, Instagram, LinkedIn)
- AI-powered performance prediction and scheduling optimization
- Content pillar organization and categorization
- Real-time calendar integration and drag-and-drop scheduling
- Comprehensive analytics and performance tracking
- Secure SQLite database viewing and export functionality

API Modules:
- content.py: Social media content management endpoints
- optimization.py: AI-powered scheduling optimization
- database.py: SQLite database inspection and export endpoints
"""

from fastapi import APIRouter

# Import all API routers
from .content import router as content_router
from .optimization import router as optimization_router
from .database import router as database_router

# Create main API router
api_router = APIRouter(prefix="/api")

# Include all sub-routers
api_router.include_router(content_router, prefix="/social", tags=["Social Media"])
api_router.include_router(optimization_router, tags=["AI Optimization"])
api_router.include_router(database_router, tags=["Database Management"])

__all__ = [
    "api_router",
    "content_router",
    "optimization_router",
    "database_router"
]