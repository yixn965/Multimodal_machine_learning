"""
图像管理服务
"""
import os
import sys
from pathlib import Path
from typing import List, Dict

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))
from models.image_embedder import ImageEmbedder
from database.vector_db import VectorDB
from utils.file_utils import get_image_files
from config import TOP_K_RESULTS, IMAGES_DIR


class ImageService:
    """图像管理服务"""
    
    def __init__(self):
        """初始化服务"""
        self.image_embedder = ImageEmbedder()
        self.vector_db = VectorDB()
    
    def add_image(self, image_path: str) -> Dict:
        """
        添加图像到系统
        
        Args:
            image_path: 图像文件路径
            
        Returns:
            处理结果字典
        """
        if not os.path.exists(image_path):
            return {"success": False, "error": f"文件不存在: {image_path}"}
        
        try:
            # 检查是否已存在
            is_existing = self.vector_db.image_exists(image_path)
            action = "更新" if is_existing else "添加"
            
            # 生成图像嵌入向量
            embedding = self.image_embedder.encode_image(image_path)
            
            if embedding is None:
                return {"success": False, "error": "无法处理图像"}
            
            # 准备元数据
            file_name = Path(image_path).name
            metadata = {
                "file_path": image_path,
                "file_name": file_name
            }
            
            # 添加到向量数据库（如果已存在会更新）
            self.vector_db.add_image(
                image_path=image_path,
                embedding=embedding.tolist(),
                metadata=metadata
            )
            
            return {
                "success": True,
                "file_path": image_path,
                "is_new": not is_existing,
                "action": action
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def search_images(self, query: str, top_k: int = None) -> List[Dict]:
        """
        以文搜图
        
        Args:
            query: 文本查询描述
            top_k: 返回前k个结果
            
        Returns:
            搜索结果列表
        """
        if top_k is None:
            top_k = TOP_K_RESULTS
        
        try:
            # 检查数据库状态
            print(f"\n🔍 数据库状态检查:")
            indexed_images = self.vector_db.get_all_indexed_images()
            print(f"   数据库中图像总数: {len(indexed_images)}")
            
            if len(indexed_images) == 0:
                print(f"   ⚠️  警告: 数据库中没有图像，请先索引图像！")
                print(f"   💡 提示: 运行 'python main.py index_images --directory data/images'")
                return []
            
            if len(indexed_images) <= 10:
                print(f"   已索引的图像文件:")
                for i, img_path in enumerate(indexed_images, 1):
                    print(f"     {i}. {img_path}")
            else:
                print(f"   已索引的图像文件（前10个）:")
                for i, img_path in enumerate(indexed_images[:10], 1):
                    print(f"     {i}. {img_path}")
                print(f"     ... 还有 {len(indexed_images) - 10} 个文件")
            
            # 使用CLIP的文本编码器生成查询向量
            print(f"\n📝 生成查询向量:")
            print(f"   查询文本: \"{query}\"")
            query_embedding = self.image_embedder.encode_text(query)
            print(f"   查询向量维度: {len(query_embedding)}")
            print(f"   查询向量前5个值: {query_embedding[:5].tolist()}")
            query_embedding = query_embedding.tolist()
            
            # 搜索
            print(f"\n🔎 执行向量搜索:")
            print(f"   搜索参数: top_k={top_k}")
            results = self.vector_db.search_images(query_embedding, top_k=top_k)
            
            print(f"   搜索结果数量: {len(results)}")
            if results:
                print(f"   找到 {len(results)} 个相关图像")
            else:
                print(f"   ⚠️  未找到匹配的图像")
            
            return results
        except (ValueError, RuntimeError) as e:
            # 捕获维度不匹配等错误，并重新抛出以便在main.py中显示
            raise
        except Exception as e:
            # 其他未知错误
            raise RuntimeError(f"搜索图像时发生未知错误: {str(e)}") from e
    
    def index_directory(self, directory: str = None) -> Dict:
        """
        索引目录中的所有图像
        
        Args:
            directory: 目录路径（默认为IMAGES_DIR）
            
        Returns:
            处理结果
        """
        if directory is None:
            directory = str(IMAGES_DIR)
        
        # 获取索引前的已存在图像列表
        indexed_before = set(self.vector_db.get_all_indexed_images())
        print(f"\n📊 索引前状态:")
        print(f"   数据库中已有图像数量: {len(indexed_before)}")
        if indexed_before:
            print(f"   已存在的图像文件:")
            for img_path in sorted(list(indexed_before))[:10]:  # 只显示前10个
                print(f"     - {img_path}")
            if len(indexed_before) > 10:
                print(f"     ... 还有 {len(indexed_before) - 10} 个文件")
        
        # 获取目录中的所有图像文件
        image_files = get_image_files(directory)
        
        if not image_files:
            return {"success": False, "error": "目录中没有找到图像文件"}
        
        print(f"\n📁 目录扫描结果:")
        print(f"   扫描目录: {directory}")
        print(f"   找到图像文件: {len(image_files)} 个")
        print(f"\n   文件列表:")
        for i, img_file in enumerate(image_files, 1):
            status = "✓" if img_file in indexed_before else "○"
            print(f"     {i:3d}. [{status}] {img_file}")
        
        # 分类文件：新文件 vs 已存在文件
        new_files = [f for f in image_files if f not in indexed_before]
        existing_files = [f for f in image_files if f in indexed_before]
        
        print(f"\n📋 文件分类:")
        print(f"   新文件（需要索引）: {len(new_files)} 个")
        print(f"   已存在文件（跳过）: {len(existing_files)} 个")
        
        if new_files:
            print(f"\n   新文件列表:")
            for i, img_file in enumerate(new_files, 1):
                print(f"     {i:3d}. {img_file}")
        
        results = {
            "total": len(image_files),
            "new_files": len(new_files),
            "existing_files": len(existing_files),
            "success": 0,
            "failed": 0,
            "skipped": 0,
            "details": []
        }
        
        print(f"\n🚀 开始索引 {len(new_files)} 个新文件...")
        print("=" * 80)
        
        # 只索引新文件
        for idx, image_file in enumerate(new_files, 1):
            print(f"\n[{idx}/{len(new_files)}] 正在处理: {image_file}")
            result = self.add_image(image_file)
            
            if result["success"]:
                results["success"] += 1
                print(f"  ✓ 成功索引")
            else:
                results["failed"] += 1
                print(f"  ✗ 失败: {result.get('error', '未知错误')}")
            
            results["details"].append({
                "file": image_file,
                "result": result
            })
        
        # 统计已存在的文件（跳过）
        results["skipped"] = len(existing_files)
        
        # 获取索引后的状态
        indexed_after = set(self.vector_db.get_all_indexed_images())
        print("\n" + "=" * 80)
        print(f"\n📊 索引后状态:")
        print(f"   数据库中图像总数: {len(indexed_after)}")
        print(f"   本次新增: {results['success']} 个")
        print(f"   本次跳过: {results['skipped']} 个")
        print(f"   本次失败: {results['failed']} 个")
        
        if indexed_after:
            print(f"\n   当前数据库中的图像文件（前20个）:")
            for i, img_path in enumerate(sorted(list(indexed_after))[:20], 1):
                print(f"     {i:3d}. {img_path}")
            if len(indexed_after) > 20:
                print(f"     ... 还有 {len(indexed_after) - 20} 个文件")
        
        return results

