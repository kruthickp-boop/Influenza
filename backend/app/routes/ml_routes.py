from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import User, DatasetInfluencer, InfluencerProfile, Campaign, get_db
from app.auth import get_current_user
from app.ml.inference import ml_engine

router = APIRouter(prefix="/api/ml", tags=["ml"])


class SentimentRequest(BaseModel):
    text: str


class CommentAnalysisRequest(BaseModel):
    comments: list[str]


class EngagementRequest(BaseModel):
    followers: int = 1000
    hashtags_count: int = 5
    caption_length: int = 100
    has_call_to_action: int = 0
    post_hour: int = 12
    day_of_week: int = 3
    account_type: str = "creator"
    media_type: str = "image"
    content_category: str = "Technology"
    traffic_source: str = "Home Feed"
    sentiment_score: float = 0.0


class RecommendRequest(BaseModel):
    campaign_id: int | None = None
    preferred_niche: str = ""
    min_followers: int = 0
    min_engagement_rate: float = 0.0
    limit: int = 20


@router.post("/predict-sentiment")
def predict_sentiment(req: SentimentRequest, current_user: User = Depends(get_current_user)):
    if not ml_engine.loaded:
        ml_engine.load_models()
    return ml_engine.predict_sentiment(req.text)


@router.post("/analyze-comments")
def analyze_comments(req: CommentAnalysisRequest, current_user: User = Depends(get_current_user)):
    if not ml_engine.loaded:
        ml_engine.load_models()
    return ml_engine.analyze_audience_comments(req.comments)


@router.post("/predict-engagement")
def predict_engagement(req: EngagementRequest, current_user: User = Depends(get_current_user)):
    if not ml_engine.loaded:
        ml_engine.load_models()
    return ml_engine.predict_engagement(req.model_dump())


@router.get("/model-info")
def model_info(current_user: User = Depends(get_current_user)):
    if not ml_engine.loaded:
        ml_engine.load_models()
    return ml_engine.get_model_info()


@router.post("/recommend-influencers")
def recommend_influencers(
    req: RecommendRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not ml_engine.loaded:
        ml_engine.load_models()

    campaign_data = {
        "preferred_niche": req.preferred_niche,
        "min_followers": req.min_followers,
        "min_engagement_rate": req.min_engagement_rate,
    }

    if req.campaign_id:
        campaign = db.query(Campaign).filter(Campaign.id == req.campaign_id).first()
        if campaign:
            campaign_data = {
                "preferred_niche": campaign.preferred_niche or req.preferred_niche,
                "min_followers": campaign.min_followers or req.min_followers,
                "min_engagement_rate": campaign.min_engagement_rate or req.min_engagement_rate,
            }

    # Gather influencers from both registered and dataset
    influencers = []

    # Registered influencers
    registered = db.query(InfluencerProfile).all()
    for inf in registered:
        influencers.append({
            "id": inf.id,
            "type": "registered",
            "name": inf.user.name if inf.user else "Unknown",
            "niche": inf.niche,
            "platform": inf.platform,
            "followers": inf.followers,
            "engagement_rate": inf.engagement_rate,
            "sentiment_score": inf.sentiment_score,
            "engagement_prediction": inf.engagement_prediction,
            "avg_likes": inf.avg_likes,
            "avg_comments": inf.avg_comments,
        })

    # Dataset influencers (sample to keep response manageable)
    dataset_q = db.query(DatasetInfluencer)
    if req.preferred_niche:
        dataset_q = dataset_q.filter(DatasetInfluencer.content_category.ilike(f"%{req.preferred_niche}%"))
    dataset_infs = dataset_q.limit(200).all()
    for di in dataset_infs:
        influencers.append({
            "id": di.id,
            "type": "dataset",
            "name": di.username or f"Creator #{di.original_id or di.id}",
            "niche": di.content_category,
            "platform": di.platform,
            "followers": di.followers,
            "engagement_rate": di.engagement_rate,
            "sentiment_score": di.sentiment_score,
            "sentiment": di.sentiment,
            "engagement_prediction": di.engagement_prediction or di.performance_label,
            "avg_likes": di.avg_likes,
            "avg_comments": di.avg_comments,
            "content_category": di.content_category,
            "performance_label": di.performance_label,
            "influencer_tier": di.influencer_tier,
        })

    ranked = ml_engine.recommend_influencers(campaign_data, influencers)
    return {"recommendations": ranked[:req.limit], "total_evaluated": len(ranked)}
