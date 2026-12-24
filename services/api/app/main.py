from fastapi import FastAPI

from app.core.config import settings

app = FastAPI (
    title=settings.APP_NAME,
    description="An AI-powered developer workflow intelligence platform.",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)


@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "status": "online",
        "environment": settings.APP_ENV,
    }


@app.get("/health")
async def health_check():
    return {
        "status" : "healthy",
        "service" : settings.APP_NAME,
        "version" : settings.APP_VERSION,
        "environment" : settings.APP_ENV,
    }

