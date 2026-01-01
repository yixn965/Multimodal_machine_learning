# 📚 本地 AI 智能文献与图像管理助手

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**基于多模态AI的智能文献与图像管理系统**

[功能特性](#-核心功能) • [快速开始](#-快速开始) • [使用指南](#-使用指南) • [结果展示](#-运行结果展示)

</div>

---

## 📋 项目简介

本项目是一个**基于Python的本地多模态AI智能助手**，旨在解决本地大量文献和图像素材管理困难的问题。不同于传统的文件名搜索，本项目利用**多模态神经网络技术**，实现对内容的**语义搜索**和**自动分类**。

### 🎯 项目任务

- ✅ **智能文献管理**：语义搜索、自动分类、批量整理
- ✅ **智能图像管理**：以文搜图、批量索引
- ✅ **本地化部署**：完全离线运行，保护隐私
- ✅ **模块化设计**：易于扩展和维护

---

## ✨ 核心功能

### 📄 智能文献管理

| 功能 | 描述 | 状态 |
|------|------|------|
| 🔍 **语义搜索** | 使用自然语言提问，基于语义理解返回相关论文 | ✅ 已实现 |
| 📁 **自动分类** | 根据论文内容智能分类到指定主题文件夹 | ✅ 已实现 |
| 📦 **批量整理** | 一键整理混乱文件夹，自动识别主题并归档 | ✅ 已实现 |
| 📋 **文件索引** | 快速定位相关文献，支持仅返回文件列表 | ✅ 已实现 |

### 🖼️ 智能图像管理

| 功能 | 描述 | 状态 |
|------|------|------|
| 🔎 **以文搜图** | 通过文字描述搜索匹配的图像 | ✅ 已实现 |
| 📥 **批量索引** | 一键索引整个图像文件夹 | ✅ 已实现 |

---

## 🤖 使用的模型与API

### 核心模型

| 模型类型 | 模型名称 | 用途 | 来源 |
|---------|---------|------|------|
| 📝 **文本嵌入** | `sentence-transformers/all-MiniLM-L6-v2` | 论文文本向量化 | SentenceTransformers |
| 🖼️ **图像嵌入** | `openai/clip-vit-large-patch14` | 图像向量化、图文匹配 | OpenAI CLIP |
| 💾 **向量数据库** | `ChromaDB` | 向量存储与检索 | ChromaDB |

### 技术栈

```
┌─────────────────────────────────────────┐
│         技术架构                        │
├─────────────────────────────────────────┤
│ 文本处理: PyPDF2, pdfplumber           │
│ 深度学习: PyTorch, Transformers         │
│ 向量数据库: ChromaDB                    │
│ 命令行: Click                           │
│ Web界面: Streamlit                      │
└─────────────────────────────────────────┘
```

---

## 🛠️ 环境要求

### 系统要求

- **操作系统**:Linux
- **Python版本**: Python 3.11
- **内存**: 40GB 
- **GPU**: NVIDIA GPU

### 依赖安装

```bash
# 安装所有依赖
pip install -r requirements.txt
```

**主要依赖包**：
- `sentence-transformers>=2.2.0` - 文本嵌入模型
- `torch>=2.0.0` - 深度学习框架
- `transformers>=4.30.0` - Transformer模型
- `chromadb>=0.4.0` - 向量数据库
- `streamlit>=1.28.0` - Web界面
- `click>=8.1.0` - 命令行工具

---

## 📁 项目目录结构

```
Local_Multimodal_AI_Agent/
├── 📄 main.py                 # 统一命令行入口
├── 🌐 app.py                    # Web界面入口
├── ⚙️ config.py                 # 配置文件
├── 📋 requirements.txt          # 依赖列表
├── 🚀 run.sh                    # 完整验证脚本
├── 📂 scripts/                  # 功能脚本目录
│   ├── add_paper.sh             # 添加论文脚本
│   ├── search_paper.sh          # 搜索论文脚本
│   ├── batch_organize.sh        # 批量整理脚本
│   ├── search_image.sh          # 以文搜图脚本
│   ├── add_image.sh             # 添加图像脚本
│   └── index_images.sh          # 索引图像脚本
│
├── 📂 models/                 # 模型模块
│   ├── text_embedder.py       # 文本嵌入模型
│   └── image_embedder.py      # 图像嵌入模型
│
├── 📂 database/               # 数据库模块
│   └── vector_db.py           # 向量数据库管理
│
├── 📂 services/               # 服务模块
│   ├── paper_service.py       # 论文管理服务
│   └── image_service.py       # 图像管理服务
│
├── 📂 utils/                  # 工具模块
│   ├── pdf_processor.py       # PDF处理工具
│   ├── file_utils.py          # 文件工具
│   └── logger.py              # 日志工具
│
├── 📂 data/                   # 数据目录
│   ├── pending_papers/        # 待整理的论文
│   ├── papers/                # 分类后的论文（按主题）
│   │   ├── quantization/
│   │   ├── 3d_Gaussian/
│   │   ├── 3d_reconstruction/
│   │   └── slam/
│   ├── images/                # 图像文件
│   └── vector_db/             # 向量数据库（自动管理）
│
└── 📂 output/                 # 输出目录
    ├── add_paper_*.txt        # 添加论文日志
    ├── search_paper_*.txt     # 搜索论文日志
    ├── search_image_*.txt     # 搜索图像日志
    ├── batch_organize_*.txt   # 批量整理日志
    ├── add_image_*.txt        # 添加图像日志
    └── index_images_*.txt     # 索引图像日志
```

---

## 🚀 快速开始

### 1. 进入项目

```bash
cd Local_Multimodal_AI_Agent
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 准备数据

```bash
# 创建待整理文件夹
mkdir -p data/pending_papers
mkdir -p data/images

# 将PDF文件放入待整理文件夹
cp ~/Downloads/*.pdf data/pending_papers/
```

### 4. 运行验证

```bash
# 方式1: 运行完整验证脚本
bash run.sh

# 方式2: 使用独立功能脚本
./scripts/search_paper.sh "diffusion" --top-k 5
./scripts/search_image.sh "花" --top-k 5
./scripts/index_images.sh --directory data/images
```

---

## 📖 使用指南

### 📄 论文管理命令

#### 1️⃣ 添加/分类论文

```bash
# 单文件处理
python main.py add_paper paper.pdf \
  --topics "CV,NLP,RL" \
  --auto-classify \
  --save-log \
  --output-dir output

# 批量处理目录（自动检测）
python main.py add_paper data/pending_papers \
  --topics "quantization,3d_Gaussian,3d_reconstruction,slam" \
  --auto-classify \
  --save-log \
  --output-dir output
```

**参数说明**：
- `<path>`: PDF文件路径或目录路径
- `--topics`: 主题列表（批量处理时必需）
- `--auto-classify`: 自动分类到主题文件夹
- `--save-log`: 保存日志到文件
- `--output-dir`: 日志输出目录

#### 2️⃣ 搜索论文

```bash
# 基本搜索
python main.py search_paper "diffusion" --top-k 5

# 仅返回文件列表
python main.py search_paper "test-time training" --files-only

# 自定义返回数量
python main.py search_paper "quantization" --top-k 10
```

**参数说明**：
- `<query>`: 搜索查询文本
- `--top-k`: 返回前K个结果（默认5）
- `--files-only`: 仅返回文件列表

#### 3️⃣ 批量整理论文

```bash
python main.py batch_organize data/pending_papers \
  --topics "quantization,3d_Gaussian,3d_reconstruction,slam" \
  --save-log \
  --output-dir output
```

### 🖼️ 图像管理命令

#### 4️⃣ 以文搜图

```bash
# 基本搜索
python main.py search_image "人脸" --top-k 5

# 自定义返回数量
python main.py search_image "大象" --top-k 10
```

#### 5️⃣ 添加图像

```bash
python main.py add_image photo.jpg --save-log --output-dir output
```

#### 6️⃣ 索引图像目录

```bash
# 使用默认目录
python main.py index_images

# 指定目录
python main.py index_images --directory data/images
```

---

## 📊 运行结果展示

所有命令的执行结果都会自动保存到 `output/` 目录，文件名包含时间戳。以下是实际运行结果的展示：

### 🔍 1. 论文搜索结果

**命令**: `python main.py search_paper "diffusion" --top-k 5 --save-log --output-dir output`

**实际输出** (`output/search_paper_*.txt`):

```
=== 搜索论文 ===
开始时间: 2026-01-01 16:23:05
查询: diffusion
返回前 5 个结果

🔍 数据库状态检查:
   数据库中论文块总数: 150
   数据库中的论文文件（前5个）:
     1. data/papers/quantization/paper1.pdf
     2. data/papers/3d_Gaussian/paper2.pdf
     ...

📝 生成查询向量:
   查询文本: "diffusion"
   查询向量维度: 384

🔎 执行向量搜索:
   搜索参数: top_k=5
   数据库集合中的论文块数量: 150
   找到 5 个相关论文块

搜索结果:

1. 文件: data/papers/diffusion/MAR.pdf
   相似度: 0.7837
   文本片段: Diffusion policy: Visuomotor policy learning via action diffusion...

2. 文件: data/papers/diffusion/Animatediff.pdf
   相似度: 0.7548
   文本片段: Latent Diffusion Model (Rombach et al., 2022) for high-quality...

3. 文件: data/papers/diffusion/LDM.pdf
   相似度: 0.7496
   文本片段: Diffusion models for high fidelity image generation...

结束时间: 2026-01-01 16:23:12
```

**关键信息**：
- ✅ 显示数据库状态（论文块总数、文件列表）
- ✅ 显示查询向量生成信息
- ✅ 显示搜索结果（文件路径、相似度、文本片段）
- 📄 完整日志保存在 `output/search_paper_*.txt`

---

### 📦 2. 批量整理结果

**命令**: `python main.py batch_organize data/pending_papers --topics "quantization,3d_Gaussian,3d_reconstruction,slam" --save-log --output-dir output`

**实际输出** (`output/batch_organize_*.txt`):

```
=== 批量整理论文 ===
开始时间: 2025-12-31 20:43:58
目录: data/pending_papers
主题: quantization,3d_Gaussian,3d_reconstruction,slam

找到 96 个PDF文件，开始批量处理...

处理文件: data/pending_papers/GOBO.pdf
正在提取PDF文本: data/pending_papers/GOBO.pdf
文本已分为 181 个块
正在生成文本嵌入向量...
正在添加到向量数据库...
  分类相似度: quantization (0.1488)
  其他主题相似度: 3d_Gaussian(0.014), 3d_reconstruction(0.016), slam(0.000)
论文已分类到主题: quantization (从 4 个主题中选择)

处理文件: data/pending_papers/VS-QUANT.pdf
正在提取PDF文本: data/pending_papers/VS-QUANT.pdf
文本已分为 123 个块
正在生成文本嵌入向量...
正在添加到向量数据库...
  分类相似度: quantization (0.4236)
  其他主题相似度: 3d_Gaussian(0.083), 3d_reconstruction(0.148), slam(0.000)
论文已分类到主题: quantization (从 4 个主题中选择)

...

=== 批量整理完成 ===
总计: 96 个文件
成功: 96 个
失败: 0 个

结束时间: 2025-12-31 20:45:22
```

**关键信息**：
- ✅ 显示处理进度（每个文件的处理状态）
- ✅ 显示智能分类结果（相似度计算）
- ✅ 显示最终统计（成功/失败数量）
- ✅ 论文自动分类到对应主题文件夹
- 📄 完整日志保存在 `output/batch_organize_*.txt`

---

### 🔎 3. 图像搜索结果

**命令**: `python main.py search_image "动物" --top-k 5 --save-log --output-dir output`

**实际输出** (`output/search_image_*.txt`):

```
=== 搜索图像 ===
开始时间: 2026-01-01 16:58:06
查询: 动物
返回前 5 个结果

加载图像嵌入模型: openai/clip-vit-large-patch14 (设备: cuda)
图像嵌入模型加载完成

🔍 数据库状态检查:
   数据库中图像总数: 594
   已索引的图像文件（前10个）:
     1. data/images/35049.jpg
     2. data/images/04451.png
     3. data/images/46904.png
     ... 还有 584 个文件

📝 生成查询向量:
   查询文本: "动物"
   查询向量维度: 768

🔎 执行向量搜索:
   搜索参数: top_k=5
   数据库集合中的图像数量: 594
   找到 5 个相关图像

搜索结果:

1. 文件: data/images/246009.jpg
   相似度: 0.3930

2. 文件: data/images/334025.jpg
   相似度: 0.3748

3. 文件: data/images/279005.jpg
   相似度: 0.3690

4. 文件: data/images/65084.jpg
   相似度: 0.3652

5. 文件: data/images/249021.jpg
   相似度: 0.3561

结束时间: 2026-01-01 16:58:13
```

**关键信息**：
- ✅ 显示数据库状态（图像总数、已索引文件列表）
- ✅ 显示使用的模型（CLIP-ViT-Large）
- ✅ 显示查询向量信息（维度768）
- ✅ 显示搜索结果（文件路径、相似度）
- 📄 完整日志保存在 `output/search_image_*.txt`

---

### 📥 4. 图像索引结果

**命令**: `python main.py index_images --directory data/images --save-log --output-dir output`

**实际输出** (`output/index_images_*.txt`):

```
================================================================================
=== 索引图像目录 ===
================================================================================
开始时间: 2026-01-01 16:58:33
目标目录: data/images
================================================================================

加载图像嵌入模型: openai/clip-vit-large-patch14 (设备: cuda)
图像嵌入模型加载完成

📊 索引前状态:
   数据库中已有图像数量: 594
   已存在的图像文件:
     - data/images/00357.png
     - data/images/00480.png
     ... 还有 584 个文件

📁 目录扫描结果:
   扫描目录: data/images
   找到图像文件: 297 个

   文件列表:
      1. [✓] data/images/35049.jpg  (已存在)
      2. [✓] data/images/04451.png  (已存在)
      3. [○] data/images/new_image.jpg  (新文件)
      ...

📋 文件分类:
   新文件（需要索引）: 5 个
   已存在文件（跳过）: 292 个

🚀 开始索引 5 个新文件...
================================================================================

[1/5] 正在处理: data/images/new_image.jpg
  ✓ 成功索引
[2/5] 正在处理: data/images/another.jpg
  ✓ 成功索引
...

================================================================================

📊 索引后状态:
   数据库中图像总数: 599
   本次新增: 5 个
   本次跳过: 292 个
   本次失败: 0 个

================================================================================
=== 索引完成 ===
================================================================================
📊 统计信息:
   目录中总文件数: 297 个
   新文件（已索引）: 5 个
   已存在文件（跳过）: 292 个
   失败文件: 0 个

结束时间: 2026-01-01 16:59:15
```

**关键信息**：
- ✅ 显示索引前后状态对比
- ✅ 显示文件分类（新文件 vs 已存在文件）
- ✅ 显示处理进度和结果
- ✅ 显示最终统计信息
- 📄 完整日志保存在 `output/index_images_*.txt`

---

## 📍 结果查看位置

### 📂 输出文件位置

所有命令的执行结果都会自动保存到 `output/` 目录，文件名格式为 `功能名_YYYYMMDD_HHMMSS.txt`：

```
output/
├── 📄 add_paper_20260101_163926.txt        # 添加论文日志
├── 📄 batch_organize_20260101_164422.txt   # 批量整理日志
├── 📄 search_paper_20260101_170626.txt     # 搜索论文日志
├── 📄 search_image_20260101_170731.txt      # 搜索图像日志
├── 📄 index_images_20260101_171102.txt      # 索引图像日志
└── 📄 add_image_20260101_*.txt              # 添加图像日志
```

**查看日志**：
```bash
# 查看最新的搜索结果
ls -t output/search_paper_*.txt | head -1 | xargs cat

# 查看最新的索引结果
ls -t output/index_images_*.txt | head -1 | xargs cat
```

### 📁 分类后的论文位置

批量整理后，论文会按主题分类到：

```
data/papers/
├── 📂 quantization/          # 量化相关论文
├── 📂 3d_Gaussian/          # 3D高斯相关论文
├── 📂 3d_reconstruction/     # 3D重建相关论文
└── 📂 slam/                  # SLAM相关论文
```

### 💾 向量数据库位置

向量索引存储在：

```
data/vector_db/              # ChromaDB数据库（自动管理）
```

---

## 🎯 功能特性详解

### 🧠 智能分类算法

系统使用**语义相似度计算**进行智能分类：

1. **文本提取**: 从PDF中提取文本内容
2. **文本分块**: 将长文本分成多个块（每块500字符）
3. **向量化**: 使用SentenceTransformers生成嵌入向量
4. **相似度计算**: 计算论文与每个主题的余弦相似度
5. **智能选择**: 选择相似度最高的主题进行分类

**示例**：
```
论文: VS-QUANT.pdf
相似度计算:
  • quantization: 0.4236 ⭐ (最高)
  • 3d_Gaussian: 0.083
  • 3d_reconstruction: 0.148
  • slam: 0.000

→ 分类到: quantization
```

### 🔍 语义搜索原理

1. **查询向量化**: 将搜索查询转换为向量
2. **向量检索**: 在向量数据库中搜索相似向量
3. **结果排序**: 按相似度排序返回结果
4. **片段提取**: 返回最相关的文本片段

---

## 🌐 Web界面使用

除了命令行和脚本，项目还提供了Web界面：

```bash
# 启动Web界面
streamlit run app.py

# 或使用启动脚本
bash start_web.sh
```

访问 `http://localhost:8501` 即可使用图形化界面。

**Web界面功能**：
- 📤 上传论文/图像
- 🔍 语义搜索（论文和图像）
- 📦 批量整理
- 📊 数据统计和可视化

---

## 📝 命令速查表

### 方式1: 使用独立脚本（推荐）

| 功能 | 脚本命令 | 示例 |
|------|---------|------|
| 📄 添加论文 | `./scripts/add_paper.sh <path> [options]` | `./scripts/add_paper.sh paper.pdf --topics "CV" --auto-classify` |
| 🔍 搜索论文 | `./scripts/search_paper.sh <query> [options]` | `./scripts/search_paper.sh "diffusion" --top-k 5` |
| 📦 批量整理 | `./scripts/batch_organize.sh <dir> --topics "..."` | `./scripts/batch_organize.sh data/papers --topics "CV,NLP"` |
| 🔎 搜索图像 | `./scripts/search_image.sh <query> [options]` | `./scripts/search_image.sh "花" --top-k 5` |
| 📥 添加图像 | `./scripts/add_image.sh <path>` | `./scripts/add_image.sh image.jpg` |
| 📂 索引图像 | `./scripts/index_images.sh [options]` | `./scripts/index_images.sh --directory data/images` |

### 方式2: 使用命令行

| 功能 | 命令 | 必需参数 | 可选参数 |
|------|------|---------|---------|
| 📄 添加论文 | `python main.py add_paper <path>` | `path` | `--topics`, `--auto-classify`, `--save-log`, `--output-dir` |
| 🔍 搜索论文 | `python main.py search_paper <query>` | `query` | `--top-k`, `--files-only`, `--save-log`, `--output-dir` |
| 📦 批量整理 | `python main.py batch_organize <dir> --topics "..."` | `dir`, `--topics` | `--save-log`, `--output-dir` |
| 🔎 搜索图像 | `python main.py search_image <query>` | `query` | `--top-k`, `--save-log`, `--output-dir` |
| 📥 添加图像 | `python main.py add_image <path>` | `path` | `--save-log`, `--output-dir` |
| 📂 索引图像 | `python main.py index_images` | - | `--directory`, `--save-log`, `--output-dir` |

---

## 🎨 项目亮点

- ✨ **智能分类**: 基于语义相似度的自动分类
- 🚀 **高效检索**: 向量数据库快速搜索
- 📊 **完整日志**: 所有操作自动保存日志
- 🔒 **本地部署**: 完全离线，保护隐私
- 🎯 **易于使用**: 命令行和Web界面双重支持
- 🔧 **模块化设计**: 易于扩展和维护

---

## 📚 技术文档

- [详细使用说明](readme.md) - 完整的功能说明
- [快速开始指南](QUICKSTART.md) - 快速上手教程
- [接口规范](readme.md#52-评测接口规范) - 命令格式规范

---



## 📄 许可证

本项目仅供学习和研究使用。

---

<div align="center">

Made with ❤️ by Jing Gao 

</div>
