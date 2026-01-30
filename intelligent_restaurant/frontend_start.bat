@echo off
chcp 65001
echo ========================================
echo 智能餐厅管理系统 - 前端启动脚本
echo ========================================
echo.

echo [1/2] 检查Node.js环境...
node --version
if errorlevel 1 (
    echo 错误: 未找到Node.js，请先安装Node.js
    pause
    exit /b 1
)

echo.
echo [2/2] 安装前端依赖并启动...
cd frontend

if not exist "node_modules" (
    echo 首次运行，正在安装依赖...
    call npm install
)

echo.
echo 前端服务将在 http://localhost:3000 启动
echo.
npm run dev

pause
