"""
配置文件
"""
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent

# 数据目录
DATA_DIR = PROJECT_ROOT / "data"
PAPERS_DIR = DATA_DIR / "papers"
IMAGES_DIR = DATA_DIR / "images"
VECTOR_DB_DIR = DATA_DIR / "vector_db"

# 创建必要的目录
for dir_path in [DATA_DIR, PAPERS_DIR, IMAGES_DIR, VECTOR_DB_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# 模型配置
TEXT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# 图像嵌入模型配置
# 可选模型:
# - "openai/clip-vit-base-patch32" (基础版，速度快，显存占用小 ~2GB)
# - "openai/clip-vit-large-patch14" (大模型，效果好，显存占用大 ~4GB，推荐用于图像搜索)
IMAGE_EMBEDDING_MODEL = "openai/clip-vit-large-patch14"  # 使用Large模型获得更好效果

# 向量数据库配置
CHROMA_COLLECTION_PAPERS = "papers"
CHROMA_COLLECTION_IMAGES = "images"

# 搜索配置
TOP_K_RESULTS = 5  # 默认返回前5个结果

# PDF处理配置
PDF_CHUNK_SIZE = 500  # PDF文本分块大小（字符数）
PDF_CHUNK_OVERLAP = 50  # 分块重叠大小

