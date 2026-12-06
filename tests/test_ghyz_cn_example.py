"""验证国内视频示例使用既有 API，不访问付费上游。"""
import runpy
from pathlib import Path

import httpx
import pytest


@pytest.mark.parametrize("protocol", ["Seedance", "DashScope"])
def test_video_request_uses_platform_model_and_explicit_provider(protocol):
    example = runpy.run_path(str(Path(__file__).parents[1] / "examples/ghyz_cn_video.py"))
    request = example["video_request"]("configured-model", protocol, "hello")
    assert request["model"] == "configured-model"
    assert request["routing"] == {"provider": "ghyz_cn"}
    assert request["type"] == "video_generation"
    if protocol == "Seedance":
        assert request["input"]["content"][0]["text"] == "hello"
        return
    assert request["input"]["input"] == {"prompt": "hello"}


def test_portrait_upload_uses_existing_url_api():
    example = runpy.run_path(str(Path(__file__).parents[1] / "examples/ghyz_cn_video.py"))
    calls = []
    def handle(request):
        calls.append(request)
        return httpx.Response(200, json={"id": "group" if len(calls) == 1 else "asset"})
    with httpx.Client(base_url="https://router.example", transport=httpx.MockTransport(handle)) as client:
        assert example["create_portrait"](client, "https://media.example/a.mp4", "video") == "asset"
    assert [request.url.path for request in calls] == ["/api/v1/assets/groups", "/api/v1/assets"]
    assert b'"source_url"' in calls[1].content
    assert b'"provider":"ghyz_cn"' in calls[1].content
