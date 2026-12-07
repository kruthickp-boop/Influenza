"""Seed database with CSV data and demo users."""
from __future__ import annotations

import sys
import os
from pathlib import Path

# Ensure backend package is importable
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
from nltk.sentiment.vader import SentimentIntensityAnalyzer

from app.database import (
    SessionLocal, init_db,
    User, InfluencerProfile, CompanyProfile, Campaign,
    SponsorshipRequest, DatasetInfluencer, Notification,
)
from app.auth import hash_password

DATA_DIR = Path(__file__).parent.parent.parent  # backend/app -> backend -> Influenza/


def seed():
    init_db()
    db = SessionLocal()

    # Check if already seeded
    if db.query(User).first():
        print("Database already seeded. Skipping.")
        db.close()
        return

    print("Seeding database...")
    sia = SentimentIntensityAnalyzer()

    # ── 1. Create demo users ──────────────────────────────────
    admin = User(email="admin@influenza.com", password_hash=hash_password("admin123"),
                 role="admin", name="Admin User")
    db.add(admin)

    # Demo influencers
    inf_user1 = User(email="sarah@influenza.com", password_hash=hash_password("password123"),
                     role="influencer", name="Sarah Johnson")
    inf_user2 = User(email="mike@influenza.com", password_hash=hash_password("password123"),
                     role="influencer", name="Mike Chen")
    inf_user3 = User(email="priya@influenza.com", password_hash=hash_password("password123"),
                     role="influencer", name="Priya Sharma")
    db.add_all([inf_user1, inf_user2, inf_user3])

    # Demo companies
    comp_user1 = User(email="techcorp@influenza.com", password_hash=hash_password("password123"),
                      role="company", name="TechCorp Marketing")
    comp_user2 = User(email="fitbrand@influenza.com", password_hash=hash_password("password123"),
                      role="company", name="FitBrand Co")
    db.add_all([comp_user1, comp_user2])
    db.flush()

    # Influencer profiles
    ip1 = InfluencerProfile(user_id=inf_user1.id, bio="Lifestyle & Travel content creator",
                            niche="Travel", platform="Instagram", followers=45000,
                            avg_likes=2200, avg_comments=150, avg_shares=80, avg_views=12000,
                            engagement_rate=5.4, sentiment_score=0.65, engagement_prediction="High",
                            location="New York", rate_min=500, rate_max=2000)
    ip2 = InfluencerProfile(user_id=inf_user2.id, bio="Tech reviewer & gadget enthusiast",
                            niche="Technology", platform="Instagram", followers=120000,
                            avg_likes=5500, avg_comments=320, avg_shares=200, avg_views=35000,
                            engagement_rate=5.0, sentiment_score=0.72, engagement_prediction="High",
                            location="San Francisco", rate_min=1000, rate_max=5000)
    ip3 = InfluencerProfile(user_id=inf_user3.id, bio="Fitness coach & wellness advocate",
                            niche="Fitness", platform="Instagram", followers=28000,
                            avg_likes=1800, avg_comments=200, avg_shares=90, avg_views=8000,
                            engagement_rate=7.5, sentiment_score=0.55, engagement_prediction="High",
                            location="Mumbai", rate_min=300, rate_max=1500)
    db.add_all([ip1, ip2, ip3])

    # Company profiles
    cp1 = CompanyProfile(user_id=comp_user1.id, company_name="TechCorp",
                         industry="Technology", budget_min=5000, budget_max=50000,
                         description="Leading tech company seeking influencer partnerships",
                         target_audience="Tech enthusiasts, 18-35")
    cp2 = CompanyProfile(user_id=comp_user2.id, company_name="FitBrand",
                         industry="Fitness", budget_min=2000, budget_max=20000,
                         description="Premium fitness equipment & supplements brand",
                         target_audience="Fitness enthusiasts, 20-40")
    db.add_all([cp1, cp2])
    db.flush()

    # Demo campaigns
    c1 = Campaign(company_id=cp1.id, title="Tech Product Launch 2024",
                  description="Looking for tech influencers to review our new AI gadget",
                  budget=10000, status="active", preferred_niche="Technology",
                  preferred_platform="Instagram", min_followers=5000, min_engagement_rate=2.0)
    c2 = Campaign(company_id=cp2.id, title="Summer Fitness Challenge",
                  description="Partner with fitness influencers for our summer campaign",
                  budget=8000, status="active", preferred_niche="Fitness",
                  preferred_platform="Instagram", min_followers=10000, min_engagement_rate=3.0)
    db.add_all([c1, c2])
    db.flush()

    # Demo sponsorship request
    sr1 = SponsorshipRequest(campaign_id=c1.id, influencer_id=ip2.id, company_id=cp1.id,
                             status="pending", message="We'd love you to review our new AI assistant!")
    db.add(sr1)
    db.flush()

    # Demo notification
    n1 = Notification(user_id=inf_user2.id, type="sponsorship_request",
                      title="New Sponsorship Request",
                      message="TechCorp wants to collaborate on 'Tech Product Launch 2024'",
                      related_id=sr1.id)
    db.add(n1)

    print(f"Created demo users, profiles, campaigns, and sponsorship requests.")

    # ── 2. Import Instagram Analytics CSV ─────────────────────
    analytics_path = DATA_DIR / "Instagram_Analytics.csv"
    if analytics_path.exists():
        print("Importing Instagram Analytics dataset...")
        df = pd.read_csv(analytics_path)

        # Aggregate by account_id to get per-influencer stats
        agg = df.groupby('account_id').agg(
            avg_likes=('likes', 'mean'),
            avg_comments=('comments', 'mean'),
            avg_shares=('shares', 'mean'),
            avg_saves=('saves', 'mean'),
            avg_reach=('reach', 'mean'),
            avg_impressions=('impressions', 'mean'),
            avg_engagement_rate=('engagement_rate', 'mean'),
            follower_count=('follower_count', 'first'),
            account_type=('account_type', 'first'),
            top_category=('content_category', lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else 'Unknown'),
            top_media=('media_type', lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else 'Unknown'),
            performance=('performance_bucket_label', lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else 'medium'),
            hashtags_count=('hashtags_count', 'mean'),
        ).reset_index()

        count = 0
        for _, row in agg.iterrows():
            perf_label = str(row['performance']).capitalize()
            if perf_label == 'Viral':
                perf_label = 'High'
            di = DatasetInfluencer(
                source_dataset="instagram_analytics",
                original_id=str(row['account_id']),
                username=f"ig_creator_{int(row['account_id'])}",
                account_type=row['account_type'],
                followers=int(row['follower_count']),
                avg_likes=round(float(row['avg_likes']), 1),
                avg_comments=round(float(row['avg_comments']), 1),
                avg_shares=round(float(row['avg_shares']), 1),
                avg_saves=round(float(row['avg_saves']), 1),
                reach=round(float(row['avg_reach']), 1),
                impressions=round(float(row['avg_impressions']), 1),
                engagement_rate=round(float(row['avg_engagement_rate']) * 100, 2),
                content_category=row['top_category'],
                media_type=row['top_media'],
                performance_label=perf_label,
                engagement_prediction=perf_label,
                platform="Instagram",
            )
            db.add(di)
            count += 1
        print(f"  Imported {count} aggregated accounts from Instagram Analytics.")
    else:
        print(f"  Instagram_Analytics.csv not found at {analytics_path}")

    # ── 3. Import Instagram Reach CSV ─────────────────────────
    reach_path = DATA_DIR / "instagram_reach.csv"
    if reach_path.exists():
        print("Importing Instagram Reach dataset...")
        df_reach = pd.read_csv(reach_path)
        count = 0
        for _, row in df_reach.iterrows():
            caption = str(row.get('Caption', ''))
            username = str(row.get('USERNAME', ''))
            followers = int(row.get('Followers', 0)) if pd.notna(row.get('Followers')) else 0
            likes = float(row.get('Likes', 0)) if pd.notna(row.get('Likes')) else 0
            hashtags = str(row.get('Hashtags', ''))

            # VADER sentiment on caption
            sent_score = 0.0
            sent_label = "Neutral"
            if caption and caption != 'nan':
                scores = sia.polarity_scores(caption)
                sent_score = scores['compound']
                if sent_score >= 0.05:
                    sent_label = "Positive"
                elif sent_score <= -0.05:
                    sent_label = "Negative"

            engagement_rate = round((likes / followers * 100), 2) if followers > 0 else 0.0

            di = DatasetInfluencer(
                source_dataset="instagram_reach",
                username=username,
                followers=followers,
                avg_likes=likes,
                engagement_rate=engagement_rate,
                caption=caption if caption != 'nan' else None,
                hashtags=hashtags if hashtags != 'nan' else None,
                sentiment=sent_label,
                sentiment_score=round(sent_score, 4),
                platform="Instagram",
            )
            db.add(di)
            count += 1
        print(f"  Imported {count} posts from Instagram Reach.")
    else:
        print(f"  instagram_reach.csv not found at {reach_path}")

    # ── 4. Import Social Media Engagement CSV ─────────────────
    eng_path = DATA_DIR / "social_media_engagement_dataset.csv"
    if eng_path.exists():
        print("Importing Social Media Engagement dataset...")
        df_eng = pd.read_csv(eng_path)

        # Sample to keep DB manageable (take 500 diverse rows)
        if len(df_eng) > 500:
            df_sample = df_eng.groupby(['Category', 'Sentiment'], group_keys=False).apply(
                lambda x: x.sample(min(len(x), 30), random_state=42)
            )
        else:
            df_sample = df_eng

        count = 0
        for _, row in df_sample.iterrows():
            followers = int(row.get('Follower_Count', 0))
            likes = float(row.get('Likes', 0))
            engagement_rate = float(row.get('Engagement_Rate', 0))

            # Determine performance label from engagement rate
            if engagement_rate >= 5:
                perf = "High"
            elif engagement_rate >= 2:
                perf = "Medium"
            else:
                perf = "Low"

            di = DatasetInfluencer(
                source_dataset="social_media_engagement",
                original_id=str(row.get('Post_ID', '')),
                followers=followers,
                avg_likes=likes,
                avg_comments=float(row.get('Comments', 0)),
                avg_shares=float(row.get('Shares', 0)),
                avg_saves=float(row.get('Saves', 0)),
                avg_views=float(row.get('Views', 0)),
                engagement_rate=round(engagement_rate, 2),
                content_category=str(row.get('Category', '')),
                media_type=str(row.get('Content_Type', '')),
                sentiment=str(row.get('Sentiment', 'Neutral')),
                influencer_tier=str(row.get('Influencer_Tier', '')),
                performance_label=perf,
                engagement_prediction=perf,
                platform=str(row.get('Platform', 'Instagram')),
            )
            db.add(di)
            count += 1
        print(f"  Imported {count} posts from Social Media Engagement.")
    else:
        print(f"  social_media_engagement_dataset.csv not found at {eng_path}")

    db.commit()
    db.close()
    print("Database seeding complete!")


if __name__ == "__main__":
    seed()
