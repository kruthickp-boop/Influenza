from __future__ import annotations

import os
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    UniqueConstraint,
    ForeignKey,
    create_engine,
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///influenza.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ---------------------------------------------------------------------------
# ORM Models
# ---------------------------------------------------------------------------

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)
    name = Column(String(255), nullable=False)
    avatar = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    influencer_profile = relationship("InfluencerProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    company_profile = relationship("CompanyProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class InfluencerProfile(Base):
    __tablename__ = "influencer_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    bio = Column(Text, nullable=True)
    niche = Column(String(100), nullable=True)
    platform = Column(String(100), default="Instagram")
    followers = Column(Integer, default=0)
    avg_likes = Column(Float, default=0)
    avg_comments = Column(Float, default=0)
    avg_shares = Column(Float, default=0)
    avg_views = Column(Float, default=0)
    engagement_rate = Column(Float, default=0)
    sentiment_score = Column(Float, nullable=True)
    engagement_prediction = Column(String(20), nullable=True)
    location = Column(String(255), nullable=True)
    website = Column(String(500), nullable=True)
    rate_min = Column(Float, nullable=True)
    rate_max = Column(Float, nullable=True)
    portfolio = Column(Text, nullable=True)

    user = relationship("User", back_populates="influencer_profile")
    sponsorship_requests = relationship("SponsorshipRequest", back_populates="influencer", cascade="all, delete-orphan")
    saved_by = relationship("SavedInfluencer", back_populates="influencer", cascade="all, delete-orphan")


class CompanyProfile(Base):
    __tablename__ = "company_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    company_name = Column(String(255), nullable=False)
    industry = Column(String(100), nullable=True)
    target_audience = Column(Text, nullable=True)
    budget_min = Column(Float, nullable=True)
    budget_max = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    website = Column(String(500), nullable=True)
    logo = Column(String(500), nullable=True)

    user = relationship("User", back_populates="company_profile")
    campaigns = relationship("Campaign", back_populates="company", cascade="all, delete-orphan")
    sponsorship_requests = relationship("SponsorshipRequest", back_populates="company", cascade="all, delete-orphan")
    saved_influencers = relationship("SavedInfluencer", back_populates="company", cascade="all, delete-orphan")


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer, ForeignKey("company_profiles.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    budget = Column(Float, nullable=True)
    status = Column(String(50), default="active")
    preferred_niche = Column(String(100), nullable=True)
    preferred_platform = Column(String(100), nullable=True)
    min_followers = Column(Integer, default=0)
    min_engagement_rate = Column(Float, default=0)
    target_audience = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    company = relationship("CompanyProfile", back_populates="campaigns")
    sponsorship_requests = relationship("SponsorshipRequest", back_populates="campaign", cascade="all, delete-orphan")


class SponsorshipRequest(Base):
    __tablename__ = "sponsorship_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    influencer_id = Column(Integer, ForeignKey("influencer_profiles.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("company_profiles.id"), nullable=False)
    status = Column(String(50), default="pending")
    message = Column(Text, nullable=True)
    response_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    campaign = relationship("Campaign", back_populates="sponsorship_requests")
    influencer = relationship("InfluencerProfile", back_populates="sponsorship_requests")
    company = relationship("CompanyProfile", back_populates="sponsorship_requests")


class SavedInfluencer(Base):
    __tablename__ = "saved_influencers"
    __table_args__ = (UniqueConstraint("company_id", "influencer_id", name="uq_saved_company_influencer"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer, ForeignKey("company_profiles.id"), nullable=False)
    influencer_id = Column(Integer, ForeignKey("influencer_profiles.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("CompanyProfile", back_populates="saved_influencers")
    influencer = relationship("InfluencerProfile", back_populates="saved_by")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=True)
    read = Column(Boolean, default=False)
    related_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")


class DatasetInfluencer(Base):
    __tablename__ = "dataset_influencers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_dataset = Column(String(100), nullable=False)
    original_id = Column(String(100), nullable=True)
    username = Column(String(255), nullable=True)
    account_type = Column(String(50), nullable=True)
    followers = Column(Integer, default=0)
    avg_likes = Column(Float, default=0)
    avg_comments = Column(Float, default=0)
    avg_shares = Column(Float, default=0)
    avg_saves = Column(Float, default=0)
    avg_views = Column(Float, default=0)
    reach = Column(Float, default=0)
    impressions = Column(Float, default=0)
    engagement_rate = Column(Float, default=0)
    content_category = Column(String(100), nullable=True)
    media_type = Column(String(50), nullable=True)
    sentiment = Column(String(50), nullable=True)
    sentiment_score = Column(Float, nullable=True)
    influencer_tier = Column(String(50), nullable=True)
    caption = Column(Text, nullable=True)
    hashtags = Column(Text, nullable=True)
    performance_label = Column(String(50), nullable=True)
    engagement_prediction = Column(String(20), nullable=True)
    platform = Column(String(50), default="Instagram")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_db():
    """FastAPI dependency – yields a SQLAlchemy session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables."""
    Base.metadata.create_all(bind=engine)
