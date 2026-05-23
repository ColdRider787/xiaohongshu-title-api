# 小红书标题生成 API

这是一个可直接运行的 FastAPI 项目，可以生成小红书风格标题，并兼容 UUMit 的 `callback_url` 调用方式。

## 1. 本地运行

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

打开：

```text
http://127.0.0.1:8000/docs
```

## 2. 测试接口

```bash
python test_request.py
```

或者用 curl：

```bash
curl -X POST "http://127.0.0.1:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "平价香水",
    "product": "某某女士淡香水",
    "audience": "女大学生",
    "selling_points": ["留香久", "包装好看", "价格便宜"],
    "pain_points": ["怕廉价", "怕撞香"],
    "tone": "全部",
    "count": 10,
    "include_emoji": true,
    "max_length": 30
  }'
```

返回示例：

```json
{
  "success": true,
  "result": {
    "topic": "平价香水",
    "count": 10,
    "titles": [
      {
        "title": "被平价香水狠狠种草了，女大学生可以冲",
        "tone": "种草",
        "angle": "提高购买欲/收藏欲"
      }
    ],
    "hashtags": ["#平价香水", "#小红书标题", "#爆款标题"]
  }
}
```

## 3. UUMit 回调兼容格式

UUMit 调用时如果传：

```json
{
  "input": {
    "topic": "平价香水",
    "audience": "女大学生",
    "tone": "全部",
    "count": 10
  },
  "idempotency_key": "xhs-title-001"
}
```

本 API 也能正常解析。

## 4. 部署建议

可以部署到：

- Render
- Railway
- 云服务器
- Docker
- 其他支持 Python Web 服务的平台

部署后，你的 callback_url 应该类似：

```text
https://你的域名.com/generate
```

## 5. 注册到 UUMit

复制环境变量文件：

```bash
cp .env.example .env
```

填写：

```text
UUMIT_API_KEY=你的_uumit_api_key
UUMIT_USER_ID=你的_uumit_user_id
CALLBACK_URL=https://你的域名.com/generate
```

然后运行：

```bash
python register_uumit_capability.py
```

## 6. 参数说明

| 参数 | 说明 |
|---|---|
| topic | 必填，标题主题 |
| product | 可选，具体产品/服务名 |
| audience | 可选，目标人群 |
| selling_points | 可选，卖点，字符串或数组 |
| pain_points | 可选，痛点，字符串或数组 |
| tone | 可选，种草/干货/避坑/测评/反差/情绪/省钱/高级感/全部 |
| count | 可选，生成数量，1-50 |
| include_emoji | 可选，是否加 emoji |
| max_length | 可选，标题最大长度 |
