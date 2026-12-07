from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import (
    User,
    CompanyProfile,
    InfluencerProfile,
    Campaign,
    get_db,
)
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/api/campaigns", tags=["Campaigns"])


# ── Pydantic schemas ────────────────────────────────────────────────────────

class CreateCampaign(BaseModel):
    title: str
    description: str | None = None
    budget: float | None = None
    preferred_niche: str | None = None
    preferred_platform: str | None = None
    min_followers: int = 0
    min_engagement_rate: float = 0
    target_audience: str | None = None


class UpdateCampaign(BaseModel):
    title: str | None = None
    description: str | None = None
    budget: float | None = None
    status: str | None = None
    preferred_niche: str | None = None
    preferred_platform: str | None = None
    min_followers: int | None = None
    min_engagement_rate: float | None = None
    target_audience: str | None = None


# ── helpers ─────────────────────────────────────────────────────────────────

def _campaign_to_dict(c: Campaign) -> dict:
    company = c.company
    return {
        "id": c.id,
        "company_id": c.company_id,
        "company_name": company.company_name if company else None,
        "title": c.title,
        "description": c.description,
        "budget": c.budget,
        "status": c.status,
        "preferred_niche": c.preferred_niche,
        "preferred_platform": c.preferred_platform,
        "min_followers": c.min_followers,
        "min_engagement_rate": c.min_engagement_rate,
        "target_audience": c.target_audience,
        "created_at": c.created_at.isoformat() if c.created_at else None,
        "updated_at": c.updated_at.isoformat() if c.updated_at else None,
    }


# ── Routes ──────────────────────────────────────────────────────────────────

@router.post("")
def create_campaign(
    body: CreateCampaign,
    current_user: User = Depends(require_role("company")),
    db: Session = Depends(get_db),
):
    """Create a new campaign (company only)."""
    profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Company profile not found")

    campaign = Campaign(
        company_id=profile.id,
        title=body.title,
        description=body.description,
        budget=body.budget,
        preferred_niche=body.preferred_niche,
        preferred_platform=body.preferred_platform,
        min_followers=body.min_followers,
        min_engagement_rate=body.min_engagement_rate,
        target_audience=body.target_audience,
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return _campaign_to_dict(campaign)


@router.get("")
def list_campaigns(
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List campaigns.
    - Company user → own campaigns
    - Influencer user → active campaigns matching their profile
    - Admin → all campaigns
    """
    q = db.query(Campaign)

    if current_user.role == "company":
        profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
        if not profile:
            return {"total": 0, "page": page, "limit": limit, "campaigns": []}
        q = q.filter(Campaign.company_id == profile.id)
    elif current_user.role == "influencer":
        q = q.filter(Campaign.status == "active")
        inf = db.query(InfluencerProfile).filter(InfluencerProfile.user_id == current_user.id).first()
        if inf:
            if inf.niche:
                q = q.filter(
                    (Campaign.preferred_niche == None) | Campaign.preferred_niche.ilike(f"%{inf.niche}%")
                )
            q = q.filter(Campaign.min_followers <= (inf.followers or 0))
    # admin gets all

    if status:
        q = q.filter(Campaign.status == status)

    q = q.order_by(Campaign.created_at.desc())
    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "campaigns": [_campaign_to_dict(c) for c in items],
    }


@router.get("/{campaign_id}")
def get_campaign(campaign_id: int, db: Session = Depends(get_db)):
    """Get a single campaign."""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return _campaign_to_dict(campaign)


@router.put("/{campaign_id}")
def update_campaign(
    campaign_id: int,
    body: UpdateCampaign,
    current_user: User = Depends(require_role("company", "admin")),
    db: Session = Depends(get_db),
):
    """Update a campaign (owner or admin)."""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    if current_user.role == "company":
        profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
        if not profile or campaign.company_id != profile.id:
            raise HTTPException(status_code=403, detail="Not your campaign")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(campaign, key, value)

    db.commit()
    db.refresh(campaign)
    return _campaign_to_dict(campaign)


@router.delete("/{campaign_id}")
def delete_campaign(
    campaign_id: int,
    current_user: User = Depends(require_role("company", "admin")),
    db: Session = Depends(get_db),
):
    """Delete / cancel a campaign (owner or admin)."""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    if current_user.role == "company":
        profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
        if not profile or campaign.company_id != profile.id:
            raise HTTPException(status_code=403, detail="Not your campaign")

    campaign.status = "cancelled"
    db.commit()
    return {"message": "Campaign cancelled", "id": campaign_id}
