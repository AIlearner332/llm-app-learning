"""自定义异常：让调用方按【错误类型】分别处理。

所有 LLM 相关异常都继承 LLMError，调用方可以按粒度选择：

    except LLMError:      # 抓所有 LLM 相关的错误
    except AuthError:     # 只抓认证错误

每个类有一个类属性 retryable，表示「这个错误重试有没有意义」。
"""


class LLMError(Exception):
    """所有 LLM 相关错误的基类。"""

    retryable = False


class AuthError(LLMError):
    """认证失败：Key 不对 / 过期 / 无权限。"""


class InsufficientBalanceError(LLMError):
    """余额不足。充钱前再试也没用"""


class RateLimitError(LLMError):
    """被限流（HTTP 429）。等一会儿就好"""
    retryable = True


class NetworkError(LLMError):
    """网络问题：连不上 / 超时"""
    retryable = True
