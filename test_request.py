import httpx

url = "http://127.0.0.1:8000/generate"

payload = {
    "topic": "平价香水",
    "product": "某某女士淡香水",
    "audience": "女大学生",
    "selling_points": ["留香久", "包装好看", "价格便宜"],
    "pain_points": ["怕廉价", "怕撞香"],
    "tone": "全部",
    "count": 12,
    "include_emoji": True,
    "max_length": 30
}

resp = httpx.post(url, json=payload, timeout=15)
print(resp.status_code)
print(resp.json())
