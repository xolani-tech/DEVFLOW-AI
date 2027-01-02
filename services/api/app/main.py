import httpx

from fastapi import FastAPI, HTTPException

from app.core.config import settings
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ollama import generate_response
from app.schemas.github import GitHubRepository
from app.services.github import get_repository

app = FastAPI(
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

@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        response = await generate_response(request.prompt)

        return ChatResponse(
            response=response,
            model=settings.OLLAMA_MODEL,
        )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="The local AI service is timed out.")

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to the local AI service.",
        )

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="The local AI service returned an unsuccessful response.",
        )

    except ValueError:
        raise HTTPException(
            status_code=502,
            detail="The local AI service returned an invalid response.",
        )

@app.get(
    "/api/v1/github/repos/{owner}/{repo}",
    response_model=GitHubRepository,
)
async def github_repository(owner: str, repo: str):
    try:
        return await get_repository(owner, repo)

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="GitHub API request timed out.",
        )

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to GitHub.",
        )

    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 401:
            raise HTTPException(
                status_code=502,
                detail="GitHub authentication failed. Check the API credentials.",
            )

        if exc.response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="GitHub repository not found.",
            )

        if exc.response.status_code == 403:
            raise HTTPException(
                status_code=403,
                detail="GitHub access denied or rate limit exceeded.",
            )

        raise HTTPException(
            status_code=502,
            detail="GitHub returned an unsuccessful response.",
        )