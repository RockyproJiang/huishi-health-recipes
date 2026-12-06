import os

def _load_dotenv(dotenv_path):
    """Minimal .env parser -- no external dependencies."""
    if not os.path.exists(dotenv_path):
        return
    with open(dotenv_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if '=' in line:
                key, _, value = line.partition('=')
                key = key.strip()
                if key and key not in os.environ:
                    os.environ[key] = value.strip()

# Load .env from the project root (same directory as this file)
_load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'))

import openai
import httpx

SECRET_KEY = os.environ.get('FLASK_SECRET_KEY', 'dev-only-insecure-secret-key')

def _env(*names, default=''):
    """按顺序取第一个非空环境变量，兼容两套命名（MYSQL_* / DB_*、AI_* / DEEPSEEK_*）。"""
    for name in names:
        val = os.environ.get(name)
        if val not in (None, ''):
            return val
    return default


DB_CONFIG = {
    "host": _env("MYSQL_HOST", "DB_HOST", default="localhost"),
    "port": int(_env("MYSQL_PORT", "DB_PORT", default="3306")),
    "user": _env("MYSQL_USER", "DB_USER", default="root"),
    "passwd": _env("MYSQL_PASSWORD", "DB_PASSWORD", default=""),
    "charset": "utf8mb4"
}
DB_NAME = _env("MYSQL_DATABASE", "DB_NAME", default="diet_platform")

AI_API_KEY = _env("AI_API_KEY", "DEEPSEEK_API_KEY")
AI_BASE_URL = _env("AI_BASE_URL", "DEEPSEEK_BASE_URL",
                   default="https://api.deepseek.com/v1")
# 线上 DeepSeek 网关只认 deepseek-flash / deepseek-v4-pro
AI_MODEL = _env("AI_MODEL", "DEEPSEEK_MODEL", default="deepseek-flash")
AI_VISION_MODEL = _env("AI_VISION_MODEL", default=AI_MODEL)
AI_TEMPERATURE = float(_env("AI_TEMPERATURE", default="0.7"))
AI_TIMEOUT = int(_env("AI_TIMEOUT", default="120"))
AI_MAX_TOKENS = int(_env("AI_MAX_TOKENS", default="2600"))
AI_VISION_MAX_TOKENS = int(_env("AI_VISION_MAX_TOKENS", default="3000"))
TONGUE_APPCODE = os.environ.get('TONGUE_APPCODE', '')
IMGBB_API_KEY = os.environ.get('IMGBB_API_KEY', '')
FREEIMAGE_API_KEY = os.environ.get('FREEIMAGE_API_KEY', '')

# ---- Admin backend (管理后台) ----
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
# 管理后台口令：必须通过环境变量 ADMIN_PASSWORD 配置，未配置时为空（拒绝登录）
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', '')

def get_ai_client():
    http_client = httpx.Client(
        timeout=httpx.Timeout(30.0, connect=10.0),
        follow_redirects=True
    )
    return openai.OpenAI(
        api_key=AI_API_KEY,
        base_url=AI_BASE_URL,
        http_client=http_client,
        max_retries=2
    )
