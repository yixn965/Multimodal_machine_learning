 export CUDA_VISIBLE_DEVICES=4

# 颜色输出
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 创建必要的目录
mkdir -p data/pending_papers
mkdir -p data/images
mkdir -p output

echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}测试 2: 搜索论文 (search_paper)${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

echo "测试基本搜索:"
python main.py search_paper "diffusion" --top-k 5 --save-log --output-dir output
echo ""

echo "测试仅返回文件列表:"
python main.py search_paper "test-time training" --files-only --save-log --output-dir output
echo ""

echo "测试自定义返回数量:"
python main.py search_paper "quantization" --top-k 10 --save-log --output-dir output
echo ""