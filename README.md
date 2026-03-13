# 高铁购票系统

基于 **FastAPI + Vue 3 + SQL Server** 的高铁购票程序。

## 快速启动

### 1. 数据库初始化
在 SQL Server 中依次执行：
```
database/init.sql       # 建库建表
database/seed_data.sql  # 插入测试数据
```

### 2. 配置后端
编辑 `backend/.env`，填写 SQL Server 连接信息：
```
DB_SERVER=localhost
DB_NAME=RailwayTicket
DB_USER=sa
DB_PASSWORD=YourPassword
```

### 3. 一键启动
双击运行 `start.bat`，自动安装依赖并启动前后端。

或手动启动：
```bash
# 后端
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

### 4. 访问地址
- 前端页面：http://localhost:5173
- API 文档：http://localhost:8000/api/docs

## 测试账号
| 账号 | 密码 | 角色 |
|------|------|------|
| admin | admin123 | 管理员 |
| testuser | test123456 | 普通用户 |

## 主要功能
- 车票查询（出发站/到达站/日期）
- 余票实时显示（商务座/一等座/二等座）
- 实名制乘客管理
- 购票（事务性库存扣减）
- 订单管理 & 退票
- 管理员后台

## 技术栈
| 层 | 技术 |
|----|------|
| 后端 | FastAPI + SQLAlchemy 2.0 |
| 数据库 | SQL Server + pyodbc |
| 认证 | JWT (python-jose) |
| 前端 | Vue 3 + Vite + Pinia |
| UI | Element Plus |
