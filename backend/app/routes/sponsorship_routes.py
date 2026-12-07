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
    SponsorshipRequest,
    Notification,
    get_db,
)
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/api/sponsorships", tags=["Sponsorships"])


# ── Pydantic schemas ────────────────────────────────────────────────────────

class CreateSponsorship(BaseModel):
    campaign_id: int
    influencer_id: int
    message: str | None = None


class UpdateSponsorship(BaseModel):
    status: str | None = None
    response_message: str | None = None


# ── helpers ─────────────────────────────────────────────────────────────────

def _sponsorship_to_dict(s: SponsorshipRequest) -> dict:
    campaign = s.campaign
    influencer = s.influencer
    company = s.company
    inf_user = influencer.user if influencer else None
    return {
        "id": s.id,
        "campaign_id": s.campaign_id,
        "campaign_title": campaign.title if campaign else None,
        "influencer_id": s.influencer_id,
        "influencer_name": inf_user.name if inf_user else None,
        "company_id": s.company_id,
        "company_name": company.company_name if company else None,
        "status": s.status,
        "message": s.message,
        "response_message": s.response_message,
        "created_at": s.created_at.isoformat() if s.created_at else None,
        "updated_at": s.updated_at.isoformat() if s.updated_at else None,
    }


def _create_notification(db: Session, user_id: int, type: str, title: str, message: str, related_id: int | None = None):
    notif = Notification(
        user_id=user_id,
        type=type,
        title=title,
        message=message,
        related_id=related_id,
    )
    db.add(notif)


# ── Routes ──────────────────────────────────────────────────────────────────

@router.post("")
def create_sponsorship(
    body: CreateSponsorship,
    current_user: User = Depends(require_role("company")),
    db: Session = Depends(get_db),
):
    """Create a sponsorship request (company sends to an influencer)."""
    company_profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not company_profile:
        raise HTTPException(status_code=404, detail="Company profile not found")

    campaign = db.query(Campaign).filter(Campaign.id == body.campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    if campaign.company_id != company_profile.id:
        raise HTTPException(status_code=403, detail="Not your campaign")

    influencer = db.query(InfluencerProfile).filter(InfluencerProfile.id == body.influencer_id).first()
    if not influencer:
        raise HTTPException(status_code=404, detail="Influencer not found")

    # Check for duplicate
    existing = (
        db.query(SponsorshipRequest)
        .filter(
            SponsorshipRequest.campaign_id == body.campaign_id,
            SponsorshipRequest.influencer_id == body.influencer_id,
            SponsorshipRequest.status.in_(["pending", "accepted"]),
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="A sponsorship request already exists for this influencer and campaign")

    sponsorship = SponsorshipRequest(
        campaign_id=body.campaign_id,
        influencer_id=body.influencer_id,
        company_id=company_profile.id,
        message=body.message,
    )
    db.add(sponsorship)
    db.flush()

    # Notify the influencer
    _create_notification(
        db,
        user_id=influencer.user_id,
        type="sponsorship_request",
        title="New Sponsorship Request",
        message=f"{company_profile.company_name} has sent you a sponsorship request for campaign '{campaign.title}'.",
        related_id=sponsorship.id,
    )

    db.commit()
    db.refresh(sponsorship)
    return _sponsorship_to_dict(sponsorship)


@router.get("")
def list_sponsorships(
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List sponsorship requests. Company → sent. Influencer → received. Admin → all."""
    q = db.query(SponsorshipRequest)

    if current_user.role == "company":
        profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
        if not profile:
            return {"total": 0, "page": page, "limit": limit, "sponsorships": []}
        q = q.filter(SponsorshipRequest.company_id == profile.id)
    elif current_user.role == "influencer":
        profile = db.query(InfluencerProfile).filter(InfluencerProfile.user_id == current_user.id).first()
        if not profile:
            return {"total": 0, "page": page, "limit": limit, "sponsorships": []}
        q = q.filter(SponsorshipRequest.influencer_id == profile.id)

    if status:
        q = q.filter(SponsorshipRequest.status == status)

    q = q.order_by(SponsorshipRequest.created_at.desc())
    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "sponsorships": [_sponsorship_to_dict(s) for s in items],
    }


@router.get("/{sponsorship_id}")
def get_sponsorship(
    sponsorship_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a single sponsorship request."""
    s = db.query(SponsorshipRequest).filter(SponsorshipRequest.id == sponsorship_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Sponsorship request not found")
    return _sponsorship_to_dict(s)


@router.put("/{sponsorship_id}")
def update_sponsorship(
    sponsorship_id: int,
    body: UpdateSponsorship,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update sponsorship status.
    - Influencer can accept/reject
    - Company can mark completed
    """
    s = db.query(SponsorshipRequest).filter(SponsorshipRequest.id == sponsorship_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Sponsorship request not found")

    if current_user.role == "influencer":
        inf_profile = db.query(InfluencerProfile).filter(InfluencerProfile.user_id == current_user.id).first()
        if not inf_profile or s.influencer_id != inf_profile.id:
            raise HTTPException(status_code=403, detail="Not your sponsorship request")
        if body.status and body.status not in ("accepted", "rejected"):
            raise HTTPException(status_code=400, detail="Influencer can only accept or reject")
    elif current_user.role == "company":
        comp_profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
        if not comp_profile or s.company_id != comp_profile.id:
            raise HTTPException(status_code=403, detail="Not your sponsorship request")
        if body.status and body.status not in ("completed", "cancelled"):
            raise HTTPException(status_code=400, detail="Company can only mark completed or cancelled")
    elif current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")

    if body.status:
        s.status = body.status
    if body.response_message:
        s.response_message = body.response_message

    s.updated_at = datetime.utcnow()
    db.flush()

    # Create notifications based on status change
    campaign = s.campaign
    if body.status == "accepted":
        company_user_id = s.company.user_id if s.company else None
        if company_user_id:
            _create_notification(
                db,
                user_id=company_user_id,
                type="request_accepted",
                title="Sponsorship Accepted",
                message=f"Your sponsorship request for campaign '{campaign.title if campaign else ''}' has been accepted.",
                related_id=s.id,
            )
    elif body.status == "rejected":
        company_user_id = s.company.user_id if s.company else None
        if company_user_id:
            _create_notification(
                db,
                user_id=company_user_id,
                type="request_rejected",
                title="Sponsorship Rejected",
                message=f"Your sponsorship request for campaign '{campaign.title if campaign else ''}' has been rejected.",
                related_id=s.id,
            )
    elif body.status == "completed":
        inf_user_id = s.influencer.user_id if s.influencer else None
        if inf_user_id:
            _create_notification(
                db,
                user_id=inf_user_id,
                type="campaign_update",
                title="Sponsorship Completed",
                message=f"The sponsorship for campaign '{campaign.title if campaign else ''}' has been marked as completed.",
                related_id=s.id,
            )

    db.commit()
    db.refresh(s)
    return _sponsorship_to_dict(s)
