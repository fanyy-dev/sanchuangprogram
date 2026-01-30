@echo off
chcp 65001
echo ========================================
echo 智能餐厅管理系统启动脚本
echo ========================================
echo.

echo [1/3] 检查Python环境...
python --version
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python
    pause
    exit /b 1
)

echo.
echo [2/3] 安装后端依赖...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo 警告: 依赖安装可能有问题，但继续启动...
)

echo.
echo [3/3] 启动后端服务...
echo 后端服务将在 http://localhost:8000 启动
echo API文档地址: http://localhost:8000/docs
echo.
echo 提示: 请在另一个终端中运行 frontend_start.bat 启动前端服务
echo.
python run.py

pause
