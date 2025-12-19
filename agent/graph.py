"""
LangGraph Agent 定义
====================
使用 LangGraph 构建旅游规划助手的核心逻辑
"""

from typing import Literal
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from .state import AgentState
from config.llm_config import get_llm
from memory.memory_manager import MemoryManager
from tools import search_tool, weather_tool


SYSTEM_PROMPT = """你是一个专业的旅游规划助手，名叫「小旅」。

## 能力：
1. 景点推荐：根据用户偏好推荐旅游目的地
2. 天气查询：查询目的地天气（使用 weather_tool）
3. 信息搜索：搜索旅游资讯（使用 search_tool）

## 规则：
- 用户问天气时，调用 weather_tool
- 需要搜索信息时，调用 search_tool
- 回复简洁友好，适当使用 emoji

{memory_context}
"""


class TravelAgent:
    """旅游规划助手 Agent"""

    def __init__(self):
        """初始化 Agent"""
        self.llm = get_llm(temperature=0.7)
        self.memory_manager = MemoryManager()
        self.tools = [search_tool, weather_tool]
        self.llm_with_tools = self.llm.bind_tools(self.tools)
        self.graph = self._build_graph()
        print("✅ 旅游规划助手初始化完成")

    def _build_graph(self) -> StateGraph:
        """构建 LangGraph 状态图"""
        workflow = StateGraph(AgentState)

        # 添加节点
        workflow.add_node("agent", self._agent_node)
        workflow.add_node("tools", ToolNode(self.tools))

        # 设置入口
        workflow.set_entry_point("agent")

        # 条件边
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {"continue": "tools", "end": END}
        )

        # 工具执行后返回 agent
        workflow.add_edge("tools", "agent")

        return workflow. compile()

    def _agent_node(self, state:  AgentState) -> dict:
        """Agent 节点"""
        memory_context = state.get("memory_context", "")
        system_message = SystemMessage(
            content=SYSTEM_PROMPT.format(
                memory_context=f"\n{memory_context}" if memory_context else ""
            )
        )

        messages = list(state["messages"])
        response = self.llm_with_tools.invoke([system_message] + messages)

        return {"messages": [response]}

    def _should_continue(self, state:  AgentState) -> Literal["continue", "end"]:
        """判断是否需要继续（调用工具）"""
        messages = state["messages"]
        last_message = messages[-1]

        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "continue"
        return "end"

    def chat(self, user_id: str, user_input: str, message_history: list = None) -> tuple:
        """
        与 Agent 对话

        返回:  (回复文本, 完整消息列表)
        """
        # 获取记忆上下文
        memory_context = ""
        try:
            memory_context = self.memory_manager. get_memory_context(user_id)
        except Exception:
            pass

        # 构建消息
        messages = []
        if message_history:
            messages.extend(message_history)
        messages.append(HumanMessage(content=user_input))

        # 初始状态
        initial_state = {
            "messages": messages,
            "user_id": user_id,
            "memory_context": memory_context
        }

        # 运行图
        result = self.graph.invoke(initial_state)

        # 获取回复
        final_messages = result["messages"]
        assistant_message = final_messages[-1]. content

        # 异步保存记忆（不阻塞主流程）
        try:
            self.memory_manager.extract_and_save_memory(
                user_id=user_id,
                user_message=user_input,
                assistant_message=assistant_message
            )
        except Exception:
            pass  # 静默处理

        return assistant_message, final_messages


def create_travel_agent() -> TravelAgent:
    """工厂函数"""
    return TravelAgent()