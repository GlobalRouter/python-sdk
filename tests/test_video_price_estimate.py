from __future__ import annotations

import json
from typing import Optional

import httpx
import pytest

from globalrouter import GlobalRouter
from globalrouter._errors import GlobalRouterError


@pytest.mark.parametrize("strategy_header", [None, "X-Routing-Strategy"])
def test_video_estimate_price_preserves_string_and_strategy_header(
    strategy_header: Optional[str],
) -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200,
            json={
                "data": [{
                    "model": "video-model",
                    "resolution": "1080p",
                    "unit_price": "0.48000000",
                    "estimated_unit_price": "0.24000000",
                    "billing_unit": "second",
                }],
            },
        )

    with GlobalRouter(
        api_key="sk-test-local",
        base_url="http://testserver",
        transport=httpx.MockTransport(handler),
    ) as client:
        estimate = client.videos.estimate_price(
            "video-model",
            routing_strategy="premium" if strategy_header else None,
            routing_strategy_header=strategy_header,
        )

    assert len(estimate.data) == 1
    assert estimate.data[0].estimated_unit_price == "0.24000000"
    assert estimate.data[0].unit_price == "0.48000000"
    assert estimate.data[0].billing_unit == "second"
    assert requests[0].method == "POST"
    assert requests[0].url.path == "/api/v1/videos/price-estimate"
    assert json.loads(requests[0].content) == {
        "model": "video-model",
    }
    assert requests[0].headers["Authorization"] == "Bearer sk-test-local"
    if strategy_header:
        assert requests[0].headers[strategy_header] == "premium"


@pytest.mark.asyncio
async def test_video_estimate_price_async_and_nested_numeric_error() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200,
            json={"data": []},
        )

    async with GlobalRouter(
        api_key="sk-test-local",
        base_url="http://testserver",
        async_transport=httpx.MockTransport(handler),
    ) as client:
        estimate = await client.videos.estimate_price_async(
            routing_strategy="stable",
            routing_strategy_header="X-GlobalRouter-Routing-Strategy",
        )

    assert estimate.data == []
    assert json.loads(requests[0].content) == {}
    assert requests[0].headers["X-GlobalRouter-Routing-Strategy"] == "stable"

    def error_handler(request: httpx.Request) -> httpx.Response:
        _ = request
        return httpx.Response(
            404,
            json={
                "error": {
                    "message": "No list price is configured.",
                    "code": 404,
                    "metadata": {
                        "type": "router_error",
                        "router_code": "MODEL_LIST_PRICE_NOT_FOUND",
                        "request_id": "req_price_nested",
                    },
                }
            },
        )

    with GlobalRouter(
        api_key="sk-test-local",
        base_url="http://testserver",
        transport=httpx.MockTransport(error_handler),
    ) as client:
        with pytest.raises(GlobalRouterError) as exc_info:
            client.videos.estimate_price("video-model", "1080p")

    assert exc_info.value.status_code == 404
    assert exc_info.value.code == "MODEL_LIST_PRICE_NOT_FOUND"
    assert exc_info.value.request_id == "req_price_nested"
