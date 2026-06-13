## 阶段性任务清单

### Phase 1: 项目初始化
- 1.1 创建项目目录结构（api/, retriever/, model/, rag/）
- 1.2 初始化 requirements.txt 和 .env 配置文件
- 1.3 配置各模块的 __init__.py 导出接口

### Phase 2: 基础层 - Model 模块
- 2.1 创建 ChatService 类，封装大模型调用
- 2.2 实现同步对话方法
- 2.3 实现流式对话方法
- 2.4 集成提示词模板功能
- 2.5 添加重试机制和异常处理
- 2.6 对外暴露模块级单例

### Phase 3: 基础层 - RAG 模块
- 3.1 创建 EmbeddingService 类（独立实体）
- 3.2 创建 VectorStore 类（向量数据库操作）
- 3.3 实现 FAQ 文档解析与入库
- 3.4 实现向量检索能力
- 3.5 对外暴露模块级单例

### Phase 4: 领域层 - Retriever 模块
- 4.1 创建 QueryRewriter 类（调用 model 改写查询）
- 4.2 创建 RetrievalPipeline 类（编排改写+检索流程）
- 4.3 通过模块公开接口调用 model 和 rag
- 4.4 对比改写前后检索效果

### Phase 5: 应用层 - API 模块
- 5.1 使用 FastAPI 创建 HTTP 服务
- 5.2 实现 /search 检索接口
- 5.3 支持 enable_rewrite 参数控制
- 5.4 格式化响应结构

### Phase 6: 测试验证
- 6.1 验证 Model 模块的同步/流式响应
- 6.2 验证 RAG 模块的入库与检索
- 6.3 验证 Retriever 的查询改写效果
- 6.4 端到端测试 API 服务

**构建顺序**：先完成基础层（model/rag，顺序不限）→ 领域层（retriever）→ 应用层（api）