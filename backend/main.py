from fastapi import FastAPI

from backend.core.config import settings


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered social media automation SaaS platform",
    debug=settings.debug
)


@app.get("/")
def home():
    return {
        "message": "Welcome to SocialPilot AI",
        "version": settings.app_version
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.app_name,
        "environment": settings.app_env
    }