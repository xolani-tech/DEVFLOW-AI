
import httpx

from app.core.config import settings


async def generate_response(prompt: str) -> str:
    """
    Send a prompt to the local Ollama model
    and return the generated response.
    """
    url = f"{settings.OLLAMA_BASE_URL}/api/generate"

    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()

        try:
            data = response.json()
        except ValueError as exc:
            raise ValueError("Ollama returned an invalid JSON response.") from exc

    generated_text = data.get("response")

    if not isinstance(generated_text, str) or not generated_text.strip():
        raise ValueError("Ollama returned an empty or invalid response.")

    return generated_text
