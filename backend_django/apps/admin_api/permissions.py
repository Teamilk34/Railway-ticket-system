"""管理员权限类。"""
from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """要求用户已认证且 is_admin=True。"""
    message = "需要管理员权限"

    def has_permission(self, request, view):
        return (
            request.user is not None
            and hasattr(request.user, "is_admin")
            and request.user.is_admin
        )
