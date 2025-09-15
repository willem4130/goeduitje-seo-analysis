from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime, timedelta
import json
import os
from typing import List, Optional
import sqlite3
from models import (
    ContentPillar, SocialPost, PlatformOptimization, ScheduledPost,
    PlatformType, PostStatus, PostType, SessionLocal, create_all_tables
)
from facebook_import_service import import_facebook_posts_from_html

# Import shared scoring utilities
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from shared_utils import calculate_instagram_score_legacy, calculate_linkedin_score_legacy

# Import modular API routes
from api import api_router
from api.content import predict_post_performance

app = FastAPI(
    title="Content Calendar & Database Management API",
    version="2.0.0",
    description="Comprehensive social media content management, scheduling platform, and secure SQLite database viewer with export capabilities",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for Next.js frontend and static HTML
# Secure origin configuration - NO WILDCARDS IN PRODUCTION
if os.getenv("NODE_ENV", "development") == "production":
    ALLOWED_ORIGINS = [
        # Production origins only
        "https://goeduitje-social-analysis.vercel.app",
        "https://social.goeduitje.com",  # Custom domain if configured
    ]
else:
    ALLOWED_ORIGINS = [
        # Development origins
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:3003",  # Frontend is running on 3003
        "http://localhost:8888",  # Standardized development port
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3002",
        "http://127.0.0.1:3003",
        "http://127.0.0.1:8888",
        # Security: No null origins or wildcards allowed
        # Use specific file:// URLs if local file access needed in development
    ]

allowed_origins = ALLOWED_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=[
        "Accept",
        "Accept-Language",
        "Content-Language",
        "Content-Type",
        "Authorization",
        "X-Requested-With",
        "X-CSRF-Token",
    ],
    expose_headers=["X-Total-Count", "X-Page-Count"],
)

# Database dependency
def get_db() -> Session:
    """Database session dependency for FastAPI endpoints"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Legacy Pydantic Models for Backward Compatibility
# These are kept in main.py for legacy endpoints
class PostCreate(BaseModel):
    """Legacy post creation model for backward compatibility"""
    title: str
    content: str
    platform: str
    post_type: str
    scheduled_date: datetime
    hashtags: Optional[str] = None
    media_url: Optional[str] = None

class PostResponse(BaseModel):
    """Legacy post response model for backward compatibility"""
    id: int
    title: str
    content: str
    platform: str
    post_type: str
    scheduled_date: datetime
    predicted_score: float
    actual_score: Optional[float]
    status: str
    hashtags: Optional[str]
    media_url: Optional[str]
    created_at: datetime

class PerformancePrediction(BaseModel):
    """Performance prediction model for legacy endpoints"""
    platform: str
    post_type: str
    scheduled_time: datetime
    predicted_score: float
    confidence: float
    optimal_times: List[str]

# Legacy scoring functions now use shared utilities for consistency
def calculate_instagram_score(likes: int, comments: int, video_views: int = 0, video_plays: int = 0) -> float:
    """Original Instagram scoring from existing system - Legacy function"""
    return calculate_instagram_score_legacy(likes, comments, video_views, video_plays)

def calculate_linkedin_score(likes: int, total_reactions: int, comments: int, shares: int) -> float:
    """Original LinkedIn scoring from existing system - Legacy function"""
    return calculate_linkedin_score_legacy(likes, total_reactions, comments, shares)

# Include modular API routes
app.include_router(api_router)

# Root endpoint
@app.get("/")
async def root():
    """Health check and API information endpoint"""
    return {
        "message": "Content Calendar & Database Management API is running",
        "version": "2.0.0",
        "docs": "/docs",
        "api_endpoints": {
            "social_media": "/api/social",
            "content_pillars": "/api/social/pillars",
            "posts": "/api/social/posts",
            "calendar": "/api/social/calendar",
            "analytics": "/api/social/analytics",
            "database_management": "/api/database",
            "database_auth": "/api/database/auth/login",
            "database_platforms": "/api/database/{database_name}/platforms",
            "database_export_preview": "/api/database/{database_name}/export/preview",
            "platform_export": "/api/database/{database_name}/export/platform/{platform}",
            "database_export": "/api/database/{database_name}/tables/{table_name}/export",
            "legacy": "/api/social/legacy"
        }
    }

# Legacy endpoints for backward compatibility - these now proxy to the new API structure
@app.get("/posts", response_model=List[PostResponse])
async def get_all_posts_legacy(db: Session = Depends(get_db)):
    """Get all scheduled posts - Legacy endpoint, redirected to new API"""
    posts = db.query(ScheduledPost).order_by(ScheduledPost.scheduled_date).all()
    return posts

@app.get("/posts/{post_id}", response_model=PostResponse)
async def get_post_legacy(post_id: int, db: Session = Depends(get_db)):
    """Get specific post by ID - Legacy endpoint"""
    post = db.query(ScheduledPost).filter(ScheduledPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@app.post("/posts", response_model=PostResponse)
async def create_post_legacy(post: PostCreate, db: Session = Depends(get_db)):
    """Create new scheduled post with performance prediction - Legacy endpoint"""
    # Get performance prediction
    prediction = predict_post_performance(post.platform, post.post_type, post.scheduled_date)

    # Create database entry
    db_post = ScheduledPost(
        title=post.title,
        content=post.content,
        platform=post.platform,
        post_type=post.post_type,
        scheduled_date=post.scheduled_date,
        predicted_score=prediction["predicted_score"],
        hashtags=post.hashtags,
        media_url=post.media_url
    )

    db.add(db_post)
    db.commit()
    db.refresh(db_post)

    return db_post

@app.put("/posts/{post_id}", response_model=PostResponse)
async def update_post_legacy(post_id: int, post: PostCreate, db: Session = Depends(get_db)):
    """Update existing post and recalculate prediction - Legacy endpoint"""
    db_post = db.query(ScheduledPost).filter(ScheduledPost.id == post_id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Update fields
    db_post.title = post.title
    db_post.content = post.content
    db_post.platform = post.platform
    db_post.post_type = post.post_type
    db_post.scheduled_date = post.scheduled_date
    db_post.hashtags = post.hashtags
    db_post.media_url = post.media_url

    # Recalculate prediction
    prediction = predict_post_performance(post.platform, post.post_type, post.scheduled_date)
    db_post.predicted_score = prediction["predicted_score"]

    db.commit()
    db.refresh(db_post)

    return db_post

@app.delete("/posts/{post_id}")
async def delete_post_legacy(post_id: int, db: Session = Depends(get_db)):
    """Delete scheduled post - Legacy endpoint"""
    db_post = db.query(ScheduledPost).filter(ScheduledPost.id == post_id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")

    db.delete(db_post)
    db.commit()

    return {"message": "Post deleted successfully"}

@app.post("/predict", response_model=PerformancePrediction)
async def get_performance_prediction_legacy(
    platform: str,
    post_type: str,
    scheduled_time: datetime
):
    """Get performance prediction for post parameters - Legacy endpoint"""
    prediction = predict_post_performance(platform, post_type, scheduled_time)

    return PerformancePrediction(
        platform=platform,
        post_type=post_type,
        scheduled_time=scheduled_time,
        predicted_score=prediction["predicted_score"],
        confidence=prediction["confidence"],
        optimal_times=prediction["optimal_times"]
    )

@app.get("/analytics/optimal-times/{platform}")
async def get_optimal_times_legacy(platform: str):
    """Get optimal posting times for platform - Legacy endpoint"""
    optimal_schedules = {
        "instagram": {
            "best_days": ["Tuesday", "Wednesday", "Thursday"],
            "best_hours": ["11:00", "13:00", "14:00", "19:00"],
            "peak_performance": "Tuesday 14:00 (Workshop videos)"
        },
        "linkedin": {
            "best_days": ["Tuesday", "Wednesday", "Thursday"],
            "best_hours": ["08:00", "09:00", "17:00", "18:00"],
            "peak_performance": "Wednesday 09:00 (Professional content)"
        },
        "facebook": {
            "best_days": ["Friday", "Saturday", "Sunday"],
            "best_hours": ["18:00", "19:00", "20:00"],
            "peak_performance": "Friday 20:00 (Community events)"
        }
    }

    if platform not in optimal_schedules:
        raise HTTPException(status_code=404, detail="Platform not found")

    return optimal_schedules[platform]

# Application startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize database and default content pillars on application startup"""
    print("🚀 Starting Content Calendar API...")

    # Create all database tables using modular schema
    create_all_tables()

    db = SessionLocal()

    try:
        # Check if pillars already exist
        existing_pillars = db.query(ContentPillar).count()
        if existing_pillars > 0:
            print(f"✅ Found {existing_pillars} existing content pillars")
            return

        # Default content pillars from Facebook posts
        default_pillars = [
            {"name": "Proef de wereld", "color": "#28a745", "description": "Cultural food education and international cuisine"},
            {"name": "Kijkje in de keuken", "color": "#17a2b8", "description": "Behind-the-scenes cooking and preparation"},
            {"name": "Behind the scenes", "color": "#795548", "description": "Team and workshop insights"},
            {"name": "Teamuitje tips", "color": "#dc3545", "description": "Team building and event suggestions"},
            {"name": "Door onze ogen", "color": "#e91e63", "description": "Personal stories and experiences"},
            {"name": "Stadsspel snapshot", "color": "#007bff", "description": "City game highlights and moments"},
            {"name": "Aankondigingen", "color": "#6f42c1", "description": "News and announcements"},
            {"name": "Impressie van boekingen", "color": "#343a40", "description": "Customer experiences and testimonials"}
        ]

        for pillar_data in default_pillars:
            pillar = ContentPillar(**pillar_data)
            db.add(pillar)

        db.commit()
        print("✅ Initialized default content pillars")
        print("🌟 Content Calendar API ready!")

    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on application shutdown"""
    print("👋 Shutting down Content Calendar API...")

# Note: All social media API endpoints have been moved to the /api/social/ namespace
# and are handled by the modular API router. The endpoints above are legacy endpoints
# maintained for backward compatibility.

# Application entry point
if __name__ == "__main__":
    import uvicorn
    print("🎯 Starting Content Calendar API Server")
    print("📚 API Documentation: http://localhost:8888/docs")
    print("🔍 API Explorer: http://localhost:8888/redoc")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8888,
        reload=True,  # Enable auto-reload in development
        log_level="info"
    )