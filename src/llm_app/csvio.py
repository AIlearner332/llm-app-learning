"""CSV 读写：读输入、断点续跑、增量写入、补 BOM。

这个模块只管「文件怎么进怎么出」，不碰任何 LLM 逻辑。
所有函数都接收 Path，不依赖当前工作目录。
"""

import csv
from pathlib import Path
from typing import TextIO,Any
from .models import Review,LabeledReview

OUTPUT_COLUMNS = ["review_id", "product", "review_text", "sentiment"]


def read_reviews(path: Path) -> list[Review]:
    """读输入 CSV。

    encoding="utf-8-sig" 会自动去掉 Excel / WPS 写入的 BOM，
    否则第一列列名会变成 \ufeffreview_id，后面所有取值都错位。
    """
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [Review(**row) for row in csv.DictReader(f)]


def load_done(path: Path) -> set[str]:
    """读出已处理过的 review_id（断点续跑用）。

    返回 set 而不是 list：判断 "in" 是 O(1)，几千条也不会变慢。
    """
    if not path.exists():
        return set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {LabeledReview(**row).review_id for row in csv.DictReader(f)}


def open_writer(path: Path) -> tuple[TextIO,Any]:
    """以追加模式打开输出文件，返回 (文件对象, 写入器)。

    文件不存在时会自动写表头。用完必须 close（调用方用 try/finally 保证）。
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    f = path.open("a", encoding="utf-8", newline="")
    writer = csv.writer(f)
    if is_new:
        writer.writerow(OUTPUT_COLUMNS)
    return f, writer


def finish_with_bom(path: Path) -> None:
    """最后补 BOM，让 WPS / Excel 双击打开不乱码。

    Python 默认写 UTF-8 无 BOM，Excel 识别不出来会显示乱码。
    这里读出来再以 utf-8-sig 写回去，文件开头就多了 EF BB BF 三个字节。
    """
    if not path.exists():
        return
    content = path.read_text(encoding="utf-8-sig")
    path.write_text(content, encoding="utf-8-sig")
