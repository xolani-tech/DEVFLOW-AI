import asyncio

from app.services.ollama import generate_response


def test_ollama_generates_response():
    prompt = "Explain What a Git branch is in simple terms."
    
    response = asyncio.run(generate_response(prompt))
    
    assert isinstance(response, str)
    assert len(response) > 0