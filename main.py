"""
旅游规划助手 - 主入口
=====================
"""

import sys
from typing import List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

from agent import create_travel_agent
from memory import MemoryManager


def print_welcome():
    """打印欢迎信息"""
    print("""
╔════════════════════════════════════════════════════════════╗
║          🌍  旅游规划助手「小旅」  🌍                       ║
╠════════════════════════════════════════════════════════════╣
║  功能：✈️ 景点推荐  🌤️ 天气查询  🔍 旅游攻略               ║
║  命令：quit/exit 退出 | clear 清除历史 | memory 查看记忆   ║
╚════════════════════════════════════════════════════════════╝
""")


class ChatSession:
    """对话会话管理"""

    def __init__(self, user_id:  str = "default_user", history_limit: int = 6):
        self.user_id = user_id
        self. history_limit = history_limit
        self.message_history:  List[BaseMessage] = []

        print("正在初始化 Agent...")
        self.agent = create_travel_agent()
        self.memory_manager = self.agent.memory_manager

    def _trim_history(self):
        """修剪历史消息"""
        if len(self.message_history) > self.history_limit:
            self. message_history = self.message_history[-self.history_limit:]

    def chat(self, user_input: str) -> str:
        """发送消息并获取回复"""
        try:
            response, all_messages = self.agent. chat(
                user_id=self.user_id,
                user_input=user_input,
                message_history=self. message_history
            )

            # 更新历史
            self.message_history.append(HumanMessage(content=user_input))
            self.message_history.append(AIMessage(content=response))
            self._trim_history()

            return response

        except Exception as e:
            error_msg = str(e)
            # 检查是否是已知的可忽略错误
            if "preferences" in error_msg or "facts" in error_msg:
                # JSON解析错误，尝试简化流程重新执行
                return self._simple_chat(user_input)
            raise e

    def _simple_chat(self, user_input:  str) -> str:
        """简化的对话模式（不使用记忆提取）"""
        try:
            from langchain_core.messages import SystemMessage
            from config.llm_config import get_llm

            llm = get_llm(temperature=0.7)

            system = SystemMessage(content="你是旅游规划助手「小旅」，帮助用户规划旅行、推荐景点、查询天气。")

            messages = [system] + self.message_history + [HumanMessage(content=user_input)]

            # 绑定工具
            from tools import search_tool, weather_tool
            llm_with_tools = llm.bind_tools([search_tool, weather_tool])

            response = llm_with_tools.invoke(messages)

            # 如果有工具调用，执行工具
            if hasattr(response, "tool_calls") and response.tool_calls:
                from tools import search, get_weather
                tool_results = []
                for tool_call in response.tool_calls:
                    if tool_call["name"] == "weather_tool":
                        result = get_weather(tool_call["args"]["city"])
                    elif tool_call["name"] == "search_tool":
                        result = search(tool_call["args"]["query"])
                    else:
                        result = "工具未找到"
                    tool_results.append(result)

                # 用工具结果再次调用
                follow_up = f"根据以下信息回答用户问题：\n\n{chr(10).join(tool_results)}\n\n用户问题：{user_input}"
                final_response = llm.invoke([system, HumanMessage(content=follow_up)])
                return final_response.content

            return response.content

        except Exception as e:
            return f"抱歉，处理请求时遇到问题：{e}"

    def clear_history(self):
        """清除对话历史"""
        self. message_history = []
        print("✅ 对话历史已清除")

    def show_memory(self):
        """显示用户记忆"""
        try:
            memory = self.memory_manager.store.get_user_memory(self.user_id)
            print("\n📚 已保存的用户记忆：")
            print("-" * 40)
            print(f"🎯 偏好: {memory.get('preferences', {}) or '（暂无）'}")
            print(f"📝 信息: {memory.get('facts', []) or '（暂无）'}")
            print("-" * 40)
        except Exception as e:
            print(f"获取记忆失败:  {e}")

    def forget_memory(self):
        """清除用户记忆"""
        self.memory_manager.clear_memory(self.user_id)


def main():
    """主函数"""
    print_welcome()

    user_id = input("请输入用户名（回车使用默认）: ").strip() or "default_user"
    print(f"\n👋 你好，{user_id}！有什么可以帮你的？\n")

    try:
        session = ChatSession(user_id=user_id)
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        sys.exit(1)

    while True:
        try:
            user_input = input("\n🧑 你:  ").strip()

            if not user_input:
                continue

            # 处理命令
            cmd = user_input.lower()
            if cmd in ["quit", "exit", "退出"]:
                print("\n👋 再见！祝旅途愉快！")
                break
            if cmd == "clear":
                session.clear_history()
                continue
            if cmd == "memory":
                session.show_memory()
                continue
            if cmd == "forget":
                session.forget_memory()
                continue

            # 正常对话
            print("\n🤖 小旅:  ", end="", flush=True)
            response = session.chat(user_input)
            print(response)
            print("-" * 50)

        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            print("请重试或输入 'quit' 退出。")


if __name__ == "__main__":
    main()