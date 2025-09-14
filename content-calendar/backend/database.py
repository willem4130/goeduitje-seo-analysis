"""
Database Configuration and Setup for Social Media Content System
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Database configuration
SQLALCHEMY_DATABASE_URL = "sqlite:///./content_calendar.db"

# Create engine with SQLite configuration
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()

def get_database_session():
    """Dependency function to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_database():
    """Initialize database tables"""
    # Import all models to ensure they are registered with Base
    from models import content, platform  # noqa: F401

    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables initialized")