from __future__ import annotations

import json
import logging
import math
import re
from pathlib import Path

import joblib
import numpy as np
import torch
import torch.nn as nn
from nltk.sentiment.vader import SentimentIntensityAnalyzer

logger = logging.getLogger(__name__)

MODELS_DIR = Path(__file__).parent / "models_saved"
LABEL_MAP = {"Negative": 0, "Neutral": 1, "Positive": 2}
INV_LABEL_MAP = {0: "Negative", 1: "Neutral", 2: "Positive"}
MAX_LEN = 64
EMBED_DIM = 128
HIDDEN_DIM = 128
NUM_CLASSES = 3


# ── Neural Network Architectures ──────────────────────────────────────────
class PositionalEncoding(nn.Module):
    def __init__(self, d_model: int, max_len: int = 128):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0)
        self.register_buffer('pe', pe)

    def forward(self, x):
        return x + self.pe[:, :x.size(1)]


class BiLSTMSentimentModel(nn.Module):
    def __init__(self, vocab_size: int, embed_dim: int = EMBED_DIM, hidden_dim: int = HIDDEN_DIM,
                 num_classes: int = NUM_CLASSES, dropout: float = 0.3):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.lstm = nn.LSTM(
            input_size=embed_dim,
            hidden_size=hidden_dim,
            num_layers=2,
            bidirectional=True,
            batch_first=True,
            dropout=dropout if dropout > 0 else 0,
        )
        self.dropout = nn.Dropout(dropout)
        self.fc1 = nn.Linear(hidden_dim * 2, 64)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(64, num_classes)

    def forward(self, x):
        embeds = self.embedding(x)
        lstm_out, _ = self.lstm(embeds)
        pooled, _ = torch.max(lstm_out, dim=1)
        out = self.dropout(pooled)
        out = self.fc1(out)
        out = self.relu(out)
        out = self.dropout(out)
        return self.fc2(out)


class BERTTransformerSentimentModel(nn.Module):
    def __init__(self, vocab_size: int, embed_dim: int = EMBED_DIM, nhead: int = 4,
                 num_layers: int = 2, num_classes: int = NUM_CLASSES, dropout: float = 0.2):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.pos_encoder = PositionalEncoding(embed_dim, max_len=MAX_LEN)
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=embed_dim,
            nhead=nhead,
            dim_feedforward=256,
            dropout=dropout,
            batch_first=True,
            activation="gelu",
        )
        self.transformer_encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Sequential(
            nn.Linear(embed_dim, 64),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(64, num_classes),
        )

    def forward(self, x):
        padding_mask = (x == 0)
        out = self.embedding(x) * math.sqrt(EMBED_DIM)
        out = self.pos_encoder(out)
        out = self.transformer_encoder(out, src_key_padding_mask=padding_mask)
        mask_expanded = (~padding_mask).unsqueeze(-1).float()
        sum_pooled = torch.sum(out * mask_expanded, dim=1)
        lengths = torch.clamp(mask_expanded.sum(dim=1), min=1e-9)
        pooled = sum_pooled / lengths
        pooled = self.dropout(pooled)
        return self.classifier(pooled)


class MLInference:
    """Loads trained models and provides inference methods."""

    def __init__(self):
        self.loaded = False
        self.vader = None
        self.tfidf = None
        self.sentiment_text_model = None
        self.sentiment_label_encoder = None
        self.sentiment_feature_model = None
        self.sentiment_feature_scaler = None
        self.sentiment_feature_le = None
        self.engagement_model = None
        self.engagement_scaler = None
        self.engagement_label_encoder = None
        self.feature_info = None
        self.stage1_metadata = None
        self.stage2_metadata = None
        self.pipeline_metadata = None
        self.stage2_advanced_metadata = None
        self.stacking_meta_learner = None
        self.stacking_base_models = {}

        # Deep learning models
        self.vocab = None
        self.bilstm_model = None
        self.bert_model = None
        self.deep_learning_metadata = None

    def load_models(self):
        """Load all saved models from disk."""
        try:
            self.vader = SentimentIntensityAnalyzer()

            if (MODELS_DIR / "tfidf_vectorizer.joblib").exists():
                self.tfidf = joblib.load(MODELS_DIR / "tfidf_vectorizer.joblib")
                self.sentiment_text_model = joblib.load(MODELS_DIR / "sentiment_text_model.joblib")
                self.sentiment_label_encoder = joblib.load(MODELS_DIR / "sentiment_label_encoder.joblib")

            if (MODELS_DIR / "sentiment_feature_model.joblib").exists():
                self.sentiment_feature_model = joblib.load(MODELS_DIR / "sentiment_feature_model.joblib")
                self.sentiment_feature_scaler = joblib.load(MODELS_DIR / "sentiment_feature_scaler.joblib")
                self.sentiment_feature_le = joblib.load(MODELS_DIR / "sentiment_feature_label_encoder.joblib")

            if (MODELS_DIR / "engagement_model.joblib").exists():
                self.engagement_model = joblib.load(MODELS_DIR / "engagement_model.joblib")
                self.engagement_scaler = joblib.load(MODELS_DIR / "engagement_scaler.joblib")
                self.engagement_label_encoder = joblib.load(MODELS_DIR / "engagement_label_encoder.joblib")

            if (MODELS_DIR / "feature_info.json").exists():
                with open(MODELS_DIR / "feature_info.json") as f:
                    self.feature_info = json.load(f)

            if (MODELS_DIR / "stage1_metadata.json").exists():
                with open(MODELS_DIR / "stage1_metadata.json") as f:
                    self.stage1_metadata = json.load(f)

            if (MODELS_DIR / "stage2_metadata.json").exists():
                with open(MODELS_DIR / "stage2_metadata.json") as f:
                    self.stage2_metadata = json.load(f)

            if (MODELS_DIR / "pipeline_metadata.json").exists():
                with open(MODELS_DIR / "pipeline_metadata.json") as f:
                    self.pipeline_metadata = json.load(f)

            if (MODELS_DIR / "stage2_advanced_metadata.json").exists():
                with open(MODELS_DIR / "stage2_advanced_metadata.json") as f:
                    self.stage2_advanced_metadata = json.load(f)

            if (MODELS_DIR / "stacking_meta_learner.joblib").exists():
                self.stacking_meta_learner = joblib.load(MODELS_DIR / "stacking_meta_learner.joblib")
                for base in ["mlp", "gradient_boosting", "random_forest"]:
                    base_path = MODELS_DIR / f"stacking_base_{base}.joblib"
                    if base_path.exists():
                        self.stacking_base_models[base] = joblib.load(base_path)

            # Load Deep Learning Models
            if (MODELS_DIR / "vocab.json").exists():
                with open(MODELS_DIR / "vocab.json") as f:
                    self.vocab = json.load(f)

            if (MODELS_DIR / "deep_learning_metadata.json").exists():
                with open(MODELS_DIR / "deep_learning_metadata.json") as f:
                    self.deep_learning_metadata = json.load(f)

            if self.vocab:
                vocab_size = len(self.vocab)
                if (MODELS_DIR / "bilstm_sentiment.pt").exists():
                    self.bilstm_model = BiLSTMSentimentModel(vocab_size=vocab_size)
                    self.bilstm_model.load_state_dict(
                        torch.load(MODELS_DIR / "bilstm_sentiment.pt", map_location=torch.device("cpu"))
                    )
                    self.bilstm_model.eval()

                if (MODELS_DIR / "bert_transformer_sentiment.pt").exists():
                    self.bert_model = BERTTransformerSentimentModel(vocab_size=vocab_size)
                    self.bert_model.load_state_dict(
                        torch.load(MODELS_DIR / "bert_transformer_sentiment.pt", map_location=torch.device("cpu"))
                    )
                    self.bert_model.eval()

            self.loaded = True
            logger.info("All ML and Deep Learning models loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load ML models: {e}")
            self.loaded = False

    def _preprocess_text(self, text: str) -> str:
        if not isinstance(text, str) or not text.strip():
            return ""
        text = re.sub(r'http\S+|www\.\S+', '', text)
        text = re.sub(r'@\w+', '', text)
        text = text.replace('#', ' ')
        text = re.sub(r'(.)\1{2,}', r'\1\1', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text.lower()

    def _text_to_tensor(self, text: str) -> torch.Tensor:
        if not self.vocab:
            return torch.zeros((1, MAX_LEN), dtype=torch.long)
        tokens = re.findall(r'\b\w+\b|[🔥✨👏💪🙌🤤🌍✈️📚📊😂👎😡💀🤔🤷😐🫤👀⚡❤️😍🎉]', text.lower())
        pad_idx = self.vocab.get("<pad>", 0)
        unk_idx = self.vocab.get("<unk>", 1)
        indices = [self.vocab.get(t, unk_idx) for t in tokens[:MAX_LEN]]
        if len(indices) < MAX_LEN:
            indices += [pad_idx] * (MAX_LEN - len(indices))
        return torch.tensor([indices], dtype=torch.long)

    def predict_sentiment(self, text: str) -> dict:
        """Predict sentiment using VADER, MLP, BiLSTM, and BERT Transformer."""
        clean_text = self._preprocess_text(text)
        if not clean_text:
            return {"sentiment": "Neutral", "score": 0.0, "confidence": 0.0, "method": "default"}

        # 1. VADER baseline
        vader_scores = self.vader.polarity_scores(clean_text) if self.vader else {"compound": 0.0, "pos": 0, "neg": 0, "neu": 1}
        compound = vader_scores['compound']
        if compound >= 0.05:
            vader_label = "Positive"
        elif compound <= -0.05:
            vader_label = "Negative"
        else:
            vader_label = "Neutral"

        result = {
            "sentiment": vader_label,
            "score": round(compound, 4),
            "vader_scores": {
                "positive": round(vader_scores.get('pos', 0), 4),
                "negative": round(vader_scores.get('neg', 0), 4),
                "neutral": round(vader_scores.get('neu', 1), 4),
                "compound": round(compound, 4),
            },
            "confidence": round(abs(compound), 4),
            "method": "ensemble_deep_learning",
        }

        # 2. Stage 1 TF-IDF + MLP
        if self.tfidf and self.sentiment_text_model and self.sentiment_label_encoder:
            try:
                X = self.tfidf.transform([clean_text])
                proba = self.sentiment_text_model.predict_proba(X)[0]
                pred_idx = int(np.argmax(proba))
                pred_label = self.sentiment_label_encoder.inverse_transform([pred_idx])[0]
                result["mlp_sentiment"] = pred_label
                result["mlp_confidence"] = round(float(proba[pred_idx]), 4)
            except Exception:
                pass

        # 3. Deep Learning: BiLSTM
        tensor_x = self._text_to_tensor(clean_text)
        if self.bilstm_model is not None:
            try:
                with torch.no_grad():
                    logits = self.bilstm_model(tensor_x)
                    probs = torch.softmax(logits, dim=1)[0].numpy()
                    pred_idx = int(np.argmax(probs))
                    result["bilstm"] = {
                        "sentiment": INV_LABEL_MAP[pred_idx],
                        "confidence": round(float(probs[pred_idx]), 4),
                        "probabilities": {
                            "Negative": round(float(probs[0]), 4),
                            "Neutral": round(float(probs[1]), 4),
                            "Positive": round(float(probs[2]), 4),
                        },
                    }
            except Exception as e:
                logger.error(f"BiLSTM inference error: {e}")

        # 4. Deep Learning: BERT Transformer
        if self.bert_model is not None:
            try:
                with torch.no_grad():
                    logits = self.bert_model(tensor_x)
                    probs = torch.softmax(logits, dim=1)[0].numpy()
                    pred_idx = int(np.argmax(probs))
                    result["bert_transformer"] = {
                        "sentiment": INV_LABEL_MAP[pred_idx],
                        "confidence": round(float(probs[pred_idx]), 4),
                        "probabilities": {
                            "Negative": round(float(probs[0]), 4),
                            "Neutral": round(float(probs[1]), 4),
                            "Positive": round(float(probs[2]), 4),
                        },
                    }
            except Exception as e:
                logger.error(f"BERT Transformer inference error: {e}")

        # ── Ensemble Majority Voting for Final Decision ──────────────────────
        # VADER is the most reliable for general English text, so it gets 2 votes.
        # BiLSTM and BERT were trained on domain-specific synthetic data, 1 vote each.
        from collections import Counter
        votes = []

        # VADER (double weight)
        votes.append(vader_label)
        votes.append(vader_label)

        # TF-IDF + MLP vote
        if result.get("mlp_sentiment"):
            votes.append(result["mlp_sentiment"])

        # BiLSTM vote
        if result.get("bilstm"):
            votes.append(result["bilstm"]["sentiment"])

        # BERT Transformer vote
        if result.get("bert_transformer"):
            votes.append(result["bert_transformer"]["sentiment"])

        vote_counts = Counter(votes)
        final_sentiment = vote_counts.most_common(1)[0][0]

        # Confidence: use the highest confidence among models that agree with the winner
        final_conf = abs(compound)  # VADER compound as baseline
        if result.get("mlp_confidence") and result.get("mlp_sentiment") == final_sentiment:
            final_conf = max(final_conf, result["mlp_confidence"])
        if result.get("bilstm") and result["bilstm"]["sentiment"] == final_sentiment:
            final_conf = max(final_conf, result["bilstm"]["confidence"])
        if result.get("bert_transformer") and result["bert_transformer"]["sentiment"] == final_sentiment:
            final_conf = max(final_conf, result["bert_transformer"]["confidence"])

        result["sentiment"] = final_sentiment
        result["confidence"] = round(final_conf, 4)
        result["method"] = "ensemble_majority_vote"
        result["vote_tally"] = dict(vote_counts)

        return result

    def analyze_audience_comments(self, comments: list[str]) -> dict:
        """
        Analyze a batch of audience comments for brand safety, sentiment breakdown,
        and toxic/negative sentiment detection using BiLSTM and BERT Transformer.
        """
        if not comments:
            return {
                "total_comments": 0,
                "brand_safety_score": 100.0,
                "risk_level": "Low Risk",
                "breakdown": {"Positive": 0, "Neutral": 0, "Negative": 0},
                "percentages": {"positive": 0.0, "neutral": 0.0, "negative": 0.0},
                "toxic_comments": [],
                "results": [],
            }

        analyzed_items = []
        counts = {"Positive": 0, "Neutral": 0, "Negative": 0}
        toxic_comments = []
        bilstm_preds = []
        bert_preds = []

        for c in comments:
            if not isinstance(c, str) or not c.strip():
                continue
            pred = self.predict_sentiment(c)
            primary_sentiment = pred.get("sentiment", "Neutral")
            counts[primary_sentiment] = counts.get(primary_sentiment, 0) + 1

            b_pred = pred.get("bilstm", {}).get("sentiment", primary_sentiment)
            t_pred = pred.get("bert_transformer", {}).get("sentiment", primary_sentiment)
            bilstm_preds.append(b_pred)
            bert_preds.append(t_pred)

            item = {
                "comment": c,
                "sentiment": primary_sentiment,
                "confidence": pred.get("confidence", 0.0),
                "vader_label": pred.get("vader_scores", {}).get("compound", 0.0),
                "bilstm_sentiment": b_pred,
                "bert_sentiment": t_pred,
            }
            analyzed_items.append(item)

            if primary_sentiment == "Negative" or pred.get("score", 0.0) <= -0.2:
                toxic_comments.append({
                    "comment": c,
                    "confidence": pred.get("confidence", 0.0),
                    "sentiment": primary_sentiment,
                })

        total = len(analyzed_items)
        if total == 0:
            return {
                "total_comments": 0,
                "brand_safety_score": 100.0,
                "risk_level": "Low Risk",
                "breakdown": {"Positive": 0, "Neutral": 0, "Negative": 0},
                "percentages": {"positive": 0.0, "neutral": 0.0, "negative": 0.0},
                "toxic_comments": [],
                "results": [],
            }

        pos_count = counts.get("Positive", 0)
        neu_count = counts.get("Neutral", 0)
        neg_count = counts.get("Negative", 0)

        # Brand Safety Score calculation (0 to 100)
        pos_ratio = pos_count / total
        neu_ratio = neu_count / total
        neg_ratio = neg_count / total
        raw_score = (pos_ratio * 100.0) + (neu_ratio * 70.0) - (neg_ratio * 80.0)
        brand_safety_score = max(0.0, min(100.0, round(raw_score, 1)))

        if brand_safety_score >= 70.0:
            risk_level = "Low Risk (Brand Safe)"
        elif brand_safety_score >= 45.0:
            risk_level = "Moderate Risk (Review Recommended)"
        else:
            risk_level = "High Risk (Brand Hazard)"

        agreement_count = sum(1 for b, t in zip(bilstm_preds, bert_preds) if b == t)
        agreement_rate = round((agreement_count / total) * 100.0, 1) if total > 0 else 100.0

        return {
            "total_comments": total,
            "brand_safety_score": brand_safety_score,
            "risk_level": risk_level,
            "breakdown": counts,
            "percentages": {
                "positive": round((pos_count / total) * 100.0, 1),
                "neutral": round((neu_count / total) * 100.0, 1),
                "negative": round((neg_count / total) * 100.0, 1),
            },
            "model_agreement_rate": agreement_rate,
            "toxic_comments": toxic_comments,
            "comments_sample": analyzed_items[:50],
        }

    def predict_engagement(self, features: dict) -> dict:
        """
        Predict engagement level (Low/Medium/High) from pre-campaign features.
        """
        if not self.engagement_model or not self.engagement_scaler:
            return {"prediction": "Medium", "confidence": 0.5, "method": "default",
                    "error": "Engagement model not loaded"}

        try:
            fi = self.feature_info or {}
            account_types = fi.get("account_types", ["brand", "creator"])
            media_types = fi.get("media_types", ["carousel", "image", "reel", "video"])
            content_cats = fi.get("content_categories", ["Technology"])
            traffic_sources = fi.get("traffic_sources", ["Home Feed"])

            followers = features.get("followers", 1000)
            hashtags_count = features.get("hashtags_count", 5)
            caption_length = features.get("caption_length", 100)
            has_cta = features.get("has_call_to_action", 0)
            post_hour = features.get("post_hour", 12)
            day_of_week = features.get("day_of_week", 3)
            sentiment_score = features.get("sentiment_score", 0.0)

            account_type = features.get("account_type", "creator")
            media_type = features.get("media_type", "image")
            content_category = features.get("content_category", "Technology")
            traffic_source = features.get("traffic_source", "Home Feed")

            log_followers = np.log1p(followers)
            hour_sin = np.sin(2 * np.pi * post_hour / 24)
            hour_cos = np.cos(2 * np.pi * post_hour / 24)
            day_sin = np.sin(2 * np.pi * day_of_week / 7)
            day_cos = np.cos(2 * np.pi * day_of_week / 7)
            is_weekend = 1 if day_of_week >= 5 else 0

            at_enc = account_types.index(account_type) if account_type in account_types else 0
            mt_enc = media_types.index(media_type) if media_type in media_types else 0
            cc_enc = content_cats.index(content_category) if content_category in content_cats else 0
            ts_enc = traffic_sources.index(traffic_source) if traffic_source in traffic_sources else 0

            feature_vector = np.array([[
                log_followers, hashtags_count, caption_length, has_cta,
                hour_sin, hour_cos, day_sin, day_cos, is_weekend,
                at_enc, mt_enc, cc_enc, ts_enc, sentiment_score
            ]])

            feature_scaled = self.engagement_scaler.transform(feature_vector)
            proba = self.engagement_model.predict_proba(feature_scaled)[0]
            pred_idx = int(np.argmax(proba))
            pred_label = self.engagement_label_encoder.inverse_transform([pred_idx])[0]

            engagement_classes = list(self.engagement_label_encoder.classes_)

            res = {
                "prediction": pred_label,
                "confidence": round(float(proba[pred_idx]), 4),
                "probabilities": {
                    cls: round(float(p), 4) for cls, p in zip(engagement_classes, proba)
                },
                "method": "mlp_neural_network",
            }

            # Optional: 5-Fold Stacking Meta-Learner prediction
            if self.stacking_meta_learner and len(self.stacking_base_models) == 3:
                try:
                    meta_features = []
                    for b_name in ["mlp", "gradient_boosting", "random_forest"]:
                        m = self.stacking_base_models[b_name]
                        meta_features.extend(m.predict_proba(feature_scaled)[0])
                    meta_vec = np.array([meta_features])
                    stacked_proba = self.stacking_meta_learner.predict_proba(meta_vec)[0]
                    stacked_idx = int(np.argmax(stacked_proba))
                    stacked_label = self.engagement_label_encoder.inverse_transform([stacked_idx])[0]
                    res["stacked_ensemble"] = {
                        "prediction": stacked_label,
                        "confidence": round(float(stacked_proba[stacked_idx]), 4),
                        "probabilities": {
                            cls: round(float(p), 4) for cls, p in zip(engagement_classes, stacked_proba)
                        },
                    }
                except Exception as ex:
                    logger.debug(f"Stacking inference note: {ex}")

            return res
        except Exception as e:
            logger.error(f"Engagement prediction error: {e}")
            return {"prediction": "Medium", "confidence": 0.5, "method": "fallback", "error": str(e)}

    def recommend_influencers(self, campaign: dict, influencers: list) -> list:
        scored = []
        preferred_niche = (campaign.get("preferred_niche") or "").lower()
        min_followers = campaign.get("min_followers", 0)
        min_engagement = campaign.get("min_engagement_rate", 0.0)

        for inf in influencers:
            score = 50.0

            inf_niche = (inf.get("niche") or inf.get("content_category") or "").lower()
            if preferred_niche and inf_niche:
                if preferred_niche == inf_niche:
                    score += 25
                elif preferred_niche in inf_niche or inf_niche in preferred_niche:
                    score += 15

            eng_rate = inf.get("engagement_rate", 0) or 0
            if eng_rate > 5:
                score += 25
            elif eng_rate > 3:
                score += 20
            elif eng_rate > 1:
                score += 15
            elif eng_rate > 0:
                score += 5

            sent = inf.get("sentiment_score")
            if sent is not None:
                score += max(0, min(15, (sent + 1) * 7.5))
            sent_label = (inf.get("sentiment") or "").lower()
            if sent_label == "positive":
                score += 5

            followers = inf.get("followers", 0) or 0
            if followers >= min_followers:
                score += 10
            elif followers >= min_followers * 0.5:
                score += 5

            pred = (inf.get("engagement_prediction") or inf.get("performance_label") or "").lower()
            if pred == "high":
                score += 15
            elif pred == "medium":
                score += 8
            elif pred in ("viral",):
                score += 20

            if eng_rate >= min_engagement:
                score += 5

            score = min(100, score)

            scored.append({
                **inf,
                "match_score": round(score, 1),
                "match_reasons": self._get_match_reasons(inf, campaign, score),
            })

        scored.sort(key=lambda x: x["match_score"], reverse=True)
        return scored

    def _get_match_reasons(self, inf: dict, campaign: dict, score: float) -> list:
        reasons = []
        preferred_niche = (campaign.get("preferred_niche") or "").lower()
        inf_niche = (inf.get("niche") or inf.get("content_category") or "").lower()
        if preferred_niche and inf_niche and (preferred_niche == inf_niche or preferred_niche in inf_niche):
            reasons.append(f"Niche match: {inf_niche}")
        eng_rate = inf.get("engagement_rate", 0) or 0
        if eng_rate > 3:
            reasons.append(f"High engagement: {eng_rate:.1f}%")
        sent = inf.get("sentiment_score")
        if sent and sent > 0.3:
            reasons.append("Positive audience sentiment")
        pred = (inf.get("engagement_prediction") or inf.get("performance_label") or "").lower()
        if pred in ("high", "viral"):
            reasons.append(f"ML predicts {pred} engagement")
        followers = inf.get("followers", 0) or 0
        if followers > 10000:
            reasons.append(f"{followers:,} followers")
        return reasons

    def get_model_info(self) -> dict:
        """Return metadata about loaded models including Deep Learning."""
        info = {
            "loaded": self.loaded,
            "models_available": {
                "vader_sentiment": self.vader is not None,
                "text_sentiment_mlp": self.sentiment_text_model is not None,
                "bilstm_sentiment": self.bilstm_model is not None,
                "bert_transformer_sentiment": self.bert_model is not None,
                "feature_sentiment_model": self.sentiment_feature_model is not None,
                "engagement_model": self.engagement_model is not None,
                "stacking_ensemble": self.stacking_meta_learner is not None,
            },
        }
        if self.deep_learning_metadata:
            info["deep_learning"] = self.deep_learning_metadata
        if self.stage2_advanced_metadata:
            info["stage2_advanced"] = self.stage2_advanced_metadata
        if self.stage1_metadata:
            info["stage1"] = self.stage1_metadata
        if self.stage2_metadata:
            info["stage2"] = self.stage2_metadata
        if self.pipeline_metadata:
            info["pipeline"] = self.pipeline_metadata
        return info


# Singleton
ml_engine = MLInference()
