export CUDA_VISIBLE_DEVICES=4

# 颜色输出
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# ==========================================
# 添加图像 (add_image)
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
