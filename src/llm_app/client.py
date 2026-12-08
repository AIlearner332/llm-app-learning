"""LLM 客户端：创建连接 + 带重试的调用。

这个模块只管「怎么跟模型说话」，不管「说什么」。
"""

import os
import sys
import time

from openai import OpenAI
from typing import Any,cast
from openai.types.chat import ChatCompletion

DEFAULT_TIMEOUT = 60
MAX_RETRY = 3


def make_client() -> OpenAI:
    """从环境变量读 Key 创建客户端。绝不能把 Key 写死在代码里。"""
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        sys.exit(
            "错误：没有读到 DEEPSEEK_API_KEY 环境变量。\n"
            "  1. 确认已经设置过（[Environment]::SetEnvironmentVariable）\n"
            "  2. 确认当前窗口是在设置之后打开的（环境变量是进程启动时的快照）"
        )
    return OpenAI(
        api_key=key,
        base_url="https://api.deepseek.com",
        timeout=DEFAULT_TIMEOUT,
        max_retries=0,  # 关掉 SDK 自带重试，统一交给下面的 call_with_retry
    )


def call_with_retry(client: OpenAI, **kwargs: Any) -> ChatCompletion:
    """调用 chat.completions.create，失败按 2/4/8 秒退避重试。

    用 **kwargs 透传参数，这样调用方想传什么就传什么，本模块不需要知道细节。
    """
    last_err = None
    for attempt in range(1, MAX_RETRY + 1):
        try:
            return cast(ChatCompletion,client.chat.completions.create(**kwargs))
        except Exception as e:  # noqa: BLE001
            last_err = e
            wait = 2**attempt
            print(f"    第 {attempt} 次失败：{type(e).__name__}，{wait} 秒后重试")
            time.sleep(wait)
    raise RuntimeError(f"重试 {MAX_RETRY} 次仍失败：{last_err}")
