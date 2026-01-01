"""
文件工具
"""
import os
import sys
import shutil
from pathlib import Path
from typing import List

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import PAPERS_DIR


def get_pdf_files(directory: str) -> List[str]:
    """
    获取目录下所有PDF文件
    
    Args:
        directory: 目录路径
        
    Returns:
        PDF文件路径列表
    """
    pdf_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.lower().endswith('.pdf'):
                pdf_files.append(os.path.join(root, file))
    return pdf_files


def get_image_files(directory: str) -> List[str]:
    """
    获取目录下所有图像文件
    
    Args:
        directory: 目录路径
        
    Returns:
        图像文件路径列表
    """
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
    image_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if Path(file).suffix.lower() in image_extensions:
                image_files.append(os.path.join(root, file))
    return image_files


def organize_paper(file_path: str, topic: str, base_dir: str = None):
    """
    将论文文件移动到指定主题目录
    
    Args:
        file_path: 论文文件路径
        topic: 主题名称
        base_dir: 基础目录（默认为PAPERS_DIR）
    """
    if base_dir is None:
        base_dir = str(PAPERS_DIR)
    
    # 创建主题目录
    topic_dir = Path(base_dir) / topic
    topic_dir.mkdir(parents=True, exist_ok=True)
    
    # 移动文件
    file_name = Path(file_path).name
    dest_path = topic_dir / file_name
    
    # 如果目标文件已存在，添加序号
    counter = 1
    while dest_path.exists():
        stem = Path(file_name).stem
        suffix = Path(file_name).suffix
        dest_path = topic_dir / f"{stem}_{counter}{suffix}"
        counter += 1
    
    shutil.move(file_path, dest_path)
    return str(dest_path)

