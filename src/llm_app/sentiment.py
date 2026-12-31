"""情感分类：prompt 与结果解析。

这个模块只管「说什么」，不管「怎么连」——连接的事交给 client。
"""

from .client import call_with_retry
from openai import OpenAI
from .config import MODEL

LABELS = ("正面", "负面", "中性")

# prompt 设计的四个要点，每一句都在堵一个口子：
#   ① 设定角色          —— 进入分类模式，不写分析报告
#   ② 封闭输出集合      —— 杜绝「比较正面」「褒贬不一」
#   ③ 边界规则          —— 只评价物流/客服的判中性（v1 没有这条，是碰巧判对）
#   ④ 反例排除          —— 不要解释、不要标点、不要换行
SYSTEM_PROMPT = (
    "你是电商评论情感分类器。"
    "把评论判定为三类之一：正面 / 负面 / 中性。"
    "判定依据是【对商品本身的评价】；只评价物流、客服或包装的，判中性。"
    "\n示例："
    "\n评论：手机壳质量很好，手感细腻 → 正面"
    "\n评论：还没用，先给个好评物流很快 → 中性"
    "只输出这一个词，不要解释、不要标点、不要换行。"
)


def classify(client: OpenAI, text: str) -> tuple[str, int, int]:
    """给一条评论分类。

    返回 (标签, 输入tokens, 输出tokens)。
    标签一定在 LABELS + "未知" 里，调用方不用再清洗。
    """
    resp = call_with_retry(
        client,
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        extra_body={"thinking": {"type": "disabled"}},  # 分类任务不需要推理
        temperature=0,  # 稳定输出
    )

    usage = resp.usage
    assert usage is not None,"API 响应里缺少 usage 字段"
    raw = (resp.choices[0].message.content or "").strip()
    for label in LABELS:
        if label in raw:
            return label, usage.prompt_tokens, usage.completion_tokens
    return "未知", usage.prompt_tokens, usage.completion_tokens
