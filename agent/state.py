"""
Agent 状态定义
=============
定义 LangGraph Agent 的状态结构。
"""

from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage
from langgraph.graph. message import add_messages


class AgentState(TypedDict):
    """
    Agent 状态类
    
    使用 TypedDict 定义状态结构，LangGraph 会自动处理状态更新。
    
    Attributes:
        messages: 对话消息历史，使用 add_messages 注解自动处理消息追加
        user_id: 当前用户 ID，用于记忆管理
        memory_context: 用户记忆上下文，注入到系统提示中
    """
    # 消息历史 - add_messages 是一个 reducer，自动将新消息追加到列表
    messages: Annotated[Sequence[BaseMessage], add_messages]
    
    # 用户标识
    user_id: str
    
    # 记忆上下文（由 MemoryManager 生成）
    memory_context:  str