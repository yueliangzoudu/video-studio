@echo off
chcp 65001 > nul
echo ======================================
echo   视频剪辑店铺客服 - 扣子桥接服务器
echo ======================================
echo.

REM 检查Python是否安装
python --version > nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 安装依赖
echo [1/2] 正在安装依赖...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)

REM 启动服务
echo [2/2] 正在启动服务...
echo.
python coze_bridge.py

pause
