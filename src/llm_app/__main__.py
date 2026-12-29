"""包入口：串联 client / sentiment / csvio，跑完整流程。

用法：
    uv run python -m llm_app                    # 用默认路径跑全部
    uv run python -m llm_app --limit 5          # 只跑前 5 条（省钱试水）
    uv run python -m llm_app -i 数据.csv -o 结果.csv
"""

import argparse
import sys
from pathlib import Path

from .client import make_client
from .csvio import finish_with_bom, load_done, open_writer, read_reviews
from .sentiment import LABELS, classify
from .errors import LLMError,AuthError,InsufficientBalanceError,RateLimitError,NetworkError
import logging


logger = logging.getLogger(__name__)

# __file__ = .../src/llm_app/__main__.py
# parents[0]=llm_app  parents[1]=src  parents[2]=仓库根
REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = REPO_ROOT / "data" / "input" / "reviews.csv"
DEFAULT_OUTPUT = REPO_ROOT / "data" / "output" / "reviews_labeled.csv"

# deepseek-flash 高峰价：输入 2 元/百万 tokens，输出 8 元/百万
PRICE_IN = 2.0 / 1_000_000
PRICE_OUT = 8.0 / 1_000_000

def setup_logging() -> None:
    fmt = logging.Formatter("%(asctime)s %(levelname)-8s %(name)s: %(message)s", "%H:%M:%S")

    screen = logging.StreamHandler()
    screen.setFormatter(fmt)

    log_dir = REPO_ROOT / "logs"
    log_dir.mkdir(exist_ok=True)
    fh = logging.FileHandler(log_dir / "llm_app.log", encoding="utf-8")
    fh.setFormatter(fmt)

    logging.basicConfig(level=logging.INFO, handlers=[screen, fh])
    logging.getLogger("httpx2").setLevel(logging.WARNING)




def parse_args(argv: list[str] | None=None) -> argparse.Namespace:
    """解析命令行参数。不传 argv 时读 sys.argv（方便测试）。"""
    p = argparse.ArgumentParser(
        prog="llm-app",
        description="批量给电商评论做情感分类（正面 / 负面 / 中性）",
    )
    p.add_argument("-i", "--input", type=Path, default=DEFAULT_INPUT, help="输入 CSV 路径")
    p.add_argument("-o", "--output", type=Path, default=DEFAULT_OUTPUT, help="输出 CSV 路径")
    p.add_argument("--limit", type=int, default=0, metavar="N", help="只处理前 N 条，0 表示全部")
    p.add_argument("--dry-run",action="store_true",help="只统计条数，不实际调用 API")
    return p.parse_args(argv)


def main(argv: list[str] | None=None) -> int:
    setup_logging()
    args = parse_args(argv)

    if not args.input.exists():
        logger.error("错误：输入文件不存在：%s",args.input)
        return 1

    
    rows = read_reviews(args.input)
    done = load_done(args.output)
    pending = [r for r in rows if r.review_id not in done]

    logger.info("输入文件：%s  共 %d 条",args.input.name,len(rows))
    if done:
        logger.info("已处理 %d 条，本次只跑剩下 %d 条（断点续跑）",len(done),len(pending))
    if args.limit > 0:
        pending = pending[: args.limit]
        logger.info("--limit 生效：本次只处理 %d 条",len(pending))
    if not pending:
        logger.info("没有待处理的数据。")
        return 0
    if args.dry_run:
        logger.info("将处理 %s 条（dry-run，不实际调用 API）",len(pending))
        return 0

    client = make_client()

    tokens_in = 0
    tokens_out = 0
    counts = {k: 0 for k in (*LABELS, "未知")}
    failed = 0

    f, writer = open_writer(args.output)
    stopped = False
    try:
        for i, row in enumerate(pending, 1):
            text = row.review_text.strip()
            tag = f"[{i:>2}/{len(pending)}]"

            if not text:
                logger.warning("%s 跳过（评论为空）%s",tag,row.review_id)
                continue

            try:
                label, ti, to = classify(client, text)
            except AuthError as e:
                logger.error("%s 认证失败，停止整批： %s",tag,e)
                stopped = True
                break
            except InsufficientBalanceError as e:
                logger.error("%s 余额不足，停止整批： %s",tag,e)
                stopped = True
                break
            except (NetworkError,RateLimitError) as e:
                logger.error("%s 网络或限流失败，停止整批：%s",tag,e)
                stopped = True
                break
            except LLMError as e:  # noqa: BLE001
                logger.error("%s 放弃 %s：%s", tag, row.review_id, e)
                failed += 1
                continue

            writer.writerow([row.review_id, row.product, text, label])
            f.flush()  # 立刻落盘：中途崩了也不丢已完成的

            tokens_in += ti
            tokens_out += to
            counts[label] += 1

            short = text if len(text) <= 18 else text[:18] + "…"
            logger.info("%s %s %s", tag, label, short)
    finally:
        f.close()

    finish_with_bom(args.output)

    cost = tokens_in * PRICE_IN + tokens_out * PRICE_OUT
    logger.info("="*52)
    logger.info("成功 %d 条，失败 %d 条",sum(counts.values()),failed)
    logger.info("分类统计：" + "  ".join(f"{k} {v}" for k, v in counts.items() if v))
    logger.info("tokens  ：输入 %d，输出 %d",tokens_in,tokens_out)
    logger.info("估算成本：%.6f 元",cost)
    logger.info("结果文件：%s",args.output)
    logger.info("="*52)
    return 1 if stopped else 0


if __name__ == "__main__":
    sys.exit(main())
