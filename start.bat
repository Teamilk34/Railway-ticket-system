@echo off
echo ========== 启动高铁购票系统 ==========

:: 启动后端
echo [1/2] 启动 FastAPI 后端...
cd /d "%~dp0backend"
if not exist venv (
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)
start "FastAPI Backend" cmd /k "uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

:: 启动前端
echo [2/2] 启动 Vue 前端...
cd /d "%~dp0frontend"
if not exist node_modules (
    npm install
)
start "Vue Frontend" cmd /k "npm run dev"

echo.
echo 后端地址: http://localhost:8000/api/docs
echo 前端地址: http://localhost:5173
echo.
