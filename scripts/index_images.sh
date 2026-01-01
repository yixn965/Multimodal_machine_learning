export CUDA_VISIBLE_DEVICES=4

# 颜色输出
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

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