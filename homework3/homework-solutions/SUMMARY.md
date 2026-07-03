# LLM Zoomcamp Module 3 - Homework Summary

## 完成情况总结

本仓库包含了LLM Zoomcamp第3模块（AI编排）的完整作业解决方案。

## 作业问题及答案

### Q1: 上下文工程
**问题:** Kestra AI Copilot比ChatGPT生成更好流程的主要原因是什么？
**答案:** 它可以访问Kestra插件文档

### Q2: RAG vs 无RAG
**问题:** 非RAG响应关于Kestra 1.1功能的描述最准确的是？
**答案:** 模糊或捏造

### Q3: 令牌使用（短摘要）
**问题:** 使用`summary_length = short`时，`multilingual_agent`的输出令牌数约为多少？
**答案:** 5-15

### Q4: 令牌使用（长摘要）
**问题:** 与短摘要相比，长摘要的输出令牌数增加了多少倍？
**答案:** 2-5倍

### Q5: 修改流程
**问题:** 将`english_brevity`从1句改为3句后，输出令牌数变化多少？
**答案:** 2-4倍

### Q6: 生产最佳实践
**问题:** 对于需要确定性、可重复性和合规性的生产环境，最合适的方法是？
**答案:** 使用传统任务流

## 文件结构

```
llm-zoomcamp-3/
├── README.md                          # 项目概述
├── docker-compose.yml                 # Docker配置
├── 03-orchestration/
│   └── flows/
│       ├── 1_chat_without_rag.yaml    # 无RAG聊天流程
│       ├── 2_chat_with_rag.yaml       # RAG聊天流程
│       ├── 4_simple_agent.yaml        # 简单智能体流程
│       └── 4_simple_agent_modified.yaml # 修改后的流程（用于Q5）
└── homework-solutions/
    ├── answers.md                     # 问题答案
    └── solution-guide.md              # 解决方案指南
```

## 环境设置

### 先决条件
- Docker 和 Docker Compose
- Gemini API密钥

### 设置步骤

1. **启动Kestra:**
   ```bash
   docker-compose up -d
   ```

2. **访问Kestra UI:**
   - 打开 http://localhost:8080

3. **配置API密钥:**
   - 前往 Settings > Secrets
   - 添加 `GEMINI_API_KEY` 密钥

4. **导入流程:**
   - 从 `03-orchestration/flows/` 目录导入所有YAML文件

## 验证答案

### Q1-Q2: 聊天流程比较
```bash
# 运行无RAG流程
# 导入并执行 1_chat_without_rag.yaml

# 运行RAG流程
# 导入并执行 2_chat_with_rag.yaml

# 比较输出结果
```

### Q3-Q4: 令牌使用分析
```bash
# 短摘要
# 导入 4_simple_agent.yaml
# 设置 summary_length = short
# 执行并查看 log_token_usage 输出

# 长摘要
# 重新执行，设置 summary_length = long
# 比较令牌使用情况
```

### Q5: 修改流程
```bash
# 导入 4_simple_agent_modified.yaml
# 设置 summary_length = long
# 执行并比较 english_brevity 的令牌使用
```

## 提交说明

1. **确保所有文件已提交:**
   ```bash
   git add .
   git commit -m "Module 3 Homework Solutions - LLM Zoomcamp"
   git push origin main
   ```

2. **通过表单提交:**
   - 访问: https://courses.datatalks.club/llm-zoomcamp-2026/homework/hw3
   - 提供GitHub仓库URL
   - 填写其他必要信息

## 学习收获

通过完成这个作业，我学到了：

1. **上下文工程的重要性:** AI模型需要相关上下文才能生成准确的结果
2. **RAG的价值:** 检索增强生成可以显著提高LLM响应的准确性
3. **令牌使用监控:** 理解令牌消耗有助于优化成本和性能
4. **生产环境考虑:** 确定性和可重复性在生产环境中至关重要
5. **Kestra AI插件:** 如何使用Kestra进行AI编排和智能体工作流

## 资源链接

- [Kestra文档](https://kestra.io/docs/)
- [Kestra AI插件](https://kestra.io/plugins/plugin-ai/)
- [LLM Zoomcamp课程](https://github.com/DataTalksClub/llm-zoomcamp)
- [作业提交表单](https://courses.datatalks.club/llm-zoomcamp-2026/homework/hw3)

---

**完成时间:** 2026-07-03  
**模块:** 3 - AI Orchestration with Kestra  
**状态:** ✅ 已完成
