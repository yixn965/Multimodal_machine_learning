#!/bin/bash
# Web界面启动脚本

echo "=========================================="
echo "本地AI智能文献与图像管理助手"
echo "=========================================="
echo ""

# 检查Python版本
python_version=$(python3 --version 2>&1)
echo "Python版本: $python_version"

# 检查依赖
echo ""
echo "检查依赖..."
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "❌ Streamlit未安装，正在安装..."
    pip install streamlit
fi

# 创建必要的目录
echo ""
echo "创建必要的目录..."
mkdir -p data/papers
mkdir -p data/images
mkdir -p data/pending_papers
mkdir -p data/vector_db

echo "✅ 目录创建完成"
echo ""

# 启动Web界面
echo "=========================================="
echo "启动Web界面..."
echo "访问地址: http://localhost:8501"
echo "按 Ctrl+C 停止服务"
echo "=========================================="
echo ""

streamlit run app.py

