"""
向量数据库管理
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import VECTOR_DB_DIR, CHROMA_COLLECTION_PAPERS, CHROMA_COLLECTION_IMAGES


class VectorDB:
    """向量数据库管理器"""
    
    def __init__(self, persist_directory: str = None):
        """
        初始化向量数据库
        
        Args:
            persist_directory: 持久化目录
        """
        if persist_directory is None:
            persist_directory = str(VECTOR_DB_DIR)
        
        os.makedirs(persist_directory, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # 创建或获取集合
        self.papers_collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION_PAPERS
        )
        self.images_collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION_IMAGES
        )
    
    def add_paper(self, file_path: str, text_chunks: List[str], metadata: Dict):
        """
        添加论文到向量数据库
        
        Args:
            file_path: 文件路径
            text_chunks: 文本块列表
            metadata: 元数据字典
        """
        if not text_chunks:
            return
        
        # 生成ID列表
        ids = [f"{file_path}_chunk_{i}" for i in range(len(text_chunks))]
        
        # 添加元数据
        metadatas = []
        for i, chunk in enumerate(text_chunks):
            chunk_metadata = metadata.copy()
            chunk_metadata["chunk_index"] = i
            chunk_metadata["chunk_text"] = chunk[:200]  # 保存前200个字符作为预览
            metadatas.append(chunk_metadata)
        
        # 注意：这里需要先获取嵌入向量，然后添加到数据库
        # 在实际使用中，embeddings会在外部计算后传入
        # 这里先添加文档，嵌入向量会在查询时计算或预先计算
        
        self.papers_collection.add(
            documents=text_chunks,
            ids=ids,
            metadatas=metadatas
        )
    
    def add_paper_with_embeddings(self, file_path: str, text_chunks: List[str], 
                                   embeddings: List, metadata: Dict):
        """
        添加论文（带预计算的嵌入向量）
        
        Args:
            file_path: 文件路径
            text_chunks: 文本块列表
            embeddings: 嵌入向量列表
            metadata: 元数据字典
        """
        if not text_chunks:
            return
        
        ids = [f"{file_path}_chunk_{i}" for i in range(len(text_chunks))]
        
        metadatas = []
        for i, chunk in enumerate(text_chunks):
            chunk_metadata = metadata.copy()
            chunk_metadata["chunk_index"] = i
            chunk_metadata["chunk_text"] = chunk[:200]
            metadatas.append(chunk_metadata)
        
        self.papers_collection.add(
            documents=text_chunks,
            embeddings=embeddings,
            ids=ids,
            metadatas=metadatas
        )
    
    def search_papers(self, query_embedding: List, top_k: int = 5, 
                     where: Optional[Dict] = None) -> List[Dict]:
        """
        搜索论文
        
        Args:
            query_embedding: 查询向量
            top_k: 返回前k个结果
            where: 过滤条件
            
        Returns:
            搜索结果列表
        """
        try:
            collection_count = self.papers_collection.count()
            print(f"   数据库集合中的论文块数量: {collection_count}")
            
            if collection_count == 0:
                print(f"   ⚠️  数据库为空，无法搜索")
                return []
            
            print(f"   执行向量相似度搜索...")
            results = self.papers_collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where
            )
            
            print(f"   查询返回的原始结果:")
            print(f"     IDs数量: {len(results.get('ids', [[]])[0]) if results.get('ids') else 0}")
            print(f"     是否有距离信息: {'distances' in results}")
            
            # 整理结果
            search_results = []
            if results["ids"] and len(results["ids"][0]) > 0:
                for i in range(len(results["ids"][0])):
                    result = {
                        "id": results["ids"][0][i],
                        "document": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i] if "distances" in results else None
                    }
                    search_results.append(result)
                    if i < 3:  # 只打印前3个结果的详细信息
                        file_path = result["metadata"].get("file_path", "未知")
                        print(f"     结果 {i+1}: {file_path}, 距离: {result.get('distance', 'N/A')}")
            
            return search_results
        except Exception as e:
            print(f"   ❌ 搜索过程中出错: {str(e)}")
            raise
    
    def add_image(self, image_path: str, embedding: List, metadata: Dict):
        """
        添加图像到向量数据库
        
        Args:
            image_path: 图像路径
            embedding: 图像嵌入向量
            metadata: 元数据字典
        """
        # 检查向量维度是否与现有数据一致
        collection_count = self.images_collection.count()
        if collection_count > 0:
            # 获取现有数据的维度
            sample_results = self.images_collection.get(limit=1)
            if sample_results["embeddings"] and len(sample_results["embeddings"]) > 0:
                stored_dim = len(sample_results["embeddings"][0])
                new_dim = len(embedding)
                
                if stored_dim != new_dim:
                    error_msg = (
                        f"\n❌ 错误：向量维度不匹配！\n"
                        f"   数据库中的向量维度: {stored_dim}\n"
                        f"   新图像的向量维度: {new_dim}\n"
                        f"\n💡 解决方案：\n"
                        f"   1. 删除旧的向量数据库: rm -rf data/vector_db/images\n"
                        f"   2. 重新索引所有图像: python main.py index_images --directory data/images\n"
                        f"\n   这通常发生在切换模型后（如从Base切换到Large模型）\n"
                    )
                    raise ValueError(error_msg)
        
        self.images_collection.add(
            embeddings=[embedding],
            ids=[image_path],
            metadatas=[metadata]
        )
    
    def search_images(self, query_embedding: List, top_k: int = 5) -> List[Dict]:
        """
        搜索图像
        
        Args:
            query_embedding: 查询向量（文本或图像）
            top_k: 返回前k个结果
            
        Returns:
            搜索结果列表
        """
        try:
            # 检查数据库中是否有数据
            collection_count = self.images_collection.count()
            print(f"   数据库集合中的图像数量: {collection_count}")
            
            if collection_count == 0:
                print(f"   ⚠️  数据库为空，无法搜索")
                return []
            
            # 检查向量维度是否匹配
            # 获取数据库中的一个样本向量来检查维度
            sample_results = self.images_collection.get(limit=1)
            if sample_results["embeddings"] and len(sample_results["embeddings"]) > 0:
                stored_dim = len(sample_results["embeddings"][0])
                query_dim = len(query_embedding)
                
                print(f"   向量维度检查:")
                print(f"     数据库向量维度: {stored_dim}")
                print(f"     查询向量维度: {query_dim}")
                
                if stored_dim != query_dim:
                    error_msg = (
                        f"\n❌ 错误：向量维度不匹配！\n"
                        f"   数据库中的向量维度: {stored_dim}\n"
                        f"   当前查询向量维度: {query_dim}\n"
                        f"\n💡 解决方案：\n"
                        f"   1. 删除旧的向量数据库: rm -rf data/vector_db/images\n"
                        f"   2. 重新索引图像: python main.py index_images --directory data/images\n"
                        f"\n   这通常发生在切换模型后（如从Base切换到Large模型）\n"
                    )
                    raise ValueError(error_msg)
                else:
                    print(f"     ✓ 维度匹配")
            
            print(f"   执行向量相似度搜索...")
            results = self.images_collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            print(f"   查询返回的原始结果:")
            print(f"     IDs数量: {len(results.get('ids', [[]])[0]) if results.get('ids') else 0}")
            print(f"     是否有距离信息: {'distances' in results}")
            
            search_results = []
            if results["ids"] and len(results["ids"][0]) > 0:
                for i in range(len(results["ids"][0])):
                    result = {
                        "id": results["ids"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i] if "distances" in results else None
                    }
                    search_results.append(result)
                    if i < 3:  # 只打印前3个结果的详细信息
                        print(f"     结果 {i+1}: {result['id']}, 距离: {result.get('distance', 'N/A')}")
            
            return search_results
            
        except ValueError as e:
            # 重新抛出维度不匹配的错误
            raise
        except Exception as e:
            # 其他错误，提供更详细的错误信息
            print(f"   ❌ 搜索过程中出错: {str(e)}")
            error_msg = f"搜索图像时出错: {str(e)}\n"
            error_msg += "\n💡 提示：如果这是维度不匹配错误，请重新索引图像：\n"
            error_msg += "   python main.py index_images --directory data/images\n"
            raise RuntimeError(error_msg) from e
    
    def get_paper_by_path(self, file_path: str) -> List[Dict]:
        """
        根据文件路径获取论文的所有块
        
        Args:
            file_path: 文件路径
            
        Returns:
            论文块列表
        """
        results = self.papers_collection.get(
            where={"file_path": file_path}
        )
        
        return results
    
    def get_all_indexed_images(self) -> List[str]:
        """
        获取所有已索引的图像路径列表
        
        Returns:
            图像路径列表
        """
        try:
            results = self.images_collection.get()
            if results and results.get("ids"):
                return results["ids"]
            return []
        except Exception:
            return []
    
    def image_exists(self, image_path: str) -> bool:
        """
        检查图像是否已存在于数据库中
        
        Args:
            image_path: 图像路径
            
        Returns:
            是否存在
        """
        try:
            results = self.images_collection.get(ids=[image_path])
            return results and results.get("ids") and len(results["ids"]) > 0
        except Exception:
            return False

