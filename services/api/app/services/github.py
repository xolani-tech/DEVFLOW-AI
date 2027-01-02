
import httpx

from app.core.config import settings


async def get_repository(owner: str, repo: str) -> dict:
    """
    Retrieve public GitHub repository metadata.
    Supports optional token authentication.
    """
    url = (
        f"{settings.GITHUB_API_BASE_URL}"
        f"/repos/{owner}/{repo}"
    )

    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "DEVFLOW-AI",
    }

    if settings.GITHUB_TOKEN:
        headers["Authorization"] = (
            f"Bearer {settings.GITHUB_TOKEN}"
        )

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()

        return response.json()
