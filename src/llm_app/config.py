"""配置中心：所有可调参数从这里来。

【这个文件是干嘛的】
  全项目唯一的「配置入口」：
    .env（本地，不提交）→ load_dotenv() → os.environ → 这里的常量
  其它模块（client.py / sentiment.py / …）不直接读 os.environ，只 from .config import ...

【优先级】shell 里已有的环境变量 ＞ .env 里的值 ＞ 这里的默认值（os.environ.get 的第二个参数）
【改配置】改 .env 就行，不用改这个文件
"""

import os  # os.environ = 环境变量字典
from pathlib import Path  # Path 处理路径

from dotenv import load_dotenv  # 读 .env 的库

# config.py 在 src/llm_app/ → parents[0]=llm_app  parents[1]=src  parents[2]=仓库根
REPO_ROOT = Path(__file__).resolve().parents[2]

# 读 <仓库根>/.env → 把里面的「键=值」写进 os.environ
#   默认 override=False：已经存在的环境变量不会被 .env 覆盖
load_dotenv(REPO_ROOT / ".env")

# 以下每项：os.environ.get("键", "默认值")
#   · 环境变量里有 → 用它
#   · 没有 → 用第二个参数（兜底默认值）
#   · 环境变量的值都是字符串 → 数字要 int() / float() 转换

MODEL = os.environ.get("MODEL", "deepseek-flash")
# ↑ 模型名（字符串）。默认 deepseek-flash → sentiment.py 的 model=MODEL

TIMEOUT = float(os.environ.get("TIMEOUT", "60"))
# ↑ 调 API 的超时（秒）。float：可能写 30.5；默认 60 → client.py 的 timeout=TIMEOUT

MAX_RETRY = int(os.environ.get("MAX_RETRY", "3"))
# ↑ 失败最多重试几次。int；默认 3 → call_with_retry 的循环次数

BASE_URL = os.environ.get("BASE_URL", "https://api.deepseek.com")
# ↑ 接口地址（换兼容 OpenAI 的服务商就改这个）→ client.py 的 base_url=

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
# ↑ API Key。默认空串 ""（没配的话后面 make_client 会报错，提示你设）
