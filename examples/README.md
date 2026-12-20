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
python examples/estimate_video_price.py
```

## Files

- `create_chat_completion.py` -> `POST /api/v1/chat/completions`, via `client.chat.send(...)`.
- `create_images.py` -> `POST /api/v1/images`, via `client.images.generate(...)`.
- `create_image_task.py` -> `POST /api/v1/image-tasks`, via `client.images.create_task(...)`.
- `generate_gemini_image.py` -> `POST /v1beta/models/{model}:generateContent`, via `client.images.generate_content(...)`.
- `create_video.py` -> `POST /api/v1/videos`, via `client.videos.create(...)`.
- `create_seed_audio.py` -> `POST /doubao/api/v3/tts/create`, via `client.audio.seed_audio(...)`.
- `estimate_video_price.py` -> `POST /api/v1/videos/price-estimate`, via `client.videos.estimate_price(...)`.

视频预估示例需要 `GLOBALROUTER_API_KEY`。不设 `GLOBALROUTER_VIDEO_MODEL` 和
`GLOBALROUTER_VIDEO_RESOLUTION` 时查询所有可访问视频模型；仅设模型时查询该模型的全部
已配置分辨率。分辨率不能单独设置。可选通过 `GLOBALROUTER_ROUTING_STRATEGY` 指定策略。
`data` 始终是数组，每条包含每秒刊例价和路由折后价（字符串）。预估不创建任务、不调用
供应商，也不锁定后续生成价格。

SeedAudio provider selection is server-side: the SDK sends only the
GlobalRouter Bearer key and official request fields, while GlobalRouter routes
the request through its dedicated `doubao_audio` provider.

The examples intentionally include only the public `/api/v1` request shapes shown in the GlobalRouter docs.

## 光环国内视频与 URL 素材

`ghyz_cn_video.py` 复用 `client.tasks.create/get`，通过 httpx 调用现有素材 API。入口模型必须由管理员配置；协议参数应与该模型关系一致。
请求不指定 Provider；请先确认服务端已有策略或兜底配置可执行该模型和协议。素材创建也使用服务端配置，不由示例指定 Provider。

```bash
python examples/ghyz_cn_video.py --model YOUR_CONFIGURED_MODEL --protocol Seedance
```

默认只打印请求。设置既有 `GLOBALROUTER_BASE_URL`、`GLOBALROUTER_API_KEY` 后，增加 `--submit` 才发起真实付费请求。可增加 `--source-url` 和 `--asset-type image|video|audio` 创建虚拟人像 URL 素材。示例输出素材 ID；素材引用应通过平台返回的本地 `asset_uri`，并等待素材达到 active 状态，只用于同一凭据的 Seedance 关系。示例不会自动删除真实创建的资源。


### ADL H3

默认仅展示请求；人工确认费用后执行 `python examples/adl_h3.py --submit --idempotency-key <稳定请求键>`。使用管理员已配置且可执行的 `MiniMax-H3` 模型；请求不指定 Provider 或工作流，实际渠道及可用工作流由服务端策略和配置决定。各工作流的素材、duration 和 resolution 以服务端元数据为准。Python 示例同时提供同步和异步路径（`--async`）。

仅通过 `/api/v1/videos` 创建和查询，content 入口为 `/api/v1/videos/{id}/content`；不支持 Seedance、原生 H3 和 generic task 创建或重试。按预扣时刻（北京时间时段）的冻结规则及请求 duration 计费；待对账时 `usage.cost` 为 null。收费 POST 不自动重试，网络结果未知时先用原幂等键确认任务，不更换键重复生成。
