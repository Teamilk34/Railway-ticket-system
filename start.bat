@echo off
echo ========== 启动高铁购票系统 ==========

:: 启动后端
echo [1/2] 启动 Django 后端...
cd /d "%~dp0backend_django"
start "Django Backend" cmd /k "python manage.py runserver 8001"

:: 启动前端
echo [2/2] 启动 Vue 前端...
cd /d "%~dp0frontend"
if not exist node_modules (
    npm install
)
start "Vue Frontend" cmd /k "npm run dev"

echo.
echo 后端地址: http://localhost:8001/api/health
echo 前端地址: http://localhost:5173
echo.
