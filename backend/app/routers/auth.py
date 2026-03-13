from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserRegister, UserLogin, TokenResponse
from app.models.user import User
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from app.config import settings

router = APIRouter()


@router.post("/register", response_model=dict, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    # 检查唯一性
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="邮箱已注册")
    if db.query(User).filter(User.phone == data.phone).first():
        raise HTTPException(status_code=400, detail="手机号已注册")

    user = User(
        username=data.username,
        email=data.email,
        phone=data.phone,
        hashed_password=get_password_hash(data.password),
        id_card=data.id_card,
        real_name=data.real_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "注册成功", "user_id": user.id}


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):
    # 支持用户名/手机/邮箱登录
    user = (
        db.query(User)
        .filter(
            (User.username == data.username)
            | (User.phone == data.username)
            | (User.email == data.username)
        )
        .first()
    )
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="账号已被禁用")

    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
