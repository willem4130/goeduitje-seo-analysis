"""
Platform-Specific Models for Social Media Optimization
"""

from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


class PlatformOptimization(Base):
    """
    Platform-specific optimization metadata for social media posts.
    Stores AI-generated recommendations for optimal timing, character counts,
    hashtag suggestions, and engagement predictions for each platform.
    """
    __tablename__ = "platform_optimizations"

    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False)
    platform = Column(String(20), nullable=False)  # facebook, instagram, linkedin

    # Optimization data
    optimal_time = Column(DateTime, nullable=True)
    character_count = Column(Integer, nullable=True)
    hashtag_suggestions = Column(Text, nullable=True)  # JSON string of suggested hashtags

    # AI predictions
    engagement_prediction = Column(Float, default=0.0)
    confidence_score = Column(Float, default=0.0)

    # Audit fields
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    post = relationship("SocialPost", back_populates="platform_optimizations")

    def __repr__(self):
        return f"<PlatformOptimization(id={self.id}, post_id={self.post_id}, platform='{self.platform}')>"


class PlatformConfig(Base):
    """
    Platform-specific configuration and settings.
    Stores optimal posting times, character limits, and other platform constraints.
    """
    __tablename__ = "platform_configs"

    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String(20), nullable=False, unique=True)

    # Platform constraints
    max_characters = Column(Integer, nullable=True)
    max_hashtags = Column(Integer, nullable=True)
    supports_video = Column(Integer, default=1)  # SQLite doesn't have boolean
    supports_carousel = Column(Integer, default=0)

    # Optimal timing data (JSON stored as text)
    optimal_times = Column(Text, nullable=True)  # JSON array of optimal posting times
    best_days = Column(Text, nullable=True)  # JSON array of best days
    peak_hours = Column(Text, nullable=True)  # JSON array of peak hours

    # Performance benchmarks
    avg_engagement_rate = Column(Float, default=0.0)
    top_performing_post_types = Column(Text, nullable=True)  # JSON array

    # Audit fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<PlatformConfig(id={self.id}, platform='{self.platform}')>"


class EngagementMetrics(Base):
    """
    Detailed engagement metrics for published posts.
    Stores platform-specific engagement data for performance analysis.
    """
    __tablename__ = "engagement_metrics"

    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False)
    platform = Column(String(20), nullable=False)

    # Common engagement metrics
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    views = Column(Integer, default=0)

    # Platform-specific metrics (stored as JSON text)
    platform_metrics = Column(Text, nullable=True)  # JSON for platform-specific metrics

    # Calculated scores
    engagement_score = Column(Float, default=0.0)
    reach_score = Column(Float, default=0.0)
    virality_score = Column(Float, default=0.0)

    # Timing data
    recorded_at = Column(DateTime, default=datetime.utcnow)
    post_published_at = Column(DateTime, nullable=True)

    # Relationships
    post = relationship("SocialPost", foreign_keys=[post_id])

    def __repr__(self):
        return f"<EngagementMetrics(id={self.id}, post_id={self.post_id}, engagement_score={self.engagement_score})>"