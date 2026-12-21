# GlobalRouter Python SDK

Python SDK for GlobalRouter, a multi-tenant AI model aggregation platform with OpenAI-compatible APIs, OpenRouter-style compatibility endpoints, routing, async multimodal tasks, billing, logs, and administration.

```bash
pip install globalrouter
```

```python
import os

from globalrouter import GlobalRouter

with GlobalRouter(api_key=os.environ["GLOBALROUTER_API_KEY"]) as client:
    response = client.chat.send(
        model="qwen3-32b",
        messages=[{"role": "user", "content": "Hello from GlobalRouter"}],
    )
    print(response.choices[0]["message"]["content"])
```

## 动态渠道策略

`chat.send` 接受完整请求字典。可通过现有
`router_metadata.routing_strategy` 字段向服务端提交动态策略 code，不需要新增 SDK 方法。
SDK 不选择 Provider；实际渠道由 GlobalRouter 服务端策略和兜底决定：

```python
with GlobalRouter(api_key=os.environ["GLOBALROUTER_API_KEY"]) as client:
    response = client.chat.send(
        {
            "model": "qwen3-32b",
            "messages": [{"role": "user", "content": "使用已配置渠道"}],
            "router_metadata": {
                "routing_strategy": os.environ["GLOBALROUTER_ROUTING_STRATEGY"],
            },
        }
    )
```

- code 来自管理员配置且对当前租户可见的策略，按去首尾空白后的精确值匹配。
- 来源优先级为 `X-Routing-Strategy` > `X-GlobalRouter-Routing-Strategy` > 请求体 > `router_metadata.routing_strategy` > API Key。已选来源无效时直接报错，不会尝试低优先级来源。
- 所有显式来源都缺失时，先使用当前租户的 `tenant_default` 策略；没有租户默认时使用旧低价兼容路径，不会自动选择其他 active 模型策略。
- API Key 的 `routing_strategy` 可作为请求默认策略，并且可以选择策略字典中当前租户可见的任意 code。
- 策略的租户可见范围由管理员统一配置。不可见 code 与未知 code 行为一致；不可见策略不会出现在 API Key 策略选项中，也不能保存为默认策略。
- 任意选定 code 都必须存在且对当前租户可见。策略主记录存在但当前模型没有该 code 的配置时，无论来源为请求头、请求体、API Key 还是租户默认，所有 code（包括 `price`、`quality` 和自定义 `default`）均回退旧低价兼容路径，不改用低优先级策略，也不继承其他策略的关系或倍率。例如上面的环境变量指定了一个仅配置视频模型的可见策略，聊天请求仍走旧低价路径。
- 删除策略会同时删除其全部模型配置，但保留 API Key 上的 code。之后用同一 code 重建时，旧 Key 会自动按新策略重新执行可见性、模型配置和关系校验；旧模型配置不会恢复。

### Provider 请求兼容

旧调用中的字符串 `provider` 请求字段仍可由 SDK 构造并发送，但 GlobalRouter 会忽略该值。
对象型 `provider` 保留，`provider.provider_id` 与 `provider.options` 参与路由与参数处理；
模型目录查询中的 `provider` 筛选也保持生效。SDK 按原样透传这些字段，不会把
`provider.options` 搬到其他请求字段。请在服务端配置模型、策略和可用渠道；实际执行渠道由
服务端策略与现有兜底规则决定。

跨 SDK/服务端版本重试已有任务时，旧任务保存的请求指纹可能与忽略 Provider 后的新请求不匹配，
服务端会保留原有 `409 TASK_IDEMPOTENCY_CONFLICT`（或 ADL 专属冲突），不会由 SDK 自动换键或重试。
遇到冲突时先查询原任务，不要自动生成新幂等键重提。

## 客户归因元数据

`metadata` 保持开放对象，SDK 将其原样发送给 GlobalRouter，不在客户端转换或剥离归因字段：

```python
with GlobalRouter(api_key=os.environ["GLOBALROUTER_API_KEY"]) as client:
    response = client.chat.send(
        model="qwen3-32b",
        messages=[{"role": "user", "content": "你好"}],
        metadata={
            "customer_user_id": 12345,  # JSON 整数；也可传字符串 "0012345"
            "customer_user": "张三",
            "customer_team": "供应链团队",
            "project_id": "project_1",  # 其他业务 metadata 保持不变
        },
    )
```

- `customer_user_id` 可选，接受 JSON 整数或字符串；服务端将整数转为十进制字符串保存，字符串去除首尾空白后最多 64 个 Unicode 字符，禁止控制字符，空字符串视为未传。布尔值、浮点数、对象和数组由服务端返回 HTTP 400（`ROUTER_INVALID_CUSTOMER_ATTRIBUTION`）。有前导零的 ID 请使用字符串，勿用浮点数表示大整数。
- 旧 `customer_user`、`customer_team` 规则不变：可选字符串，去除首尾空白后最多 32 个 Unicode 字符，禁止控制字符；非空 body metadata 优先于原有 `X-Customer-User`、`X-Customer-Team` 请求头。不传用户 ID 时保持旧行为；标准 `user` 字段不替代客户归因字段。
- `customer_team` 是客户传入的团队名，不是部门，也不是 Portal 的 `teams`。部门由服务端按认证租户查询用户目录：有用户 ID 时只按 ID 查询，未命中不按姓名兜底；没有 ID 时才按 `customer_user` 查询。
- `customer_user_id`、`customer_user`、`customer_team` 三个字段只用于平台归因，**由服务端剥离，不发送给 Provider**；其他业务 metadata 原样保留，仅剥离后为空时移除整个 `metadata`。SDK 本身不能证明 Provider 侧剥离，需由服务端集成测试验证。
- Responses 同样可通过 `client.responses.create(..., metadata={...})` 传递，不改变响应协议。

上线前必须先将只负责新字段剥离和脱敏的保护版本部署到全部服务实例，再开放 `customer_user_id`。不得将新字段发送到仍会转发或公开该字段的旧实例。

## OpenRouter-Compatible Surface

The default high-level resources use GlobalRouter's `/api/v1/*` OpenRouter-compatible facade.

```python
client = GlobalRouter()

chat = client.chat.send(
    models=["qwen3-32b"],
    messages=[{"role": "user", "content": "Use the first available model"}],
)

for chunk in client.chat.stream(
    model="qwen3-32b",
    messages=[{"role": "user", "content": "Stream this"}],
):
    print(chunk.choices)

models = client.models.list()
credits = client.credits.get()
providers = client.providers.list()
```

### Image generation

`client.images` uses the `/api/v1/images` contract. Image-generation parameters are
sent unchanged, including reference images. Legacy `provider` request fields
remain accepted by the SDK for compatibility, but GlobalRouter ignores them and
determines the actual provider server-side.

```python
reference_url = "https://assets.example.test/reference.jpg"

image = client.images.generate(
    model="gpt-image-2",
    prompt="Edit the character outfit while preserving facial features.",
    size="1792x1024",
    input_references=[
        {
            "type": "image_url",
            "image_url": {"url": reference_url},
        }
    ],
)
```

Available OpenRouter-compatible resources:

- `client.chat`
- `client.responses`
- `client.messages`
- `client.embeddings`
- `client.models`
- `client.credits`
- `client.generations`
- `client.keys`
- `client.providers`
- `client.videos`
- `client.images`

## Native GlobalRouter Surface

Native resources use GlobalRouter's `/v1/*` APIs for tasks and resource-specific
multimodal generation.

```python
task = client.tasks.create(
    type="image_generation",
    model="seedream-image",
    input={"prompt": "a calm dashboard"},
)

for event in client.tasks.events(task.id):
    print(event)

image_task = client.images.create_task(
    model="jimeng_t2i_v31",
    prompt="a calm dashboard",
)
image_task = client.images.get_task(image_task.id)

gemini_image = client.images.generate_content(
    "gemini-nano-banana-2.1",
    contents=[
        {
            "role": "user",
            "parts": [{"text": "A lighthouse at sunset"}],
        }
    ],
    generationConfig={
        "responseModalities": ["TEXT", "IMAGE"],
        "imageConfig": {"aspectRatio": "16:9", "imageSize": "2K"},
    },
)
```

Available native resources:

- `client.tasks`
- `client.images`
  - `client.images.generate_content`
  - `await client.images.generate_content_async`
  - `client.images.create_task`
  - `client.images.get_task`
- `client.audio`
  - `client.audio.seed_audio(...)`
  - `await client.audio.seed_audio_async(...)`
- `client.three_d`

`tasks.create`, `tasks.create_batch`, `tasks.retry`, `videos.create`, and
`three_d.generate` are sent once and are never automatically retried by the SDK.
If their outcome is unknown, query the task first; any caller-initiated retry must
reuse the same `idempotency_key` where the API supports it.

## Doubao SeedAudio

```python
response = client.audio.seed_audio(
    {
        "model": "doubao-seed-audio-1-0",
        "text_prompt": "Use @音频1 as a style reference for a calm piano passage",
        "references": [{"audio_url": "https://example.com/reference.mp3"}],
        "audio_config": {"format": "mp3", "enable_subtitle": True},
        "watermark": {"aigc_watermark": False},
    }
)
print(response.url, response.original_duration)
```

`seed_audio` and `seed_audio_async` send `POST /doubao/api/v3/tts/create`.
The request accepts any `Mapping`, so new official SeedAudio fields can be
used without waiting for an SDK release. Configure only the GlobalRouter API
key; do not send a Volcengine `X-Api-Key`. GlobalRouter selects the dedicated
`doubao_audio` provider and its upstream credential on the server, so the SDK
does not send a `provider` field.

## Async

Every resource includes async methods with the `_async` suffix.

```python
from globalrouter import GlobalRouter

async with GlobalRouter() as client:
    response = await client.chat.send_async(
        model="qwen3-32b",
        messages=[{"role": "user", "content": "Hello async"}],
    )
```

## Configuration

```python
client = GlobalRouter(
    api_key="sk-...",
    base_url="https://api.globalrouter.com",
    timeout_seconds=30,
    max_retries=2,
)
```

If `api_key` is omitted, the SDK reads `GLOBALROUTER_API_KEY`.

## Errors

```python
from globalrouter import GlobalRouterError

try:
    client.models.list()
except GlobalRouterError as exc:
    print(exc.status_code, exc.code, exc.error_type, exc.request_id, exc.metadata)
```

The SDK normalizes both GlobalRouter native error envelopes and OpenRouter-compatible error envelopes into `GlobalRouterError`.
For OpenRouter-compatible errors, `exc.metadata` preserves the original `error.metadata` object.

## Webhook Signatures

```python
ok = GlobalRouter.verify_webhook_signature(
    secret="whsec_...",
    payload=b'{"event":"task.succeeded"}',
    signature="t=1778413678,v1=...",
)
```
