"""访问认证路由"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services import auth

router = APIRouter(prefix="/api/auth", tags=["认证"])


class LoginRequest(BaseModel):
    password: str


class SetupRequest(BaseModel):
    password: str
    enabled: bool = True


@router.get("/status")
def auth_status():
    """获取认证状态"""
    return {
        "enabled": auth.is_login_enabled(),
        "hasPassword": auth.has_password(),
    }


@router.post("/login")
def login(data: LoginRequest):
    """登录，返回 token"""
    if not auth.has_password():
        raise HTTPException(status_code=400, detail="尚未设置访问密码")
    if not auth.verify_password(data.password):
        raise HTTPException(status_code=401, detail="密码错误")
    token = auth.create_token()
    return {"token": token, "message": "登录成功"}


@router.post("/logout")
def logout():
    """退出登录"""
    auth.clear_tokens()
    return {"message": "已退出"}


@router.post("/setup")
def setup(data: SetupRequest):
    """设置访问密码并启用/禁用登录"""
    if not auth.set_password(data.password):
        raise HTTPException(status_code=400, detail="密码长度至少 4 位")
    auth.set_login_enabled(data.enabled)
    return {"message": "已设置访问密码", "enabled": data.enabled}


@router.post("/disable")
def disable_login():
    """禁用登录保护"""
    auth.set_login_enabled(False)
    return {"message": "已禁用登录保护"}
