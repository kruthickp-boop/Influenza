from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.ml.inference import ml_engine

from app.routes.auth_routes import router as auth_router
from app.routes.influencer_routes import router as influencer_router
from app.routes.company_routes import router as company_router
from app.routes.campaign_routes import router as campaign_router
from app.routes.sponsorship_routes import router as sponsorship_router
from app.routes.saved_routes import router as saved_router
from app.routes.notification_routes import router as notification_router
from app.routes.analytics_routes import router as analytics_router
from app.routes.admin_routes import router as admin_router
from app.routes.ml_routes import router as ml_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    ml_engine.load_models()

    # Auto-seed if DB is empty
    from app.database import SessionLocal, User
    db = SessionLocal()
    if not db.query(User).first():
        db.close()
        from app.seed_data import seed
        seed()
    else:
        db.close()

    yield
    # Shutdown (nothing to clean up)


app = FastAPI(
    title="INFLUENZA API",
    description="Influencer Marketing Platform with ML-powered Analytics",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(influencer_router)
app.include_router(company_router)
app.include_router(campaign_router)
app.include_router(sponsorship_router)
app.include_router(saved_router)
app.include_router(notification_router)
app.include_router(analytics_router)
app.include_router(admin_router)
app.include_router(ml_router)


@app.get("/")
def root():
    return {
        "name": "INFLUENZA API",
        "version": "1.0.0",
        "description": "Influencer Marketing Platform with ML-powered Sentiment & Engagement Analysis",
        "docs": "/docs",
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "ml_loaded": ml_engine.loaded}
