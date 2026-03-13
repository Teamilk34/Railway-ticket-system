from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import auth, users, trains, schedules, orders, passengers, admin
from app.core.exceptions import register_exception_handlers

app = FastAPI(
    title=settings.APP_NAME,
    description="高铁购票系统 REST API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册异常处理器
register_exception_handlers(app)

# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(trains.router, prefix="/api/trains", tags=["列车"])
app.include_router(schedules.router, prefix="/api/schedules", tags=["时刻表"])
app.include_router(orders.router, prefix="/api/orders", tags=["订单"])
app.include_router(passengers.router, prefix="/api/passengers", tags=["乘客"])
app.include_router(admin.router, prefix="/api/admin", tags=["管理员"])


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
