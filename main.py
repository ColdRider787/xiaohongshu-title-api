from typing import Any, Dict, List, Optional, Union
import hashlib
import random
import re

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


APP_VERSION = "1.0.0"

app = FastAPI(
    title="Xiaohongshu Title Generator API",
    description="一个可直接部署、可接入 UUMit callback_url 的小红书标题生成 API。",
    version=APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TitleRequest(BaseModel):
    topic: str = Field(..., description="主题，例如：平价香水、iPhone手机壳、成都火锅店")
    product: Optional[str] = Field(None, description="具体产品名/服务名，可为空")
    audience: Optional[str] = Field("普通女生/大学生/上班族", description="目标人群")
    selling_points: Optional[Union[str, List[str]]] = Field(
        None, description="卖点，支持字符串或数组，例如：留香久、包装好看、价格便宜"
    )
    pain_points: Optional[Union[str, List[str]]] = Field(
        None, description="痛点，支持字符串或数组，例如：不知道怎么选、怕踩雷、预算有限"
    )
    tone: Optional[str] = Field(
        "种草",
        description="标题风格：种草/干货/避坑/测评/反差/情绪/省钱/高级感/全部",
    )
    count: Optional[int] = Field(10, ge=1, le=50, description="生成标题数量，1-50")
    include_emoji: Optional[bool] = Field(True, description="是否加 emoji")
    max_length: Optional[int] = Field(28, ge=10, le=60, description="单个标题最大长度")


def split_to_list(value: Optional[Union[str, List[str]]]) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    parts = re.split(r"[，,、；;\n]+", str(value))
    return [p.strip() for p in parts if p.strip()]


def stable_seed(payload: Dict[str, Any]) -> int:
    text = str(sorted(payload.items()))
    digest = hashlib.md5(text.encode("utf-8")).hexdigest()
    return int(digest[:8], 16)


def pick(items: List[str], fallback: str, rng: random.Random) -> str:
    valid = [x for x in items if x]
    return rng.choice(valid) if valid else fallback


def clean_title(title: str, max_length: int) -> str:
    title = re.sub(r"\s+", "", title)
    title = title.replace("！！", "！").replace("？？", "？")
    if len(title) > max_length:
        # 尽量保留标题冲击力，不硬切到奇怪的位置
        title = title[: max_length - 1].rstrip("，,、：:") + "…"
    return title


def emoji_for_tone(tone: str, rng: random.Random) -> str:
    mapping = {
        "种草": ["✨", "🥹", "🔥", "💗", "🫶"],
        "干货": ["📌", "📝", "✅", "💡", "⚡"],
        "避坑": ["⚠️", "❌", "😭", "🧐", "🚫"],
        "测评": ["👀", "🔍", "🧪", "✅", "📦"],
        "反差": ["😳", "🤯", "救命", "狠狠爱了", "真香"],
        "情绪": ["🥲", "😭", "谁懂", "🫶", "💗"],
        "省钱": ["💰", "🧾", "薅到", "真省", "✅"],
        "高级感": ["🖤", "✨", "氛围感", "高级", "质感"],
    }
    pool = mapping.get(tone, ["✨", "📌", "🔥", "✅"])
    return rng.choice(pool)


TEMPLATES: Dict[str, List[str]] = {
    "种草": [
        "{topic}真的有点东西！{point}太戳我了",
        "被{topic}狠狠种草了，{audience}可以冲",
        "{product}用完才懂，{point}不是吹的",
        "这届{audience}真的需要一个{topic}",
        "{topic}我愿称之为近期快乐源泉",
        "别问了，{topic}真的越用越喜欢",
    ],
    "干货": [
        "{audience}选{topic}前先看这篇",
        "{topic}怎么选？记住这{num}点就够了",
        "关于{topic}，我整理了超实用攻略",
        "新手买{topic}，先搞懂{point}",
        "{topic}入门不踩雷，看这一篇就行",
        "{audience}必看：{topic}真实选择指南",
    ],
    "避坑": [
        "买{topic}前一定要避开这个坑",
        "{topic}别乱买！先看完这{num}点",
        "{audience}买{topic}，最怕的就是{pain}",
        "我踩过的{topic}坑，劝你别再踩",
        "{topic}看着简单，其实很容易翻车",
        "别被{topic}表面骗了，关键看{point}",
    ],
    "测评": [
        "{topic}到底值不值？真实测评来了",
        "{product}真实体验：优缺点都说清楚",
        "{topic}用了{num}天，我的感受很真实",
        "不吹不黑，{topic}到底适不适合{audience}",
        "{topic}开箱测评，和想象中不太一样",
        "{topic}实测后，我只想说这几点",
    ],
    "反差": [
        "我以为{topic}很普通，结果真香了",
        "{topic}不是智商税，关键看你会不会选",
        "谁懂啊，{topic}居然这么好用",
        "本来没抱期待，结果被{topic}惊到",
        "{topic}看着平平无奇，实际很上头",
        "低估{topic}了，用完直接改观",
    ],
    "情绪": [
        "{audience}真的会懂，{topic}太治愈了",
        "谁懂啊，{topic}把生活幸福感拉满",
        "最近靠{topic}续命，真的很舒服",
        "{topic}给我的情绪价值太足了",
        "累的时候就想拥有一个{topic}",
        "{topic}不是必需品，但真的很快乐",
    ],
    "省钱": [
        "{topic}平替怎么选？这几个很能打",
        "预算有限也能买到好用的{topic}",
        "{audience}省钱买{topic}，看这篇就够",
        "{topic}不用买贵的，关键看{point}",
        "花小钱买到好{topic}，真的香",
        "{topic}省钱攻略，别再乱花钱了",
    ],
    "高级感": [
        "{topic}高级感拿捏住了，质感很在线",
        "{product}真的很有氛围感，越看越喜欢",
        "{topic}这样选，普通人也能很精致",
        "{topic}不浮夸，但质感真的在线",
        "{audience}提升精致感，可以试试{topic}",
        "{topic}低调但很加分，细节控会爱",
    ],
}


def build_titles(req: TitleRequest) -> List[Dict[str, str]]:
    data = req.model_dump()
    rng = random.Random(stable_seed(data))

    topic = req.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="topic 不能为空")

    product = (req.product or topic).strip()
    audience = (req.audience or "普通人").strip()
    selling_points = split_to_list(req.selling_points)
    pain_points = split_to_list(req.pain_points)

    point = pick(selling_points, "好看又实用", rng)
    pain = pick(pain_points, "怕踩雷", rng)

    tone = (req.tone or "种草").strip()
    tones = list(TEMPLATES.keys()) if tone in ["全部", "all", "ALL"] else [tone]
    if tone not in TEMPLATES and tone not in ["全部", "all", "ALL"]:
        tones = ["种草", "干货", "测评"]

    candidates: List[Dict[str, str]] = []
    used = set()

    for i in range(200):
        if len(candidates) >= (req.count or 10):
            break

        current_tone = rng.choice(tones)
        template = rng.choice(TEMPLATES[current_tone])
        num = str(rng.choice([3, 5, 7, 9]))

        raw = template.format(
            topic=topic,
            product=product,
            audience=audience,
            point=point,
            pain=pain,
            num=num,
        )

        if req.include_emoji:
            if rng.random() < 0.45:
                raw = f"{emoji_for_tone(current_tone, rng)}{raw}"
            elif rng.random() < 0.35:
                raw = f"{raw}{emoji_for_tone(current_tone, rng)}"

        title = clean_title(raw, req.max_length or 28)

        if title in used:
            # 换一个卖点/痛点再试
            point = pick(selling_points, "好看又实用", rng)
            pain = pick(pain_points, "怕踩雷", rng)
            continue

        used.add(title)
        candidates.append(
            {
                "title": title,
                "tone": current_tone,
                "angle": angle_for_tone(current_tone),
            }
        )

    return candidates


def angle_for_tone(tone: str) -> str:
    angles = {
        "种草": "提高购买欲/收藏欲",
        "干货": "提供信息差和方法论",
        "避坑": "制造风险提醒，提升点击",
        "测评": "强调真实体验和可信度",
        "反差": "用前后反差制造好奇",
        "情绪": "提供共鸣和情绪价值",
        "省钱": "突出低预算、高性价比",
        "高级感": "突出质感、审美和氛围",
    }
    return angles.get(tone, "综合种草角度")


@app.get("/")
def root() -> Dict[str, Any]:
    return {
        "name": "Xiaohongshu Title Generator API",
        "version": APP_VERSION,
        "routes": ["/health", "/generate"],
        "example": {
            "topic": "平价香水",
            "audience": "女大学生",
            "selling_points": ["留香久", "包装好看", "价格便宜"],
            "pain_points": ["怕廉价", "怕撞香"],
            "tone": "全部",
            "count": 10,
        },
    }


@app.get("/health")
def health() -> Dict[str, Any]:
    return {"ok": True, "version": APP_VERSION}


@app.post("/generate")
async def generate(request: Request) -> Dict[str, Any]:
    """
    支持两种请求格式：

    1. 普通调用：
    {
      "topic": "平价香水",
      "audience": "女大学生",
      "tone": "全部",
      "count": 10
    }

    2. UUMit 回调兼容：
    {
      "input": {
        "topic": "平价香水",
        "audience": "女大学生",
        "tone": "全部",
        "count": 10
      },
      "idempotency_key": "xhs-001"
    }
    """
    payload = await request.json()

    # 兼容 UUMit invoke 传过来的 input 包装
    input_data = payload.get("input", payload) if isinstance(payload, dict) else payload

    try:
        req = TitleRequest(**input_data)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"参数错误：{exc}")

    titles = build_titles(req)

    return {
        "success": True,
        "result": {
            "topic": req.topic,
            "count": len(titles),
            "titles": titles,
            "hashtags": build_hashtags(req),
            "usage_tip": "建议选 1 个情绪型标题 + 1 个干货型标题做 A/B 测试。",
        },
    }


def build_hashtags(req: TitleRequest) -> List[str]:
    topic = re.sub(r"\s+", "", req.topic)
    audience = re.sub(r"\s+", "", req.audience or "")
    tags = [
        f"#{topic}",
        "#小红书标题",
        "#爆款标题",
        "#种草文案",
    ]
    if audience:
        tags.append(f"#{audience}")
    if req.tone and req.tone not in ["全部", "all", "ALL"]:
        tags.append(f"#{req.tone}")
    return tags[:8]
