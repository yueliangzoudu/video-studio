@echo off
chcp 65001 >nul
echo ========================================
echo   PPT 工作室 - 一键部署脚本
echo   适用于 阿里云轻量服务器 (Ubuntu)
echo ========================================
echo.

REM 检查 Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未安装 Node.js，请先安装 Node.js 18+
    echo 下载地址: https://nodejs.org/
    pause
    exit /b 1
)

REM 检查 Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未安装 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

echo [1/5] 安装前端依赖...
cd /d "%~dp0"
call npm install
if %errorlevel% neq 0 (
    echo [错误] npm install 失败
    pause
    exit /b 1
)

echo [2/5] 构建前端...
call npm run build
if %errorlevel% neq 0 (
    echo [错误] 构建失败，请检查代码
    pause
    exit /b 1
)

echo [3/5] 安装桥接服务器依赖...
cd bridge
pip install -r requirements.txt 2>nul
cd ..

echo [4/5] 创建环境变量文件...
if not exist .env.local (
    echo NEXT_PUBLIC_SUPABASE_URL=你的Supabase项目URL > .env.local
    echo NEXT_PUBLIC_SUPABASE_ANON_KEY=你的Supabase匿名密钥 >> .env.local
    echo.
    echo [提示] 已创建 .env.local 模板，请编辑填写 Supabase 配置
)

echo.
echo ========================================
echo  部署完成! 
echo ========================================
echo.
echo  启动方式:
echo   前端: npm run start (端口 3000)
echo   桥接: cd bridge && python coze_bridge.py
echo.
echo  推荐使用 PM2 管理进程:
echo   npm install -g pm2
echo   pm2 start npm --name "ppt-web" -- start
echo   pm2 start bridge/coze_bridge.py --name "ai-bridge" --interpreter python
echo.
pause
