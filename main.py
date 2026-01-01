#!/usr/bin/env python3
"""
本地多模态AI智能文献与图像管理助手
统一入口文件
"""
import sys
from pathlib import Path
import click
import json
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))
from services.paper_service import PaperService
from services.image_service import ImageService
from utils.logger import TeeLogger


@click.group()
def cli():
    """本地多模态AI智能文献与图像管理助手"""
    pass


@cli.command(name='add_paper')
@click.argument('path', type=click.Path(exists=True))
@click.option('--topics', help='主题列表，用逗号分隔，如 "CV,NLP,RL"')
@click.option('--auto-classify', is_flag=True, help='自动分类到主题文件夹')
@click.option('--save-log', is_flag=True, default=False, help='保存日志到文件')
@click.option('--output-dir', default='output', help='日志输出目录（默认: output）')
def add_paper(path, topics, auto_classify, save_log, output_dir):
    """添加论文到系统
    
    PATH: PDF文件路径或包含PDF文件的目录路径
    """
    import os
    
    # 设置日志记录
    logger = None
    original_stdout = sys.stdout
    
    if save_log:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = output_path / f"add_paper_{timestamp}.txt"
        logger = TeeLogger(str(log_file))
        sys.stdout = logger
        print(f"日志将保存到: {log_file}")
        print("=" * 80)
    
    try:
        path_obj = Path(path)
        
        # 检查路径是文件还是目录
        if path_obj.is_file():
            # 单文件处理
            print(f"\n=== 添加论文 ===")
            print(f"文件路径: {path}")
            
            topics_list = None
            if topics:
                topics_list = [t.strip() for t in topics.split(',')]
                print(f"主题: {topics_list}")
            
            service = PaperService()
            result = service.add_paper(path, topics=topics_list, auto_classify=auto_classify)
            
            if result["success"]:
                print(f"\n✓ 成功添加论文")
                print(f"  文件: {result['file_path']}")
                print(f"  文本块数: {result['num_chunks']}")
                if result.get('topics'):
                    print(f"  主题: {result['topics']}")
            else:
                print(f"\n✗ 添加失败: {result.get('error', '未知错误')}")
        
        elif path_obj.is_dir():
            # 目录批量处理
            if not topics:
                print("\n✗ 错误: 批量处理目录时必须指定 --topics 参数")
                print("   示例: python main.py add_paper <directory> --topics \"CV,NLP,RL\" --auto-classify")
                return
            
            print(f"\n=== 批量整理论文 ===")
            print(f"目录: {path}")
            
            topics_list = [t.strip() for t in topics.split(',')]
            print(f"主题: {topics_list}\n")
            
            service = PaperService()
            result = service.batch_organize(path, topics_list)
            
            print(f"\n=== 处理完成 ===")
            print(f"总计: {result['total']} 个文件")
            print(f"成功: {result['success']} 个")
            print(f"失败: {result['failed']} 个")
            
            if result['failed'] > 0:
                print("\n失败的文件:")
                for detail in result['details']:
                    if not detail['result']['success']:
                        print(f"  - {detail['file']}: {detail['result'].get('error', '未知错误')}")
        else:
            print(f"\n✗ 错误: 路径不存在或无效: {path}")
    
    except Exception as e:
        print(f"\n✗ 发生错误: {str(e)}")
    
    finally:
        # 恢复标准输出
        if logger:
            sys.stdout = original_stdout
            logger.close()
            if save_log:
                print(f"\n日志已保存到: {log_file}")


@cli.command(name='search_paper')
@click.argument('query')
@click.option('--top-k', default=5, help='返回前K个结果（默认: 5）')
@click.option('--files-only', is_flag=True, help='仅返回文件列表')
@click.option('--save-log', is_flag=True, default=True, help='保存日志到文件（默认启用）')
@click.option('--output-dir', default='output', help='日志输出目录（默认: output）')
def search_paper(query, top_k, files_only, save_log, output_dir):
    """搜索论文
    
    QUERY: 搜索查询文本
    """
    # 设置日志记录
    logger = None
    original_stdout = sys.stdout
    
    if save_log:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = output_path / f"search_paper_{timestamp}.txt"
        logger = TeeLogger(str(log_file))
        sys.stdout = logger
        print(f"日志将保存到: {log_file}")
        print("=" * 80)
    
    try:
        print(f"\n=== 搜索论文 ===")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"查询: {query}")
        print(f"返回前 {top_k} 个结果\n")
        
        service = PaperService()
        results = service.search_papers(query, top_k=top_k, return_files_only=files_only)
        
        if not results:
            print("未找到相关论文")
        else:
            if files_only:
                print("相关文件列表:")
                for i, result in enumerate(results, 1):
                    print(f"  {i}. {result['file_path']}")
            else:
                print("搜索结果:")
                for i, result in enumerate(results, 1):
                    print(f"\n{i}. 文件: {result['metadata']['file_path']}")
                    if result.get('distance'):
                        print(f"   相似度: {1 - result['distance']:.4f}")
                    print(f"   文本片段: {result['document'][:200]}...")
        
        print(f"\n结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    finally:
        # 恢复标准输出
        if logger:
            sys.stdout = original_stdout
            logger.close()
            if save_log:
                print(f"\n日志已保存到: {log_file}")


@cli.command(name='batch_organize')
@click.argument('directory', type=click.Path(exists=True))
@click.option('--topics', required=True, help='主题列表，用逗号分隔，如 "CV,NLP,RL"')
@click.option('--save-log', is_flag=True, default=True, help='保存日志到文件（默认启用）')
@click.option('--output-dir', default='output', help='日志输出目录（默认: output）')
def batch_organize(directory, topics, save_log, output_dir):
    """批量整理文件夹中的论文
    
    DIRECTORY: 要整理的目录路径
    """
    # 设置日志记录
    logger = None
    original_stdout = sys.stdout
    
    if save_log:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = output_path / f"batch_organize_{timestamp}.txt"
        logger = TeeLogger(str(log_file))
        sys.stdout = logger
        print(f"日志将保存到: {log_file}")
        print("=" * 80)
    
    try:
        print(f"\n=== 批量整理论文 ===")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"目录: {directory}")
        
        topics_list = [t.strip() for t in topics.split(',')]
        print(f"主题: {topics_list}\n")
        
        service = PaperService()
        result = service.batch_organize(directory, topics_list)
        
        print(f"\n=== 处理完成 ===")
        print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"总计: {result['total']} 个文件")
        print(f"成功: {result['success']} 个")
        print(f"失败: {result['failed']} 个")
        
        if result['failed'] > 0:
            print("\n失败的文件:")
            for detail in result['details']:
                if not detail['result']['success']:
                    print(f"  - {detail['file']}: {detail['result'].get('error', '未知错误')}")
        
        # 显示分类统计
        if result['success'] > 0:
            print("\n分类统计:")
            from utils.file_utils import get_pdf_files
            from config import PAPERS_DIR
            if Path(PAPERS_DIR).exists():
                for topic in topics_list:
                    topic_dir = Path(PAPERS_DIR) / topic
                    if topic_dir.exists():
                        count = len(get_pdf_files(str(topic_dir)))
                        if count > 0:
                            print(f"  {topic}: {count} 篇")
        
    finally:
        # 恢复标准输出
        if logger:
            sys.stdout = original_stdout
            logger.close()
            if save_log:
                print(f"\n日志已保存到: {log_file}")


@cli.command(name='search_image')
@click.argument('query')
@click.option('--top-k', default=5, help='返回前K个结果（默认: 5）')
@click.option('--save-log', is_flag=True, default=True, help='保存日志到文件（默认启用）')
@click.option('--output-dir', default='output', help='日志输出目录（默认: output）')
def search_image(query, top_k, save_log, output_dir):
    """以文搜图
    
    QUERY: 图像描述文本
    """
    # 设置日志记录
    logger = None
    original_stdout = sys.stdout
    
    if save_log:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = output_path / f"search_image_{timestamp}.txt"
        logger = TeeLogger(str(log_file))
        sys.stdout = logger
        print(f"日志将保存到: {log_file}")
        print("=" * 80)
    
    try:
        print(f"\n=== 搜索图像 ===")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"查询: {query}")
        print(f"返回前 {top_k} 个结果\n")
        
        service = ImageService()
        results = service.search_images(query, top_k=top_k)
        
        if not results:
            print("未找到相关图像")
        else:
            print("搜索结果:")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. 文件: {result['id']}")
                if result.get('distance'):
                    print(f"   相似度: {1 - result['distance']:.4f}")
        
        print(f"\n结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    except (ValueError, RuntimeError) as e:
        # 捕获维度不匹配等错误
        error_msg = str(e)
        print(f"\n❌ 错误: {error_msg}")
        if "维度不匹配" in error_msg or "dimension" in error_msg.lower():
            print("\n" + "="*80)
            print("💡 快速解决方案：")
            print("   1. 删除旧的向量数据库:")
            print("      rm -rf data/vector_db/images")
            print("\n   2. 重新索引图像:")
            print("      python main.py index_images --directory data/images")
            print("="*80)
        raise
    
    finally:
        # 恢复标准输出
        if logger:
            sys.stdout = original_stdout
            logger.close()
            if save_log:
                print(f"\n日志已保存到: {log_file}")


@cli.command(name='add_image')
@click.argument('image_path', type=click.Path(exists=True))
@click.option('--save-log', is_flag=True, default=True, help='保存日志到文件（默认启用）')
@click.option('--output-dir', default='output', help='日志输出目录（默认: output）')
def add_image(image_path, save_log, output_dir):
    """添加图像到系统
    
    IMAGE_PATH: 图像文件路径
    """
    # 设置日志记录
    logger = None
    original_stdout = sys.stdout
    
    if save_log:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = output_path / f"add_image_{timestamp}.txt"
        logger = TeeLogger(str(log_file))
        sys.stdout = logger
        print(f"日志将保存到: {log_file}")
        print("=" * 80)
    
    try:
        print(f"\n=== 添加图像 ===")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"文件路径: {image_path}")
        
        service = ImageService()
        result = service.add_image(image_path)
        
        if result["success"]:
            print(f"\n✓ 成功添加图像")
            print(f"  文件: {result['file_path']}")
        else:
            print(f"\n✗ 添加失败: {result.get('error', '未知错误')}")
        
        print(f"\n结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    finally:
        # 恢复标准输出
        if logger:
            sys.stdout = original_stdout
            logger.close()
            if save_log:
                print(f"\n日志已保存到: {log_file}")


@cli.command(name='index_images')
@click.option('--directory', type=click.Path(exists=True), help='要索引的图像目录（默认: data/images）')
@click.option('--save-log', is_flag=True, default=True, help='保存日志到文件（默认启用）')
@click.option('--output-dir', default='output', help='日志输出目录（默认: output）')
def index_images(directory, save_log, output_dir):
    """索引目录中的所有图像
    
    如果不指定目录，将索引默认的images目录
    """
    # 设置日志记录
    logger = None
    original_stdout = sys.stdout
    
    if save_log:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = output_path / f"index_images_{timestamp}.txt"
        logger = TeeLogger(str(log_file))
        sys.stdout = logger
        print(f"日志将保存到: {log_file}")
        print("=" * 80)
    
    try:
        print(f"\n{'='*80}")
        print(f"=== 索引图像目录 ===")
        print(f"{'='*80}")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        if directory:
            print(f"目标目录: {directory}")
        else:
            print("目标目录: data/images (默认)")
        print(f"{'='*80}")
        
        service = ImageService()
        result = service.index_directory(directory)
        
        if result.get("error"):
            print(f"\n❌ 错误: {result.get('error', '未知错误')}")
        else:
            print(f"\n{'='*80}")
            print(f"=== 索引完成 ===")
            print(f"{'='*80}")
            print(f"📊 统计信息:")
            print(f"   目录中总文件数: {result.get('total', 0)} 个")
            print(f"   新文件（已索引）: {result.get('success', 0)} 个")
            print(f"   已存在文件（跳过）: {result.get('skipped', 0)} 个")
            print(f"   失败文件: {result.get('failed', 0)} 个")
            
            if result.get('failed', 0) > 0:
                print(f"\n❌ 失败的文件详情:")
                for detail in result.get('details', []):
                    if not detail.get('result', {}).get('success', True):
                        error_msg = detail.get('result', {}).get('error', '未知错误')
                        print(f"   - {detail.get('file', '未知文件')}")
                        print(f"     错误: {error_msg}")
            
            if result.get('success', 0) > 0:
                print(f"\n✅ 成功索引的文件:")
                success_count = 0
                for detail in result.get('details', []):
                    if detail.get('result', {}).get('success', False):
                        success_count += 1
                        print(f"   {success_count}. {detail.get('file', '未知文件')}")
                        if success_count >= 20:  # 只显示前20个
                            remaining = result.get('success', 0) - 20
                            if remaining > 0:
                                print(f"   ... 还有 {remaining} 个文件")
                            break
        
        print(f"\n{'='*80}")
        print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}")
    
    finally:
        # 恢复标准输出
        if logger:
            sys.stdout = original_stdout
            logger.close()
            if save_log:
                print(f"\n日志已保存到: {log_file}")


if __name__ == '__main__':
    cli()

