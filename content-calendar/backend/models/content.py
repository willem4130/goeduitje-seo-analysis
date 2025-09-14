"""
Content Models for Social Media Content Management
"""

from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum

from database import Base


class PlatformType(str, Enum):
    """Supported social media platforms"""
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    LINKEDIN = "linkedin"


class PostStatus(str, Enum):
    """Post status throughout lifecycle"""
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    CANCELLED = "cancelled"


class PostType(str, Enum):
    """Types of social media posts"""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    CAROUSEL = "carousel"


class ContentPillar(Base):
    """
    Content Pillars define thematic categories for social media content.
    Each pillar has a unique name, color for visual identification, and description.
    """
    __tablename__ = "content_pillars"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    color = Column(String(7), nullable=False)  # Hex color code like #28a745
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    posts = relationship("SocialPost", back_populates="pillar")

    def __repr__(self):
        return f"<ContentPillar(id={self.id}, name='{self.name}', color='{self.color}')>"


class SocialPost(Base):
    """
    Main social media post model supporting multi-platform content management.
    Includes content versioning, scheduling, performance tracking, and pillar categorization.
    """
    __tablename__ = "social_posts"

    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    platform = Column(String(20), nullable=False)  # facebook, instagram, linkedin

    # Content categorization
    category = Column(String(100), nullable=True)  # Legacy category field
    pillar_id = Column(Integer, ForeignKey("content_pillars.id"), nullable=True)

    # Scheduling and status
    scheduled_date = Column(DateTime, nullable=True)
    status = Column(String(20), default="draft")  # draft, scheduled, published, cancelled

    # Post metadata
    post_type = Column(String(20), default="text")  # text, image, video, carousel
    hashtags = Column(Text, nullable=True)
    media_url = Column(String(500), nullable=True)

    # Performance tracking
    predicted_score = Column(Float, default=0.0)
    actual_score = Column(Float, nullable=True)

    # Audit fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    pillar = relationship("ContentPillar", back_populates="posts")
    platform_optimizations = relationship("PlatformOptimization", back_populates="post", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<SocialPost(id={self.id}, platform='{self.platform}', status='{self.status}')>"


class ScheduledPost(Base):
    """
    Legacy scheduled post model for backward compatibility.
    New posts should use SocialPost with scheduled_date field.
    """
    __tablename__ = "scheduled_posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    platform = Column(String(50), nullable=False)  # instagram, linkedin, facebook
    post_type = Column(String(50), nullable=False)  # image, video, text
    scheduled_date = Column(DateTime, nullable=False)

    # Performance tracking
    predicted_score = Column(Float, default=0.0)
    actual_score = Column(Float, nullable=True)

    # Status and metadata
    status = Column(String(20), default="scheduled")  # scheduled, published, cancelled
    hashtags = Column(Text, nullable=True)
    media_url = Column(String(500), nullable=True)

    # Audit fields
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<ScheduledPost(id={self.id}, title='{self.title}', platform='{self.platform}')>"