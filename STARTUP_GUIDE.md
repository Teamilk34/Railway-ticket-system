# 高铁购票系统 - 完整启动指南

## 系统架构

```
railway-ticket-system/
├── frontend/          # Vue3 + Element Plus 前端
├── backend_django/    # Django REST Framework 后端（新）
└── database/          # SQL Server 数据库脚本
```

---

## 一、数据库准备

### 1.1 启动 SQL Server

确保 SQL Server 服务正在运行：
- 打开"服务"（services.msc）
- 找到 `SQL Server (MSSQLSERVER)` 或 `SQL Server (SQLEXPRESS)`
- 确认状态为"正在运行"

### 1.2 执行数据库脚本

按顺序在 SSMS 中执行：

```sql
-- 1. 创建数据库和表结构
database/init.sql

-- 2. 插入基础数据（车站、用户）
database/seed_data.sql

-- 3. 插入更多车次数据
database/more_data.sql

-- 4. 插入下午/晚上车次（16趟）
database/extra_trains.sql

-- 5. 生成座位数据（可选，也可用管理后台生成）
database/gen_seats.sql
```

### 1.3 验证数据

```sql
USE RailwayTicket;

-- 检查车站数量（应该有 18 个）
SELECT COUNT(*) FROM Stations;

-- 检查列车数量（应该有 26 趟）
SELECT COUNT(*) FROM Trains WHERE is_active = 1;

-- 检查座位数据（如果执行了 gen_seats.sql）
SELECT COUNT(*) FROM Seats;
```

---

## 二、后端启动（Django）

### 2.1 安装 Python 依赖

```bash
cd backend_django
pip install -r requirements.txt
```

**依赖包：**
- Django 6.0
- djangorestframework 3.16
- django-cors-headers
- mssql-django 1.7
- pyodbc 5.1
- python-dotenv
- bcrypt

### 2.2 配置环境变量

编辑 `backend_django/.env`：

**方式 A：SQL Server（Windows 身份验证）**
```env
DEBUG=1
SECRET_KEY=railway-django-secret-key-change-in-production
ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=http://localhost:5173

DB_ENGINE=mssql
DB_NAME=RailwayTicket
DB_USER=
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=1433
DB_OPTIONS_DRIVER=ODBC Driver 17 for SQL Server
DB_OPTIONS_TRUST_SERVER_CERTIFICATE=yes

ACCESS_TOKEN_MAX_AGE_SECONDS=86400
```

**方式 B：SQLite（快速测试，无需 SQL Server）**
```env
DEBUG=1
SECRET_KEY=railway-django-secret-key
ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=http://localhost:5173

DB_ENGINE=sqlite

ACCESS_TOKEN_MAX_AGE_SECONDS=86400
```

### 2.3 验证配置

```bash
python manage.py check
```

应该输出：`System check identified no issues (0 silenced).`

### 2.4 启动后端服务器

```bash
python manage.py runserver 8001
```

**测试接口：**
```bash
curl http://localhost:8001/api/health
# 应返回: {"status":"ok"}
```

---

## 三、前端启动（Vue3）

### 3.1 安装 Node.js 依赖

```bash
cd frontend
npm install
```

### 3.2 配置 API 地址

编辑 `frontend/.env` 或 `frontend/.env.development`：

```env
VITE_API_BASE=http://localhost:8001
```

### 3.3 启动前端开发服务器

```bash
npm run dev
```

前端将运行在：http://localhost:5173

---

## 四、系统测试

### 4.1 测试用户登录

**默认管理员账号：**
- 用户名：`admin`
- 密码：`admin123`

**默认普通用户：**
- 用户名：`user1`
- 密码：`password123`

### 4.2 功能测试清单

#### 普通用户功能
1. ✅ 注册新用户
2. ✅ 登录系统
3. ✅ 搜索车次（北京→上海）
4. ✅ 查看今日车次看板
5. ✅ 添加乘客信息
6. ✅ 选择座位（点击"加载座位图"）
7. ✅ 创建订单
8. ✅ 查看订单列表
9. ✅ 申请退票

#### 管理员功能
1. ✅ 查看数据统计
2. ✅ 用户管理
3. ✅ 列车管理（增删改查）
4. ✅ 经停站配置
5. ✅ 生成座位数据（单个/全部）
6. ✅ 班次管理（单日/批量创建）
7. ✅ 库存管理（手动/自动初始化）

---

## 五、常见问题

### 5.1 SQL Server 连接失败

**错误：** `TCP 提供程序: 远程目标计算机拒绝了无法连接`

**解决方案：**
1. 确认 SQL Server 服务已启动
2. 检查 SQL Server 配置管理器中 TCP/IP 是否启用
3. 临时方案：修改 `.env` 中 `DB_ENGINE=sqlite` 使用 SQLite

### 5.2 座位图显示"暂无座位数据"

**原因：** `Seats` 表为空

**解决方案：**
- 方式 A：在 SSMS 执行 `database/gen_seats.sql`
- 方式 B：管理后台 → 列车管理 → 点击"一键生成全部座位数据"

### 5.3 前端无法连接后端

**检查：**
1. 后端是否在 8001 端口运行
2. 前端 `.env` 中 `VITE_API_BASE` 是否正确
3. 浏览器控制台是否有 CORS 错误

### 5.4 下午/晚上没有车次

**原因：** 未执行 `extra_trains.sql`

**解决方案：**
```sql
-- 在 SSMS 中执行
USE RailwayTicket;
EXEC sp_MSforeachtable 'SELECT * FROM ?';  -- 先备份
-- 然后执行 extra_trains.sql
```

---

## 六、端口占用说明

| 服务 | 端口 | 说明 |
|------|------|------|
| Django 后端 | 8001 | 新 Django 后端 |
| Vue 前端 | 5173 | Vite 开发服务器 |
| SQL Server | 1433 | 数据库服务 |

---

## 七、开发建议

### 7.1 推荐开发流程

1. 先用 SQLite 快速验证功能（`DB_ENGINE=sqlite`）
2. 功能稳定后切换到 SQL Server
3. 使用管理后台生成座位和库存数据

### 7.2 数据初始化顺序

```
1. init.sql          → 创建表结构
2. seed_data.sql     → 基础数据（车站、用户）
3. more_data.sql     → 早上车次（10趟）
4. extra_trains.sql  → 下午/晚上车次（16趟）
5. gen_seats.sql     → 生成座位（或用管理后台）
```

### 7.3 快速重置数据库

```sql
USE master;
DROP DATABASE RailwayTicket;
-- 然后重新执行所有脚本
```

---

## 八、生产部署建议

1. **修改 SECRET_KEY**：生成随机密钥
2. **关闭 DEBUG**：`.env` 中设置 `DEBUG=0`
3. **配置 ALLOWED_HOSTS**：添加实际域名
4. **使用 Gunicorn**：`gunicorn railway.wsgi:application`
5. **配置 Nginx**：反向代理到 Django
6. **启用 HTTPS**：配置 SSL 证书

---

## 九、技术支持

- Django 文档：https://docs.djangoproject.com/
- DRF 文档：https://www.django-rest-framework.org/
- Vue3 文档：https://cn.vuejs.org/
- Element Plus：https://element-plus.org/zh-CN/
