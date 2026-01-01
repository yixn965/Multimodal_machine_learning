
export CUDA_VISIBLE_DEVICES=4

# 颜色输出
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# # ==========================================
# # 1. 添加/分类论文 (add_paper)
# # ==========================================
# echo -e "${BLUE}==========================================${NC}"
# echo -e "${BLUE}测试 1: 添加/分类论文 (add_paper)${NC}"
# echo -e "${BLUE}==========================================${NC}"
# echo ""

# # 方式1: 单文件处理（如果有PDF文件）
# if [ -f "data/pending_paper"/*.pdf ] 2>/dev/null || [ -f "data/pending_paper"/*.PDF ] 2>/dev/null; then
#     FIRST_PDF=$(find data/pending_paper -name "*.pdf" -o -name "*.PDF" | head -1)
#     if [ -n "$FIRST_PDF" ]; then
#         echo "测试单文件添加:"
#         python main.py add_paper "$FIRST_PDF" \
#             --topics "quantization,3d_Gaussian,3d_reconstruction,slam" \
#             --auto-classify \
#             --save-log \
#             --output-dir output
#         echo ""
#     fi
# fi

# 方式2: 批量处理目录
if [ -d "data/pending_papers" ] && [ -n "$(find data/pending_papers -name "*.pdf" -o -name "*.PDF" 2>/dev/null)" ]; then
    echo "测试批量处理目录:"
    python main.py add_paper data/pending_papers \
        --topics "quantization,slam,3d_Gaussian,3d_reconstruction" \
        --auto-classify \
        --save-log \
        --output-dir output
    echo ""
else
    echo -e "${YELLOW}提示: data/pending_papers 目录中没有PDF文件，跳过批量处理测试${NC}"
    echo ""
fi
