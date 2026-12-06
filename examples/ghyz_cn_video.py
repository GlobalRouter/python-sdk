"""通过现有 Task SDK 提交国内视频；素材 API 使用 httpx。"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from globalrouter import GlobalRouter  # noqa: E402


def video_request(model: str, protocol: str, prompt: str) -> dict:
    video_input = {"content": [{"type": "text", "text": prompt}]} if protocol == "Seedance" else {"input": {"prompt": prompt}, "parameters": {}}
    return {"type": "video_generation", "model": model, "routing": {"provider": "ghyz_cn"}, "input": video_input}


def create_portrait(http: httpx.Client, source_url: str, asset_type: str) -> str:
    group = http.post("/api/v1/assets/groups", json={"provider": "ghyz_cn", "name": "SDK portrait", "group_type": "AIGC"})
    group.raise_for_status()
    asset = http.post("/api/v1/assets", json={"provider": "ghyz_cn", "group_id": group.json()["id"], "name": "SDK URL asset", "source_url": source_url, "asset_type": asset_type})
    asset.raise_for_status()
    return asset.json()["id"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="平台已配置的入口模型 ID")
    parser.add_argument("--protocol", choices=["Seedance", "DashScope"], required=True)
    parser.add_argument("--prompt", default="一朵云缓缓飘过山峰")
    parser.add_argument("--source-url")
    parser.add_argument("--asset-type", choices=["image", "video", "audio"], default="image")
    parser.add_argument("--submit", action="store_true", help="显式启用可能计费的真实请求")
    args = parser.parse_args()
    request = video_request(args.model, args.protocol, args.prompt)
    if not args.submit:
        print(json.dumps(request, ensure_ascii=False, indent=2))
        return
    base_url = os.environ["GLOBALROUTER_BASE_URL"]
    api_key = os.environ["GLOBALROUTER_API_KEY"]
    if args.source_url:
        with httpx.Client(base_url=base_url, headers={"Authorization": "Bearer " + api_key}, timeout=60) as http:
            print("asset_id=" + create_portrait(http, args.source_url, args.asset_type))
    client = GlobalRouter(api_key=api_key, base_url=base_url)
    try:
        task = client.tasks.create(request)
        deadline = time.monotonic() + 600
        while task.status not in {"succeeded", "failed", "canceled", "timeout"} and time.monotonic() < deadline:
            time.sleep(5)
            task = client.tasks.get(task.id)
        print(json.dumps(task.model_dump(mode="json", exclude_none=True), ensure_ascii=False, indent=2))
    finally:
        client.close()


if __name__ == "__main__":
    main()
