"""批量调用 LLM 给电商评论做情感分类，结果写回新的 CSV。

用法（在仓库根目录执行）：
    uv run stage-a-foundation/sentiment_batch.py

第一次运行前：
    uv add openai
    并确认 DEEPSEEK_API_KEY 环境变量已设置（在设置之后打开的窗口里跑）
"""

import csv
import os
import sys
import time
from pathlib import Path

from openai import OpenAI

BASE_DIR = Path(__file__).parent
INPUT_FILE = BASE_DIR / "reviews.csv"
OUTPUT_FILE = BASE_DIR / "reviews_labeled.csv"

MODEL = "deepseek-flash"
LABELS = ("正面", "负面", "中性")
MAX_RETRY = 3

SYSTEM_PROMPT = (
    "你是电商评论情感分类器。"
    "把评论判定为三类之一：正面 / 负面 / 中性。"
    "只输出这一个词，不要解释、不要标点、不要换行。"
)

# deepseek-flash 高峰价：输入 2 元/百万 tokens，输出 8 元/百万
PRICE_IN = 2.0 / 1_000_000
PRICE_OUT = 8.0 / 1_000_000


def make_client() -> OpenAI:
    """从环境变量读 Key。绝不能把 Key 写死在代码里。"""
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        sys.exit(
            "错误：没有读到 DEEPSEEK_API_KEY 环境变量。\n"
            "  1. 确认已经设置过\n"
            "  2. 确认当前窗口是在设置之后打开的（环境变量是进程启动时的快照）"
        )
    return OpenAI(
        api_key=key,
        base_url="https://api.deepseek.com",   # 只改这一行就能换成别家兼容 OpenAI 的服务
        timeout=60,                            # 单次请求最多等 60 秒，防止网络卡死
        max_retries=0,                         # 关掉 SDK 自带重试，统一交给 classify() 处理
    )


def classify(client: OpenAI, text: str) -> tuple[str, int, int]:
    """调用模型分类。返回 (标签, 输入tokens, 输出tokens)。失败会自动重试。"""
    last_err = None
    for attempt in range(1, MAX_RETRY + 1):
        try:
            resp = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": text},
                ],
                # 关闭思考模式：分类任务不需要推理，能省一半以上输出 token
                extra_body={"thinking": {"type": "disabled"}},
                temperature=0,
            )
            raw = (resp.choices[0].message.content or "").strip()
            usage = resp.usage
            for label in LABELS:
                if label in raw:
                    return label, usage.prompt_tokens, usage.completion_tokens
            return "未知", usage.prompt_tokens, usage.completion_tokens
        except Exception as e:  # noqa: BLE001
            last_err = e
            wait = 2 ** attempt
            print(f"    第 {attempt} 次失败：{type(e).__name__}，{wait} 秒后重试")
            time.sleep(wait)
    raise RuntimeError(f"重试 {MAX_RETRY} 次仍失败：{last_err}")


def load_done(path: Path) -> set[str]:
    """读出已经处理过的 review_id（断点续跑用）。"""
    if not path.exists():
        return set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {row["review_id"] for row in csv.DictReader(f) if row.get("review_id")}


def main() -> None:
    client = make_client()

    with INPUT_FILE.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    done = load_done(OUTPUT_FILE)
    pending = [r for r in rows if r["review_id"] not in done]

    print(f"输入文件：{INPUT_FILE.name}   共 {len(rows)} 条")
    if done:
        print(f"已处理 {len(done)} 条，本次只跑剩下 {len(pending)} 条（断点续跑）")
    if not pending:
        print("没有待处理的数据。")
        return

    tokens_in = 0
    tokens_out = 0
    counts = {k: 0 for k in (*LABELS, "未知")}
    failed = 0

    is_new = (not OUTPUT_FILE.exists()) or len(done) == 0
    mode = "w" if is_new else "a"

    with OUTPUT_FILE.open(mode, encoding="utf-8", newline="") as fout:
        writer = csv.writer(fout)
        if is_new:
            writer.writerow(["review_id", "product", "review_text", "sentiment"])

        for i, row in enumerate(pending, 1):
            text = (row["review_text"] or "").strip()
            tag = f"[{i:>2}/{len(pending)}]"

            if not text:
                print(f"{tag} 跳过（评论为空）{row['review_id']}")
                continue

            try:
                label, ti, to = classify(client, text)
            except Exception as e:  # noqa: BLE001
                print(f"{tag} 放弃 {row['review_id']}：{e}")
                failed += 1
                continue

            writer.writerow([row["review_id"], row["product"], text, label])
            fout.flush()  # 立刻落盘：中途崩了也不丢已完成的

            tokens_in += ti
            tokens_out += to
            counts[label] += 1

            short = text if len(text) <= 18 else text[:18] + "…"
            print(f"{tag} {label}  {short}")

    # 补 BOM，让 WPS / Excel 双击打开不乱码
    content = OUTPUT_FILE.read_text(encoding="utf-8")
    OUTPUT_FILE.write_text(content, encoding="utf-8-sig")

    cost = tokens_in * PRICE_IN + tokens_out * PRICE_OUT
    print("\n" + "=" * 52)
    print(f"成功 {len(pending) - failed} 条，失败 {failed} 条")
    print("分类统计：" + "  ".join(f"{k} {v}" for k, v in counts.items() if v))
    print(f"tokens  ：输入 {tokens_in}，输出 {tokens_out}")
    print(f"估算成本：{cost:.6f} 元")
    print(f"结果文件：{OUTPUT_FILE.name}")
    print("=" * 52)


if __name__ == "__main__":
    main()
