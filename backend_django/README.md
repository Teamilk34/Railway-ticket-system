# Django 后端 - 高铁购票系统

用 Django REST Framework 完整重写的后端，与原 FastAPI 后端 API 完全兼容，前端无需修改。

## 快速开始

### 1. 安装依赖

```bash
cd backend_django
pip install -r requirements.txt
```

### 2. 配置环境变量

编辑 `.env` 文件：

**SQL Server（Windows 身份验证）：**
```env
DB_ENGINE=mssql
DB_NAME=RailwayTicket
DB_USER=
DB_PASSWORD=
DB_HOST=localhost
DB_OPTIONS_DRIVER=ODBC Driver 17 for SQL Server
```

**SQLite（快速测试）：**
```env
DB_ENGINE=sqlite
```

### 3. 启动服务器

```bash
python manage.py runserver 8001
```

访问：http://localhost:8001/api/health

## API 端点

所有端点路径和响应格式与 FastAPI 后端完全一致。

### 认证
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录

### 用户与乘客
- `GET /api/users/me` - 当前用户信息
- `GET/POST /api/passengers` - 乘客列表/新增
- `DELETE /api/passengers/{id}` - 删除乘客

### 车次查询
- `GET /api/stations` - 车站列表
- `GET /api/schedules/search?from=北京&to=上海&date=2026-03-15` - 搜索车次
- `GET /api/schedules/today` - 今日车次（过滤已发车）
- `GET /api/schedules/{id}/seats?from_stop=1&to_stop=3&seat_type=second` - 座位图

### 订单
- `POST /api/orders` - 创建订单
- `GET /api/orders` - 订单列表
- `GET /api/orders/{id}` - 订单详情
- `POST /api/orders/{id}/refund` - 退票

### 管理员接口（需要 is_admin=True）
- `GET /api/admin/stats` - 数据统计
- `GET /api/admin/users` - 用户列表
- `GET /api/admin/stations` - 车站管理
- `GET/POST /api/admin/trains` - 列车管理
- `POST /api/admin/trains/{id}/generate-seats` - 生成座位数据
- `POST /api/admin/trains/generate-seats/all` - 一键生成全部座位
- `GET/POST /api/admin/schedules` - 班次管理
- `POST /api/admin/schedules/batch` - 批量创建班次
- `POST /api/admin/schedules/{id}/inventory/auto` - 自动初始化库存

## 技术栈

- **Django 6.0** - Web 框架
- **Django REST Framework 3.16** - REST API
- **mssql-django 1.7** - SQL Server 支持
- **python-dotenv** - 环境变量管理
- **bcrypt** - 密码加密

## 架构特点

1. **无迁移设计**：所有模型使用 `managed=False`，直接映射已有数据库表
2. **JWT 认证**：使用 Django Signer 实现无状态 Token
3. **完全兼容**：API 路径、请求/响应格式与 FastAPI 后端一致
4. **Windows 身份验证**：支持 SQL Server Trusted_Connection

## 注意事项

- 不需要运行 `makemigrations` 或 `migrate`
- JWT token 格式与原 FastAPI 不同（使用 Django Signer）
- 默认端口 8001，避免与原后端冲突
- 所有模型已设置 `managed=False`
