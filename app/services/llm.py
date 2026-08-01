"""AI 服务：LLM 调用封装 + API 配置管理

支持 OpenAI 兼容接口（DeepSeek / OpenAI / 通义千问等），
通过前端设置页填写 base_url + api_key + model。
"""
import json
from pathlib import Path

from openai import OpenAI

from app.config import BASE_DIR

CONFIG_FILE = BASE_DIR / "config.json"

DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"

_DEFAULT_CONFIG = {
    "api_key": "",
    "base_url": DEFAULT_BASE_URL,
    "model": DEFAULT_MODEL,
    "max_context_notes": 5,  # RAG 检索召回的最大笔记数
}


def _normalize(cfg: dict) -> dict:
    """规范化配置字段类型"""
    cfg = {**_DEFAULT_CONFIG, **cfg}
    try:
        cfg["max_context_notes"] = int(cfg["max_context_notes"])
    except (ValueError, TypeError):
        cfg["max_context_notes"] = _DEFAULT_CONFIG["max_context_notes"]
    for key in ("api_key", "base_url", "model"):
        cfg[key] = str(cfg[key] or "").strip()
    return cfg


def load_config() -> dict:
    """读取 AI 配置"""
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            return _normalize(data)
        except Exception:
            pass
    return dict(_DEFAULT_CONFIG)


def save_config(cfg: dict) -> dict:
    """保存 AI 配置（只允许更新白名单字段）"""
    current = load_config()
    allowed = {"api_key", "base_url", "model", "max_context_notes"}
    for key in allowed:
        if key in cfg and cfg[key] is not None:
            current[key] = cfg[key]
    current = _normalize(current)
    CONFIG_FILE.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
    return current


def is_configured() -> bool:
    """检查是否已配置 API Key"""
    return bool(load_config().get("api_key"))


def get_client() -> OpenAI:
    """创建 OpenAI 兼容客户端"""
    cfg = load_config()
    if not cfg.get("api_key"):
        raise ValueError("尚未配置 API Key，请先到设置页填写")
    return OpenAI(
        api_key=cfg["api_key"],
        base_url=cfg.get("base_url") or DEFAULT_BASE_URL,
        timeout=60,
    )


def chat(messages: list, temperature: float = 0.7, max_tokens: int = 2000) -> str:
    """调用大模型对话，返回文本回复"""
    client = get_client()
    cfg = load_config()
    try:
        resp = client.chat.completions.create(
            model=cfg.get("model") or DEFAULT_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content or ""
    except Exception as e:
        raise RuntimeError(f"AI 调用失败: {e}")
