from __future__ import annotations

import json

import httpx
import pytest

from globalrouter import GlobalRouter


@pytest.mark.parametrize("field", ["router_metadata", "_router"])
def test_chat_sends_dynamic_channel_code_from_request_mapping(field: str) -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200,
            json={
                "id": "chat_strategy",
                "object": "chat.completion",
                "model": "qwen3-32b",
                "choices": [],
            },
        )

    with GlobalRouter(
        api_key="sk-test-local",
        base_url="http://testserver",
        transport=httpx.MockTransport(handler),
    ) as client:
        client.chat.send(
            {
                "model": "qwen3-32b",
                "messages": [{"role": "user", "content": "hello"}],
                field: {"routing_strategy": "primary"},
            }
        )

    body = json.loads(requests[0].content)
    assert body[field] == {"routing_strategy": "primary"}
    assert "provider" not in body


def test_video_provider_kwargs_remain_serializable_for_compatibility() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            202,
            json={"id": "job_legacy", "status": "pending"},
        )

    with GlobalRouter(
        api_key="sk-test-local",
        base_url="http://testserver",
        transport=httpx.MockTransport(handler),
    ) as client:
        client.videos.create(
            model="legacy-model",
            prompt="legacy request",
            provider={
                "provider_id": "legacy-provider",
                "options": {"legacy-provider": {"mode": "compatibility"}},
            },
        )

    body = json.loads(requests[0].content)
    assert body["provider"] == {
        "provider_id": "legacy-provider",
        "options": {"legacy-provider": {"mode": "compatibility"}},
    }


def test_video_response_preserves_actual_provider() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            202,
            json={
                "id": "job_actual",
                "status": "pending",
                "provider": "server-selected-provider",
            },
        )

    with GlobalRouter(
        api_key="sk-test-local",
        base_url="http://testserver",
        transport=httpx.MockTransport(handler),
    ) as client:
        job = client.videos.create(model="configured-model", prompt="hello")

    assert job.provider == "server-selected-provider"
