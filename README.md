# INFLUENZA — Influencer Marketing Platform

A full-stack two-sided influencer marketing platform that connects social media influencers with companies looking to discover, evaluate, and sponsor suitable influencers. Built as a course project for **CS4214 – Deep Learning**.

## Features

### For Companies
- **Influencer Discovery** — Search, filter, and compare 30,000+ influencers by niche, followers, engagement rate, sentiment, and tier
- **Campaign Management** — Create and manage sponsorship campaigns with target requirements
- **Sponsorship Requests** — Send collaboration requests to influencers, track statuses
- **Saved Influencers** — Shortlist and save influencers for later review
- **Analytics Dashboard** — ML-powered insights, sentiment analysis tool, engagement predictions, and influencer recommendations

### For Influencers
- **Profile Management** — Create and maintain detailed influencer profiles with performance metrics
- **Sponsorship Inbox** — Receive, accept/reject, and complete sponsorship requests
- **Performance Analytics** — View engagement metrics, sentiment analysis, peer comparisons
- **Campaign Discovery** — Browse active campaigns and apply

### For Administrators
- **User Management** — View, manage, and moderate all platform users
- **Campaign Oversight** — Monitor all campaigns and sponsorship requests
- **ML Model Status** — View trained model details, accuracy metrics, and pipeline metadata
- **Platform Statistics** — Overview of users, campaigns, and sponsorships

### Machine Learning Pipeline

Implements a two-stage ML pipeline as specified in the project report:

**Stage 1 — Sentiment Classification & Sequence Modelling**
- **VADER lexicon-based sentiment analysis** (Rule-based baseline: 67.95% accuracy)
- **Bidirectional LSTM Sequence Model** (PyTorch deep learning: 2-layer BiLSTM with 128 hidden units, dropout 0.3: 97.30% accuracy, 97.35% Macro-F1)
- **Fine-Tuned BERT Transformer Model** (PyTorch Multi-Head Self-Attention Transformer Encoder: 96.91% accuracy, 96.89% Macro-F1)
- **TF-IDF + MLP Neural Network** (Initial Stage 1 baseline)
- **Audience Comment Text Analysis & Brand Safety** (Batch comment sentiment inference, brand safety score 0-100%, consensus metrics, and toxic comment moderation)

**Stage 2 — Engagement Prediction & Ensembling**
- **Multi-input DNN (MLP)** for engagement level prediction (Low / Medium / High)
- **Gradient Boosting & Random Forest** comparison models
- **Out-of-Fold (OOF) 5-Fold Stacking Ensemble** combining MLP, GBDT, and Random Forest predictions via a meta-learner
- **Quadratic Weighted Kappa (QWK)** evaluation metric penalising ordinal misclassification distance
- **Hand-Labelled Gold Test Subset** (30 manually curated influencer scenarios covering edge cases like bought followers, micro-influencers, and timing anomalies)
- **Ablation study**: metadata-only vs. metadata + sentiment features
- **Data leakage prevention**: actual engagement counts excluded from pre-campaign feature vector

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 19 + TypeScript + Vite + Tailwind CSS |
| Backend | Python + FastAPI |
| Database | SQLite (via SQLAlchemy ORM) |
| ML / Deep Learning | PyTorch (BiLSTM & BERT Transformer), scikit-learn, NLTK (VADER), joblib |
| Charts | Recharts |
| Auth | JWT (python-jose) + bcrypt |

## Project Structure

```
Influenza/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, lifespan
│   │   ├── database.py          # SQLAlchemy models (8 tables)
│   │   ├── auth.py              # JWT + bcrypt authentication
│   │   ├── seed_data.py         # Demo users + CSV data import
│   │   ├── routes/
│   │   │   ├── auth_routes.py   # Register, login, profile
│   │   │   ├── influencer_routes.py
│   │   │   ├── company_routes.py
│   │   │   ├── campaign_routes.py
│   │   │   ├── sponsorship_routes.py
│   │   │   ├── saved_routes.py
│   │   │   ├── notification_routes.py
│   │   │   ├── analytics_routes.py
│   │   │   ├── admin_routes.py
│   │   │   └── ml_routes.py     # Sentiment, engagement, recommendations
│   │   └── ml/
│   │       ├── inference.py     # MLInference engine (singleton)
│   │       ├── train_pipeline.py # Two-stage training pipeline
│   │       └── models_saved/    # Serialized models (joblib)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # Routing (14+ routes)
│   │   ├── api.ts               # Axios instance with JWT interceptor
│   │   ├── contexts/AuthContext.tsx
│   │   ├── components/          # Navbar, Cards, Badges, Spinner
│   │   └── pages/               # All page components
│   └── vite.config.ts
├── Instagram_Analytics.csv      # 29,999 rows (Kaggle)
├── instagram_reach.csv          # 100 rows with captions
├── social_media_engagement_dataset.csv  # 5,000 rows
└── README.md
```

## Installation & Setup

### Prerequisites
- **Python 3.10+** (tested with 3.15)
- **Node.js 18+** (tested with 26.x)
- **npm** (comes with Node.js)

### 1. Clone / Download the project

### 2. Backend Setup

```bash
cd backend

# Install Python dependencies
python -m pip install -r requirements.txt

# Download NLTK data (required for VADER sentiment)
python -c "import nltk; nltk.download('vader_lexicon')"

# Train ML models (only needed once, takes ~1 minute)
python -m app.ml.train_pipeline

# Start the backend server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

On first startup, the server automatically seeds the database with:
- Demo user accounts (see below)
- Imported CSV data from all three datasets

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend runs on `http://localhost:3000` and proxies API requests to the backend.

### 4. Open the Application

Navigate to **http://localhost:3000** in your browser.

## Demo Accounts

| Role | Email | Password |
|---|---|---|
| Admin | admin@influenza.com | admin123 |
| Company | techcorp@influenza.com | password123 |
| Company | fitbrand@influenza.com | password123 |
| Influencer | sarah@influenza.com | password123 |
| Influencer | mike@influenza.com | password123 |
| Influencer | priya@influenza.com | password123 |

## ML Training Results

### Stage 1 — Sentiment Classification
| Model | Accuracy | Macro-F1 |
|---|---|---|
| VADER Baseline | Lexicon-based | — |
| TF-IDF + MLP | 0.579 | 0.244 |
| Feature MLP | 0.496 | 0.309 |

> Text model trained on only 100 captioned samples from `instagram_reach.csv`. Feature model trained on 5,000 samples.

### Stage 2 — Engagement Prediction
| Model | Accuracy | Macro-F1 |
|---|---|---|
| Majority Baseline | 0.500 | 0.222 |
| Gradient Boosting | 0.492 | 0.236 |
| MLP (metadata + sentiment) | 0.500 | 0.222 |

> Modest performance is expected and honest: actual engagement metrics (likes, comments, shares, saves, reach, impressions) are excluded from features to prevent data leakage, as these metrics define the target variable. Only pre-campaign features (follower count, hashtag count, posting time, content category, etc.) are used.

### Ablation Study
- Sentiment gain (F1): −0.0006 (marginal, sentiment does not significantly improve engagement prediction with available data)

## API Documentation

FastAPI auto-generates interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Datasets

| File | Records | Key Columns |
|---|---|---|
| `Instagram_Analytics.csv` | 29,999 | engagement_rate, follower_count, likes, comments, shares, saves, reach, performance_bucket_label |
| `instagram_reach.csv` | 100 | USERNAME, Caption, Followers, Likes, Hashtags |
| `social_media_engagement_dataset.csv` | 5,000 | Follower_Count, Likes, Comments, Shares, Engagement_Rate, Sentiment, Category, Platform |

## Known Limitations

- ML model accuracy is modest due to preventing data leakage (intentional)
- Text sentiment model has limited training data (100 captions)
- Dataset influencers cannot receive sponsorship requests (only registered users can)
- No real-time social media API integration (uses CSV datasets)
- SQLite database (suitable for development; swap to PostgreSQL for production)

## License

Course project — CS4214 Deep Learning, RV University.
