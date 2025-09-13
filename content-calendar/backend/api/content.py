"""
Social Media Content Management API

This module provides REST endpoints for managing social media content including:
- Content pillars management with color-coded categorization
- Multi-platform social post creation, updating, and deletion
- AI-powered performance prediction and scheduling optimization
- Calendar integration for unified content planning
- Analytics and performance tracking
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import json

# Import models and database
from models import (
    ContentPillar, SocialPost, PlatformOptimization, ScheduledPost,
    PlatformType, PostStatus, PostType, SessionLocal
)
from facebook_import_service import import_facebook_posts_from_html

# Create router
router = APIRouter()

# Database dependency
def get_db() -> Session:
    """Database session dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic Models for API
class ContentPillarCreate(BaseModel):
    """Model for creating new content pillars"""
    name: str
    color: str  # Hex color code like #28a745
    description: Optional[str] = None

class ContentPillarResponse(BaseModel):
    """Response model for content pillars"""
    id: int
    name: str
    color: str
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class SocialPostCreate(BaseModel):
    """Model for creating social media posts"""
    content: str
    platform: PlatformType
    category: Optional[str] = None
    pillar_id: Optional[int] = None
    scheduled_date: Optional[datetime] = None
    status: PostStatus = PostStatus.DRAFT
    post_type: PostType = PostType.TEXT
    hashtags: Optional[str] = None
    media_url: Optional[str] = None

class SocialPostResponse(BaseModel):
    """Response model for social media posts"""
    id: int
    content: str
    platform: str
    category: Optional[str]
    pillar_id: Optional[int]
    scheduled_date: Optional[datetime]
    status: str
    post_type: str
    predicted_score: float
    actual_score: Optional[float]
    hashtags: Optional[str]
    media_url: Optional[str]
    created_at: datetime
    updated_at: datetime
    pillar: Optional[ContentPillarResponse] = None

    class Config:
        from_attributes = True

class CalendarEvent(BaseModel):
    """Model for calendar events"""
    id: int
    title: str
    content: str
    platform: str
    date: datetime
    pillar_color: Optional[str] = None
    status: str
    predicted_score: float

class ScheduleOptimizationRequest(BaseModel):
    """Request model for schedule optimization"""
    posts: List[SocialPostCreate]
    start_date: datetime
    end_date: datetime
    max_posts_per_day: int = 2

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
    """Legacy post response model"""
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
    """Performance prediction model"""
    platform: str
    post_type: str
    scheduled_time: datetime
    predicted_score: float
    confidence: float
    optimal_times: List[str]

# Performance Prediction Functions
def predict_post_performance(platform: str, post_type: str, scheduled_time: datetime) -> Dict[str, Any]:
    """
    Predict performance based on historical patterns and optimal timing

    Args:
        platform: Target social media platform
        post_type: Type of post (text, image, video)
        scheduled_time: When the post will be published

    Returns:
        Dictionary containing prediction score, confidence, and optimal times
    """
    # Base scores by platform and type (from existing data analysis)
    base_scores = {
        "instagram": {
            "video": 800,  # Workshop behind-scenes videos perform well
            "image": 400,
            "text": 200
        },
        "linkedin": {
            "video": 300,
            "image": 200,
            "text": 150
        },
        "facebook": {
            "video": 250,
            "image": 150,
            "text": 100
        }
    }

    # Time multipliers based on day and hour
    day_of_week = scheduled_time.weekday()  # 0 = Monday
    hour = scheduled_time.hour

    # Optimal timing multipliers (based on social media best practices)
    time_multipliers = {
        "instagram": {
            "weekday": 1.2 if day_of_week < 5 else 0.8,
            "hour": 1.3 if 11 <= hour <= 14 else 1.0 if 18 <= hour <= 21 else 0.7
        },
        "linkedin": {
            "weekday": 1.4 if day_of_week < 5 else 0.6,
            "hour": 1.5 if 8 <= hour <= 10 else 1.2 if 17 <= hour <= 19 else 0.6
        },
        "facebook": {
            "weekday": 1.0 if day_of_week < 5 else 1.2,
            "hour": 1.3 if 19 <= hour <= 21 else 1.0 if 12 <= hour <= 15 else 0.7
        }
    }

    base_score = base_scores.get(platform, {}).get(post_type, 100)
    platform_multipliers = time_multipliers.get(platform, {"weekday": 1.0, "hour": 1.0})

    predicted_score = base_score * platform_multipliers["weekday"] * platform_multipliers["hour"]

    # Confidence based on how much data we have for this combination
    confidence = 0.8 if platform in ["instagram", "linkedin"] else 0.6

    # Optimal times for this platform
    optimal_times = {
        "instagram": ["Tuesday 14:00", "Wednesday 11:00", "Thursday 13:00"],
        "linkedin": ["Tuesday 09:00", "Wednesday 17:00", "Thursday 08:30"],
        "facebook": ["Friday 20:00", "Saturday 19:30", "Sunday 18:00"]
    }

    return {
        "predicted_score": round(predicted_score, 1),
        "confidence": confidence,
        "optimal_times": optimal_times.get(platform, [])
    }

# Content Pillars Endpoints
@router.get("/pillars", response_model=List[ContentPillarResponse])
async def get_content_pillars(db: Session = Depends(get_db)) -> List[ContentPillar]:
    """Get all content pillars with colors and descriptions"""
    pillars = db.query(ContentPillar).all()
    return pillars

@router.post("/pillars", response_model=ContentPillarResponse)
async def create_content_pillar(
    pillar: ContentPillarCreate,
    db: Session = Depends(get_db)
) -> ContentPillar:
    """Create new content pillar"""
    db_pillar = ContentPillar(**pillar.dict())
    db.add(db_pillar)
    db.commit()
    db.refresh(db_pillar)
    return db_pillar

@router.get("/pillars/{pillar_id}", response_model=ContentPillarResponse)
async def get_content_pillar(pillar_id: int, db: Session = Depends(get_db)) -> ContentPillar:
    """Get specific content pillar by ID"""
    pillar = db.query(ContentPillar).filter(ContentPillar.id == pillar_id).first()
    if not pillar:
        raise HTTPException(status_code=404, detail="Content pillar not found")
    return pillar

# Social Posts Endpoints
@router.get("/posts", response_model=List[SocialPostResponse])
async def get_social_posts(
    platform: Optional[str] = Query(None, description="Filter by platform"),
    status: Optional[str] = Query(None, description="Filter by status"),
    pillar_id: Optional[int] = Query(None, description="Filter by content pillar"),
    db: Session = Depends(get_db)
) -> List[SocialPost]:
    """Get social posts with optional filtering"""
    query = db.query(SocialPost)

    if platform:
        query = query.filter(SocialPost.platform == platform)
    if status:
        query = query.filter(SocialPost.status == status)
    if pillar_id:
        query = query.filter(SocialPost.pillar_id == pillar_id)

    posts = query.order_by(SocialPost.scheduled_date.desc()).all()
    return posts

@router.get("/posts/platform/{platform}", response_model=List[SocialPostResponse])
async def get_posts_by_platform(
    platform: str,
    db: Session = Depends(get_db)
) -> List[SocialPost]:
    """Retrieve posts by platform"""
    posts = db.query(SocialPost).filter(
        SocialPost.platform == platform
    ).order_by(SocialPost.scheduled_date.desc()).all()
    return posts

@router.post("/posts", response_model=SocialPostResponse)
async def create_social_post(
    post: SocialPostCreate,
    db: Session = Depends(get_db)
) -> SocialPost:
    """Create new social post with AI optimization"""

    # Create post
    db_post = SocialPost(**post.dict())

    # Predict performance if scheduled
    if post.scheduled_date:
        prediction = predict_post_performance(
            post.platform.value,
            post.post_type.value,
            post.scheduled_date
        )
        db_post.predicted_score = prediction["predicted_score"]

    db.add(db_post)
    db.commit()
    db.refresh(db_post)

    # Create platform optimization if scheduled
    if post.scheduled_date:
        optimization = PlatformOptimization(
            post_id=db_post.id,
            platform=post.platform.value,
            optimal_time=post.scheduled_date,
            character_count=len(post.content),
            engagement_prediction=prediction["predicted_score"],
            confidence_score=prediction["confidence"]
        )
        db.add(optimization)
        db.commit()

    return db_post

@router.get("/posts/{post_id}", response_model=SocialPostResponse)
async def get_social_post(post_id: int, db: Session = Depends(get_db)) -> SocialPost:
    """Get specific social post by ID"""
    post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@router.put("/posts/{post_id}", response_model=SocialPostResponse)
async def update_social_post(
    post_id: int,
    post_update: SocialPostCreate,
    db: Session = Depends(get_db)
) -> SocialPost:
    """Update social post and recalculate performance prediction"""
    db_post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Update fields
    for field, value in post_update.dict(exclude_unset=True).items():
        setattr(db_post, field, value)

    # Recalculate performance prediction
    if post_update.scheduled_date:
        prediction = predict_post_performance(
            post_update.platform.value,
            post_update.post_type.value,
            post_update.scheduled_date
        )
        db_post.predicted_score = prediction["predicted_score"]

    db_post.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_post)

    return db_post

@router.delete("/posts/{post_id}")
async def delete_social_post(post_id: int, db: Session = Depends(get_db)) -> Dict[str, str]:
    """Delete social post"""
    db_post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")

    db.delete(db_post)
    db.commit()
    return {"message": "Post deleted successfully"}

# Calendar Integration
@router.get("/calendar", response_model=List[CalendarEvent])
async def get_social_calendar(
    start_date: Optional[datetime] = Query(None, description="Calendar start date"),
    end_date: Optional[datetime] = Query(None, description="Calendar end date"),
    db: Session = Depends(get_db)
) -> List[CalendarEvent]:
    """Unified calendar view for social posts"""
    query = db.query(SocialPost).filter(SocialPost.scheduled_date.isnot(None))

    if start_date:
        query = query.filter(SocialPost.scheduled_date >= start_date)
    if end_date:
        query = query.filter(SocialPost.scheduled_date <= end_date)

    posts = query.order_by(SocialPost.scheduled_date).all()

    calendar_events = []
    for post in posts:
        event = CalendarEvent(
            id=post.id,
            title=f"{post.platform.title()} - {post.category or 'Post'}",
            content=post.content[:100] + "..." if len(post.content) > 100 else post.content,
            platform=post.platform,
            date=post.scheduled_date,
            pillar_color=post.pillar.color if post.pillar else None,
            status=post.status,
            predicted_score=post.predicted_score
        )
        calendar_events.append(event)

    return calendar_events

# Performance Prediction Endpoint
@router.post("/predict", response_model=PerformancePrediction)
async def get_performance_prediction(
    platform: str,
    post_type: str,
    scheduled_time: datetime
) -> PerformancePrediction:
    """Get performance prediction for post parameters"""

    prediction = predict_post_performance(platform, post_type, scheduled_time)

    return PerformancePrediction(
        platform=platform,
        post_type=post_type,
        scheduled_time=scheduled_time,
        predicted_score=prediction["predicted_score"],
        confidence=prediction["confidence"],
        optimal_times=prediction["optimal_times"]
    )

# AI Scheduling Optimization
@router.post("/schedule")
async def optimize_post_schedule(
    request: ScheduleOptimizationRequest,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Schedule posts with AI optimization"""

    optimized_schedule = []
    current_date = request.start_date
    posts_per_day = {}

    # Sort posts by predicted performance
    post_predictions = []
    for post in request.posts:
        prediction = predict_post_performance(
            post.platform.value,
            post.post_type.value,
            current_date
        )
        post_predictions.append((post, prediction))

    # Sort by predicted score descending
    post_predictions.sort(key=lambda x: x[1]["predicted_score"], reverse=True)

    # Schedule posts optimally
    for post, prediction in post_predictions:
        # Find optimal day for this platform
        optimal_times = prediction["optimal_times"]
        platform = post.platform.value

        # Get platform-specific optimal days
        platform_schedules = {
            "instagram": [1, 2, 3],  # Tue, Wed, Thu
            "linkedin": [1, 2, 3],   # Tue, Wed, Thu
            "facebook": [4, 5, 6]    # Fri, Sat, Sun
        }

        optimal_days = platform_schedules.get(platform, [1, 2, 3, 4, 5])

        # Find next available optimal day
        scheduled = False
        days_checked = 0

        while not scheduled and days_checked < 30:  # Check up to 30 days
            check_date = current_date + timedelta(days=days_checked)

            if check_date > request.end_date:
                break

            if check_date.weekday() in optimal_days:
                day_key = check_date.strftime("%Y-%m-%d")

                if posts_per_day.get(day_key, 0) < request.max_posts_per_day:
                    # Schedule at optimal time for platform
                    if optimal_times:
                        time_str = optimal_times[0].split()[1]  # Extract time
                        try:
                            hour, minute = map(int, time_str.split(":"))
                            scheduled_datetime = check_date.replace(
                                hour=hour, minute=minute, second=0, microsecond=0
                            )
                        except:
                            scheduled_datetime = check_date.replace(
                                hour=12, minute=0, second=0, microsecond=0
                            )
                    else:
                        scheduled_datetime = check_date.replace(
                            hour=12, minute=0, second=0, microsecond=0
                        )

                    # Create scheduled post
                    post.scheduled_date = scheduled_datetime

                    optimized_schedule.append({
                        "post": post.dict(),
                        "scheduled_date": scheduled_datetime.isoformat(),
                        "predicted_score": prediction["predicted_score"],
                        "confidence": prediction["confidence"],
                        "optimal_time": optimal_times[0] if optimal_times else None
                    })

                    posts_per_day[day_key] = posts_per_day.get(day_key, 0) + 1
                    scheduled = True

            days_checked += 1

        if not scheduled:
            # If we couldn't schedule optimally, add to next available slot
            fallback_date = request.end_date
            optimized_schedule.append({
                "post": post.dict(),
                "scheduled_date": fallback_date.isoformat(),
                "predicted_score": 0,
                "confidence": 0,
                "optimal_time": None,
                "warning": "Could not find optimal slot within date range"
            })

    return {
        "optimized_schedule": optimized_schedule,
        "total_posts": len(request.posts),
        "scheduled_posts": len([s for s in optimized_schedule if "warning" not in s]),
        "date_range": {
            "start": request.start_date.isoformat(),
            "end": request.end_date.isoformat()
        }
    }

# Analytics Endpoints
@router.get("/analytics/performance")
async def get_performance_analytics(
    platform: Optional[str] = Query(None, description="Filter by platform"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get performance analytics for social posts"""
    query = db.query(SocialPost).filter(SocialPost.actual_score.isnot(None))

    if platform:
        query = query.filter(SocialPost.platform == platform)

    posts = query.all()

    if not posts:
        return {"message": "No performance data available"}

    # Calculate analytics
    total_posts = len(posts)
    avg_score = sum(post.actual_score for post in posts) / total_posts
    max_score = max(post.actual_score for post in posts)
    min_score = min(post.actual_score for post in posts)

    # Performance by platform
    platform_performance = {}
    for post in posts:
        if post.platform not in platform_performance:
            platform_performance[post.platform] = []
        platform_performance[post.platform].append(post.actual_score)

    platform_averages = {
        platform: sum(scores) / len(scores)
        for platform, scores in platform_performance.items()
    }

    return {
        "total_posts": total_posts,
        "average_score": round(avg_score, 2),
        "max_score": max_score,
        "min_score": min_score,
        "platform_averages": platform_averages
    }

@router.get("/analytics/optimal-times/{platform}")
async def get_optimal_times(platform: str) -> Dict[str, Any]:
    """Get optimal posting times for platform"""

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

# Data Import Endpoints
@router.post("/import/facebook")
async def import_facebook_posts(
    file_path: Optional[str] = Query(None, description="Path to Facebook HTML file")
) -> Dict[str, Any]:
    """Import Facebook posts from HTML file"""
    if not file_path:
        file_path = "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses/facebook-posts-extended.html"

    try:
        results = import_facebook_posts_from_html(file_path)
        return {
            "status": "success",
            "message": f"Imported {results.get('imported', 0)} posts",
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Import failed: {str(e)}")

# Statistics Endpoint
@router.get("/stats")
async def get_social_stats(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get overview statistics for social media content"""
    total_posts = db.query(SocialPost).count()
    total_pillars = db.query(ContentPillar).count()

    # Posts by platform
    platform_counts = {}
    for platform in ["facebook", "instagram", "linkedin"]:
        count = db.query(SocialPost).filter(SocialPost.platform == platform).count()
        platform_counts[platform] = count

    # Posts by status
    status_counts = {}
    for status in ["draft", "scheduled", "published", "cancelled"]:
        count = db.query(SocialPost).filter(SocialPost.status == status).count()
        status_counts[status] = count

    # Recent posts
    recent_posts = db.query(SocialPost).order_by(
        SocialPost.created_at.desc()
    ).limit(5).all()

    return {
        "total_posts": total_posts,
        "total_pillars": total_pillars,
        "platform_counts": platform_counts,
        "status_counts": status_counts,
        "recent_posts": [
            {
                "id": post.id,
                "content": post.content[:100] + "..." if len(post.content) > 100 else post.content,
                "platform": post.platform,
                "status": post.status,
                "created_at": post.created_at.isoformat()
            } for post in recent_posts
        ]
    }

# Legacy endpoints for backward compatibility
@router.get("/legacy/posts", response_model=List[PostResponse])
async def get_all_posts_legacy(db: Session = Depends(get_db)) -> List[ScheduledPost]:
    """Get all scheduled posts - Legacy endpoint"""
    posts = db.query(ScheduledPost).order_by(ScheduledPost.scheduled_date).all()
    return posts

@router.post("/legacy/posts", response_model=PostResponse)
async def create_post_legacy(
    post: PostCreate,
    db: Session = Depends(get_db)
) -> ScheduledPost:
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