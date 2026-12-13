"""通过现有 Videos SDK 提交 Seedance GR 素材引用。"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from globalrouter import GlobalRouter  # noqa: E402


def build_request() -> dict[str, Any]:
    return {
        "model": "doubao-seedance-1-0-pro-fast-251015",
        "prompt": "保持参考素材中的主体外观，生成一段自然流畅的视频。",
        "duration": 5,
        "resolution": "720p",
        "aspect_ratio": "16:9",
        "frame_images": [
            {
                "type": "image_url",
                "image_url": {
                    "url": "asset://gr/asset-gr-20260701091529-a1b2c",
                },
                "frame_type": "first_frame",
            },
        ],
        "input_references": [
            {
                "type": "image_url",
                "image_url": {
                    "url": "asset:asset-gr-20260701091529-d4e5f",
                },
            },
            {
                "type": "video_url",
                "video_url": {
                    "url": "https://media.example/reference.mp4",
                },
            },
            {
                "type": "audio_url",
                "audio_url": {
                    "url": "asset:asset-gr-20260701091529-h6i7j",
                },
            },
        ],
    }


def main() -> None:
    if os.environ.get("GLOBALROUTER_EXAMPLE_REAL") == "1":
        client = GlobalRouter(
            api_key=os.environ["GLOBALROUTER_API_KEY"],
            base_url=os.environ.get("GLOBALROUTER_BASE_URL", "https://api.globalrouter.com"),
        )
    else:
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                202,
                json={
                    "id": "job_gr_asset",
                    "polling_url": "/api/v1/videos/job_gr_asset",
                    "status": "pending",
                },
                request=request,
            )

        client = GlobalRouter(
            api_key="sk-local-example",
            base_url=os.environ.get("GLOBALROUTER_BASE_URL", "http://127.0.0.1:8000"),
            transport=httpx.MockTransport(handler),
            max_retries=0,
        )

    try:
        response = client.videos.create(build_request())
        print(
            json.dumps(
                response.model_dump(mode="json", exclude_none=True),
                ensure_ascii=False,
                indent=2,
            )
        )
    finally:
        client.close()


if __name__ == "__main__":
    main()
