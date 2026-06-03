#!/bin/bash

echo "========================================"
echo "   闲鱼AI客服 桥接服务器启动脚本"
echo "========================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "❌ 错误：未检测到Python！"
        echo ""
        echo "请先安装Python："
        echo "  1. 访问 https://www.python.org/downloads/"
        echo "  2. 下载最新版本的Python 3.11+"
        echo "  3. 安装后重启终端"
        echo ""
        exit 1
    fi
    PYTHON_CMD="python"
else
    PYTHON_CMD="python3"
fi

echo "✅ 检测到Python环境: $($PYTHON_CMD --version)"
echo ""

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "❌ 错误：.env 配置文件不存在！"
    echo ""
    echo "请确保 .env 文件在当前目录下。"
    echo ""
    exit 1
fi

# 检查.env是否已配置
if grep -q "在这里填入你的扣子" .env; then
    echo "❌ 错误：.env 文件尚未配置！"
    echo ""
    echo "请用文本编辑器打开 .env 文件，"
    echo "将 \"COZE_API_TOKEN=在这里填入你的扣子API_Token\""
    echo "替换为你的实际扣子API Token。"
    echo ""
    echo "获取方式："
    echo "  1. 访问 https://www.coze.cn"
    echo "  2. 登录后进入个人设置"
    echo "  3. 点击\"API\"标签"
    echo "  4. 创建或复制你的API Token"
    echo ""
    exit 1
fi

echo "✅ .env 配置文件检查通过"
echo ""

# 安装依赖
echo "📦 正在安装依赖包..."
$PYTHON_CMD -m pip install -r requirements.txt -q
if [ $? -ne 0 ]; then
    echo "❌ 依赖安装失败！"
    echo ""
    exit 1
fi

echo "✅ 依赖安装完成"
echo ""

# 启动服务
echo "🚀 正在启动桥接服务器..."
echo ""
echo "启动成功后，可以打开浏览器访问："
echo "  http://127.0.0.1:9090/health"
echo ""
echo "按 Ctrl+C 可以停止服务"
echo ""
echo "========================================"
echo ""

$PYTHON_CMD coze_bridge.py
