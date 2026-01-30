# 智能餐厅管理系统

## 项目简介

这是一个整合了 **RAG（检索增强生成）** 和 **智能体（Agent）** 技术的智能餐厅管理系统。系统通过大语言模型提供智能对话、菜品推荐、配送范围查询等功能。

## 技术栈

### 后端
- **Python 3.8+**
- **FastAPI** - Web框架
- **LangChain** - 大语言模型应用框架
- **MySQL** - 关系型数据库
- **Pinecone** - 向量数据库（菜品语义搜索）
- **ChromaDB** - 向量数据库（RAG知识库）
- **DashBcope** - 阿里云通义千问API
- **BGE** - 中文嵌入模型

### 前端
- **Vue 3** - 前端框架
- **Vite** - 构建工具
- **Element Plus** - UI组件库
- **Axios** - HTTP客户端

## 核心功能

### 1. 智能对话助手（RAG + 智能体）
- 自动识别用户意图（菜品推荐、知识查询、配送查询、一般对话）
- 整合RAG知识库回答餐厅相关问题
- 基于向量语义搜索推荐菜品
- 支持多轮对话

### 2. 配送范围查询
- 集成高德地图API
- 支持步行、骑行、驾车三种路径规划
- 实时计算距离和预计送达时间
- 自动判断是否在配送范围内

### 3. 菜品管理
- 展示完整菜品列表
- 支持按分类、辣度、价格等筛选
- 菜品向量化存储（支持语义搜索）
- 推荐菜品高亮显示

### 4. RAG知识库
- 支持PDF、Word、TXT等多种文档格式
- 自动分块和向量化
- 基于语义检索相关知识

## 项目结构

```
intelligent_restaurant/
├── backend/                 # 后端项目
│   ├── api/                # API接口层
│   │   └── main.py        # FastAPI路由定义
│   ├── agent/              # 智能体模块
│   │   └── assistant.py   # LLM助手
│   ├── service/            # 业务逻辑层
│   │   └── restaurant_service.py
│   ├── tools/              # 工具模块
│   │   ├── db_tool.py     # MySQL数据库工具
│   │   ├── amap_tool.py   # 高德地图工具
│   │   ├── pinecone_tool.py # Pinecone向量数据库
│   │   └── rag_tool.py   # RAG工具
│   ├── rag/                # RAG模块
│   │   ├── rag_service.py  # RAG服务
│   │   └── knowledge_base/ # 知识库目录
│   ├── config/             # 配置模块
│   │   └── settings.py    # 配置管理
│   ├── requirements.txt    # Python依赖
│   ├── .env               # 环境变量
│   └── run.py             # 启动脚本
├── frontend/              # 前端项目
│   ├── src/
│   │   ├── components/    # Vue组件
│   │   │   ├── ChatAssistant.vue
│   │   │   ├── DeliveryChecker.vue
│   │   │   └── MenuDisplay.vue
│   │   ├── api/          # API调用
│   │   ├── App.vue       # 主组件
│   │   └── main.js       # 入口文件
│   ├── package.json
│   └── vite.config.js
├── start.bat              # 后端启动脚本
├── frontend_start.bat     # 前端启动脚本
└── README.md             # 项目文档
```

## 快速开始

### 1. 环境准备

**安装Python依赖：**
```bash
cd backend
pip install -r requirements.txt
```

**安装Node.js依赖：**
```bash
cd frontend
npm install
```

### 2. 配置环境变量

编辑 `backend/.env` 文件，配置以下关键参数：

```bash
# 高德地图API
AMAP_API_KEY=your_amap_api_key

# 通义千问API
DASHSCOPE_API_KEY=your_dashscope_api_key

# Pinecone向量数据库
PINECONE_API_KEY=your_pinecone_api_key

# MySQL数据库
MYSQL_HOST=localhost
MYSQL_USER_NAME=root
MYSQL_USER_PASSWORD=your_password
MYSQL_DB_NAME=menu
```

### 3. 初始化数据库

运行MySQL脚本创建数据库和表：

```bash
mysql -u root -p < database/menu.sql
```

### 4. 启动服务

**方式一：使用启动脚本（推荐）**

启动后端：
```bash
start.bat
```

启动前端（新终端）：
```bash
frontend_start.bat
```

**方式二：手动启动**

启动后端：
```bash
cd backend
python run.py
```

启动前端（新终端）：
```bash
cd frontend
npm run dev
```

### 5. 访问系统

- 前端界面：http://localhost:3000
- 后端API：http://localhost:8000
- API文档：http://localhost:8000/docs

## API接口

### 智能对话
```
POST /api/chat
{
  "query": "推荐一道不太辣的川菜"
}
```

### 配送查询
```
POST /api/delivery
{
  "address": "北京市海淀区中关村大街1号",
  "travel_mode": 2
}
```

### 菜品列表
```
GET /api/menu/list
```

### 菜品搜索
```
POST /api/menu/search
{
  "category": "川菜",
  "spice_level": 1,
  "min_price": 10,
  "max_price": 50
}
```

### RAG查询
```
POST /api/rag/query
{
  "query": "营业时间是什么？"
}
```

### 同步向量
```
POST /api/menu/sync-vectors
```

## 使用示例

### 1. 智能对话
- "推荐一道不太辣的川菜"
- "营业时间是什么？"
- "能不能送到北京市海淀区中关村大街1号？"

### 2. 配送查询
- 输入地址：北京市海淀区中关村大街1号
- 选择出行方式：骑行
- 查询配送范围

### 3. 菜品推荐
- 系统会根据语义搜索推荐相关菜品
- 推荐菜品会在菜单中高亮显示

## 技术亮点

1. **智能体架构**：LLM自动选择合适的工具，无需硬编码
2. **RAG技术**：基于知识库回答餐厅相关问题
3. **向量语义搜索**：支持自然语言查询菜品
4. **多数据源融合**：MySQL + Pinecone + ChromaDB
5. **实时配送计算**：集成高德地图API
6. **现代化技术栈**：Vue 3 + FastAPI + LangChain

## 注意事项

1. 首次运行需要下载嵌入模型，可能需要较长时间
2. 确保MySQL数据库已正确配置
3. Pinecone向量数据库需要先创建索引
4. 知识库文档放在 `backend/rag/knowledge_base/` 目录下

## 许可证

MIT License
