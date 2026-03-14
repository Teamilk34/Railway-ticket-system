"""users app 视图：注册、登录、当前用户、乘客 CRUD。"""
from __future__ import annotations

from django.db import IntegrityError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.utils import bad_request, not_found

from .authentication import make_token
from .models import VALID_PASSENGER_TYPES, Passenger, User, hash_password, find_user_by_login, verify_password


# ─────────────────────────────── 注册 ────────────────────────────────

class RegisterView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        d = request.data
        required = ["username", "password", "email", "phone", "real_name", "id_card"]
        for f in required:
            if not d.get(f):
                return bad_request(f"缺少字段：{f}")

        try:
            user = User(
                username=d["username"].strip(),
                email=d["email"].strip(),
                phone=d["phone"].strip(),
                id_card=d["id_card"].strip(),
                real_name=d["real_name"].strip(),
                is_active=True,
                is_admin=False,
            )
            user.hashed_password = hash_password(d["password"])
            user.save(force_insert=True)
        except IntegrityError:
            return bad_request("用户名、邮箱或手机号已被注册")

        token = make_token(user.id)
        return Response({"access_token": token, "user": _user_dict(user)}, status=201)


# ─────────────────────────────── 登录 ────────────────────────────────

class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        login_id = (request.data.get("username") or "").strip()
        password = request.data.get("password", "")
        if not login_id or not password:
            return bad_request("用户名/邮箱/手机号和密码不能为空")

        user = find_user_by_login(login_id)
        if user is None or not verify_password(password, user.hashed_password):
            return bad_request("用户名或密码错误")
        if not user.is_active:
            return bad_request("账号已被禁用")

        token = make_token(user.id)
        return Response({"access_token": token, "user": _user_dict(user)})


# ─────────────────────────────── 当前用户 ─────────────────────────────

class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(_user_dict(request.user))

    def put(self, request):
        user = request.user
        d = request.data
        if "email" in d:
            user.email = d["email"].strip()
        if "phone" in d:
            user.phone = d["phone"].strip()
        if "real_name" in d:
            user.real_name = d["real_name"].strip()
        if "id_card" in d:
            user.id_card = d["id_card"].strip()
        if "password" in d and d["password"]:
            user.hashed_password = hash_password(d["password"])
        try:
            user.save()
        except IntegrityError:
            return bad_request("邮箱或手机号已被使用")
        return Response(_user_dict(user))


# ─────────────────────────────── 乘客管理 ─────────────────────────────

class PassengerListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        passengers = Passenger.objects.filter(user=request.user)
        return Response([_passenger_dict(p) for p in passengers])

    def post(self, request):
        d = request.data
        for f in ["real_name", "id_card"]:
            if not d.get(f):
                return bad_request(f"缺少字段：{f}")
        ptype = d.get("passenger_type", "adult")
        if ptype not in VALID_PASSENGER_TYPES:
            return bad_request(f"passenger_type 无效，可选：{', '.join(VALID_PASSENGER_TYPES)}")

        is_default = bool(d.get("is_default", False))
        if is_default:
            Passenger.objects.filter(user=request.user, is_default=True).update(is_default=False)

        p = Passenger(
            user=request.user,
            real_name=d["real_name"].strip(),
            id_card=d["id_card"].strip(),
            phone=d.get("phone", "").strip() or None,
            passenger_type=ptype,
            is_default=is_default,
        )
        p.save(force_insert=True)
        return Response(_passenger_dict(p), status=201)


class PassengerDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def _get(self, request, pk):
        try:
            return Passenger.objects.get(id=pk, user=request.user)
        except Passenger.DoesNotExist:
            return None

    def put(self, request, pk):
        p = self._get(request, pk)
        if p is None:
            return not_found("乘客不存在")
        d = request.data
        if "real_name" in d:
            p.real_name = d["real_name"].strip()
        if "id_card" in d:
            p.id_card = d["id_card"].strip()
        if "phone" in d:
            p.phone = d["phone"].strip() or None
        if "passenger_type" in d:
            if d["passenger_type"] not in VALID_PASSENGER_TYPES:
                return bad_request("passenger_type 无效")
            p.passenger_type = d["passenger_type"]
        if d.get("is_default"):
            Passenger.objects.filter(user=request.user, is_default=True).update(is_default=False)
            p.is_default = True
        p.save()
        return Response(_passenger_dict(p))

    def delete(self, request, pk):
        p = self._get(request, pk)
        if p is None:
            return not_found("乘客不存在")
        p.delete()
        return Response({"detail": "已删除"})


# ─────────────────────────────── 辅助 ────────────────────────────────

def _user_dict(u: User) -> dict:
    return {
        "id": u.id,
        "username": u.username,
        "email": u.email,
        "phone": u.phone,
        "real_name": u.real_name,
        "id_card": u.id_card,
        "is_admin": u.is_admin,
        "is_active": u.is_active,
    }


def _passenger_dict(p: Passenger) -> dict:
    return {
        "id": p.id,
        "real_name": p.real_name,
        "id_card": p.id_card,
        "phone": p.phone,
        "passenger_type": p.passenger_type,
        "is_default": p.is_default,
    }
