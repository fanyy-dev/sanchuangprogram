# 智能餐厅管理系统 - 启动指南

## 🔧 已修复的问题

1. ✅ 修复了模块导入路径问题（使用相对导入）
2. ✅ 修复了MySQL数据库连接的懒加载问题
3. ✅ 修复了所有Python文件的导入错误

## 📋 启动前检查清单

### 1. 环境准备

- [ ] Python 3.8+ 已安装
- [ ] Node.js 16+ 已安装
- [ ] MySQL 8.0+ 已安装并运行
- [ ] 已配置有效的API密钥

### 2. 安装依赖

**后端依赖：**
```bash
cd backend
pip install -r requirements.txt
```

**前端依赖：**
```bash
cd frontend
npm install
```

### 3. 配置环境变量

编辑 `backend/.env` 文件，确保以下配置正确：

```bash
# 高德地图API（必须配置）
AMAP_API_KEY=your_amap_api_key_here

# 通义千问API（必须配置）
DASHSCOPE_API_KEY=your_dashscope_api_key_here

# Pinecone向量数据库（必须配置）
PINECONE_API_KEY=your_pinecone_api_key_here

# MySQL数据库（必须配置）
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER_NAME=root
MYSQL_USER_PASSWORD=your_mysql_password
MYSQL_DB_NAME=menu
```

### 4. 初始化数据库

**创建数据库：**
```bash
# 登录MySQL
mysql -u root -p

# 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS menu CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 退出
exit;
```

**导入数据：**
```bash
mysql -u root -p menu < database/menu.sql
```

### 5. 验证配置

**测试Python导入：**
```bash
cd backend
python -c "import sys; sys.path.append('.'); from api.main import app; print('✅ 导入成功')"
```

**测试数据库连接：**
```bash
cd backend
python -c "from tools.db_tool import get_db; db = get_db(); print('✅ 数据库连接成功')"
```

## 🚀 启动服务

### 方式一：使用启动脚本（推荐）

**启动后端：**
```bash
# 在项目根目录
start.bat
```

**启动前端（新终端）：**
```bash
# 在项目根目录
frontend_start.bat
```

### 方式二：手动启动

**启动后端：**
```bash
cd backend
python run.py
```

**启动前端（新终端）：**
```bash
cd frontend
npm run dev
```

## 🌐 访问系统

- **前端界面**：http://localhost:3000
- **后端API**：http://localhost:8000
- **API文档**：http://localhost:8000/docs

## ⚠️ 常见问题

### 1. ModuleNotFoundError: No module named 'backend'

**原因**：模块导入路径错误
**解决**：已在代码中修复，确保在 `backend` 目录下运行

### 2. MySQL连接失败

**错误信息**：`Access denied for user 'root'@'localhost'`

**解决**：
- 检查 `.env` 文件中的MySQL密码是否正确
- 确保MySQL服务正在运行
- 确保数据库 `menu` 已创建

### 3. API密钥错误

**错误信息**：`API key not found` 或 `Authentication failed`

**解决**：
- 检查 `.env` 文件中的API密钥是否正确
- 确保API密钥有效且未过期

### 4. 前端无法连接后端

**错误信息**：`Network Error` 或 `CORS error`

**解决**：
- 确保后端服务正在运行（http://localhost:8000）
- 检查 `vite.config.js` 中的代理配置

### 5. Pinecone向量数据库错误

**错误信息**：`Pinecone connection failed`

**解决**：
- 检查Pinecone API密钥是否正确
- 确保Pinecone索引已创建
- 首次运行需要创建索引，可能需要等待

## 📝 首次运行注意事项

1. **下载嵌入模型**：首次运行会下载BGE中文嵌入模型（约400MB），需要较长时间
2. **创建向量索引**：首次使用Pinecone需要创建索引
3. **构建知识库**：首次运行会自动从 `knowledge_base` 目录加载文档
4. **同步菜品向量**：需要在界面中点击"同步向量"按钮

## 🎯 功能测试清单

### 基础功能
- [ ] 访问前端界面（http://localhost:3000）
- [ ] 查看API文档（http://localhost:8000/docs）
- [ ] 查看菜品列表

### 智能对话
- [ ] 测试菜品推荐："推荐一道不太辣的川菜"
- [ ] 测试知识查询："营业时间是什么？"
- [ ] 测试配送查询："能不能送到某个地址？"

### 配送查询
- [ ] 输入地址测试配送范围
- [ ] 测试不同出行方式

### 菜品管理
- [ ] 刷新菜单
- [ ] 同步菜品到向量数据库

## 🔍 调试模式

### 查看后端日志
后端启动后会显示详细的日志信息，包括：
- API请求日志
- 数据库查询日志
- 错误信息

### 查看前端日志
打开浏览器开发者工具（F12），查看Console标签页

## 📞 获取帮助

如果遇到问题：

1. 查看本文档的"常见问题"部分
2. 检查后端和前端的日志输出
3. 确保所有依赖都已正确安装
4. 验证环境变量配置

## ✅ 启动成功标志

看到以下信息表示启动成功：

**后端：**
```
启动智能餐厅管理系统后端服务...
API地址: http://0.0.0.0:8000
API文档: http://0.0.0.0:8000/docs
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**前端：**
```
  VITE v4.4.5  ready in 1234 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

祝您使用愉快！🎉
