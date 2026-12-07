from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import User, CompanyProfile, get_db
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/api/companies", tags=["Companies"])


# ── Pydantic schemas ────────────────────────────────────────────────────────

class UpdateCompanyProfile(BaseModel):
    company_name: str | None = None
    industry: str | None = None
    target_audience: str | None = None
    budget_min: float | None = None
    budget_max: float | None = None
    description: str | None = None
    website: str | None = None
    logo: str | None = None


# ── helpers ─────────────────────────────────────────────────────────────────

def _company_to_dict(profile: CompanyProfile) -> dict:
    user = profile.user
    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "name": user.name if user else None,
        "email": user.email if user else None,
        "avatar": user.avatar if user else None,
        "company_name": profile.company_name,
        "industry": profile.industry,
        "target_audience": profile.target_audience,
        "budget_min": profile.budget_min,
        "budget_max": profile.budget_max,
        "description": profile.description,
        "website": profile.website,
        "logo": profile.logo,
    }


# ── Routes ──────────────────────────────────────────────────────────────────

@router.get("/profile")
def get_own_profile(
    current_user: User = Depends(require_role("company")),
    db: Session = Depends(get_db),
):
    """Get the current company's own profile."""
    profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Company profile not found")
    return _company_to_dict(profile)


@router.put("/profile")
def update_profile(
    body: UpdateCompanyProfile,
    current_user: User = Depends(require_role("company")),
    db: Session = Depends(get_db),
):
    """Update the current company's profile."""
    profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Company profile not found")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(profile, key, value)

    db.commit()
    db.refresh(profile)
    return _company_to_dict(profile)


@router.get("/{company_id}")
def get_company(company_id: int, db: Session = Depends(get_db)):
    """Get a company by profile id."""
    profile = db.query(CompanyProfile).filter(CompanyProfile.id == company_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Company not found")
    return _company_to_dict(profile)
