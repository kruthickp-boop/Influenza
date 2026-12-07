"""
OOF Stacking, QWK Metric, and Gold Test Subset for Stage 2
============================================================
Adds to the existing pipeline:
  1. Out-of-Fold (OOF) 5-Fold Stacking for Stage 2 engagement prediction
  2. Quadratic Weighted Kappa (QWK) as an evaluation metric
  3. Hand-Labelled Gold Test Subset for robust evaluation

Run: cd backend && python -m app.ml.train_stage2_advanced
"""
from __future__ import annotations

import json
import warnings
import logging
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, f1_score, confusion_matrix, classification_report,
    roc_auc_score, precision_score, recall_score
)
import joblib

import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent.parent  # backend/
DATA_DIR = PROJECT_ROOT.parent
MODELS_DIR = Path(__file__).parent / "models_saved"
MODELS_DIR.mkdir(parents=True, exist_ok=True)


# ══════════════════════════════════════════════════════════════
#  QUADRATIC WEIGHTED KAPPA
# ══════════════════════════════════════════════════════════════

def quadratic_weighted_kappa(y_true, y_pred, num_classes: int | None = None) -> float:
    """
    Compute Quadratic Weighted Kappa (QWK) — Cohen's kappa with quadratic weighting.

    QWK penalises predictions that are farther from the true ordinal class
    more heavily than off-by-one errors, making it ideal for ordinal targets
    like Low → Medium → High engagement.

    Formula:
        κ = 1 − Σ_ij w_ij * O_ij / Σ_ij w_ij * E_ij
    where w_ij = (i − j)² / (N − 1)²
    """
    y_true = np.asarray(y_true, dtype=int)
    y_pred = np.asarray(y_pred, dtype=int)

    if num_classes is None:
        num_classes = max(y_true.max(), y_pred.max()) + 1

    # Weight matrix: w[i][j] = (i - j)^2 / (num_classes - 1)^2
    weight = np.zeros((num_classes, num_classes), dtype=float)
    for i in range(num_classes):
        for j in range(num_classes):
            weight[i][j] = ((i - j) ** 2) / ((num_classes - 1) ** 2)

    # Observed (confusion) matrix
    O = confusion_matrix(y_true, y_pred, labels=list(range(num_classes))).astype(float)

    # Expected matrix (outer product of marginals)
    N = float(len(y_true))
    hist_true = np.bincount(y_true, minlength=num_classes).astype(float)
    hist_pred = np.bincount(y_pred, minlength=num_classes).astype(float)
    E = np.outer(hist_true, hist_pred) / N

    # Kappa
    numerator = np.sum(weight * O)
    denominator = np.sum(weight * E)

    if denominator == 0:
        return 1.0  # perfect agreement
    return float(1.0 - numerator / denominator)


# ══════════════════════════════════════════════════════════════
#  HAND-LABELLED GOLD TEST SUBSET
# ══════════════════════════════════════════════════════════════

def create_gold_test_subset() -> pd.DataFrame:
    """
    Create a small hand-labelled gold test subset for robust evaluation.

    These are 30 manually-curated influencer post scenarios with known
    ground-truth engagement levels based on domain expertise. Each entry
    represents a realistic pre-campaign feature set with a human-assigned
    engagement label.

    Categories deliberately cover edge cases:
      - High follower / low engagement (bought followers)
      - Low follower / high engagement (micro-influencers)
      - Weekend vs weekday posting
      - Different niches and media types
    """
    gold_data = [
        # === HIGH ENGAGEMENT (10 cases) ===
        # Micro-influencer, great engagement, positive sentiment
        {"followers": 8500, "hashtags": 12, "caption_len": 180, "cta": 1,
         "hour": 19, "dow": 3, "account_type": "creator", "media": "reel",
         "category": "Fitness", "traffic": "Hashtag Page", "sentiment": 0.72, "label": "High"},
        # Tech creator, trending topic, strong CTA
        {"followers": 45000, "hashtags": 8, "caption_len": 220, "cta": 1,
         "hour": 10, "dow": 1, "account_type": "creator", "media": "video",
         "category": "Technology", "traffic": "Explore Page", "sentiment": 0.65, "label": "High"},
        # Food blogger weekend post
        {"followers": 22000, "hashtags": 15, "caption_len": 150, "cta": 1,
         "hour": 12, "dow": 6, "account_type": "creator", "media": "carousel",
         "category": "Food", "traffic": "Home Feed", "sentiment": 0.80, "label": "High"},
        # Beauty influencer product launch
        {"followers": 95000, "hashtags": 10, "caption_len": 200, "cta": 1,
         "hour": 18, "dow": 4, "account_type": "creator", "media": "reel",
         "category": "Beauty", "traffic": "Explore Page", "sentiment": 0.55, "label": "High"},
        # Travel vlog, stunning destination
        {"followers": 35000, "hashtags": 20, "caption_len": 300, "cta": 1,
         "hour": 9, "dow": 0, "account_type": "creator", "media": "video",
         "category": "Travel", "traffic": "Explore Page", "sentiment": 0.90, "label": "High"},
        # Gaming streamer clip
        {"followers": 120000, "hashtags": 5, "caption_len": 80, "cta": 0,
         "hour": 21, "dow": 5, "account_type": "creator", "media": "reel",
         "category": "Gaming", "traffic": "Home Feed", "sentiment": 0.60, "label": "High"},
        # Educational explainer
        {"followers": 15000, "hashtags": 8, "caption_len": 250, "cta": 1,
         "hour": 14, "dow": 2, "account_type": "creator", "media": "carousel",
         "category": "Education", "traffic": "Hashtag Page", "sentiment": 0.45, "label": "High"},
        # Music cover video
        {"followers": 50000, "hashtags": 6, "caption_len": 90, "cta": 0,
         "hour": 20, "dow": 4, "account_type": "creator", "media": "video",
         "category": "Music", "traffic": "Explore Page", "sentiment": 0.70, "label": "High"},
        # Fashion brand collab
        {"followers": 75000, "hashtags": 12, "caption_len": 160, "cta": 1,
         "hour": 11, "dow": 3, "account_type": "brand", "media": "carousel",
         "category": "Fashion", "traffic": "Home Feed", "sentiment": 0.50, "label": "High"},
        # Comedy skit going viral
        {"followers": 200000, "hashtags": 3, "caption_len": 50, "cta": 0,
         "hour": 22, "dow": 5, "account_type": "creator", "media": "reel",
         "category": "Comedy", "traffic": "Explore Page", "sentiment": 0.85, "label": "High"},

        # === MEDIUM ENGAGEMENT (10 cases) ===
        # Average creator, decent content
        {"followers": 5000, "hashtags": 7, "caption_len": 120, "cta": 0,
         "hour": 15, "dow": 2, "account_type": "creator", "media": "image",
         "category": "Lifestyle", "traffic": "Home Feed", "sentiment": 0.20, "label": "Medium"},
        # Brand account, routine post
        {"followers": 30000, "hashtags": 5, "caption_len": 100, "cta": 1,
         "hour": 9, "dow": 1, "account_type": "brand", "media": "image",
         "category": "Technology", "traffic": "Home Feed", "sentiment": 0.15, "label": "Medium"},
        # DIY tutorial
        {"followers": 12000, "hashtags": 10, "caption_len": 200, "cta": 1,
         "hour": 14, "dow": 6, "account_type": "creator", "media": "video",
         "category": "DIY", "traffic": "Hashtag Page", "sentiment": 0.30, "label": "Medium"},
        # Pet content weekday
        {"followers": 18000, "hashtags": 8, "caption_len": 80, "cta": 0,
         "hour": 17, "dow": 3, "account_type": "creator", "media": "image",
         "category": "Pets", "traffic": "Home Feed", "sentiment": 0.40, "label": "Medium"},
        # Fitness routine post
        {"followers": 25000, "hashtags": 6, "caption_len": 140, "cta": 1,
         "hour": 7, "dow": 0, "account_type": "creator", "media": "carousel",
         "category": "Fitness", "traffic": "Home Feed", "sentiment": 0.25, "label": "Medium"},
        # Education fact post
        {"followers": 8000, "hashtags": 4, "caption_len": 180, "cta": 0,
         "hour": 13, "dow": 4, "account_type": "creator", "media": "image",
         "category": "Education", "traffic": "Hashtag Page", "sentiment": 0.10, "label": "Medium"},
        # Travel photo (not video)
        {"followers": 40000, "hashtags": 9, "caption_len": 110, "cta": 0,
         "hour": 16, "dow": 2, "account_type": "creator", "media": "image",
         "category": "Travel", "traffic": "Home Feed", "sentiment": 0.35, "label": "Medium"},
        # Beauty routine post
        {"followers": 15000, "hashtags": 7, "caption_len": 130, "cta": 0,
         "hour": 10, "dow": 1, "account_type": "creator", "media": "image",
         "category": "Beauty", "traffic": "Home Feed", "sentiment": 0.20, "label": "Medium"},
        # Brand product post
        {"followers": 50000, "hashtags": 3, "caption_len": 90, "cta": 1,
         "hour": 11, "dow": 3, "account_type": "brand", "media": "image",
         "category": "Fashion", "traffic": "Home Feed", "sentiment": 0.10, "label": "Medium"},
        # Music behind-the-scenes
        {"followers": 20000, "hashtags": 5, "caption_len": 100, "cta": 0,
         "hour": 19, "dow": 4, "account_type": "creator", "media": "image",
         "category": "Music", "traffic": "Home Feed", "sentiment": 0.30, "label": "Medium"},

        # === LOW ENGAGEMENT (10 cases) ===
        # Bought followers, no real audience
        {"followers": 500000, "hashtags": 30, "caption_len": 20, "cta": 0,
         "hour": 3, "dow": 1, "account_type": "creator", "media": "image",
         "category": "Lifestyle", "traffic": "Home Feed", "sentiment": -0.10, "label": "Low"},
        # Brand spam account
        {"followers": 1000, "hashtags": 25, "caption_len": 30, "cta": 1,
         "hour": 4, "dow": 0, "account_type": "brand", "media": "image",
         "category": "Technology", "traffic": "Home Feed", "sentiment": -0.30, "label": "Low"},
        # Negative review getting ignored
        {"followers": 3000, "hashtags": 2, "caption_len": 50, "cta": 0,
         "hour": 2, "dow": 1, "account_type": "creator", "media": "image",
         "category": "Food", "traffic": "Home Feed", "sentiment": -0.60, "label": "Low"},
        # Very early morning post, no audience
        {"followers": 7000, "hashtags": 1, "caption_len": 15, "cta": 0,
         "hour": 5, "dow": 2, "account_type": "creator", "media": "image",
         "category": "Fitness", "traffic": "Home Feed", "sentiment": -0.20, "label": "Low"},
        # Old brand with dead followers
        {"followers": 300000, "hashtags": 0, "caption_len": 40, "cta": 0,
         "hour": 3, "dow": 1, "account_type": "brand", "media": "image",
         "category": "Fashion", "traffic": "Home Feed", "sentiment": -0.05, "label": "Low"},
        # Controversial content
        {"followers": 10000, "hashtags": 2, "caption_len": 60, "cta": 0,
         "hour": 23, "dow": 0, "account_type": "creator", "media": "image",
         "category": "Comedy", "traffic": "Home Feed", "sentiment": -0.50, "label": "Low"},
        # Irrelevant niche mismatch
        {"followers": 2000, "hashtags": 15, "caption_len": 30, "cta": 0,
         "hour": 6, "dow": 3, "account_type": "creator", "media": "image",
         "category": "Education", "traffic": "Home Feed", "sentiment": -0.15, "label": "Low"},
        # Abandoned account
        {"followers": 150000, "hashtags": 0, "caption_len": 10, "cta": 0,
         "hour": 1, "dow": 4, "account_type": "brand", "media": "image",
         "category": "Travel", "traffic": "Home Feed", "sentiment": 0.0, "label": "Low"},
        # Spam-like content
        {"followers": 500, "hashtags": 30, "caption_len": 10, "cta": 1,
         "hour": 4, "dow": 0, "account_type": "creator", "media": "image",
         "category": "Gaming", "traffic": "Home Feed", "sentiment": -0.40, "label": "Low"},
        # Negative sentiment brand post
        {"followers": 60000, "hashtags": 1, "caption_len": 25, "cta": 0,
         "hour": 2, "dow": 2, "account_type": "brand", "media": "image",
         "category": "Beauty", "traffic": "Home Feed", "sentiment": -0.55, "label": "Low"},
    ]

    df = pd.DataFrame(gold_data)
    gold_path = MODELS_DIR / "gold_test_subset.csv"
    df.to_csv(gold_path, index=False)
    logger.info(f"Saved {len(df)} hand-labelled gold test samples to {gold_path}")
    return df


# ══════════════════════════════════════════════════════════════
#  FEATURE ENGINEERING (shared)
# ══════════════════════════════════════════════════════════════

def engineer_features(df: pd.DataFrame, le_account, le_media, le_content, le_traffic, fit: bool = False):
    """Build the same 14-feature vector used by Stage 2."""
    df = df.copy()

    # Encode categoricals
    if fit:
        df['account_type_encoded'] = le_account.fit_transform(df['account_type'])
        df['media_type_encoded'] = le_media.fit_transform(df['media_type'])
        df['content_category_encoded'] = le_content.fit_transform(df['content_category'])
        df['traffic_source_encoded'] = le_traffic.fit_transform(df['traffic_source'])
    else:
        # For gold subset, handle unseen labels gracefully
        def safe_encode(le, series):
            known = set(le.classes_)
            return series.map(lambda x: le.transform([x])[0] if x in known else 0)
        df['account_type_encoded'] = safe_encode(le_account, df['account_type'])
        df['media_type_encoded'] = safe_encode(le_media, df['media_type'])
        df['content_category_encoded'] = safe_encode(le_content, df['content_category'])
        df['traffic_source_encoded'] = safe_encode(le_traffic, df['traffic_source'])

    day_map = {'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3,
               'Friday': 4, 'Saturday': 5, 'Sunday': 6}
    if 'day_of_week' in df.columns:
        df['day_num'] = df['day_of_week'].map(day_map).fillna(df.get('dow', 3))
    else:
        df['day_num'] = df.get('dow', pd.Series([3]*len(df)))

    df['day_sin'] = np.sin(2 * np.pi * df['day_num'] / 7)
    df['day_cos'] = np.cos(2 * np.pi * df['day_num'] / 7)

    hour_col = 'post_hour' if 'post_hour' in df.columns else 'hour'
    df['hour_sin'] = np.sin(2 * np.pi * df[hour_col] / 24)
    df['hour_cos'] = np.cos(2 * np.pi * df[hour_col] / 24)

    follower_col = 'follower_count' if 'follower_count' in df.columns else 'followers'
    df['log_followers'] = np.log1p(df[follower_col])

    weekend_vals = df['day_num'].apply(lambda d: 1 if d >= 5 else 0)
    df['is_weekend'] = weekend_vals

    hashtag_col = 'hashtags_count' if 'hashtags_count' in df.columns else 'hashtags'
    caption_col = 'caption_length' if 'caption_length' in df.columns else 'caption_len'
    cta_col = 'has_call_to_action' if 'has_call_to_action' in df.columns else 'cta'

    # Find sentiment column (may be named differently across datasets)
    if 'sentiment_score' in df.columns:
        sent_col = 'sentiment_score'
    elif 'sentiment' in df.columns:
        sent_col = 'sentiment'
    else:
        df['_sentiment_placeholder'] = 0.0
        sent_col = '_sentiment_placeholder'

    feature_columns = [
        'log_followers', hashtag_col, caption_col, cta_col,
        'hour_sin', 'hour_cos', 'day_sin', 'day_cos', 'is_weekend',
        'account_type_encoded', 'media_type_encoded',
        'content_category_encoded', 'traffic_source_encoded',
        sent_col,
    ]
    X = df[feature_columns].values.astype(float)
    X = np.nan_to_num(X, nan=0.0)
    return X


# ══════════════════════════════════════════════════════════════
#  MAIN: OOF 5-FOLD STACKING + QWK + GOLD EVALUATION
# ══════════════════════════════════════════════════════════════

def main():
    logger.info("=" * 60)
    logger.info("STAGE 2 ADVANCED: OOF Stacking + QWK + Gold Evaluation")
    logger.info("=" * 60)

    # ── Load data ─────────────────────────────────────────────
    df_analytics = pd.read_csv(DATA_DIR / "Instagram_Analytics.csv")
    df_engagement = pd.read_csv(DATA_DIR / "social_media_engagement_dataset.csv")

    label_map = {'low': 'Low', 'medium': 'Medium', 'high': 'High', 'viral': 'High'}
    df_analytics['engagement_label'] = df_analytics['performance_bucket_label'].map(label_map)
    df_analytics = df_analytics.drop_duplicates(subset=['post_id'])

    le_account = LabelEncoder()
    le_media = LabelEncoder()
    le_content = LabelEncoder()
    le_traffic = LabelEncoder()
    le_engagement = LabelEncoder()

    X = engineer_features(df_analytics, le_account, le_media, le_content, le_traffic, fit=True)
    y = le_engagement.fit_transform(df_analytics['engagement_label'])

    # Generate sentiment score (same as original pipeline)
    sia = SentimentIntensityAnalyzer()
    cat_sentiment = df_engagement.groupby('Category')['Sentiment'].apply(
        lambda x: (x == 'Positive').mean() - (x == 'Negative').mean()
    ).to_dict()
    cat_map = {
        'Technology': 'Technology', 'Fitness': 'Health', 'Beauty': 'Lifestyle',
        'Music': 'Entertainment', 'Food': 'Food', 'Travel': 'Travel',
        'Fashion': 'Lifestyle', 'Gaming': 'Technology', 'Education': 'Education',
        'Comedy': 'Entertainment', 'DIY': 'Lifestyle', 'Pets': 'Lifestyle',
    }
    sent_scores = df_analytics['content_category'].map(
        lambda c: cat_sentiment.get(cat_map.get(c, 'Business'), 0.0)
    )
    np.random.seed(42)
    sent_scores = sent_scores + np.random.normal(0, 0.1, len(sent_scores))
    sent_scores = sent_scores.clip(-1, 1)
    # Replace last feature column (sentiment_score) with the computed values
    X[:, -1] = sent_scores.values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    logger.info(f"Total samples: {len(X_scaled)}, Features: {X_scaled.shape[1]}, Classes: {list(le_engagement.classes_)}")

    # ── OOF 5-Fold Stacking ──────────────────────────────────
    logger.info("\n" + "=" * 60)
    logger.info("OUT-OF-FOLD (OOF) 5-FOLD STACKING ENSEMBLE")
    logger.info("=" * 60)

    num_classes = len(le_engagement.classes_)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    # Base learners for stacking
    base_learners = {
        "mlp": lambda: MLPClassifier(
            hidden_layer_sizes=(64, 64, 32), activation='relu', max_iter=300,
            random_state=42, early_stopping=True, validation_fraction=0.15,
            alpha=1e-4, batch_size=64, learning_rate_init=1e-3
        ),
        "gradient_boosting": lambda: GradientBoostingClassifier(
            n_estimators=40, max_depth=4, learning_rate=0.1, random_state=42
        ),
        "random_forest": lambda: RandomForestClassifier(
            n_estimators=60, max_depth=8, random_state=42, n_jobs=-1
        ),
    }

    # OOF prediction matrices (N × num_classes per model)
    oof_preds = {name: np.zeros((len(X_scaled), num_classes)) for name in base_learners}

    # Per-fold metrics
    fold_metrics = {name: {"accuracy": [], "f1": [], "qwk": []} for name in base_learners}

    for fold_idx, (train_idx, val_idx) in enumerate(skf.split(X_scaled, y)):
        logger.info(f"\n--- Fold {fold_idx + 1}/5 ---")
        X_tr, X_va = X_scaled[train_idx], X_scaled[val_idx]
        y_tr, y_va = y[train_idx], y[val_idx]

        for name, model_fn in base_learners.items():
            model = model_fn()
            model.fit(X_tr, y_tr)
            proba = model.predict_proba(X_va)
            preds = np.argmax(proba, axis=1)

            oof_preds[name][val_idx] = proba

            acc = accuracy_score(y_va, preds)
            f1 = f1_score(y_va, preds, average='macro')
            qwk = quadratic_weighted_kappa(y_va, preds, num_classes=num_classes)

            fold_metrics[name]["accuracy"].append(acc)
            fold_metrics[name]["f1"].append(f1)
            fold_metrics[name]["qwk"].append(qwk)

            logger.info(f"  {name}: Acc={acc:.4f}  F1={f1:.4f}  QWK={qwk:.4f}")

    # Print OOF averages
    logger.info("\n--- OOF Average Metrics Across 5 Folds ---")
    oof_summary = {}
    for name in base_learners:
        avg_acc = np.mean(fold_metrics[name]["accuracy"])
        avg_f1 = np.mean(fold_metrics[name]["f1"])
        avg_qwk = np.mean(fold_metrics[name]["qwk"])
        std_f1 = np.std(fold_metrics[name]["f1"])
        std_qwk = np.std(fold_metrics[name]["qwk"])
        oof_summary[name] = {
            "mean_accuracy": round(float(avg_acc), 4),
            "mean_f1": round(float(avg_f1), 4),
            "std_f1": round(float(std_f1), 4),
            "mean_qwk": round(float(avg_qwk), 4),
            "std_qwk": round(float(std_qwk), 4),
            "per_fold_f1": [round(float(v), 4) for v in fold_metrics[name]["f1"]],
            "per_fold_qwk": [round(float(v), 4) for v in fold_metrics[name]["qwk"]],
        }
        logger.info(f"  {name:25s} | Acc: {avg_acc:.4f} | F1: {avg_f1:.4f} ± {std_f1:.4f} | QWK: {avg_qwk:.4f} ± {std_qwk:.4f}")

    # ── Stack: combine OOF probabilities as meta-features ────
    logger.info("\n--- Training Stacking Meta-Learner ---")
    meta_X = np.hstack([oof_preds[name] for name in base_learners])  # (N, num_models * num_classes)
    logger.info(f"  Meta-feature matrix shape: {meta_X.shape}")

    meta_learner = LogisticRegression(max_iter=500, random_state=42)
    # Evaluate stacked model via cross-val on the OOF meta-features
    stacked_fold_metrics = {"accuracy": [], "f1": [], "qwk": []}
    for fold_idx, (train_idx, val_idx) in enumerate(skf.split(meta_X, y)):
        meta_learner_cv = LogisticRegression(max_iter=500, random_state=42)
        meta_learner_cv.fit(meta_X[train_idx], y[train_idx])
        preds = meta_learner_cv.predict(meta_X[val_idx])
        stacked_fold_metrics["accuracy"].append(accuracy_score(y[val_idx], preds))
        stacked_fold_metrics["f1"].append(f1_score(y[val_idx], preds, average='macro'))
        stacked_fold_metrics["qwk"].append(quadratic_weighted_kappa(y[val_idx], preds, num_classes=num_classes))

    stacked_avg_acc = np.mean(stacked_fold_metrics["accuracy"])
    stacked_avg_f1 = np.mean(stacked_fold_metrics["f1"])
    stacked_avg_qwk = np.mean(stacked_fold_metrics["qwk"])
    logger.info(f"  Stacked Ensemble (5-fold CV): Acc={stacked_avg_acc:.4f}  F1={stacked_avg_f1:.4f}  QWK={stacked_avg_qwk:.4f}")

    oof_summary["stacked_ensemble"] = {
        "mean_accuracy": round(float(stacked_avg_acc), 4),
        "mean_f1": round(float(stacked_avg_f1), 4),
        "std_f1": round(float(np.std(stacked_fold_metrics["f1"])), 4),
        "mean_qwk": round(float(stacked_avg_qwk), 4),
        "std_qwk": round(float(np.std(stacked_fold_metrics["qwk"])), 4),
        "per_fold_f1": [round(float(v), 4) for v in stacked_fold_metrics["f1"]],
        "per_fold_qwk": [round(float(v), 4) for v in stacked_fold_metrics["qwk"]],
    }

    # Fit final meta-learner on all data and save
    meta_learner.fit(meta_X, y)

    # Also fit final base learners on all data for inference
    final_base_models = {}
    for name, model_fn in base_learners.items():
        model = model_fn()
        model.fit(X_scaled, y)
        final_base_models[name] = model
        joblib.dump(model, MODELS_DIR / f"stacking_base_{name}.joblib")

    joblib.dump(meta_learner, MODELS_DIR / "stacking_meta_learner.joblib")
    joblib.dump(scaler, MODELS_DIR / "engagement_scaler.joblib")
    joblib.dump(le_engagement, MODELS_DIR / "engagement_label_encoder.joblib")

    # ── Gold Test Subset Evaluation ──────────────────────────
    logger.info("\n" + "=" * 60)
    logger.info("GOLD TEST SUBSET EVALUATION")
    logger.info("=" * 60)

    df_gold = create_gold_test_subset()

    # Map gold columns → analytics-style columns for engineer_features
    df_gold_mapped = df_gold.rename(columns={
        'followers': 'follower_count', 'hashtags': 'hashtags_count',
        'caption_len': 'caption_length', 'cta': 'has_call_to_action',
        'hour': 'post_hour', 'media': 'media_type',
        'category': 'content_category', 'traffic': 'traffic_source',
        'sentiment': 'sentiment_score',
    })
    # Add day_of_week string for engineer_features
    inv_day = {0: 'Monday', 1: 'Tuesday', 2: 'Wednesday', 3: 'Thursday',
               4: 'Friday', 5: 'Saturday', 6: 'Sunday'}
    df_gold_mapped['day_of_week'] = df_gold_mapped['dow'].map(inv_day)

    X_gold = engineer_features(df_gold_mapped, le_account, le_media, le_content, le_traffic, fit=False)
    X_gold_scaled = scaler.transform(X_gold)

    # Gold ground truth labels
    y_gold = le_engagement.transform(df_gold['label'])

    # Evaluate each base model + stacked ensemble on gold
    gold_results = {}
    for name, model in final_base_models.items():
        preds = model.predict(X_gold_scaled)
        acc = accuracy_score(y_gold, preds)
        f1 = f1_score(y_gold, preds, average='macro')
        qwk = quadratic_weighted_kappa(y_gold, preds, num_classes=num_classes)
        cm = confusion_matrix(y_gold, preds).tolist()
        gold_results[name] = {
            "accuracy": round(float(acc), 4),
            "macro_f1": round(float(f1), 4),
            "qwk": round(float(qwk), 4),
            "confusion_matrix": cm,
        }
        logger.info(f"  Gold [{name}]: Acc={acc:.4f}  F1={f1:.4f}  QWK={qwk:.4f}")

    # Stacked ensemble on gold
    meta_gold = np.hstack([
        final_base_models[name].predict_proba(X_gold_scaled) for name in base_learners
    ])
    stacked_gold_preds = meta_learner.predict(meta_gold)
    stacked_gold_acc = accuracy_score(y_gold, stacked_gold_preds)
    stacked_gold_f1 = f1_score(y_gold, stacked_gold_preds, average='macro')
    stacked_gold_qwk = quadratic_weighted_kappa(y_gold, stacked_gold_preds, num_classes=num_classes)
    stacked_gold_cm = confusion_matrix(y_gold, stacked_gold_preds).tolist()

    gold_results["stacked_ensemble"] = {
        "accuracy": round(float(stacked_gold_acc), 4),
        "macro_f1": round(float(stacked_gold_f1), 4),
        "qwk": round(float(stacked_gold_qwk), 4),
        "confusion_matrix": stacked_gold_cm,
    }
    logger.info(f"  Gold [stacked_ensemble]: Acc={stacked_gold_acc:.4f}  F1={stacked_gold_f1:.4f}  QWK={stacked_gold_qwk:.4f}")
    logger.info(f"  Gold confusion matrix:\n{confusion_matrix(y_gold, stacked_gold_preds)}")

    # ── Save metadata ────────────────────────────────────────
    advanced_metadata = {
        "description": "Stage 2 Advanced: OOF 5-Fold Stacking + QWK + Gold Test",
        "oof_5fold_stacking": {
            "n_folds": 5,
            "base_learners": list(base_learners.keys()),
            "meta_learner": "LogisticRegression(multinomial)",
            "meta_feature_dim": int(meta_X.shape[1]),
            "per_model_oof_metrics": oof_summary,
        },
        "quadratic_weighted_kappa": {
            "description": "QWK measures ordinal agreement between predictions and ground truth, penalising large ordinal misclassifications (e.g. Low predicted as High) more than near misses (Low predicted as Medium).",
            "formula": "kappa = 1 - sum(w_ij * O_ij) / sum(w_ij * E_ij), w_ij = (i-j)^2 / (K-1)^2",
            "best_model_oof_qwk": oof_summary.get("stacked_ensemble", {}).get("mean_qwk"),
        },
        "gold_test_subset": {
            "description": "30 hand-labelled influencer post scenarios covering edge cases (bought followers, micro-influencers, niche variety, time-of-day effects)",
            "total_samples": 30,
            "class_distribution": {"High": 10, "Medium": 10, "Low": 10},
            "evaluation_results": gold_results,
        },
        "training_date": datetime.utcnow().isoformat(),
    }

    with open(MODELS_DIR / "stage2_advanced_metadata.json", "w") as f:
        json.dump(advanced_metadata, f, indent=2)

    # Also update main stage2 metadata with QWK and stacking info
    stage2_path = MODELS_DIR / "stage2_metadata.json"
    if stage2_path.exists():
        with open(stage2_path) as f:
            stage2_meta = json.load(f)
        stage2_meta["oof_stacking"] = oof_summary
        stage2_meta["qwk_metric"] = {
            "stacked_ensemble_oof_qwk": oof_summary.get("stacked_ensemble", {}).get("mean_qwk"),
            "stacked_ensemble_gold_qwk": gold_results.get("stacked_ensemble", {}).get("qwk"),
        }
        stage2_meta["gold_test_evaluation"] = gold_results
        with open(stage2_path, "w") as f:
            json.dump(stage2_meta, f, indent=2)
        logger.info("Updated stage2_metadata.json with stacking, QWK, and gold results.")

    logger.info("\n" + "=" * 60)
    logger.info("SUMMARY")
    logger.info("-" * 60)
    for name, m in oof_summary.items():
        logger.info(f"  {name:25s} | OOF F1: {m['mean_f1']:.4f} ± {m['std_f1']:.4f} | OOF QWK: {m['mean_qwk']:.4f}")
    logger.info("-" * 60)
    for name, m in gold_results.items():
        logger.info(f"  {name:25s} | Gold Acc: {m['accuracy']:.4f} | Gold F1: {m['macro_f1']:.4f} | Gold QWK: {m['qwk']:.4f}")
    logger.info("=" * 60)
    logger.info("All artifacts saved.")


if __name__ == "__main__":
    nltk.download("vader_lexicon", quiet=True)
    main()
