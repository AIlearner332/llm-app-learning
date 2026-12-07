"""llm_app —— 电商评论情感分类流水线。

模块划分（职责单一，互不依赖业务细节）：
    client    —— LLM 客户端创建 + 带重试的调用
    sentiment —— 情感分类的 prompt 与结果解析
    csvio     —— CSV 读写（含 BOM 处理、断点续跑）

用法：
    uv run python -m llm_app
    uv run python -m llm_app --input data/input/reviews.csv --limit 5
"""

__version__ = "0.1.0"
