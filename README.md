# 高铁购票系统

基于 **Django + Vue 3 + SQL Server** 的高铁购票系统。

## 技术栈

| 层 | 技术 |
|----|------|
| 后端 | Django 6.0 + Django REST Framework |
| 数据库 | SQL Server / SQLite |
| 认证 | Token Authentication |
| 前端 | Vue 3 + Vite + Pinia |
| UI | Element Plus |

## 快速启动

### 方式一：一键启动
双击运行 `start.bat`，自动启动前后端服务。

### 方式二：手动启动

**1. 启动后端**
```bash
cd backend_django
pip install -r requirements.txt
python manage.py runserver 8001
```

**2. 启动前端**
```bash
cd frontend
npm install
npm run dev
```

### 访问地址
- 前端页面：http://localhost:5173
- 后端API：http://localhost:8001/api/health

## 数据库配置

编辑 `backend_django/.env`：

**SQL Server（推荐）**
```env
DB_ENGINE=mssql
DB_NAME=RailwayTicket
DB_HOST=localhost
DB_PORT=1433
```

**SQLite（快速测试）**
```env
DB_ENGINE=sqlite
```

详细配置请参考 [STARTUP_GUIDE.md](STARTUP_GUIDE.md)

## 测试账号

| 账号 | 密码 | 角色 |
|------|------|------|
| admin | admin123 | 管理员 |
| user1 | password123 | 普通用户 |

## 主要功能

### 用户端
- 车票查询（出发站/到达站/日期）
- 余票实时显示（商务座/一等座/二等座）
- 座位选择（可视化座位图）
- 乘客管理
- 在线购票
- 订单查询与退票

### 管理员端
- 数据概览（用户/列车/订单统计）
- 列车管理（增删改查）
- 班次管理（单日/批量创建）
- 订单管理（查看所有订单）
- 库存管理（自动初始化）
- 座位数据生成

## 项目结构

```
railway-ticket-system/
├── backend_django/     # Django后端
│   ├── apps/          # 应用模块
│   ├── railway/       # 项目配置
│   └── manage.py
├── frontend/          # Vue3前端
│   ├── src/
│   └── package.json
├── database/          # SQL Server初始化脚本
├── start.bat          # 一键启动脚本
└── STARTUP_GUIDE.md   # 详细启动指南
```

## 开发文档

完整的启动指南、功能测试和常见问题请查看：
- [STARTUP_GUIDE.md](STARTUP_GUIDE.md) - 详细启动指南
