"""read_reviews 的测试（pytest）。

【为什么要写这个文件】
  把「read_reviews 应该是什么行为」写成可执行的断言 → 让机器替你检查。
  1) 现在对不对 → 直接验证
  2) 以后改代码 → uv run pytest 立刻知道有没有改坏（回归保护）
  3) 一份「能跑的说明书」：正常 / 边界 / 异常 三类输入 → 各应得到什么

【3 条用例各管什么】
  test_read_reviews_normal           正常：普通 CSV，2 行 → 2 条，字段对得上
  test_read_reviews_bom              边界：带 BOM 的 CSV → 也能读，review_id 不带 BOM 字符
  test_read_reviews_missing_column   异常：缺 review_text 列 → 必须抛 ValidationError

【怎么跑】
  uv run pytest -v
"""

# Path：只在类型注解 tmp_path: Path 里用
from pathlib import Path

# 被测函数。绝对导入：从顶层包名 llm_app 写起
from llm_app.csvio import read_reviews

# pytest.raises(...)：断言「这段代码必须抛异常」
import pytest

# Review(**row) 缺必填字段时抛的异常类
from pydantic import ValidationError


def test_read_reviews_normal(tmp_path: Path) -> None:
    """正常路径：普通 CSV（表头 + 2 行数据）→ 读出来应是 2 条 Review。

    · 函数名 test_ 开头 → pytest 会自动找到并执行
    · tmp_path 参数 → pytest 自动传进来一个全新的临时目录（Path）
    · -> None → 这个测试函数不 return 东西
    直白：pytest，这是第 1 道「正常路径」的题，并给它发了个专属临时文件夹。
    """
    # 用 \n 换行，拼出 CSV 原文：第 1 行是表头，后面 2 行是数据
    # 直白：先想好「一份正常的输入应该长什么样」
    csv_text = "review_id,product,review_text\nR001,手机壳,质量很好\nR002,数据线,坏了\n"

    # pathlib 的 / 是「拼路径」不是除法 → <tmp_path>/reviews.csv
    # 直白：给这份假数据定个临时文件路径
    p = tmp_path / "reviews.csv"

    # write_text：文件不存在就创建并写入；encoding 指定编码（这里是普通 utf-8，无 BOM）
    # 直白：把「想象中的输入」变成真的 CSV 文件
    p.write_text(csv_text, encoding="utf-8")

    # 调被测函数 → 返回 list[Review]，接到 rows 手里
    # 直白：让被测函数读这份文件，结果接在手里
    rows = read_reviews(p)

    # assert：为真才继续；为假 → 这条测试失败
    # 直白：检查「读出来的行数 = 2」
    assert len(rows) == 2

    # rows[0] 是第一条 Review 对象，.review_id 是它的字段
    # 直白：第一条的编号对不对
    assert rows[0].review_id == "R001"

    # 直白：第一条的正文对不对
    assert rows[0].review_text == "质量很好"


def test_read_reviews_bom(tmp_path: Path) -> None:
    """边界情况：带 BOM 的 CSV（WPS / Excel 存的会带）→ 也能正确读。

    BOM = 文件开头 3 个字节 EF BB BF。
    用 encoding="utf-8" 读：它会变成一个看不见的字符 \\ufeff 混进第一列的列名；
    read_reviews 用的是 encoding="utf-8-sig" → 自动跳过 BOM。
    直白：专门测「WPS 存出来的、开头带隐形记号的文件也能读」。
    """
    # 这次 1 行数据就够（够测 BOM 就行）
    # 直白：造一条最简单的输入
    csv_text = "review_id,product,review_text\nR001,手机壳,质量很好\n"

    # 换个文件名，别和 normal 的撞名
    # 直白：给这份「带 BOM 的数据」单独起个文件名
    p = tmp_path / "reviews_bom.csv"

    # ★ 关键：utf-8-sig = UTF-8 + 文件开头写 BOM → 造出「WPS 存的 CSV」
    #   （如果写 encoding="utf-8" 就没 BOM → 这条测试等于没测）
    # 直白：专门造一份「开头带隐形记号」的 CSV
    p.write_text(csv_text, encoding="utf-8-sig")

    # 直白：拿这份 BOM 文件去测
    rows = read_reviews(p)

    # 直白：应该读得出 1 条（不是 0 条）
    assert len(rows) == 1

    # 直白：编号应该是干净的 R001，而不是前面多一个 \ufeff 的字符串
    # （没处理好 BOM 的话，这里会抛 ValidationError 或者不等）
    assert rows[0].review_id == "R001"


def test_read_reviews_missing_column(tmp_path: Path) -> None:
    """异常情况：CSV 少了 review_text 列 → read_reviews 必须抛 ValidationError。

    直白：故意给它一份「缺了必填列」的坏数据，看它是不是按约定报错。
    """
    # 表头只有 2 列 —— 少了 review_text
    # 直白：故意做一份「缺了必填列」的坏 CSV
    csv_text = "review_id,product\nR001,手机壳\n"

    # 直白：给它起名 bad —— 一看就是坏数据
    p = tmp_path / "bad.csv"

    # 直白：把这份坏数据写成文件
    p.write_text(csv_text, encoding="utf-8")

    # with pytest.raises(异常类): 「这个 with 块里必须抛这个异常」
    #   · 抛了 ValidationError → 通过（异常被接住）
    #   · 没抛 → 失败：DID NOT RAISE
    #   · 抛了别的异常 → 也失败
    # 直白：把「它应该抛错」这件事写成断言
    with pytest.raises(ValidationError):
        # 缩进在 with 里面（多 4 格）—— 这一句必须抛错
        # 直白：拿坏数据去调它 —— 就等着它抛 ValidationError
        read_reviews(p)
