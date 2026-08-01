"""访问认证：简单的密码登录保护（可选启用）"""
import hashlib
import json
import threading
import time
import uuid

from app.config import BASE_DIR

CONFIG_FILE = BASE_DIR / "config.json"
TOKEN_TTL = 7 * 24 * 3600  # token 有效期 7 天

# 内存 token 存储（服务重启后需重新登录）
_tokens = {}
_token_lock = threading.Lock()


def _load_config() -> dict:
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _save_config(cfg: dict):
    current = _load_config()
    current.update(cfg)
    CONFIG_FILE.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")


def hash_password(password: str) -> str:
    """密码哈希（加盐）"""
    salt = "mk-knowledge"
    return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()


def is_login_enabled() -> bool:
    return bool(_load_config().get("login_enabled"))


def has_password() -> bool:
    return bool(_load_config().get("password_hash"))


def set_password(password: str) -> bool:
    """设置/更新密码"""
    if len(password) < 4:
        return False
    _save_config({"password_hash": hash_password(password)})
    return True


def set_login_enabled(enabled: bool):
    _save_config({"login_enabled": enabled})
    if not enabled:
        clear_tokens()


def verify_password(password: str) -> bool:
    cfg = _load_config()
    stored = cfg.get("password_hash")
    if not stored:
        return True  # 未设置密码则放行
    return hash_password(password) == stored


def create_token() -> str:
    token = uuid.uuid4().hex
    with _token_lock:
        _tokens[token] = time.time()
    return token


def validate_token(token: str) -> bool:
    if not token:
        return False
    with _token_lock:
        ts = _tokens.get(token)
        if ts is None:
            return False
        if time.time() - ts > TOKEN_TTL:
            _tokens.pop(token, None)
            return False
    return True


def clear_tokens():
    with _token_lock:
        _tokens.clear()
