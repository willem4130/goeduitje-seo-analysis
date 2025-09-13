"""
AI Optimization API Endpoints

This module provides comprehensive AI-powered optimization endpoints for content
scheduling, performance prediction, and content analysis.

Features:
- Real-time scheduling suggestions
- Batch content optimization
- Content quality analysis and scoring
- Performance forecasting
- Content pattern recognition
- Hashtag optimization
- Content similarity detection
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel, Field

from database import get_database_session
from models.content import SocialPost, ContentPillar, PlatformType, PostType, PostStatus
from models.platform import PlatformOptimization, EngagementMetrics
from services.ai_optimizer import AIOptimizer, OptimizationStrategy, ScheduleSuggestion
from services.content_analysis import ContentAnalyzer, ContentQuality


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
ai_optimizer = AIOptimizer()
content_analyzer = ContentAnalyzer()

router = APIRouter(prefix="/optimization", tags=["AI Optimization"])


# Request/Response Models
class OptimizationRequest(BaseModel):
    """Request model for batch optimization"""
    posts: List[Dict[str, Any]]
    start_date: datetime
    end_date: datetime
    strategy: OptimizationStrategy = OptimizationStrategy.ENGAGEMENT_FOCUSED
    max_posts_per_day: int = Field(default=3, ge=1, le=10)
    pillar_balance: bool = True


class ContentAnalysisRequest(BaseModel):
    """Request model for content analysis"""
    content: str = Field(..., min_length=1, max_length=2000)
    platform: str = Field(..., pattern="^(instagram|linkedin|facebook)$")
    post_type: str = Field(default="text", pattern="^(text|image|video|carousel)$")
    hashtags: Optional[str] = None


class SuggestionRequest(BaseModel):
    """Request model for real-time suggestions"""
    platform: str = Field(..., pattern="^(instagram|linkedin|facebook)$")
    post_type: str = Field(default="text", pattern="^(text|image|video|carousel)$")
    current_schedule: List[datetime] = Field(default_factory=list)
    content_length: Optional[int] = Field(None, ge=0, le=2000)


class HashtagOptimizationRequest(BaseModel):
    """Request model for hashtag optimization"""
    content: str = Field(..., min_length=1, max_length=2000)
    platform: str = Field(..., pattern="^(instagram|linkedin|facebook)$")
    pillar_name: Optional[str] = None
    current_hashtags: Optional[List[str]] = None


class SimilarityCheckRequest(BaseModel):
    """Request model for content similarity check"""
    content: str = Field(..., min_length=1, max_length=2000)
    similarity_threshold: float = Field(default=0.7, ge=0.1, le=1.0)
    days_back: int = Field(default=30, ge=7, le=365)


class PerformancePredictionRequest(BaseModel):
    """Request model for performance prediction"""
    content: str = Field(..., min_length=1, max_length=2000)
    platform: str = Field(..., pattern="^(instagram|linkedin|facebook)$")
    post_type: str = Field(default="text", pattern="^(text|image|video|carousel)$")
    scheduled_time: datetime
    hashtags: Optional[str] = None
    pillar_id: Optional[int] = None


# AI Optimization Endpoints

@router.post("/schedule/batch", response_model=Dict[str, Any])
async def optimize_content_schedule(
    request: OptimizationRequest,
    db: Session = Depends(get_database_session)
) -> Dict[str, Any]:
    """
    Optimize entire content calendar using advanced AI algorithms

    This endpoint uses multi-objective optimization to:
    - Maximize predicted engagement
    - Balance content pillars
    - Optimize posting frequency
    - Distribute content across optimal time slots
    """
    try:
        logger.info(f"Starting batch optimization for {len(request.posts)} posts")

        # Validate date range
        if request.end_date <= request.start_date:
            raise HTTPException(
                status_code=400,
                detail="End date must be after start date"
            )

        # Validate posts data
        if not request.posts:
            raise HTTPException(
                status_code=400,
                detail="At least one post is required for optimization"
            )

        # Get historical data for learning
        historical_posts = db.query(SocialPost).filter(
            SocialPost.actual_score.isnot(None)
        ).limit(100).all()

        historical_data = [
            {
                "platform": post.platform,
                "post_type": post.post_type,
                "actual_score": post.actual_score,
                "pillar_id": post.pillar_id
            }
            for post in historical_posts
        ]

        # Run optimization
        result = ai_optimizer.optimize_schedule_batch(
            posts=request.posts,
            start_date=request.start_date,
            end_date=request.end_date,
            strategy=request.strategy,
            max_posts_per_day=request.max_posts_per_day,
            pillar_balance=request.pillar_balance
        )

        logger.info(f"Optimization completed. Score: {result.optimization_score}")

        return {
            "success": True,
            "optimization_result": {
                "optimized_posts": result.optimized_posts,
                "total_predicted_engagement": result.total_predicted_engagement,
                "optimization_score": result.optimization_score,
                "pillar_balance_score": result.pillar_balance_score,
                "time_distribution_score": result.time_distribution_score,
                "warnings": result.warnings,
                "suggestions": result.suggestions
            },
            "metadata": {
                "total_posts": len(request.posts),
                "scheduled_posts": len(result.optimized_posts),
                "unscheduled_posts": len(request.posts) - len(result.optimized_posts),
                "optimization_strategy": request.strategy.value,
                "date_range": {
                    "start": request.start_date.isoformat(),
                    "end": request.end_date.isoformat()
                }
            }
        }

    except Exception as e:
        logger.error(f"Error in batch optimization: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Optimization failed: {str(e)}"
        )


@router.post("/suggestions/realtime", response_model=List[Dict[str, Any]])
async def get_realtime_suggestions(
    request: SuggestionRequest,
    db: Session = Depends(get_database_session)
) -> List[Dict[str, Any]]:
    """
    Get real-time posting suggestions for immediate scheduling

    Provides intelligent time slot recommendations based on:
    - Platform-specific optimal times
    - Current scheduling competition
    - Content type performance patterns
    - Historical engagement data
    """
    try:
        logger.info(f"Generating real-time suggestions for {request.platform}")

        # Get suggestions from AI optimizer
        suggestions = ai_optimizer.get_real_time_suggestions(
            platform=request.platform,
            post_type=request.post_type,
            current_schedule=request.current_schedule,
            content_length=request.content_length
        )

        # Convert to response format
        response_suggestions = []
        for suggestion in suggestions:
            response_suggestions.append({
                "datetime": suggestion.datetime.isoformat(),
                "predicted_score": suggestion.predicted_score,
                "confidence": suggestion.confidence,
                "platform": suggestion.platform,
                "post_type": suggestion.post_type,
                "reasoning": suggestion.reasoning,
                "competition_score": suggestion.competition_score,
                "day_of_week": suggestion.datetime.strftime("%A"),
                "time_slot": suggestion.datetime.strftime("%H:%M"),
                "relative_timing": _calculate_relative_timing(suggestion.datetime)
            })

        logger.info(f"Generated {len(response_suggestions)} suggestions")

        return response_suggestions

    except Exception as e:
        logger.error(f"Error generating real-time suggestions: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate suggestions: {str(e)}"
        )


@router.post("/forecast/performance", response_model=Dict[str, Any])
async def forecast_content_performance(
    posts: List[Dict[str, Any]] = Body(...),
    forecast_days: int = Query(default=30, ge=7, le=90),
    db: Session = Depends(get_database_session)
) -> Dict[str, Any]:
    """
    Forecast overall content performance over specified time period

    Provides comprehensive performance projections including:
    - Daily engagement forecasts
    - Platform performance breakdown
    - Content pillar analysis
    - Trend insights and recommendations
    """
    try:
        logger.info(f"Forecasting performance for {len(posts)} posts over {forecast_days} days")

        if not posts:
            raise HTTPException(
                status_code=400,
                detail="At least one post is required for forecasting"
            )

        # Run forecast analysis
        forecast_result = ai_optimizer.forecast_content_performance(
            posts=posts,
            forecast_days=forecast_days
        )

        if "error" in forecast_result:
            raise HTTPException(
                status_code=500,
                detail=forecast_result["error"]
            )

        # Get additional insights from content pillars
        pillars = db.query(ContentPillar).all()
        pillar_insights = {}

        for pillar in pillars:
            pillar_posts = [p for p in posts if p.get("pillar_id") == pillar.id]
            if pillar_posts:
                pillar_insights[pillar.name] = {
                    "post_count": len(pillar_posts),
                    "predicted_engagement": sum(
                        p.get("predicted_score", 0) for p in pillar_posts
                    )
                }

        return {
            "success": True,
            "forecast": forecast_result,
            "pillar_insights": pillar_insights,
            "recommendations": _generate_forecast_recommendations(forecast_result),
            "metadata": {
                "forecast_period": forecast_days,
                "total_posts_analyzed": len(posts),
                "generated_at": datetime.now().isoformat()
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in performance forecasting: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Forecasting failed: {str(e)}"
        )


# Content Analysis Endpoints

@router.post("/analyze/content", response_model=Dict[str, Any])
async def analyze_content_quality(
    request: ContentAnalysisRequest,
    db: Session = Depends(get_database_session)
) -> Dict[str, Any]:
    """
    Comprehensive content quality analysis and optimization recommendations

    Provides detailed analysis including:
    - Overall quality scoring
    - Readability assessment
    - Engagement potential analysis
    - Platform-specific optimization suggestions
    - Actionable improvement recommendations
    """
    try:
        logger.info(f"Analyzing content quality for {request.platform}")

        # Analyze content quality
        quality_result = content_analyzer.analyze_content_quality(
            content=request.content,
            platform=request.platform,
            post_type=request.post_type,
            hashtags=request.hashtags
        )

        # Get engagement prediction based on content
        engagement_prediction = content_analyzer.predict_engagement_from_content(
            content=request.content,
            platform=request.platform,
            post_type=request.post_type,
            hashtags=request.hashtags
        )

        return {
            "success": True,
            "content_analysis": {
                "overall_score": quality_result.overall_score,
                "quality_level": quality_result.quality_level.value,
                "detailed_scores": {
                    "readability": quality_result.readability_score,
                    "engagement_potential": quality_result.engagement_potential,
                    "hashtag_effectiveness": quality_result.hashtag_effectiveness,
                    "length_optimization": quality_result.length_optimization
                },
                "strengths": quality_result.strengths,
                "improvement_suggestions": quality_result.improvement_suggestions
            },
            "engagement_prediction": engagement_prediction,
            "content_metrics": {
                "character_count": len(request.content),
                "word_count": len(request.content.split()),
                "hashtag_count": len(request.hashtags.split()) if request.hashtags else 0,
                "platform": request.platform,
                "post_type": request.post_type
            }
        }

    except Exception as e:
        logger.error(f"Error analyzing content quality: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Content analysis failed: {str(e)}"
        )


@router.post("/analyze/patterns", response_model=Dict[str, Any])
async def analyze_content_patterns(
    min_frequency: int = Query(default=3, ge=2, le=10),
    days_back: int = Query(default=90, ge=30, le=365),
    db: Session = Depends(get_database_session)
) -> Dict[str, Any]:
    """
    Identify recurring patterns in content for optimization insights

    Analyzes historical content to identify:
    - Recurring content themes and their performance
    - Hashtag usage patterns and effectiveness
    - Optimal timing patterns
    - Content length patterns and engagement correlation
    """
    try:
        logger.info(f"Analyzing content patterns over {days_back} days")

        # Get recent posts for pattern analysis
        cutoff_date = datetime.now() - timedelta(days=days_back)
        recent_posts = db.query(SocialPost).filter(
            SocialPost.created_at >= cutoff_date
        ).all()

        if not recent_posts:
            return {
                "success": True,
                "patterns": [],
                "message": "No recent posts found for pattern analysis"
            }

        # Convert to analysis format
        posts_data = []
        for post in recent_posts:
            posts_data.append({
                "id": post.id,
                "content": post.content,
                "platform": post.platform,
                "post_type": post.post_type,
                "hashtags": post.hashtags,
                "scheduled_date": post.scheduled_date,
                "created_at": post.created_at,
                "actual_score": post.actual_score,
                "predicted_score": post.predicted_score,
                "pillar_id": post.pillar_id
            })

        # Analyze patterns
        patterns = content_analyzer.identify_content_patterns(
            posts=posts_data,
            min_frequency=min_frequency
        )

        # Convert patterns to response format
        pattern_results = []
        for pattern in patterns:
            pattern_results.append({
                "type": pattern.pattern_type,
                "frequency": pattern.frequency,
                "performance_impact": pattern.performance_impact,
                "examples": pattern.examples[:3],  # Limit examples
                "recommendation": pattern.recommendation
            })

        return {
            "success": True,
            "patterns": pattern_results,
            "analysis_summary": {
                "total_posts_analyzed": len(posts_data),
                "patterns_found": len(pattern_results),
                "analysis_period_days": days_back,
                "min_frequency_threshold": min_frequency
            },
            "insights": _generate_pattern_insights(pattern_results)
        }

    except Exception as e:
        logger.error(f"Error analyzing content patterns: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Pattern analysis failed: {str(e)}"
        )


@router.post("/analyze/pillars", response_model=Dict[str, Any])
async def analyze_pillar_performance(
    days_back: int = Query(default=90, ge=30, le=365),
    db: Session = Depends(get_database_session)
) -> Dict[str, Any]:
    """
    Analyze content pillar performance and optimization opportunities

    Provides comprehensive pillar analysis including:
    - Performance metrics by pillar
    - Engagement trends over time
    - Top-performing content identification
    - Content theme extraction
    - Pillar-specific optimization suggestions
    """
    try:
        logger.info(f"Analyzing pillar performance over {days_back} days")

        # Get pillars and recent posts
        pillars = db.query(ContentPillar).all()
        cutoff_date = datetime.now() - timedelta(days=days_back)

        recent_posts = db.query(SocialPost).filter(
            SocialPost.created_at >= cutoff_date,
            SocialPost.pillar_id.isnot(None)
        ).all()

        if not pillars:
            raise HTTPException(
                status_code=404,
                detail="No content pillars found"
            )

        # Convert data for analysis
        pillars_data = [
            {"id": pillar.id, "name": pillar.name, "color": pillar.color}
            for pillar in pillars
        ]

        posts_data = []
        for post in recent_posts:
            posts_data.append({
                "id": post.id,
                "content": post.content,
                "platform": post.platform,
                "post_type": post.post_type,
                "scheduled_date": post.scheduled_date,
                "created_at": post.created_at,
                "actual_score": post.actual_score,
                "predicted_score": post.predicted_score,
                "pillar_id": post.pillar_id
            })

        # Analyze pillar performance
        pillar_analyses = content_analyzer.analyze_pillar_performance(
            posts=posts_data,
            pillars=pillars_data
        )

        # Convert to response format
        analysis_results = []
        for analysis in pillar_analyses:
            analysis_results.append({
                "pillar_id": analysis.pillar_id,
                "pillar_name": analysis.pillar_name,
                "metrics": {
                    "post_count": analysis.post_count,
                    "average_performance": analysis.average_performance,
                    "engagement_trend": analysis.engagement_trend
                },
                "top_content": [
                    {
                        "content_preview": content.get("content", "")[:100] + "...",
                        "performance": content.get("actual_score") or content.get("predicted_score", 0),
                        "platform": content.get("platform")
                    }
                    for content in analysis.top_performing_content
                ],
                "themes": analysis.content_themes,
                "suggestions": analysis.optimization_suggestions
            })

        # Calculate overall insights
        total_posts = sum(a.post_count for a in pillar_analyses)
        avg_performance = sum(
            a.average_performance * a.post_count for a in pillar_analyses
        ) / max(total_posts, 1)

        return {
            "success": True,
            "pillar_analysis": analysis_results,
            "summary": {
                "total_pillars_analyzed": len(analysis_results),
                "total_posts_analyzed": total_posts,
                "overall_average_performance": round(avg_performance, 1),
                "analysis_period_days": days_back
            },
            "recommendations": _generate_pillar_recommendations(analysis_results)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing pillar performance: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Pillar analysis failed: {str(e)}"
        )


@router.post("/optimize/hashtags", response_model=Dict[str, Any])
async def optimize_hashtags(
    request: HashtagOptimizationRequest,
    db: Session = Depends(get_database_session)
) -> Dict[str, Any]:
    """
    Generate optimized hashtag suggestions for content

    Provides intelligent hashtag recommendations based on:
    - Content analysis and keyword extraction
    - Platform-specific hashtag guidelines
    - Content pillar relevance
    - Brand hashtag integration
    - Performance optimization tips
    """
    try:
        logger.info(f"Optimizing hashtags for {request.platform}")

        # Generate hashtag suggestions
        hashtag_result = content_analyzer.suggest_hashtags(
            content=request.content,
            platform=request.platform,
            pillar_name=request.pillar_name,
            current_hashtags=request.current_hashtags
        )

        if "error" in hashtag_result:
            raise HTTPException(
                status_code=500,
                detail=hashtag_result["error"]
            )

        return {
            "success": True,
            "hashtag_optimization": hashtag_result,
            "content_analysis": {
                "character_count": len(request.content),
                "word_count": len(request.content.split()),
                "platform": request.platform,
                "pillar": request.pillar_name
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error optimizing hashtags: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Hashtag optimization failed: {str(e)}"
        )


@router.post("/check/similarity", response_model=Dict[str, Any])
async def check_content_similarity(
    request: SimilarityCheckRequest,
    db: Session = Depends(get_database_session)
) -> Dict[str, Any]:
    """
    Check content similarity to ensure diversity and avoid repetition

    Analyzes content against recent posts to:
    - Detect similar content and prevent repetition
    - Calculate content diversity score
    - Provide recommendations for content variation
    - Identify potential content conflicts
    """
    try:
        logger.info(f"Checking content similarity over {request.days_back} days")

        # Get recent posts for comparison
        cutoff_date = datetime.now() - timedelta(days=request.days_back)
        recent_posts = db.query(SocialPost).filter(
            SocialPost.created_at >= cutoff_date
        ).all()

        # Convert to analysis format
        existing_posts = []
        for post in recent_posts:
            existing_posts.append({
                "id": post.id,
                "content": post.content,
                "platform": post.platform,
                "scheduled_date": post.scheduled_date,
                "created_at": post.created_at
            })

        # Analyze similarity
        similarity_result = content_analyzer.detect_content_similarity(
            new_content=request.content,
            existing_posts=existing_posts,
            similarity_threshold=request.similarity_threshold
        )

        if "error" in similarity_result:
            raise HTTPException(
                status_code=500,
                detail=similarity_result["error"]
            )

        return {
            "success": True,
            "similarity_analysis": similarity_result,
            "analysis_parameters": {
                "similarity_threshold": request.similarity_threshold,
                "days_back": request.days_back,
                "posts_compared": len(existing_posts)
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking content similarity: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Similarity check failed: {str(e)}"
        )


@router.post("/predict/performance", response_model=Dict[str, Any])
async def predict_content_performance(
    request: PerformancePredictionRequest,
    db: Session = Depends(get_database_session)
) -> Dict[str, Any]:
    """
    Predict content performance using advanced AI analysis

    Combines multiple prediction models:
    - Time-based optimization scoring
    - Content quality assessment
    - Platform-specific performance factors
    - Historical data learning
    - Engagement pattern analysis
    """
    try:
        logger.info(f"Predicting performance for {request.platform} content")

        # Get historical data for enhanced prediction
        historical_posts = db.query(SocialPost).filter(
            SocialPost.platform == request.platform,
            SocialPost.actual_score.isnot(None)
        ).limit(50).all()

        historical_data = [
            {
                "platform": post.platform,
                "post_type": post.post_type,
                "actual_score": post.actual_score,
                "pillar_id": post.pillar_id
            }
            for post in historical_posts
        ]

        # Enhanced performance prediction
        prediction_result = ai_optimizer.predict_post_performance(
            platform=request.platform,
            post_type=request.post_type,
            scheduled_time=request.scheduled_time,
            content_length=len(request.content),
            pillar_id=request.pillar_id,
            historical_data=historical_data
        )

        # Content-based prediction
        content_prediction = content_analyzer.predict_engagement_from_content(
            content=request.content,
            platform=request.platform,
            post_type=request.post_type,
            hashtags=request.hashtags
        )

        # Combine predictions (weighted average)
        if "error" not in prediction_result and "error" not in content_prediction:
            combined_score = (
                prediction_result["predicted_score"] * 0.6 +
                content_prediction["predicted_engagement"] * 0.4
            )
            combined_confidence = (
                prediction_result.get("confidence", 0.7) * 0.6 +
                content_prediction.get("confidence", 0.7) * 0.4
            )
        else:
            combined_score = prediction_result.get("predicted_score", 100)
            combined_confidence = prediction_result.get("confidence", 0.5)

        return {
            "success": True,
            "performance_prediction": {
                "combined_score": round(combined_score, 1),
                "combined_confidence": round(combined_confidence, 2),
                "time_based_prediction": prediction_result,
                "content_based_prediction": content_prediction
            },
            "scheduling_info": {
                "scheduled_time": request.scheduled_time.isoformat(),
                "day_of_week": request.scheduled_time.strftime("%A"),
                "hour": request.scheduled_time.hour,
                "platform": request.platform,
                "post_type": request.post_type
            },
            "recommendations": _generate_performance_recommendations(
                combined_score, prediction_result, content_prediction
            )
        }

    except Exception as e:
        logger.error(f"Error predicting content performance: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Performance prediction failed: {str(e)}"
        )


# Health and Status Endpoints

@router.get("/health", response_model=Dict[str, Any])
async def optimization_health_check(
    db: Session = Depends(get_database_session)
) -> Dict[str, Any]:
    """
    Health check for optimization services

    Provides status information about:
    - AI optimizer service availability
    - Content analyzer service status
    - Database connectivity
    - Recent optimization statistics
    """
    try:
        # Check database connectivity
        db.execute(text("SELECT 1"))

        # Get recent optimization statistics
        recent_posts = db.query(SocialPost).filter(
            SocialPost.created_at >= datetime.now() - timedelta(days=7)
        ).count()

        optimized_posts = db.query(SocialPost).filter(
            SocialPost.predicted_score > 0,
            SocialPost.created_at >= datetime.now() - timedelta(days=7)
        ).count()

        return {
            "status": "healthy",
            "services": {
                "ai_optimizer": "online",
                "content_analyzer": "online",
                "database": "connected"
            },
            "statistics": {
                "recent_posts_7_days": recent_posts,
                "optimized_posts_7_days": optimized_posts,
                "optimization_rate": round(
                    (optimized_posts / max(recent_posts, 1)) * 100, 1
                )
            },
            "capabilities": [
                "batch_optimization",
                "realtime_suggestions",
                "content_analysis",
                "pattern_recognition",
                "performance_forecasting",
                "hashtag_optimization",
                "similarity_detection"
            ],
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


# Helper Functions

def _calculate_relative_timing(target_time: datetime) -> str:
    """Calculate relative timing description"""
    now = datetime.now()
    delta = target_time - now

    if delta.days > 7:
        return f"in {delta.days} days"
    elif delta.days > 0:
        return f"in {delta.days} day(s)"
    elif delta.seconds > 3600:
        hours = delta.seconds // 3600
        return f"in {hours} hour(s)"
    elif delta.seconds > 60:
        minutes = delta.seconds // 60
        return f"in {minutes} minute(s)"
    else:
        return "now"


def _generate_forecast_recommendations(forecast_result: Dict[str, Any]) -> List[str]:
    """Generate recommendations based on forecast results"""
    recommendations = []

    if "insights" in forecast_result:
        recommendations.extend(forecast_result["insights"][:3])

    avg_daily = forecast_result.get("average_daily_engagement", 0)
    if avg_daily < 100:
        recommendations.append("Consider increasing posting frequency to boost overall engagement")
    elif avg_daily > 500:
        recommendations.append("Great engagement predicted! Maintain current content strategy")

    platform_breakdown = forecast_result.get("platform_breakdown", {})
    if platform_breakdown:
        best_platform = max(platform_breakdown.items(), key=lambda x: x[1])
        recommendations.append(f"Focus more content on {best_platform[0]} for optimal performance")

    return recommendations


def _generate_pattern_insights(patterns: List[Dict[str, Any]]) -> List[str]:
    """Generate insights from pattern analysis"""
    insights = []

    if not patterns:
        return ["No significant patterns found. Consider analyzing a longer time period."]

    # Find best performing pattern
    best_pattern = max(patterns, key=lambda x: x["performance_impact"])
    insights.append(f"Top performing pattern: {best_pattern['type']} with {best_pattern['performance_impact']:.1f} avg engagement")

    # Count pattern types
    theme_patterns = [p for p in patterns if "Theme:" in p["type"]]
    hashtag_patterns = [p for p in patterns if "Hashtag:" in p["type"]]

    if theme_patterns:
        insights.append(f"Found {len(theme_patterns)} recurring content themes")

    if hashtag_patterns:
        insights.append(f"Identified {len(hashtag_patterns)} effective hashtag patterns")

    return insights


def _generate_pillar_recommendations(pillar_analyses: List[Dict[str, Any]]) -> List[str]:
    """Generate recommendations from pillar analysis"""
    recommendations = []

    if not pillar_analyses:
        return ["No pillar data available for analysis"]

    # Find best and worst performing pillars
    best_pillar = max(pillar_analyses, key=lambda x: x["metrics"]["average_performance"])
    worst_pillar = min(pillar_analyses, key=lambda x: x["metrics"]["average_performance"])

    recommendations.append(
        f"Best performing pillar: {best_pillar['pillar_name']} "
        f"({best_pillar['metrics']['average_performance']:.1f} avg engagement)"
    )

    if worst_pillar["metrics"]["average_performance"] < best_pillar["metrics"]["average_performance"] * 0.7:
        recommendations.append(
            f"Consider optimizing {worst_pillar['pillar_name']} content strategy"
        )

    # Check for pillar balance
    post_counts = [p["metrics"]["post_count"] for p in pillar_analyses]
    if max(post_counts) > min(post_counts) * 2:
        recommendations.append("Content pillar distribution is unbalanced - consider evening out posting frequency")

    return recommendations


def _generate_performance_recommendations(
    combined_score: float,
    time_prediction: Dict[str, Any],
    content_prediction: Dict[str, Any]
) -> List[str]:
    """Generate performance recommendations"""
    recommendations = []

    if combined_score >= 400:
        recommendations.append("Excellent predicted performance! This is an optimal post.")
    elif combined_score >= 250:
        recommendations.append("Good predicted performance with room for minor optimizations.")
    elif combined_score >= 150:
        recommendations.append("Average performance expected. Consider optimization strategies.")
    else:
        recommendations.append("Low predicted performance. Significant optimization recommended.")

    # Time-based recommendations
    if "optimal_alternatives" in time_prediction:
        alternatives = time_prediction["optimal_alternatives"]
        if alternatives:
            recommendations.append(f"Consider scheduling at {alternatives[0]} for better timing")

    # Content-based recommendations
    if "insights" in content_prediction:
        content_insights = content_prediction["insights"]
        if content_insights:
            recommendations.extend(content_insights[:2])

    return recommendations[:4]