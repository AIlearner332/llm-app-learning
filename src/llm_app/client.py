"""LLM 客户端：创建连接 + 带重试的调用。

这个模块只管「怎么跟模型说话」，不管「说什么」。
"""

import os
import sys
import time

from openai import OpenAI
from typing import Any,cast
from openai.types.chat import ChatCompletion
from .errors import LLMError,AuthError,InsufficientBalanceError,RateLimitError,NetworkError
from openai import (
    APIConnectionError as OpenAIConnectionError,
    APIStatusError as OpenAIStatusError,
    AuthenticationError as OpenAIAuthenticationError,
    RateLimitError as OpenAIRateLimitError
)
import logging


logger = logging.getLogger(__name__)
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

def _translate(e:Exception) -> LLMError:
    """将OpenAI中的异常转变成自定义的异常"""
    if isinstance(e,LLMError):
        return e
    if isinstance(e,OpenAIAuthenticationError): #401 Key 错误
        return AuthError(str(e))
    if isinstance(e,OpenAIRateLimitError):    #429 限流s
        return RateLimitError(str(e))
    if isinstance(e,OpenAIStatusError) and e.status_code == 402:    #402 余额不足
        return InsufficientBalanceError(str(e))
    if isinstance(e,OpenAIConnectionError):     #连接超时
        return NetworkError(str(e))
    return LLMError(str(e))   #兜底，不认识的错误一律不可重试

def call_with_retry(client: OpenAI, **kwargs: Any) -> ChatCompletion:
    """调用 chat.completions.create，失败按 2/4/8 秒退避重试。

    用 **kwargs 透传参数，这样调用方想传什么就传什么，本模块不需要知道细节。
    """
    for attempt in range(1, MAX_RETRY + 1):
        try:
            return cast(ChatCompletion,client.chat.completions.create(**kwargs))
        except Exception as e:  # noqa: BLE001
            err = _translate(e)
            if not err.retryable:   #如果是不可重试的异常，直接抛出
                raise err from e
            if attempt == MAX_RETRY:    #如果是最后一轮重试，直接抛出
                raise err from e
            wait = 2**attempt
            logger.warning(" 第 %d 次失败：%s，%d 秒后重试", attempt, type(err).__name__, wait)
            time.sleep(wait)
    # 正常不会走到这里：第 MAX_RETRY 轮必定已经 raise
    # 这行是给 mypy 看的（它不会推理「循环一定会 raise」）
    raise AssertionError("unreachable")