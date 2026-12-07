from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.database import User, InfluencerProfile, CompanyProfile, get_db
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


# ── Pydantic schemas ────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: str
    password: str
    role: str
    name: str
    company_name: str | None = None


class LoginRequest(BaseModel):
    email: str
    password: str


# ── Routes ──────────────────────────────────────────────────────────────────

@router.post("/register")
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new user and create the matching profile."""
    if body.role not in ("influencer", "company", "admin"):
        raise HTTPException(status_code=400, detail="Role must be influencer, company, or admin")

    existing = db.query(User).filter(User.email == body.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        role=body.role,
        name=body.name,
    )
    db.add(user)
    db.flush()  # get user.id

    if body.role == "influencer":
        profile = InfluencerProfile(user_id=user.id)
        db.add(profile)
    elif body.role == "company":
        company_name = body.company_name or body.name
        profile = CompanyProfile(user_id=user.id, company_name=company_name)
        db.add(profile)

    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id), "role": user.role})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _user_dict(user),
    }


@router.post("/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate and return a JWT."""
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": str(user.id), "role": user.role})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _user_dict(user),
    }


@router.get("/me")
def me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Return the current user with their profile."""
    data = _user_dict(current_user)

    if current_user.role == "influencer" and current_user.influencer_profile:
        p = current_user.influencer_profile
        data["profile"] = {
            "id": p.id,
            "bio": p.bio,
            "niche": p.niche,
            "platform": p.platform,
            "followers": p.followers,
            "avg_likes": p.avg_likes,
            "avg_comments": p.avg_comments,
            "avg_shares": p.avg_shares,
            "avg_views": p.avg_views,
            "engagement_rate": p.engagement_rate,
            "sentiment_score": p.sentiment_score,
            "engagement_prediction": p.engagement_prediction,
            "location": p.location,
            "website": p.website,
            "rate_min": p.rate_min,
            "rate_max": p.rate_max,
            "portfolio": p.portfolio,
        }
    elif current_user.role == "company" and current_user.company_profile:
        c = current_user.company_profile
        data["profile"] = {
            "id": c.id,
            "company_name": c.company_name,
            "industry": c.industry,
            "target_audience": c.target_audience,
            "budget_min": c.budget_min,
            "budget_max": c.budget_max,
            "description": c.description,
            "website": c.website,
            "logo": c.logo,
        }

    return data


# ── helpers ─────────────────────────────────────────────────────────────────

def _user_dict(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "name": user.name,
        "avatar": user.avatar,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
