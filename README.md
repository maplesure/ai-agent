# 🤖 AI 智能助手

一个基于 LangChain 和通义千问的 AI Agent，支持多种实用工具。

## ✨ 功能

- 🧮 **数学计算**：精确计算复杂表达式
- 🕐 **实时时间**：获取当前日期时间
- 🌤️ **天气查询**：查询全球城市实时天气
- 💱 **汇率换算**：实时汇率转换，支持150+货币

## 🛠 技术栈

- **前端**：HTML5 + CSS3 + JavaScript
- **后端**：Python + FastAPI
- **AI 框架**：LangChain + LangGraph
- **大模型**：阿里百炼（通义千问 Qwen-Turbo）

## 🚀 本地运行

1. 克隆仓库
2. 安装依赖：`pip install -r requirements.txt`
3. 创建 `.env` 文件，填入你的 API Key：`OPENAI_API_KEY=sk-xxx`
4. 运行：`python web_agent.py`
5. 浏览器打开 `http://localhost:8080`