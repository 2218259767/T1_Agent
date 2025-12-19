# 🌍 旅游规划助手「小旅」

基于 LangGraph 构建的智能旅游规划助手，支持多轮对话、自动搜索、天气查询和用户记忆功能。

## ✨ 功能特性

### 1. 🗣️ 多轮对话
- 支持连续对话，理解上下文语境
- 自动维护最近 2-3 轮对话历史
- 输出连贯、符合上下文的回复

### 2. 🔍 智能搜索
- 自动判断何时需要搜索信息
- 基于 SerpApi 的网页搜索
- 智能解析搜索结果，返回最相关内容

### 3. 🌤️ 天气查询
- 实时查询全球城市天气
- 显示当前温度、湿度、风速等详细信息
- 提供未来 3 天天气预报

### 4. 🧠 用户记忆
- 自动从对话中提取用户偏好和信息
- JSON 文件持久化存储
- 后续对话中自动应用记忆

### 5. 🔧 LLM 统一管理
- 单例模式管理 LLM 实例
- 支持多 Provider 扩展
- 配置集中管理，易于维护

## 📁 项目结构

```
travel_agent/
├── . env                     # 环境变量配置
├── requirements.txt         # 项目依赖
├── main.py                  # 主入口（命令行交互）
├── config/
│   ├── __init__.py
│   └── llm_config.py        # LLM 统一管理模块
├── memory/
│   ├── __init__.py
│   ├── memory_store.py      # 记忆存储（JSON持久化）
│   └── memory_manager.py    # 记忆管理（提取/读取）
├── tools/
│   ├── __init__. py
│   ├── search_tool.py       # 搜索工具（SerpApi）
│   └── weather_tool.py      # 天气查询工具
├── agent/
│   ├── __init__.py
│   ├── state.py             # Agent 状态定义
│   └── graph.py             # LangGraph 图定义
└── data/
    └── user_memory.json     # 用户记忆存储文件
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件并填入你的 API Key：

```ini
# OpenAI 兼容接口配置（支持 OpenAI、DeepSeek 等）
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat

# SerpApi 配置（用于网页搜索）
SERPAPI_API_KEY=your_serpapi_key_here
```

> 💡 **提示**：如果使用 OpenAI 官方接口，将 `OPENAI_BASE_URL` 设为 `https://api.openai.com/v1`

### 3. 运行程序

```bash
python main.py
```

## 📖 使用示例

```
╔════════════════════════════════════════════════════════════╗
║          🌍  旅游规划助手「小旅」  🌍                       ║
╚════════════════════════════════════════════════════════════╝

请输入用户名（回车使用默认）: 张三

👋 你好，张三！有什么可以帮你的？

🧑 你:  我想去云南旅游，帮我看看昆明天气怎么样？

🤖 小旅: 🌤️ 正在查询 [昆明] 的天气... 

📍 昆明 天气信息：
━━━━━━━━━━━━━━━━━━━━
🌡️ 当前温度:  18°C (体感:  17°C)
☁️ 天气状况: 多云
💧 湿度: 65%
💨 风速: 12 km/h
━━━━━━━━━━━━━━━━━━━━

昆明现在天气很不错呢！🌸 气温适宜，非常适合出游。需要我推荐一些云南的景点吗？

--------------------------------------------------

🧑 你: 好的，我喜欢自然风景，预算中等

🤖 小旅:  🔍 正在执行 [SerpApi] 网页搜索:  云南自然风景旅游景点推荐 中等预算

了解了！既然你喜欢自然风景，给你推荐几个必去的地方：

1. **泸沽湖** 🏞️ - "高原明珠"，湖水清澈见底，可以环湖骑行
2. **香格里拉普达措** 🏔️ - 原始森林和高山草甸，空气超棒
3. **大理苍山洱海** 🌅 - 经典的风花雪月，适合休闲度假

💾 记住偏好:  {'旅游类型': '自然风景', '预算': '中等'}

--------------------------------------------------

🧑 你:  memory

📚 已保存的用户记忆：
----------------------------------------
🎯 偏好: {'旅游类型': '自然风景', '预算':  '中等'}
📝 信息: ['计划去云南旅游']
----------------------------------------
```

## ⌨️ 命令列表

| 命令 | 功能 |
|------|------|
| `quit` / `exit` | 退出程序 |
| `clear` | 清除当前对话历史 |
| `memory` | 查看已保存的用户记忆 |
| `forget` | 清除所有用户记忆 |

## 🏗️ 架构设计

### LangGraph 状态图

```
┌─────────────┐
│   START     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   agent     │ ◄──────┐
└──────┬──────┘        │
       │               │
       ▼               │
┌─────────────┐        │
│  should     │        │
│  continue?   │        │
└──────┬──────┘        │
       │               │
  ┌────┴────┐          │
  │         │          │
  ▼         ▼          │
┌────┐   ┌───────┐     │
│END │   │ tools │─────┘
└────┘   └───────┘
```

### 核心模块说明

#### 1. LLM 管理器 (`config/llm_config.py`)

```python
from config import get_llm

# 获取默认 LLM
llm = get_llm()

# 指定参数
llm = get_llm(model="gpt-4o", temperature=0.5)
```

**设计特点**：
- 单例模式，全局配置一致
- 实例缓存，避免重复创建
- 易于扩展多个 Provider

#### 2. 记忆系统 (`memory/`)

```python
from memory import MemoryManager

manager = MemoryManager()

# 从对话中提取并保存记忆
manager.extract_and_save_memory(user_id, user_msg, assistant_msg)

# 获取记忆上下文（注入到提示词）
context = manager.get_memory_context(user_id)
```

**记忆结构**：
```json
{
  "user_123": {
    "preferences": {
      "旅游类型": "自然风景",
      "预算": "中等"
    },
    "facts": [
      "来自北京",
      "计划带家人出游"
    ],
    "last_updated": "2024-01-01T12:00:00"
  }
}
```

#### 3. 工具系统 (`tools/`)

```python
from tools import search_tool, weather_tool

# 工具已使用 @tool 装饰器定义
# Agent 会自动决定何时调用
```

**可用工具**：
| 工具 | 功能 | 触发场景 |
|------|------|----------|
| `weather_tool` | 查询天气 | 用户询问天气、气温、是否适合出行 |
| `search_tool` | 网页搜索 | 需要查找景点、攻略、最新资讯 |

## 🔧 扩展开发

### 添加新工具

1. 在 `tools/` 目录创建新文件：

```python
# tools/hotel_tool.py
from langchain_core.tools import tool

@tool
def hotel_tool(city: str, check_in:  str) -> str:
    """
    酒店查询工具：查询指定城市的酒店信息。
    
    Args:
        city: 城市名称
        check_in: 入住日期
    """
    # 实现酒店查询逻辑
    return f"{city} 的酒店信息..."
```

2. 在 `tools/__init__.py` 中导出：

```python
from .hotel_tool import hotel_tool
```

3. 在 `agent/graph.py` 中注册：

```python
self.tools = [search_tool, weather_tool, hotel_tool]
```

### 添加新的 LLM Provider

在 `config/llm_config.py` 中扩展：

```python
# 添加配置
self.default_config = {
    "openai": {... },
    "anthropic": {
        "api_key": os.getenv("ANTHROPIC_API_KEY"),
        "model": "claude-3-sonnet",
    },
}

# 添加创建方法
def _create_anthropic_llm(self, model, temperature, **kwargs):
    from langchain_anthropic import ChatAnthropic
    return ChatAnthropic(...)
```

## 📋 依赖说明

| 依赖 | 版本 | 用途 |
|------|------|------|
| `langgraph` | >=0.2.0 | 构建 Agent 状态图 |
| `langchain` | >=0.3.0 | LLM 抽象层 |
| `langchain-openai` | >=0.2.0 | OpenAI 兼容接口 |
| `python-dotenv` | >=1.0.0 | 环境变量管理 |
| `google-search-results` | >=2.4.2 | SerpApi 搜索 |
| `requests` | >=2.28.0 | HTTP 请求（天气API） |

## ❓ 常见问题

### Q: 出现 401 认证错误？

检查 `.env` 文件：
- 确保 API Key 正确
- 确保没有多余的引号
- 确保文件在项目根目录

### Q: 搜索功能不工作？

- 检查 `SERPAPI_API_KEY` 是否配置
- 可在 [SerpApi](https://serpapi.com/) 免费注册获取

### Q: 如何切换到 OpenAI 官方接口？

修改 `.env`：
```ini
OPENAI_API_KEY=sk-your-openai-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o
```

## 📄 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！