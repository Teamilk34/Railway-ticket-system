"""Bearer Token 认证：使用 Django signed cookies (Signer) 实现无状态 Token。"""
from __future__ import annotations

import hashlib
import time

from django.conf import settings
from django.core.signing import BadSignature, Signer
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import User

_signer = None


def _get_signer() -> Signer:
    global _signer
    if _signer is None:
        _signer = Signer(salt="railway-token")
    return _signer


def make_token(user_id: int) -> str:
    """生成 token：格式 <user_id>:<timestamp>，再用 Signer 签名。"""
    payload = f"{user_id}:{int(time.time())}"
    return _get_signer().sign(payload)


def parse_token(token: str) -> int | None:
    """解析并验证 token，返回 user_id；超时或无效返回 None。"""
    try:
        payload = _get_signer().unsign(token)
        user_id_str, ts_str = payload.rsplit(":", 1)
        max_age = getattr(settings, "ACCESS_TOKEN_MAX_AGE_SECONDS", 86400)
        if time.time() - int(ts_str) > max_age:
            return None
        return int(user_id_str)
    except (BadSignature, ValueError, AttributeError):
        return None


class BearerTokenAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return None
        token = auth_header[7:].strip()
        if not token:
            return None
        user_id = parse_token(token)
        if user_id is None:
            raise AuthenticationFailed("Token 无效或已过期")
        try:
            user = User.objects.get(id=user_id, is_active=True)
        except User.DoesNotExist:
            raise AuthenticationFailed("用户不存在或已被禁用")
        return (user, token)

    def authenticate_header(self, request):
        return "Bearer"
