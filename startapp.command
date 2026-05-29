#!/bin/bash

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 切换到脚本所在目录
cd "$SCRIPT_DIR"

# 启动Streamlit应用
echo "正在启动 Set Seek 工具..."
echo "应用地址: http://localhost:8502"
echo "按 Ctrl+C 停止应用"
echo ""

streamlit run dj_tool.py --server.port 8502
