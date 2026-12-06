"""ADL H3：显式提交，使用同一幂等键恢复请求；默认只展示参数。"""

import argparse
import asyncio
import json
import os
import time

from globalrouter import GlobalRouter


def request_body() -> dict:
    return {
        "model": "MiniMax-H3", "prompt": "黄昏海边，镜头缓缓推进",
        "duration": 3, "resolution": "768p", "aspect_ratio": "16:9",
        "generate_audio": True,
        "provider": {"provider_id": "adl", "options": {"adl": {
            "workflow_id": "minimax_h3_lightx2v_no_pic",
        }}},
    }


def run(key: str) -> None:
    with GlobalRouter(api_key=os.environ["GLOBALROUTER_API_KEY"]) as client:
        job = client.videos.create(request_body(), idempotency_key=key)
        while job.status in {"pending", "in_progress"}:
            time.sleep(5)
            job = client.videos.get(job.id)
        print(job.model_dump_json())
        if job.status == "completed":
            print(f"内容入口：/api/v1/videos/{job.id}/content")


async def run_async(key: str) -> None:
    async with GlobalRouter(api_key=os.environ["GLOBALROUTER_API_KEY"]) as client:
        job = await client.videos.create_async(request_body(), idempotency_key=key)
        while job.status in {"pending", "in_progress"}:
            await asyncio.sleep(5)
            job = await client.videos.get_async(job.id)
        print(job.model_dump_json())
        if job.status == "completed":
            print(f"内容入口：/api/v1/videos/{job.id}/content")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--submit", action="store_true")
    parser.add_argument("--async", dest="asynchronous", action="store_true")
    parser.add_argument("--idempotency-key")
    args = parser.parse_args()
    if not args.submit:
        print(json.dumps(request_body(), ensure_ascii=False, indent=2))
        return
    if not args.idempotency_key:
        parser.error("提交时必须提供稳定的 --idempotency-key")
    if args.asynchronous:
        asyncio.run(run_async(args.idempotency_key))
        return
    run(args.idempotency_key)


if __name__ == "__main__":
    main()
