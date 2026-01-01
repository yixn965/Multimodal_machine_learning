export CUDA_VISIBLE_DEVICES=4

# 颜色输出
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}测试 4: 批量整理论文 (batch_organize)${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

if [ -d "data/pending_papers" ] && [ -n "$(find data/pending_papers -name "*.pdf" -o -name "*.PDF" 2>/dev/null)" ]; then
    echo "测试批量整理:"
    python main.py batch_organize data/pending_papers \
        --topics "quantization,3d_Gaussian,3d_reconstruction,slam" \
        --save-log \
        --output-dir output
    echo ""
else
    echo -e "${YELLOW}提示: data/pending_papers 目录中没有PDF文件，跳过批量整理测试${NC}"
    echo ""
fi
