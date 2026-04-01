#!/bin/bash

# ==========================================================
#         AI Agent 启动脚本 (V2 - 已修正代理地址)
# ==========================================================
#
# 使用方法:
# 1. (仅需一次) 确保此文件有执行权限: chmod +x start.sh
# 2. 在终端里运行: ./start.sh
#
# ==========================================================

# --- 1. 设置网络代理 (已修正) ---
# 所有在此脚本中运行的程序都会自动使用这个代理
export http_proxy="http://127.0.0.1:2080"
export https_proxy="http://127.0.0.1:2080" # 【【【 已修正这里的拼写错误 】】】
echo "✅ Proxy has been correctly set to http://127.0.0.1:2080"

# --- 2. 激活 Python 虚拟环境 ---
# 确保虚拟环境文件夹 'venv' 与此脚本位于同一目录
if [ -d "venv" ]; then
    echo "🚀 Activating Python virtual environment..."
    source venv/bin/activate
else
    echo "⚠️ Warning: Virtual environment 'venv' not found. Running with system Python."
fi

# --- 3. 启动核心的 AI Agent 程序 ---
echo "🔥 Starting the AI Agent service... (Press Ctrl+C to stop)"
python agent.py

# --- 4. 程序结束后自动退出虚拟环境 ---
echo "✅ Service stopped. Deactivating environment."
deactivate
