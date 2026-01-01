"""
论文管理服务
"""
import os
import sys
from pathlib import Path
from typing import List, Dict, Optional

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))
from models.text_embedder import TextEmbedder
from database.vector_db import VectorDB
from utils.pdf_processor import extract_text_from_pdf, chunk_text
from utils.file_utils import get_pdf_files, organize_paper
from config import TOP_K_RESULTS


class PaperService:
    """论文管理服务"""
    
    def __init__(self):
        """初始化服务"""
        self.text_embedder = TextEmbedder()
        self.vector_db = VectorDB()
    
    def add_paper(self, file_path: str, topics: Optional[List[str]] = None, 
                  auto_classify: bool = False) -> Dict:
        """
        添加论文到系统
        
        Args:
            file_path: PDF文件路径
            topics: 主题列表（用于分类）
            auto_classify: 是否自动分类
            
        Returns:
            处理结果字典
        """
        if not os.path.exists(file_path):
            return {"success": False, "error": f"文件不存在: {file_path}"}
        
        if not file_path.lower().endswith('.pdf'):
            return {"success": False, "error": "仅支持PDF文件"}
        
        try:
            # 提取文本
            print(f"正在提取PDF文本: {file_path}")
            text = extract_text_from_pdf(file_path)
            
            if not text:
                return {"success": False, "error": "无法从PDF中提取文本"}
            
            # 分块
            chunks = chunk_text(text)
            print(f"文本已分为 {len(chunks)} 个块")
            
            # 生成嵌入向量
            print("正在生成文本嵌入向量...")
            embeddings = self.text_embedder.encode(chunks).tolist()
            
            # 准备元数据
            file_name = Path(file_path).name
            metadata = {
                "file_path": file_path,
                "file_name": file_name,
                "num_chunks": len(chunks)
            }
            
            if topics:
                metadata["topics"] = ",".join(topics)
            
            # 添加到向量数据库
            print("正在添加到向量数据库...")
            self.vector_db.add_paper_with_embeddings(
                file_path=file_path,
                text_chunks=chunks,
                embeddings=embeddings,
                metadata=metadata
            )
            
            # 自动分类 - 基于语义相似度智能分类
            new_path = file_path
            if auto_classify and topics and len(topics) > 0:
                # 智能分类：计算论文内容与每个主题的相似度
                topic = self._classify_by_similarity(chunks, topics)
                new_path = organize_paper(file_path, topic)
                print(f"论文已分类到主题: {topic} (从 {len(topics)} 个主题中选择)")
            
            return {
                "success": True,
                "file_path": new_path,
                "num_chunks": len(chunks),
                "topics": topics
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def search_papers(self, query: str, top_k: int = None, 
                     return_files_only: bool = False) -> List[Dict]:
        """
        搜索论文
        
        Args:
            query: 查询文本
            top_k: 返回前k个结果
            return_files_only: 是否仅返回文件列表
            
        Returns:
            搜索结果列表
        """
        if top_k is None:
            top_k = TOP_K_RESULTS
        
        # 检查数据库状态
        print(f"\n🔍 数据库状态检查:")
        try:
            paper_count = self.vector_db.papers_collection.count()
            print(f"   数据库中论文块总数: {paper_count}")
            
            if paper_count == 0:
                print(f"   ⚠️  警告: 数据库中没有论文，请先添加论文！")
                print(f"   💡 提示: 运行 'python main.py add_paper <pdf_path> --topics \"...\"'")
                return []
            
            # 获取一些样本数据来检查
            sample_results = self.vector_db.papers_collection.get(limit=min(5, paper_count))
            if sample_results.get("ids") and len(sample_results["ids"]) > 0:
                print(f"   数据库中的论文文件（前5个）:")
                seen_files = set()
                for i, paper_id in enumerate(sample_results["ids"][:5], 1):
                    # 从ID中提取文件路径（格式: file_path_chunk_0）
                    file_path = "_chunk_".join(paper_id.rsplit("_chunk_", 1)[:-1])
                    if file_path not in seen_files:
                        seen_files.add(file_path)
                        print(f"     {len(seen_files)}. {file_path}")
        except Exception as e:
            print(f"   ⚠️  检查数据库状态时出错: {str(e)}")
        
        # 生成查询向量
        print(f"\n📝 生成查询向量:")
        print(f"   查询文本: \"{query}\"")
        query_embedding = self.text_embedder.encode_query(query)
        print(f"   查询向量维度: {len(query_embedding)}")
        print(f"   查询向量前5个值: {query_embedding[:5].tolist()}")
        query_embedding = query_embedding.tolist()
        
        # 搜索
        print(f"\n🔎 执行向量搜索:")
        print(f"   搜索参数: top_k={top_k}")
        results = self.vector_db.search_papers(query_embedding, top_k=top_k)
        
        print(f"   搜索结果数量: {len(results)}")
        if results:
            print(f"   找到 {len(results)} 个相关论文块")
        else:
            print(f"   ⚠️  未找到匹配的论文")
        
        if return_files_only:
            # 仅返回文件路径列表（去重）
            file_paths = list(set([r["metadata"]["file_path"] for r in results]))
            return [{"file_path": fp} for fp in file_paths]
        
        return results
    
    def batch_organize(self, directory: str, topics: List[str]) -> Dict:
        """
        批量整理文件夹中的论文
        
        Args:
            directory: 目录路径
            topics: 主题列表
            
        Returns:
            处理结果
        """
        pdf_files = get_pdf_files(directory)
        
        if not pdf_files:
            return {"success": False, "error": "目录中没有找到PDF文件"}
        
        results = {
            "total": len(pdf_files),
            "success": 0,
            "failed": 0,
            "details": []
        }
        
        print(f"找到 {len(pdf_files)} 个PDF文件，开始批量处理...")
        
        for pdf_file in pdf_files:
            print(f"\n处理文件: {pdf_file}")
            result = self.add_paper(pdf_file, topics=topics, auto_classify=True)
            
            if result["success"]:
                results["success"] += 1
            else:
                results["failed"] += 1
            
            results["details"].append({
                "file": pdf_file,
                "result": result
            })
        
        return results
    
    def _classify_by_similarity(self, text_chunks: List[str], topics: List[str]) -> str:
        """
        基于语义相似度对论文进行分类
        
        Args:
            text_chunks: 论文文本块列表
            topics: 主题列表
            
        Returns:
            最匹配的主题
        """
        if not text_chunks or not topics:
            return topics[0] if topics else "未分类"
        
        # 如果只有一个主题，直接返回
        if len(topics) == 1:
            return topics[0]
        
        # 取前几个文本块作为代表（避免计算量过大）
        representative_chunks = text_chunks[:min(5, len(text_chunks))]
        combined_text = " ".join(representative_chunks)
        
        # 计算论文内容与每个主题的相似度
        try:
            # 生成论文内容的嵌入向量
            paper_embedding = self.text_embedder.encode([combined_text])[0]
            
            # 生成每个主题的嵌入向量
            topic_embeddings = self.text_embedder.encode(topics)
            
            # 计算相似度（余弦相似度）
            import numpy as np
            similarities = []
            for topic_emb in topic_embeddings:
                # 归一化向量
                paper_norm = paper_embedding / (np.linalg.norm(paper_embedding) + 1e-8)
                topic_norm = topic_emb / (np.linalg.norm(topic_emb) + 1e-8)
                # 计算余弦相似度
                similarity = np.dot(paper_norm, topic_norm)
                similarities.append(similarity)
            
            # 选择相似度最高的主题
            best_idx = np.argmax(similarities)
            best_topic = topics[best_idx]
            best_similarity = similarities[best_idx]
            
            print(f"  分类相似度: {best_topic} ({best_similarity:.4f})")
            if len(similarities) > 1:
                print(f"  其他主题相似度: {', '.join([f'{t}({s:.3f})' for t, s in zip(topics, similarities) if t != best_topic])}")
            
            return best_topic
            
        except Exception as e:
            print(f"  警告: 智能分类失败 ({str(e)[:50]})，使用第一个主题")
            return topics[0]
    
    def classify_paper(self, file_path: str, topics: List[str]) -> Dict:
        """
        分类论文（需要先分析内容，然后分类）
        
        注意：这是一个简化版本，实际应该使用LLM来分析论文内容并分类
        这里我们假设用户已经指定了主题
        
        Args:
            file_path: 文件路径
            topics: 主题列表
            
        Returns:
            分类结果
        """
        # 先添加论文
        result = self.add_paper(file_path, topics=topics, auto_classify=True)
        return result

