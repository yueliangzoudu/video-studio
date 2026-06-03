#!/bin/bash

echo "======================================"
echo "  视频剪辑店铺客服 - 扣子桥接服务器"
echo "======================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "[错误] 未找到Python，请先安装Python 3.8+"
        exit 1
    fi
    PYTHON_CMD="python"
else
    PYTHON_CMD="python3"
fi

# 安装依赖
echo "[1/2] 正在安装依赖..."
$PYTHON_CMD -m pip install -r requirements.txt -q
if [ $? -ne 0 ]; then
    echo "[错误] 依赖安装失败"
    exit 1
fi

# 启动服务
echo "[2/2] 正在启动服务..."
echo ""
$PYTHON_CMD coze_bridge.py
