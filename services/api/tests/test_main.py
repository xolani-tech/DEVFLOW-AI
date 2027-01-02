
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to DEVFLOW AI API",
        "status": "online",
        "environment": "development",
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "DEVFLOW AI API",
        "version": "0.1.0",
        "environment": "development",
    }


@patch("app.main.generate_response")
def test_chat_endpoint_success(mock_generate):
    mock_generate.return_value = "A Git branch is an independent line of development."

    response = client.post(
        "/api/v1/chat",
        json={"prompt": "Explain Git branches."},
    )

    assert response.status_code == 200
    assert response.json()["response"] == (
        "A Git branch is an independent line of development."
    )
    assert response.json()["model"] == "qwen2.5:1.5b"


@patch("app.main.generate_response")
def test_chat_connection_error(mock_generate):
    mock_generate.side_effect = httpx.ConnectError("Connection failed")

    response = client.post(
        "/api/v1/chat",
        json={"prompt": "Test connection"},
    )

    assert response.status_code == 503


@patch("app.main.generate_response")
def test_chat_timeout_error(mock_generate):
    mock_generate.side_effect = httpx.TimeoutException("Request timed out")

    response = client.post(
        "/api/v1/chat",
        json={"prompt": "Test timeout"},
    )

    assert response.status_code == 504


@patch("app.main.generate_response")
def test_chat_http_error(mock_generate):
    request = httpx.Request("POST", "http://localhost:11434/api/generate")

    mock_generate.side_effect = httpx.HTTPStatusError(
        "Server error",
        request=request,
        response=httpx.Response(500, request=request),
    )

    response = client.post(
        "/api/v1/chat",
        json={"prompt": "Test HTTP error"},
    )
    assert response.status_code == 502


@patch("app.main.generate_response")
def test_chat_invalid_response(mock_generate):
    mock_generate.side_effect = ValueError("Invalid response")

    response = client.post(
        "/api/v1/chat",
        json={"prompt": "Test invalid response"},
    )
    assert response.status_code == 502


def test_chat_empty_prompt():
    response = client.post(
        "/api/v1/chat",
        json={"prompt": ""},
    )

    assert response.status_code == 422

@patch("app.main.get_repository")
def test_github_repository_success(mock_repository):
    mock_repository.return_value = {
        "name": "DEVFLOW-AI",
        "full_name": "xolani-tech/DEVFLOW-AI",
        "description": "An AI-powered developer workflow platform.",
        "html_url": "https://github.com/xolani-tech/DEVFLOW-AI",
        "private": False,
        "default_branch": "main",
        "stargazers_count": 0,
        "forks_count": 0,
        "open_issues_count": 0,
        "owner": {
            "login": "xolani-tech"
        },
    }

    response = client.get(
        "/api/v1/github/repos/xolani-tech/DEVFLOW-AI"
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "xolani-tech/DEVFLOW-AI"
    assert response.json()["owner"]["login"] == "xolani-tech"


@patch("app.main.get_repository")
def test_github_repository_not_found(mock_repository):
    request = httpx.Request(
        "GET",
        "https://api.github.com/repos/unknown/unknown",
    )

    mock_repository.side_effect = httpx.HTTPStatusError(
        "Not found",
        request=request,
        response=httpx.Response(404, request=request),
    )

    response = client.get(
        "/api/v1/github/repos/unknown/unknown"
    )

    assert response.status_code == 404


@patch("app.main.get_repository")
def test_github_authentication_error(mock_repository):
    request = httpx.Request(
        "GET",
        "https://api.github.com/repos/xolani-tech/DEVFLOW-AI",
    )

    mock_repository.side_effect = httpx.HTTPStatusError(
        "Unauthorized",
        request=request,
        response=httpx.Response(401, request=request),
    )

    response = client.get(
        "/api/v1/github/repos/xolani-tech/DEVFLOW-AI"
    )

    assert response.status_code == 502


@patch("app.main.get_repository")
def test_github_access_denied(mock_repository):
    request = httpx.Request(
        "GET",
        "https://api.github.com/repos/xolani-tech/DEVFLOW-AI",
    )

    mock_repository.side_effect = httpx.HTTPStatusError(
        "Forbidden",
        request=request,
        response=httpx.Response(403, request=request),
    )

    response = client.get(
        "/api/v1/github/repos/xolani-tech/DEVFLOW-AI"
    )

    assert response.status_code == 403


@patch("app.main.get_repository")
def test_github_connection_error(mock_repository):
    mock_repository.side_effect = httpx.ConnectError(
        "Connection failed"
    )

    response = client.get(
        "/api/v1/github/repos/xolani-tech/DEVFLOW-AI"
    )

    assert response.status_code == 503


@patch("app.main.get_repository")
def test_github_timeout_error(mock_repository):
    mock_repository.side_effect = httpx.TimeoutException(
        "Request timed out"
    )

    response = client.get(
        "/api/v1/github/repos/xolani-tech/DEVFLOW-AI"
    )

    assert response.status_code == 504
