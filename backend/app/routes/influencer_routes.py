from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import or_, func
from sqlalchemy.orm import Session

from app.database import (
    User,
    InfluencerProfile,
    DatasetInfluencer,
    get_db,
)
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/api/influencers", tags=["Influencers"])


# ── Pydantic schemas ────────────────────────────────────────────────────────

class UpdateInfluencerProfile(BaseModel):
    bio: str | None = None
    niche: str | None = None
    platform: str | None = None
    followers: int | None = None
    avg_likes: float | None = None
    avg_comments: float | None = None
    avg_shares: float | None = None
    avg_views: float | None = None
    engagement_rate: float | None = None
    location: str | None = None
    website: str | None = None
    rate_min: float | None = None
    rate_max: float | None = None
    portfolio: str | None = None


# ── helpers ─────────────────────────────────────────────────────────────────

def _influencer_to_dict(profile: InfluencerProfile) -> dict:
    user = profile.user
    sentiment_label = None
    if profile.sentiment_score is not None:
        if profile.sentiment_score >= 0.05:
            sentiment_label = "Positive"
        elif profile.sentiment_score <= -0.05:
            sentiment_label = "Negative"
        else:
            sentiment_label = "Neutral"
    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "name": user.name if user else None,
        "email": user.email if user else None,
        "avatar": user.avatar if user else None,
        "bio": profile.bio,
        "niche": profile.niche,
        "platform": profile.platform,
        "followers": profile.followers,
        "avg_likes": profile.avg_likes,
        "avg_comments": profile.avg_comments,
        "avg_shares": profile.avg_shares,
        "avg_views": profile.avg_views,
        "engagement_rate": profile.engagement_rate,
        "sentiment_score": profile.sentiment_score,
        "sentiment_label": sentiment_label,
        "engagement_prediction": profile.engagement_prediction,
        "location": profile.location,
        "website": profile.website,
        "rate_min": profile.rate_min,
        "rate_max": profile.rate_max,
        "portfolio": profile.portfolio,
        "tier": None,
        "type": "registered",
        "source": "registered",
    }


def _dataset_to_dict(d: DatasetInfluencer) -> dict:
    return {
        "id": d.id,
        "dataset_id": d.id,
        "name": d.username or f"Creator #{d.id}",
        "username": d.username,
        "account_type": d.account_type,
        "followers": d.followers,
        "avg_likes": d.avg_likes,
        "avg_comments": d.avg_comments,
        "avg_shares": d.avg_shares,
        "avg_saves": d.avg_saves,
        "avg_views": d.avg_views,
        "reach": d.reach,
        "impressions": d.impressions,
        "engagement_rate": d.engagement_rate,
        "niche": d.content_category,
        "content_category": d.content_category,
        "media_type": d.media_type,
        "sentiment": d.sentiment,
        "sentiment_label": d.sentiment,
        "sentiment_score": d.sentiment_score,
        "tier": d.influencer_tier,
        "influencer_tier": d.influencer_tier,
        "caption": d.caption,
        "hashtags": d.hashtags,
        "performance_label": d.performance_label,
        "engagement_prediction": d.engagement_prediction,
        "platform": d.platform,
        "type": "dataset",
        "source": "dataset",
        "source_dataset": d.source_dataset,
    }


# ── Routes ──────────────────────────────────────────────────────────────────

@router.get("/dataset")
def get_dataset_influencers(
    search: str | None = Query(None),
    niche: str | None = Query(None),
    platform: str | None = Query(None),
    min_followers: int | None = Query(None),
    max_followers: int | None = Query(None),
    min_engagement: float | None = Query(None),
    max_engagement: float | None = Query(None),
    sentiment: str | None = Query(None),
    tier: str | None = Query(None),
    sort_by: str = Query("followers"),
    sort_order: str = Query("desc"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Return dataset influencers with filtering and pagination."""
    q = db.query(DatasetInfluencer)

    if search:
        q = q.filter(
            or_(
                DatasetInfluencer.username.ilike(f"%{search}%"),
                DatasetInfluencer.content_category.ilike(f"%{search}%"),
                DatasetInfluencer.caption.ilike(f"%{search}%"),
            )
        )
    if niche:
        q = q.filter(DatasetInfluencer.content_category.ilike(f"%{niche}%"))
    if platform:
        q = q.filter(DatasetInfluencer.platform.ilike(f"%{platform}%"))
    if min_followers is not None:
        q = q.filter(DatasetInfluencer.followers >= min_followers)
    if max_followers is not None:
        q = q.filter(DatasetInfluencer.followers <= max_followers)
    if min_engagement is not None:
        q = q.filter(DatasetInfluencer.engagement_rate >= min_engagement)
    if max_engagement is not None:
        q = q.filter(DatasetInfluencer.engagement_rate <= max_engagement)
    if sentiment:
        q = q.filter(DatasetInfluencer.sentiment.ilike(f"%{sentiment}%"))
    if tier:
        q = q.filter(DatasetInfluencer.influencer_tier.ilike(f"%{tier}%"))

    # sorting
    sort_column_map = {
        "followers": DatasetInfluencer.followers,
        "engagement_rate": DatasetInfluencer.engagement_rate,
        "avg_likes": DatasetInfluencer.avg_likes,
        "sentiment_score": DatasetInfluencer.sentiment_score,
        "username": DatasetInfluencer.username,
    }
    sort_col = sort_column_map.get(sort_by, DatasetInfluencer.followers)
    q = q.order_by(sort_col.desc() if sort_order == "desc" else sort_col.asc())

    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "influencers": [_dataset_to_dict(i) for i in items],
    }


@router.get("/profile")
def get_own_profile(
    current_user: User = Depends(require_role("influencer")),
    db: Session = Depends(get_db),
):
    """Get the current influencer's own profile."""
    profile = db.query(InfluencerProfile).filter(InfluencerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Influencer profile not found")
    return _influencer_to_dict(profile)


@router.put("/profile")
def update_profile(
    body: UpdateInfluencerProfile,
    current_user: User = Depends(require_role("influencer")),
    db: Session = Depends(get_db),
):
    """Update the current influencer's profile."""
    profile = db.query(InfluencerProfile).filter(InfluencerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Influencer profile not found")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(profile, key, value)

    db.commit()
    db.refresh(profile)
    return _influencer_to_dict(profile)


@router.get("/{profile_id}/analytics")
def get_influencer_analytics(
    profile_id: int,
    db: Session = Depends(get_db),
):
    """Get analytics for a registered influencer."""
    profile = db.query(InfluencerProfile).filter(InfluencerProfile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Influencer not found")

    # Peer comparison: averages among all registered influencers
    avg_engagement = db.query(func.avg(InfluencerProfile.engagement_rate)).scalar() or 0
    avg_followers = db.query(func.avg(InfluencerProfile.followers)).scalar() or 0

    return {
        "influencer": _influencer_to_dict(profile),
        "analytics": {
            "engagement_rate": profile.engagement_rate,
            "followers": profile.followers,
            "avg_likes": profile.avg_likes,
            "avg_comments": profile.avg_comments,
            "avg_shares": profile.avg_shares,
            "avg_views": profile.avg_views,
            "sentiment_score": profile.sentiment_score,
            "engagement_prediction": profile.engagement_prediction,
            "peer_avg_engagement": round(avg_engagement, 4),
            "peer_avg_followers": round(avg_followers, 0),
            "engagement_vs_peers": round(profile.engagement_rate - avg_engagement, 4) if profile.engagement_rate else 0,
        },
    }


@router.get("/{profile_id}")
def get_influencer(
    profile_id: int,
    type: str = Query("registered"),
    db: Session = Depends(get_db),
):
    """Get a single influencer by id. Use type=dataset for dataset influencers."""
    if type == "dataset":
        ds = db.query(DatasetInfluencer).filter(DatasetInfluencer.id == profile_id).first()
        if not ds:
            raise HTTPException(status_code=404, detail="Influencer not found")
        return _dataset_to_dict(ds)
    else:
        profile = db.query(InfluencerProfile).filter(InfluencerProfile.id == profile_id).first()
        if not profile:
            raise HTTPException(status_code=404, detail="Influencer not found")
        return _influencer_to_dict(profile)


@router.get("")
def list_influencers(
    search: str | None = Query(None),
    niche: str | None = Query(None),
    platform: str | None = Query(None),
    min_followers: int | None = Query(None),
    max_followers: int | None = Query(None),
    min_engagement: float | None = Query(None),
    max_engagement: float | None = Query(None),
    sentiment: str | None = Query(None),
    tier: str | None = Query(None),
    sort_by: str = Query("followers"),
    sort_order: str = Query("desc"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List / search / filter influencers (registered + dataset combined)."""

    # --- registered influencers ---
    rq = db.query(InfluencerProfile)
    if search:
        rq = rq.join(User).filter(
            or_(
                User.name.ilike(f"%{search}%"),
                InfluencerProfile.niche.ilike(f"%{search}%"),
                InfluencerProfile.bio.ilike(f"%{search}%"),
            )
        )
    if niche:
        rq = rq.filter(InfluencerProfile.niche.ilike(f"%{niche}%"))
    if platform:
        rq = rq.filter(InfluencerProfile.platform.ilike(f"%{platform}%"))
    if min_followers is not None:
        rq = rq.filter(InfluencerProfile.followers >= min_followers)
    if max_followers is not None:
        rq = rq.filter(InfluencerProfile.followers <= max_followers)
    if min_engagement is not None:
        rq = rq.filter(InfluencerProfile.engagement_rate >= min_engagement)
    if max_engagement is not None:
        rq = rq.filter(InfluencerProfile.engagement_rate <= max_engagement)

    registered = rq.all()
    registered_dicts = [_influencer_to_dict(p) for p in registered]

    # --- dataset influencers ---
    dq = db.query(DatasetInfluencer)
    if search:
        dq = dq.filter(
            or_(
                DatasetInfluencer.username.ilike(f"%{search}%"),
                DatasetInfluencer.content_category.ilike(f"%{search}%"),
            )
        )
    if niche:
        dq = dq.filter(DatasetInfluencer.content_category.ilike(f"%{niche}%"))
    if platform:
        dq = dq.filter(DatasetInfluencer.platform.ilike(f"%{platform}%"))
    if min_followers is not None:
        dq = dq.filter(DatasetInfluencer.followers >= min_followers)
    if max_followers is not None:
        dq = dq.filter(DatasetInfluencer.followers <= max_followers)
    if min_engagement is not None:
        dq = dq.filter(DatasetInfluencer.engagement_rate >= min_engagement)
    if max_engagement is not None:
        dq = dq.filter(DatasetInfluencer.engagement_rate <= max_engagement)
    if sentiment:
        dq = dq.filter(DatasetInfluencer.sentiment.ilike(f"%{sentiment}%"))
    if tier:
        dq = dq.filter(DatasetInfluencer.influencer_tier.ilike(f"%{tier}%"))

    dataset = dq.limit(500).all()
    dataset_dicts = [_dataset_to_dict(d) for d in dataset]

    # combine & sort
    combined = registered_dicts + dataset_dicts

    sort_key = sort_by if sort_by in ("followers", "engagement_rate", "avg_likes", "sentiment_score") else "followers"
    reverse = sort_order == "desc"
    combined.sort(key=lambda x: x.get(sort_key) or 0, reverse=reverse)

    total = len(combined)
    start = (page - 1) * limit
    page_items = combined[start: start + limit]

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "influencers": page_items,
    }
