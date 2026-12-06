# GlobalRouter Python SDK examples

These examples follow the public GlobalRouter docs at:

```text
https://test-global-router.xiaoniuds.com/zh-CN/docs
```

They use `httpx.MockTransport` by default, so running them prints the SDK request and a mock response without calling GlobalRouter.

Run from `gr_sdk_demo/py_sdk`:

```bash
python examples/create_chat_completion.py
python examples/create_images.py
python examples/create_image_task.py
python examples/generate_gemini_image.py
python examples/create_video.py
python examples/create_seed_audio.py
```

## Files

- `create_chat_completion.py` -> `POST /api/v1/chat/completions`, via `client.chat.send(...)`.
- `create_images.py` -> `POST /api/v1/images`, via `client.images.generate(...)`.
- `create_image_task.py` -> `POST /api/v1/image-tasks`, via `client.images.create_task(...)`.
- `generate_gemini_image.py` -> `POST /v1beta/models/{model}:generateContent`, via `client.images.generate_content(...)`.
- `create_video.py` -> `POST /api/v1/videos`, via `client.videos.create(...)`.
- `create_seed_audio.py` -> `POST /doubao/api/v3/tts/create`, via `client.audio.seed_audio(...)`.

SeedAudio provider selection is server-side: the SDK sends only the
GlobalRouter Bearer key and official request fields, while GlobalRouter routes
the request through its dedicated `doubao_audio` provider.

The examples intentionally include only the public `/api/v1` request shapes shown in the GlobalRouter docs.


### ADL H3

默认仅展示请求；人工确认费用后执行 `python examples/adl_h3.py --submit --idempotency-key <稳定请求键>`。选择 `MiniMax-H3`、provider `adl`，并在 `provider.options.adl.workflow_id` 指定工作流。各工作流的素材、duration 和 resolution 以服务端元数据为准。Python 示例同时提供同步和异步路径（`--async`）。

仅通过 `/api/v1/videos` 创建和查询，content 入口为 `/api/v1/videos/{id}/content`；不支持 Seedance、原生 H3 和 generic task 创建或重试。按预扣时刻（北京时间时段）的冻结规则及请求 duration 计费；待对账时 `usage.cost` 为 null。收费 POST 不自动重试，网络结果未知时先用原幂等键确认任务，不更换键重复生成。
