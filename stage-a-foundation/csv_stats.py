"""统计跨境电商订单数据。

用法（在仓库根目录）：
    uv run stage-a-foundation/csv_stats.py

或用 Python 直接跑：
    python stage-a-foundation/csv_stats.py
"""

import csv
from collections import Counter, defaultdict
from pathlib import Path

# __file__ 是「本脚本的路径」，with_name 换成同目录下的 orders.csv
# 这样无论从哪个目录运行都能找到数据
DATA_FILE = Path(__file__).with_name("orders.csv")


def load_orders(path: Path) -> list[dict]:
    """读取 CSV，返回「字典组成的列表」，每个字典是一行。

    encoding="utf-8-sig"：自动去掉 Excel/WPS 写入的 BOM，否则第一列列名会带隐藏字符
    newline=""：交给 csv 模块自己处理换行，避免 Windows 下多出空行
    """
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    orders = load_orders(DATA_FILE)

    print("=" * 56)
    print(f"数据文件：{DATA_FILE.name}")
    print(f"订单总数：{len(orders)} 行")
    print(f"字段数量：{len(orders[0])} 个")
    print(f"字段列表：{', '.join(orders[0].keys())}")
    print("=" * 56)

    # ---------- 1. 缺失值检查 ----------
    print("\n【1】缺失值检查")
    has_missing = False
    for col in orders[0].keys():
        missing = sum(1 for o in orders if not o[col].strip())
        if missing:
            print(f"    {col:<14} 缺失 {missing} 个")
            has_missing = True
    if not has_missing:
        print("    所有字段完整")

    # ---------- 2. 销售额概览 ----------
    total = sum(float(o["total_amount"]) for o in orders)
    print("\n【2】销售额概览")
    print(f"    总销售额  ：{total:>12,.2f}")
    print(f"    平均客单价：{total / len(orders):>12,.2f}")

    # ---------- 3. 按国家统计 ----------
    amount_by_country = defaultdict(float)
    count_by_country = Counter()
    for o in orders:
        country = o["country"].strip() or "（缺失）"
        amount_by_country[country] += float(o["total_amount"])
        count_by_country[country] += 1

    print("\n【3】按国家统计（按销售额降序）")
    print(f"    {'国家':<10}{'订单数':>8}{'销售额':>14}")
    for country, amount in sorted(amount_by_country.items(), key=lambda kv: -kv[1]):
        print(f"    {country:<10}{count_by_country[country]:>8}{amount:>14,.2f}")

    # ---------- 4. 按品类统计 ----------
    amount_by_cat = defaultdict(float)
    for o in orders:
        amount_by_cat[o["category"]] += float(o["total_amount"])

    print("\n【4】按品类统计（含占比）")
    print(f"    {'品类':<10}{'销售额':>14}{'占比':>9}")
    for cat, amount in sorted(amount_by_cat.items(), key=lambda kv: -kv[1]):
        print(f"    {cat:<10}{amount:>14,.2f}{amount / total:>9.1%}")

    # ---------- 5. 销售额 Top 5 订单 ----------
    top5 = sorted(orders, key=lambda o: -float(o["total_amount"]))[:5]
    print("\n【5】销售额 Top 5 订单")
    print(f"    {'订单号':<10}{'品类':<10}{'国家':<8}{'金额':>10}")
    for o in top5:
        country = o["country"] or "（缺失）"
        print(f"    {o['order_id']:<10}{o['category']:<10}{country:<8}"
              f"{float(o['total_amount']):>10,.2f}")

    print("\n完成。")


if __name__ == "__main__":
    main()
