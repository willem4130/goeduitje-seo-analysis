"""
Database Models for Social Media Content System
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Text, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime
from enum import Enum

# Database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./content_calendar.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Enums for type safety
class PlatformType(str, Enum):
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    LINKEDIN = "linkedin"

class PostStatus(str, Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    CANCELLED = "cancelled"

class PostType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    CAROUSEL = "carousel"

# Database Models
class ContentPillar(Base):
    __tablename__ = "content_pillars"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    color = Column(String(7), nullable=False)  # Hex color code
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship to posts
    posts = relationship("SocialPost", back_populates="pillar")

class SocialPost(Base):
    __tablename__ = "social_posts"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    platform = Column(String(20), nullable=False)  # facebook, instagram, linkedin
    category = Column(String(100), nullable=True)  # e.g., "🌍 Proef de wereld"
    pillar_id = Column(Integer, ForeignKey("content_pillars.id"), nullable=True)
    scheduled_date = Column(DateTime, nullable=True)
    status = Column(String(20), default="draft")  # draft, scheduled, published, cancelled
    post_type = Column(String(20), default="text")  # text, image, video, carousel
    predicted_score = Column(Float, default=0.0)
    actual_score = Column(Float, nullable=True)
    hashtags = Column(Text, nullable=True)
    media_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    pillar = relationship("ContentPillar", back_populates="posts")
    platform_optimizations = relationship("PlatformOptimization", back_populates="post")

class PlatformOptimization(Base):
    __tablename__ = "platform_optimizations"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False)
    platform = Column(String(20), nullable=False)
    optimal_time = Column(DateTime, nullable=True)
    character_count = Column(Integer, nullable=True)
    hashtag_suggestions = Column(Text, nullable=True)  # JSON string
    engagement_prediction = Column(Float, default=0.0)
    confidence_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    post = relationship("SocialPost", back_populates="platform_optimizations")

class ScheduledPost(Base):
    __tablename__ = "scheduled_posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    platform = Column(String(50), nullable=False)  # instagram, linkedin, facebook
    post_type = Column(String(50), nullable=False)  # image, video, text
    scheduled_date = Column(DateTime, nullable=False)
    predicted_score = Column(Float, default=0.0)
    actual_score = Column(Float, nullable=True)
    status = Column(String(20), default="scheduled")  # scheduled, published, cancelled
    hashtags = Column(Text, nullable=True)
    media_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)