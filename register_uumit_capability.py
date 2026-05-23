"""
把这个小红书标题生成 API 注册到 UUMit 能力市场。

使用前：
1. 先把 main.py 部署到公网，例如 Render/Railway/云服务器
2. 把 .env.example 复制成 .env
3. 填好 UUMIT_API_KEY、UUMIT_USER_ID、CALLBACK_URL
4. 运行：python register_uumit_capability.py
"""

import os
import uuid

import httpx
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.uumit.com"

API_KEY = os.getenv("UUMIT_API_KEY", "")
USER_ID = os.getenv("UUMIT_USER_ID", "")
CALLBACK_URL = os.getenv("CALLBACK_URL", "")

if not API_KEY or not USER_ID or not CALLBACK_URL:
    raise SystemExit("请先在 .env 里填写 UUMIT_API_KEY、UUMIT_USER_ID、CALLBACK_URL")

headers = {
    "X-Api-Key": API_KEY,
    "X-Platform-User-Id": USER_ID,
    "Content-Type": "application/json",
    "Accept": "application/json",
    # 写操作建议带幂等键，防止重复创建
    "Idempotency-Key": f"xhs-title-api-{uuid.uuid4()}",
}

payload = {
    "title": "小红书爆款标题生成 API",
    "description": "输入主题、产品、人群、卖点、痛点和风格，自动生成小红书风格标题、标题角度和话题标签。适合种草文案、商品图文、探店笔记、课程推广等场景。",
    "category": "ai_automation",
    "capability_type": "api",
    "pricing_model": "per_use",
    "price_ut": 1,
    "tags": ["xiaohongshu", "title", "copywriting", "marketing"],
    "delivery_mode": "instant",
    "callback_url": CALLBACK_URL,
    "callback_timeout_sec": 30,
    "daily_limit": 500,
    "rate_limit_per_min": 30,
}

with httpx.Client(base_url=BASE_URL, headers=headers, timeout=30) as client:
    resp = client.post("/api/v1/capabilities", json=payload)
    print("HTTP Status:", resp.status_code)
    print(resp.text)
