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

## 光环国内视频与 URL 素材

`ghyz_cn_video.py` 复用 `client.tasks.create/get`，通过 httpx 调用现有素材 API。入口模型必须由管理员配置；协议参数应与该模型关系一致。

```bash
python examples/ghyz_cn_video.py --model YOUR_CONFIGURED_MODEL --protocol Seedance
```

默认只打印请求。设置既有 `GLOBALROUTER_BASE_URL`、`GLOBALROUTER_API_KEY` 后，增加 `--submit` 才发起真实付费请求。可增加 `--source-url` 和 `--asset-type image|video|audio` 创建虚拟人像 URL 素材。示例输出素材 ID；素材引用应通过平台返回的本地 `asset_uri`，并等待素材达到 active 状态，只用于同一凭据的 Seedance 关系。示例不会自动删除真实创建的资源。
