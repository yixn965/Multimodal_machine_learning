#!/bin/bash
# 验证所有readme.md中要求的命令功能
# 对应 readme.md 5.2 评测接口规范

export CUDA_VISIBLE_DEVICES=4

# 颜色输出
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}测试 3: 以文搜图 (search_image)${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

echo "测试基本图像搜索:"
python main.py search_image "花" --top-k 5 --save-log --output-dir output
echo ""

echo "测试自定义返回数量:"
python main.py search_image "动物" --top-k 5 --save-log --output-dir output
echo ""
