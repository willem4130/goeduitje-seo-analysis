"""
FastAPI Content Calendar API Package

This package provides a modular REST API for content calendar management with:
- Multi-platform social media post management (Facebook, Instagram, LinkedIn)
- AI-powered performance prediction and scheduling optimization
- Content pillar organization and categorization
- Real-time calendar integration and drag-and-drop scheduling
- Comprehensive analytics and performance tracking

API Modules:
- content.py: Social media content management endpoints
- analytics.py: Performance analytics and insights
- scheduling.py: AI-powered scheduling optimization
- calendar.py: Calendar integration and event management
"""

from fastapi import APIRouter

# Import all API routers
from .content import router as content_router
from .optimization import router as optimization_router

# Create main API router
api_router = APIRouter(prefix="/api")

# Include all sub-routers
api_router.include_router(content_router, prefix="/social", tags=["Social Media"])
api_router.include_router(optimization_router, tags=["AI Optimization"])

__all__ = [
    "api_router",
    "content_router",
    "optimization_router"
]