from __future__ import annotations

from typing import Optional

from django.contrib.auth.hashers import check_password as django_check_password
from django.contrib.auth.hashers import make_password
from django.db import models
from django.utils import timezone


class User(models.Model):
    id = models.BigAutoField(primary_key=True)
    username = models.CharField(max_length=50, unique=True)
    email = models.CharField(max_length=100, unique=True)
    phone = models.CharField(max_length=20, unique=True)
    hashed_password = models.CharField(max_length=256)
    id_card = models.CharField(max_length=18)
    real_name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "Users"
        managed = False

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    def set_password(self, raw_password: str) -> None:
        self.hashed_password = make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        if self.hashed_password.startswith("$2a$") or self.hashed_password.startswith("$2b$"):
            try:
                import bcrypt

                return bcrypt.checkpw(raw_password.encode("utf-8"), self.hashed_password.encode("utf-8"))
            except Exception:
                return False
        try:
            return django_check_password(raw_password, self.hashed_password)
        except Exception:
            return False


class Passenger(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="passengers", db_column="user_id")
    real_name = models.CharField(max_length=50)
    id_card = models.CharField(max_length=18)
    phone = models.CharField(max_length=20, null=True, blank=True)
    passenger_type = models.CharField(max_length=20, default="adult")
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = "Passengers"
        managed = False


VALID_PASSENGER_TYPES = {"adult", "child", "student", "senior"}


def hash_password(raw_password: str) -> str:
    return make_password(raw_password)


def verify_password(raw_password: str, hashed_password: str) -> bool:
    temp = User(hashed_password=hashed_password)
    return temp.check_password(raw_password)


def find_user_by_login(login_id: str) -> Optional[User]:
    from django.db.models import Q

    return User.objects.filter(Q(username=login_id) | Q(email=login_id) | Q(phone=login_id)).first()
