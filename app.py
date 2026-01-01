#!/usr/bin/env python3
"""
Web界面 - 本地多模态AI智能文献与图像管理助手
使用Streamlit构建
"""
import streamlit as st
import sys
import os
from pathlib import Path
import zipfile
import shutil
import tempfile

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))
from services.paper_service import PaperService
from services.image_service import ImageService
from utils.file_utils import get_pdf_files, get_image_files
from config import PAPERS_DIR, IMAGES_DIR, DATA_DIR

# 页面配置
st.set_page_config(
    page_title="本地AI智能文献与图像管理助手",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化服务（使用缓存避免重复加载模型）
@st.cache_resource
def get_paper_service():
    """获取论文服务（带缓存）"""
    return PaperService()

@st.cache_resource
def get_image_service():
    """获取图像服务（带缓存）"""
    return ImageService()

# 侧边栏导航
st.sidebar.title("📚 AI智能管理助手")
page = st.sidebar.selectbox(
    "选择功能",
    ["🏠 首页", "📄 论文管理", "🖼️ 图像管理", "📊 数据统计"]
)

# 首页
if page == "🏠 首页":
    st.title("🏠 欢迎使用本地AI智能文献与图像管理助手")
    st.markdown("---")
    
    st.markdown("""
    ### 📖 功能简介
    
    本系统提供以下核心功能：
    
    1. **📄 智能文献管理**
       - ✅ 语义搜索：使用自然语言搜索论文内容
       - ✅ 单文件上传：上传单个PDF并自动分类
       - ✅ 批量整理：扫描文件夹，自动识别主题并归档
       - ✅ 文件索引：快速定位相关文献
    
    2. **🖼️ 智能图像管理**
       - ✅ 以文搜图：通过文字描述搜索图像
       - ✅ 批量索引：一键索引整个图像文件夹
    
    ### 🚀 快速开始
    
    1. **准备论文文件夹**：将待整理的PDF文件放在一个文件夹中
    2. **选择主题**：定义分类主题（如：CV, NLP, RL等）
    3. **批量整理**：使用"论文管理"页面的批量整理功能
    4. **搜索使用**：使用语义搜索快速找到需要的文献
    
    ### 📁 数据目录
    
    - **论文存储**：`data/papers/` （按主题分类）
    - **图像存储**：`data/images/`
    - **向量数据库**：`data/vector_db/`
    """)
    
    # 显示目录结构
    st.markdown("### 📂 当前目录结构")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**论文目录**")
        if os.path.exists(PAPERS_DIR):
            papers = [d for d in os.listdir(PAPERS_DIR) if os.path.isdir(os.path.join(PAPERS_DIR, d))]
            if papers:
                for p in papers:
                    count = len(get_pdf_files(os.path.join(PAPERS_DIR, p)))
                    st.write(f"- {p} ({count} 篇)")
            else:
                st.write("暂无分类")
        else:
            st.write("目录不存在")
    
    with col2:
        st.markdown("**图像目录**")
        if os.path.exists(IMAGES_DIR):
            images = get_image_files(str(IMAGES_DIR))
            st.write(f"已索引: {len(images)} 张图像")
        else:
            st.write("目录不存在")

# 论文管理页面
elif page == "📄 论文管理":
    st.title("📄 智能文献管理")
    st.markdown("---")
    
    paper_service = get_paper_service()
    
    # 功能选择
    tab1, tab2, tab3, tab4 = st.tabs(["📤 上传论文", "🔍 语义搜索", "📦 批量整理", "📋 文件索引"])
    
    # Tab 1: 上传论文
    with tab1:
        st.header("📤 上传并分类论文")
        
        # 方式1: 单文件上传
        st.subheader("方式1: 单文件上传")
        uploaded_file = st.file_uploader("选择PDF文件", type=['pdf'], key="single_upload")
        
        col1, col2 = st.columns(2)
        with col1:
            topics_input = st.text_input(
                "主题列表（用逗号分隔）",
                value="CV,NLP,RL",
                help="例如: CV,NLP,RL"
            )
        with col2:
            auto_classify = st.checkbox("自动分类到主题文件夹", value=True)
        
        if st.button("上传并处理", key="upload_single"):
            if uploaded_file is not None:
                # 保存上传的文件到临时目录
                with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                    tmp_file.write(uploaded_file.read())
                    tmp_path = tmp_file.name
                
                try:
                    topics_list = [t.strip() for t in topics_input.split(',')] if topics_input else None
                    
                    with st.spinner("正在处理论文..."):
                        result = paper_service.add_paper(
                            tmp_path,
                            topics=topics_list,
                            auto_classify=auto_classify
                        )
                    
                    if result["success"]:
                        st.success(f"✅ 成功添加论文！")
                        st.json(result)
                        # 删除临时文件
                        os.unlink(tmp_path)
                    else:
                        st.error(f"❌ 处理失败: {result.get('error', '未知错误')}")
                        os.unlink(tmp_path)
                except Exception as e:
                    st.error(f"❌ 发生错误: {str(e)}")
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)
            else:
                st.warning("请先选择PDF文件")
        
        st.markdown("---")
        
        # 方式2: 批量上传（ZIP文件）
        st.subheader("方式2: 批量上传（ZIP压缩包）")
        uploaded_zip = st.file_uploader("选择ZIP压缩包（包含PDF文件）", type=['zip'], key="zip_upload")
        
        if uploaded_zip is not None:
            zip_topics = st.text_input(
                "主题列表（用逗号分隔）",
                value="CV,NLP,RL",
                help="例如: CV,NLP,RL",
                key="zip_topics"
            )
            zip_auto_classify = st.checkbox("自动分类到主题文件夹", value=True, key="zip_classify")
            
            if st.button("解压并批量处理", key="process_zip"):
                with tempfile.TemporaryDirectory() as tmp_dir:
                    try:
                        # 保存ZIP文件
                        zip_path = os.path.join(tmp_dir, "uploaded.zip")
                        with open(zip_path, 'wb') as f:
                            f.write(uploaded_zip.read())
                        
                        # 解压ZIP文件
                        extract_dir = os.path.join(tmp_dir, "extracted")
                        os.makedirs(extract_dir, exist_ok=True)
                        
                        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                            zip_ref.extractall(extract_dir)
                        
                        # 批量处理
                        topics_list = [t.strip() for t in zip_topics.split(',')] if zip_topics else None
                        
                        with st.spinner("正在批量处理论文..."):
                            result = paper_service.batch_organize(extract_dir, topics_list)
                        
                        st.success(f"✅ 批量处理完成！")
                        st.json({
                            "总计": result['total'],
                            "成功": result['success'],
                            "失败": result['failed']
                        })
                        
                        # 显示失败的文件
                        if result['failed'] > 0:
                            st.warning("部分文件处理失败：")
                            for detail in result['details']:
                                if not detail['result']['success']:
                                    st.write(f"- {detail['file']}: {detail['result'].get('error', '未知错误')}")
                    
                    except Exception as e:
                        st.error(f"❌ 处理ZIP文件时发生错误: {str(e)}")
    
    # Tab 2: 语义搜索
    with tab2:
        st.header("🔍 语义搜索论文")
        
        search_query = st.text_input(
            "输入搜索查询",
            placeholder="例如：Transformer的核心架构是什么？",
            key="search_query"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            top_k = st.slider("返回结果数量", 1, 20, 5, key="search_top_k")
        with col2:
            files_only = st.checkbox("仅显示文件列表", key="files_only")
        
        if st.button("搜索", key="search_btn"):
            if search_query:
                with st.spinner("正在搜索..."):
                    results = paper_service.search_papers(
                        search_query,
                        top_k=top_k,
                        return_files_only=files_only
                    )
                
                if results:
                    st.success(f"找到 {len(results)} 个相关结果")
                    
                    if files_only:
                        st.markdown("### 📋 相关文件列表")
                        for i, result in enumerate(results, 1):
                            st.write(f"{i}. `{result['file_path']}`")
                    else:
                        st.markdown("### 📄 搜索结果详情")
                        for i, result in enumerate(results, 1):
                            with st.expander(f"结果 {i}: {Path(result['metadata']['file_path']).name}"):
                                st.write(f"**文件路径**: `{result['metadata']['file_path']}`")
                                if result.get('distance'):
                                    similarity = 1 - result['distance']
                                    st.write(f"**相似度**: {similarity:.4f}")
                                st.write(f"**文本片段**:")
                                st.text(result['document'][:500] + "...")
                else:
                    st.info("未找到相关论文")
            else:
                st.warning("请输入搜索查询")
    
    # Tab 3: 批量整理
    with tab3:
        st.header("📦 批量整理文件夹")
        st.markdown("""
        此功能可以扫描指定文件夹中的所有PDF文件，自动识别主题并归档到相应目录。
        
        **使用步骤**：
        1. 准备一个包含PDF文件的文件夹
        2. 输入文件夹路径
        3. 指定主题列表
        4. 点击"开始整理"
        """)
        
        folder_path = st.text_input(
            "文件夹路径",
            placeholder="/path/to/papers/folder",
            help="输入包含PDF文件的文件夹路径"
        )
        
        batch_topics = st.text_input(
            "主题列表（用逗号分隔）",
            value="CV,NLP,RL",
            help="例如: CV,NLP,RL",
            key="batch_topics"
        )
        
        if st.button("开始批量整理", key="batch_organize_btn"):
            if folder_path and os.path.exists(folder_path):
                topics_list = [t.strip() for t in batch_topics.split(',')] if batch_topics else []
                
                if topics_list:
                    with st.spinner("正在批量整理..."):
                        result = paper_service.batch_organize(folder_path, topics_list)
                    
                    st.success("✅ 批量整理完成！")
                    
                    # 显示统计信息
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("总计", result['total'])
                    with col2:
                        st.metric("成功", result['success'], delta=f"{result['success']/result['total']*100:.1f}%")
                    with col3:
                        st.metric("失败", result['failed'])
                    
                    # 显示详细信息
                    with st.expander("查看详细信息"):
                        st.json(result)
                    
                    # 显示失败的文件
                    if result['failed'] > 0:
                        st.warning("以下文件处理失败：")
                        for detail in result['details']:
                            if not detail['result']['success']:
                                st.write(f"- `{detail['file']}`: {detail['result'].get('error', '未知错误')}")
                else:
                    st.warning("请至少指定一个主题")
            else:
                st.error("文件夹路径无效或不存在")
        
        # 快速创建测试文件夹
        st.markdown("---")
        st.subheader("💡 提示")
        st.info("""
        如果你想测试批量整理功能，可以：
        1. 创建一个测试文件夹（如：`data/pending_papers/`）
        2. 将一些PDF文件放入该文件夹
        3. 在上面的输入框中输入文件夹路径
        4. 点击"开始批量整理"
        """)
    
    # Tab 4: 文件索引
    with tab4:
        st.header("📋 文件索引")
        st.markdown("查看已索引的论文文件")
        
        if st.button("刷新索引", key="refresh_index"):
            st.rerun()
        
        # 显示已分类的论文
        if os.path.exists(PAPERS_DIR):
            topics = [d for d in os.listdir(PAPERS_DIR) if os.path.isdir(os.path.join(PAPERS_DIR, d))]
            
            if topics:
                selected_topic = st.selectbox("选择主题", ["全部"] + topics)
                
                all_files = []
                if selected_topic == "全部":
                    for topic in topics:
                        files = get_pdf_files(os.path.join(PAPERS_DIR, topic))
                        all_files.extend(files)
                else:
                    all_files = get_pdf_files(os.path.join(PAPERS_DIR, selected_topic))
                
                st.write(f"**找到 {len(all_files)} 个文件**")
                
                for i, file_path in enumerate(all_files, 1):
                    st.write(f"{i}. `{file_path}`")
            else:
                st.info("暂无已分类的论文")
        else:
            st.info("论文目录不存在")

# 图像管理页面
elif page == "🖼️ 图像管理":
    st.title("🖼️ 智能图像管理")
    st.markdown("---")
    
    image_service = get_image_service()
    
    tab1, tab2, tab3 = st.tabs(["📤 上传图像", "🔍 以文搜图", "📦 批量索引"])
    
    # Tab 1: 上传图像
    with tab1:
        st.header("📤 上传图像")
        
        uploaded_images = st.file_uploader(
            "选择图像文件",
            type=['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'],
            accept_multiple_files=True,
            key="image_upload"
        )
        
        if st.button("上传并索引", key="upload_images"):
            if uploaded_images:
                success_count = 0
                fail_count = 0
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for i, uploaded_image in enumerate(uploaded_images):
                    # 保存到临时文件
                    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_image.name).suffix) as tmp_file:
                        tmp_file.write(uploaded_image.read())
                        tmp_path = tmp_file.name
                    
                    try:
                        result = image_service.add_image(tmp_path)
                        if result["success"]:
                            # 移动到images目录
                            dest_path = IMAGES_DIR / uploaded_image.name
                            shutil.move(tmp_path, dest_path)
                            success_count += 1
                        else:
                            fail_count += 1
                            os.unlink(tmp_path)
                    except Exception as e:
                        fail_count += 1
                        if os.path.exists(tmp_path):
                            os.unlink(tmp_path)
                    
                    progress_bar.progress((i + 1) / len(uploaded_images))
                    status_text.text(f"处理中: {i+1}/{len(uploaded_images)}")
                
                st.success(f"✅ 成功上传 {success_count} 张图像，失败 {fail_count} 张")
            else:
                st.warning("请先选择图像文件")
    
    # Tab 2: 以文搜图
    with tab2:
        st.header("🔍 以文搜图")
        
        image_query = st.text_input(
            "输入图像描述",
            placeholder="例如：海边的日落",
            key="image_query"
        )
        
        image_top_k = st.slider("返回结果数量", 1, 20, 5, key="image_top_k")
        
        if st.button("搜索图像", key="search_image_btn"):
            if image_query:
                with st.spinner("正在搜索..."):
                    results = image_service.search_images(image_query, top_k=image_top_k)
                
                if results:
                    st.success(f"找到 {len(results)} 张相关图像")
                    
                    # 显示图像
                    cols = st.columns(min(len(results), 3))
                    for i, result in enumerate(results):
                        with cols[i % 3]:
                            image_path = result['id']
                            if os.path.exists(image_path):
                                st.image(image_path, use_container_width=True)
                                st.caption(f"相似度: {1 - result['distance']:.4f}" if result.get('distance') else "")
                                st.caption(f"`{Path(image_path).name}`")
                else:
                    st.info("未找到相关图像")
            else:
                st.warning("请输入图像描述")
    
    # Tab 3: 批量索引
    with tab3:
        st.header("📦 批量索引图像目录")
        
        image_dir = st.text_input(
            "图像文件夹路径",
            placeholder="/path/to/images/folder",
            help="输入包含图像文件的文件夹路径",
            key="image_dir"
        )
        
        if st.button("开始索引", key="index_images_btn"):
            if image_dir and os.path.exists(image_dir):
                with st.spinner("正在索引图像..."):
                    result = image_service.index_directory(image_dir)
                
                if result.get("success", True):
                    st.success("✅ 索引完成！")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("总计", result['total'])
                    with col2:
                        st.metric("成功", result['success'])
                    with col3:
                        st.metric("失败", result['failed'])
                else:
                    st.error(f"❌ 索引失败: {result.get('error', '未知错误')}")
            else:
                st.error("文件夹路径无效或不存在")

# 数据统计页面
elif page == "📊 数据统计":
    st.title("📊 数据统计")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 论文统计")
        if os.path.exists(PAPERS_DIR):
            topics = [d for d in os.listdir(PAPERS_DIR) if os.path.isdir(os.path.join(PAPERS_DIR, d))]
            total_papers = 0
            
            for topic in topics:
                count = len(get_pdf_files(os.path.join(PAPERS_DIR, topic)))
                total_papers += count
                st.write(f"- **{topic}**: {count} 篇")
            
            st.metric("总计论文数", total_papers)
        else:
            st.info("暂无论文数据")
    
    with col2:
        st.subheader("🖼️ 图像统计")
        if os.path.exists(IMAGES_DIR):
            images = get_image_files(str(IMAGES_DIR))
            st.metric("已索引图像数", len(images))
        else:
            st.info("暂无图像数据")

# 运行应用
if __name__ == "__main__":
    pass

