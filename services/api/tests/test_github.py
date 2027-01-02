import httpx
import pytest


import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.github import get_repository


def test_get_repository_success():
    mock_data = {
        "name": "DEVFLOW-AI",
        "full_name": "xolani-tech/DEVFLOW-AI",
        "private": False,
        "default_branch": "main",
    }

    mock_response = MagicMock()
    mock_response.json.return_value = mock_data
    mock_response.raise_for_status.return_value = None

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response

    with patch(
        "app.services.github.httpx.AsyncClient"
    ) as mock_async_client:
        mock_async_client.return_value.__aenter__.return_value = mock_client

        result = asyncio.run(
            get_repository("xolani-tech", "DEVFLOW-AI")
        )

    assert result == mock_data
    mock_client.get.assert_awaited_once()


def test_get_repository_not_found():
    mock_response = MagicMock()
    mock_response.status_code = 404

    mock_response.raise_for_status.side_effect = (
        httpx.HTTPStatusError(
            "Not Found",
            request=MagicMock(),
            response=mock_response,
        )
    )

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response

    with patch(
        "app.services.github.httpx.AsyncClient"
    ) as mock_async_client:
        mock_async_client.return_value.__aenter__.return_value = mock_client

        with pytest.raises(httpx.HTTPStatusError):
            asyncio.run(
                get_repository("xolani-tech", "nonexistent-repo")
            )


def test_get_repository_connection_error():
    mock_client = AsyncMock()
    mock_client.get.side_effect = httpx.ConnectError(
        "Connection failed"
    )

    with patch(
        "app.services.github.httpx.AsyncClient"
    ) as mock_async_client:
        mock_async_client.return_value.__aenter__.return_value = mock_client

        with pytest.raises(httpx.ConnectError):
            asyncio.run(
                get_repository("xolani-tech", "DEVFLOW-AI")
            )


def test_get_repository_timeout():
    mock_client = AsyncMock()
    mock_client.get.side_effect = httpx.TimeoutException(
        "Request timed out"
    )

    with patch(
        "app.services.github.httpx.AsyncClient"
    ) as mock_async_client:
        mock_async_client.return_value.__aenter__.return_value = mock_client

        with pytest.raises(httpx.TimeoutException):
            asyncio.run(
                get_repository("xolani-tech", "DEVFLOW-AI")
            )
