from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import (
    User,
    InfluencerProfile,
    CompanyProfile,
    Campaign,
    SponsorshipRequest,
    DatasetInfluencer,
    get_db,
)
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/overview")
def analytics_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Platform-wide analytics overview."""
    total_influencers = db.query(InfluencerProfile).count()
    total_dataset = db.query(DatasetInfluencer).count()
    total_companies = db.query(CompanyProfile).count()
    total_campaigns = db.query(Campaign).count()
    total_sponsorships = db.query(SponsorshipRequest).count()

    # Engagement distribution from dataset
    engagement_dist = {"low": 0, "medium": 0, "high": 0}
    rows = (
        db.query(
            DatasetInfluencer.engagement_prediction,
            func.count(DatasetInfluencer.id),
        )
        .filter(DatasetInfluencer.engagement_prediction != None)
        .group_by(DatasetInfluencer.engagement_prediction)
        .all()
    )
    for label, cnt in rows:
        if label:
            engagement_dist[label.lower()] = cnt

    # Sentiment distribution from dataset
    sentiment_dist: dict[str, int] = {}
    rows = (
        db.query(
            DatasetInfluencer.sentiment,
            func.count(DatasetInfluencer.id),
        )
        .filter(DatasetInfluencer.sentiment != None)
        .group_by(DatasetInfluencer.sentiment)
        .all()
    )
    for label, cnt in rows:
        if label:
            sentiment_dist[label] = cnt

    # Niche / content category distribution
    niche_dist: dict[str, int] = {}
    rows = (
        db.query(
            DatasetInfluencer.content_category,
            func.count(DatasetInfluencer.id),
        )
        .filter(DatasetInfluencer.content_category != None)
        .group_by(DatasetInfluencer.content_category)
        .all()
    )
    for label, cnt in rows:
        if label:
            niche_dist[label] = cnt

    return {
        "total_influencers": total_influencers + total_dataset,
        "registered_influencers": total_influencers,
        "dataset_influencers": total_dataset,
        "total_companies": total_companies,
        "total_campaigns": total_campaigns,
        "total_sponsorships": total_sponsorships,
        "engagement_distribution": engagement_dist,
        "sentiment_distribution": sentiment_dist,
        "niche_distribution": niche_dist,
    }


@router.get("/influencer/{profile_id}")
def influencer_analytics(
    profile_id: int,
    db: Session = Depends(get_db),
):
    """Detailed analytics for a registered influencer."""
    profile = db.query(InfluencerProfile).filter(InfluencerProfile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Influencer not found")

    user = profile.user

    # Peer stats
    peer_avg_engagement = db.query(func.avg(InfluencerProfile.engagement_rate)).scalar() or 0
    peer_avg_followers = db.query(func.avg(InfluencerProfile.followers)).scalar() or 0
    peer_avg_likes = db.query(func.avg(InfluencerProfile.avg_likes)).scalar() or 0
    peer_avg_comments = db.query(func.avg(InfluencerProfile.avg_comments)).scalar() or 0

    # Sponsorship stats
    total_requests = db.query(SponsorshipRequest).filter(SponsorshipRequest.influencer_id == profile.id).count()
    accepted_requests = (
        db.query(SponsorshipRequest)
        .filter(SponsorshipRequest.influencer_id == profile.id, SponsorshipRequest.status == "accepted")
        .count()
    )
    completed_requests = (
        db.query(SponsorshipRequest)
        .filter(SponsorshipRequest.influencer_id == profile.id, SponsorshipRequest.status == "completed")
        .count()
    )

    return {
        "influencer": {
            "id": profile.id,
            "name": user.name if user else None,
            "niche": profile.niche,
            "platform": profile.platform,
            "followers": profile.followers,
        },
        "engagement_metrics": {
            "engagement_rate": profile.engagement_rate,
            "avg_likes": profile.avg_likes,
            "avg_comments": profile.avg_comments,
            "avg_shares": profile.avg_shares,
            "avg_views": profile.avg_views,
        },
        "sentiment_analysis": {
            "sentiment_score": profile.sentiment_score,
            "engagement_prediction": profile.engagement_prediction,
        },
        "peer_comparison": {
            "peer_avg_engagement": round(peer_avg_engagement, 4),
            "peer_avg_followers": round(peer_avg_followers, 0),
            "peer_avg_likes": round(peer_avg_likes, 2),
            "peer_avg_comments": round(peer_avg_comments, 2),
            "engagement_vs_peers": round((profile.engagement_rate or 0) - peer_avg_engagement, 4),
            "followers_vs_peers": round((profile.followers or 0) - peer_avg_followers, 0),
        },
        "sponsorship_stats": {
            "total_requests": total_requests,
            "accepted": accepted_requests,
            "completed": completed_requests,
            "acceptance_rate": round(accepted_requests / total_requests, 2) if total_requests > 0 else 0,
        },
    }


@router.get("/company")
def company_analytics(
    current_user: User = Depends(require_role("company")),
    db: Session = Depends(get_db),
):
    """Company-specific analytics."""
    profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Company profile not found")

    # Campaign stats
    total_campaigns = db.query(Campaign).filter(Campaign.company_id == profile.id).count()
    active_campaigns = (
        db.query(Campaign)
        .filter(Campaign.company_id == profile.id, Campaign.status == "active")
        .count()
    )

    # Sponsorship stats
    total_sponsorships = db.query(SponsorshipRequest).filter(SponsorshipRequest.company_id == profile.id).count()
    pending = (
        db.query(SponsorshipRequest)
        .filter(SponsorshipRequest.company_id == profile.id, SponsorshipRequest.status == "pending")
        .count()
    )
    accepted = (
        db.query(SponsorshipRequest)
        .filter(SponsorshipRequest.company_id == profile.id, SponsorshipRequest.status == "accepted")
        .count()
    )
    rejected = (
        db.query(SponsorshipRequest)
        .filter(SponsorshipRequest.company_id == profile.id, SponsorshipRequest.status == "rejected")
        .count()
    )
    completed = (
        db.query(SponsorshipRequest)
        .filter(SponsorshipRequest.company_id == profile.id, SponsorshipRequest.status == "completed")
        .count()
    )

    # Top matched influencers – highest engagement among those who accepted
    top_influencers = (
        db.query(InfluencerProfile)
        .join(SponsorshipRequest, SponsorshipRequest.influencer_id == InfluencerProfile.id)
        .filter(
            SponsorshipRequest.company_id == profile.id,
            SponsorshipRequest.status.in_(["accepted", "completed"]),
        )
        .order_by(InfluencerProfile.engagement_rate.desc())
        .limit(10)
        .all()
    )

    return {
        "campaign_stats": {
            "total": total_campaigns,
            "active": active_campaigns,
        },
        "sponsorship_stats": {
            "total": total_sponsorships,
            "pending": pending,
            "accepted": accepted,
            "rejected": rejected,
            "completed": completed,
            "acceptance_rate": round(accepted / total_sponsorships, 2) if total_sponsorships > 0 else 0,
        },
        "top_matched_influencers": [
            {
                "id": inf.id,
                "name": inf.user.name if inf.user else None,
                "niche": inf.niche,
                "followers": inf.followers,
                "engagement_rate": inf.engagement_rate,
            }
            for inf in top_influencers
        ],
    }


@router.get("/ml-status")
def ml_status():
    """ML model status info."""
    return {
        "models": {
            "sentiment_analysis": {
                "status": "available",
                "type": "NLTK VADER + scikit-learn",
                "description": "Sentiment analysis on captions and text content",
            },
            "engagement_prediction": {
                "status": "available",
                "type": "scikit-learn classifier",
                "description": "Predicts engagement level (Low/Medium/High) based on influencer metrics",
            },
        },
        "last_trained": None,
        "note": "Models use rule-based defaults when trained models are not available.",
    }
