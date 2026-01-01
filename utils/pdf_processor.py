"""
PDF处理工具
"""
import sys
from pathlib import Path
import PyPDF2
import pdfplumber
from typing import List

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import PDF_CHUNK_SIZE, PDF_CHUNK_OVERLAP


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    从PDF文件中提取文本
    
    Args:
        pdf_path: PDF文件路径
        
    Returns:
        提取的文本内容
    """
    text = ""
    
    # 方法1: 尝试使用pdfplumber（更准确，但可能遇到颜色空间问题）
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                except Exception as page_error:
                    # 跳过有问题的页面，继续处理其他页面
                    print(f"警告: 跳过第 {page_num} 页（pdfplumber错误: {str(page_error)[:100]}）")
                    continue
    except Exception as e:
        error_msg = str(e)
        # 检查是否是颜色空间错误
        if "P6" in error_msg or "color" in error_msg.lower() or "gray" in error_msg.lower():
            print(f"检测到颜色空间问题，切换到PyPDF2: {error_msg[:100]}")
        else:
            print(f"使用pdfplumber提取失败，尝试PyPDF2: {error_msg[:100]}")
        
        # 方法2: 回退到PyPDF2
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                    except Exception as page_error:
                        # 跳过有问题的页面
                        print(f"警告: 跳过第 {page_num} 页（PyPDF2错误: {str(page_error)[:100]}）")
                        continue
        except Exception as e2:
            print(f"PyPDF2提取也失败: {str(e2)[:100]}")
            # 方法3: 尝试使用pymupdf (fitz) 作为最后备选
            try:
                import fitz  # PyMuPDF
                doc = fitz.open(pdf_path)
                for page_num in range(len(doc)):
                    try:
                        page = doc[page_num]
                        page_text = page.get_text()
                        if page_text:
                            text += page_text + "\n"
                    except Exception as page_error:
                        print(f"警告: 跳过第 {page_num+1} 页（PyMuPDF错误: {str(page_error)[:100]}）")
                        continue
                doc.close()
            except ImportError:
                print("提示: 可以安装 PyMuPDF (pip install pymupdf) 以获得更好的PDF处理能力")
            except Exception as e3:
                print(f"所有PDF提取方法都失败: {str(e3)[:100]}")
                return ""
    
    return text.strip()


def chunk_text(text: str, chunk_size: int = None, chunk_overlap: int = None) -> List[str]:
    """
    将文本分块
    
    Args:
        text: 原始文本
        chunk_size: 块大小（字符数）
        chunk_overlap: 重叠大小（字符数）
        
    Returns:
        文本块列表
    """
    if chunk_size is None:
        chunk_size = PDF_CHUNK_SIZE
    if chunk_overlap is None:
        chunk_overlap = PDF_CHUNK_OVERLAP
    
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # 尝试在句号、换行符等位置断开
        if end < len(text):
            # 向后查找合适的断点
            for i in range(end, max(start + chunk_size // 2, end - 100), -1):
                if text[i] in ['\n', '.', '。', '!', '?', '！', '？']:
                    end = i + 1
                    break
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        # 移动起始位置，考虑重叠
        start = end - chunk_overlap
        if start >= len(text):
            break
    
    return chunks

