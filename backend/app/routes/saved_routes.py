from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import (
    User,
    CompanyProfile,
    InfluencerProfile,
    SavedInfluencer,
    get_db,
)
from app.auth import require_role

router = APIRouter(prefix="/api/saved", tags=["Saved Influencers"])


# ── Pydantic schemas ────────────────────────────────────────────────────────

class SaveInfluencerBody(BaseModel):
    influencer_id: int


# ── helpers ─────────────────────────────────────────────────────────────────

def _saved_to_dict(s: SavedInfluencer) -> dict:
    inf = s.influencer
    inf_user = inf.user if inf else None
    return {
        "id": s.id,
        "company_id": s.company_id,
        "influencer_id": s.influencer_id,
        "influencer_name": inf_user.name if inf_user else None,
        "influencer_niche": inf.niche if inf else None,
        "influencer_platform": inf.platform if inf else None,
        "influencer_followers": inf.followers if inf else 0,
        "influencer_engagement_rate": inf.engagement_rate if inf else 0,
        "influencer_avatar": inf_user.avatar if inf_user else None,
        "created_at": s.created_at.isoformat() if s.created_at else None,
    }


# ── Routes ──────────────────────────────────────────────────────────────────

@router.post("")
def save_influencer(
    body: SaveInfluencerBody,
    current_user: User = Depends(require_role("company")),
    db: Session = Depends(get_db),
):
    """Save an influencer to favorites (company only)."""
    company_profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not company_profile:
        raise HTTPException(status_code=404, detail="Company profile not found")

    influencer = db.query(InfluencerProfile).filter(InfluencerProfile.id == body.influencer_id).first()
    if not influencer:
        raise HTTPException(status_code=404, detail="Influencer not found")

    existing = (
        db.query(SavedInfluencer)
        .filter(
            SavedInfluencer.company_id == company_profile.id,
            SavedInfluencer.influencer_id == body.influencer_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Influencer already saved")

    saved = SavedInfluencer(company_id=company_profile.id, influencer_id=body.influencer_id)
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return _saved_to_dict(saved)


@router.get("")
def get_saved_influencers(
    current_user: User = Depends(require_role("company")),
    db: Session = Depends(get_db),
):
    """List saved influencers (company only)."""
    company_profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not company_profile:
        return {"saved": []}

    items = (
        db.query(SavedInfluencer)
        .filter(SavedInfluencer.company_id == company_profile.id)
        .order_by(SavedInfluencer.created_at.desc())
        .all()
    )
    return {"saved": [_saved_to_dict(s) for s in items]}


@router.delete("/{influencer_id}")
def unsave_influencer(
    influencer_id: int,
    current_user: User = Depends(require_role("company")),
    db: Session = Depends(get_db),
):
    """Remove an influencer from saved list."""
    company_profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not company_profile:
        raise HTTPException(status_code=404, detail="Company profile not found")

    saved = (
        db.query(SavedInfluencer)
        .filter(
            SavedInfluencer.company_id == company_profile.id,
            SavedInfluencer.influencer_id == influencer_id,
        )
        .first()
    )
    if not saved:
        raise HTTPException(status_code=404, detail="Saved influencer not found")

    db.delete(saved)
    db.commit()
    return {"message": "Influencer unsaved", "influencer_id": influencer_id}
