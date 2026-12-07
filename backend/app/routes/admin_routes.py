from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import (
    User, InfluencerProfile, CompanyProfile, Campaign,
    SponsorshipRequest, Notification, DatasetInfluencer, get_db,
)
from app.auth import require_role

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _user_dict(u: User) -> dict:
    d = {
        "id": u.id, "email": u.email, "name": u.name,
        "role": u.role, "avatar": u.avatar,
        "created_at": u.created_at.isoformat() if u.created_at else None,
    }
    if u.influencer_profile:
        d["profile"] = {"id": u.influencer_profile.id, "niche": u.influencer_profile.niche,
                        "followers": u.influencer_profile.followers}
    if u.company_profile:
        d["profile"] = {"id": u.company_profile.id, "company_name": u.company_profile.company_name,
                        "industry": u.company_profile.industry}
    return d


@router.get("/users")
def list_users(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: str = Query("", alias="search"),
    role: str = Query("", alias="role"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    q = db.query(User)
    if search:
        q = q.filter(User.name.ilike(f"%{search}%") | User.email.ilike(f"%{search}%"))
    if role:
        q = q.filter(User.role == role)
    total = q.count()
    users = q.order_by(User.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"users": [_user_dict(u) for u in users], "total": total, "page": page, "limit": limit}


@router.put("/users/{user_id}")
def update_user(
    user_id: int,
    body: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if "name" in body:
        user.name = body["name"]
    if "role" in body and body["role"] in ("influencer", "company", "admin"):
        user.role = body["role"]
    if "email" in body:
        user.email = body["email"]
    db.commit()
    db.refresh(user)
    return _user_dict(user)


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"message": "User deleted"}


@router.get("/stats")
def platform_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    total_users = db.query(User).count()
    total_influencers = db.query(User).filter(User.role == "influencer").count()
    total_companies = db.query(User).filter(User.role == "company").count()
    total_campaigns = db.query(Campaign).count()
    active_campaigns = db.query(Campaign).filter(Campaign.status == "active").count()
    total_sponsorships = db.query(SponsorshipRequest).count()
    pending_sponsorships = db.query(SponsorshipRequest).filter(SponsorshipRequest.status == "pending").count()
    accepted_sponsorships = db.query(SponsorshipRequest).filter(SponsorshipRequest.status == "accepted").count()
    dataset_count = db.query(DatasetInfluencer).count()
    return {
        "total_users": total_users,
        "total_influencers": total_influencers,
        "total_companies": total_companies,
        "total_campaigns": total_campaigns,
        "active_campaigns": active_campaigns,
        "total_sponsorships": total_sponsorships,
        "pending_sponsorships": pending_sponsorships,
        "accepted_sponsorships": accepted_sponsorships,
        "dataset_influencers": dataset_count,
    }


@router.get("/campaigns")
def list_all_campaigns(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    total = db.query(Campaign).count()
    campaigns = db.query(Campaign).order_by(Campaign.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    results = []
    for c in campaigns:
        company_name = c.company.user.name if c.company and c.company.user else "Unknown"
        results.append({
            "id": c.id, "title": c.title, "budget": c.budget, "status": c.status,
            "preferred_niche": c.preferred_niche, "company_name": company_name,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        })
    return {"campaigns": results, "total": total, "page": page}


@router.get("/sponsorships")
def list_all_sponsorships(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    total = db.query(SponsorshipRequest).count()
    reqs = db.query(SponsorshipRequest).order_by(SponsorshipRequest.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    results = []
    for r in reqs:
        influencer_name = r.influencer.user.name if r.influencer and r.influencer.user else "Unknown"
        company_name = r.company.user.name if r.company and r.company.user else "Unknown"
        results.append({
            "id": r.id, "status": r.status,
            "influencer_name": influencer_name, "company_name": company_name,
            "campaign_title": r.campaign.title if r.campaign else "Unknown",
            "created_at": r.created_at.isoformat() if r.created_at else None,
        })
    return {"sponsorships": results, "total": total, "page": page}
