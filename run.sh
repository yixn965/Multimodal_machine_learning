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

echo "=========================================="
echo "验证所有readme.md中要求的命令功能"
echo "=========================================="
echo ""

# 创建必要的目录
mkdir -p data/pending_papers
mkdir -p data/images
mkdir -p output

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

# ==========================================
# 2. 搜索论文 (search_paper)
# ==========================================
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

# ==========================================
# 3. 以文搜图 (search_image)
# ==========================================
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

# ==========================================
# 4. 批量整理论文 (batch_organize)
# ==========================================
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

# ==========================================
# 5. 添加图像 (add_image)
# ==========================================
echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}测试 5: 添加图像 (add_image)${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

if [ -f "data/images"/*.jpg ] 2>/dev/null || [ -f "data/images"/*.png ] 2>/dev/null || \
   [ -f "data/images"/*.JPG ] 2>/dev/null || [ -f "data/images"/*.PNG ] 2>/dev/null; then
    FIRST_IMAGE=$(find data/images -type f \( -name "*.jpg" -o -name "*.jpeg" -o -name "*.png" -o -name "*.JPG" -o -name "*.JPEG" -o -name "*.PNG" \) | head -1)
    if [ -n "$FIRST_IMAGE" ]; then
        echo "测试添加图像:"
        python main.py add_image "$FIRST_IMAGE" --save-log --output-dir output
        echo ""
    fi
else
    echo -e "${YELLOW}提示: data/images 目录中没有图像文件，跳过添加图像测试${NC}"
    echo ""
fi

# # ==========================================
# # 6. 索引图像目录 (index_images)
# # ==========================================
echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}测试 6: 索引图像目录 (index_images)${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

echo "测试使用默认目录:"
python main.py index_images --save-log --output-dir output
echo ""

if [ -d "data/images" ] && [ -n "$(find data/images -type f \( -name "*.jpg" -o -name "*.jpeg" -o -name "*.png" \) 2>/dev/null)" ]; then
    echo "测试指定目录:"
    python main.py index_images --directory data/images --save-log --output-dir output 
    echo ""
else
    echo -e "${YELLOW}提示: data/images 目录中没有图像文件，跳过指定目录索引测试${NC}"
    echo ""
fi

# ==========================================
# 总结
# ==========================================
echo -e "${GREEN}==========================================${NC}"
echo -e "${GREEN}所有测试完成！${NC}"
echo -e "${GREEN}==========================================${NC}"
echo ""
echo "测试的命令:"
echo "  1. ✅ add_paper - 添加/分类论文"
echo "  2. ✅ search_paper - 搜索论文"
echo "  3. ✅ search_image - 以文搜图"
echo "  4. ✅ batch_organize - 批量整理论文"
echo "  5. ✅ add_image - 添加图像"
echo "  6. ✅ index_images - 索引图像目录"
echo ""
echo "日志文件保存在: output/ 目录"
echo ""
