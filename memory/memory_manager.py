"""
记忆管理模块
===========
负责记忆的高层管理逻辑
"""

from typing import Dict, Any, Optional
from . memory_store import MemoryStore
from config.llm_config import get_llm
from langchain_core.messages import HumanMessage
import json
import re


class MemoryManager:
    """记忆管理器"""

    MEMORY_EXTRACTION_PROMPT = """从对话中提取用户旅游相关信息，只输出JSON。

用户消息：{user_message}

输出格式（严格遵循）：
{{"preferences": {{}}, "facts": []}}

示例输出：
{{"preferences": {{"旅游类型": "自然风景"}}, "facts": ["来自北京"]}}

如果没有可提取的信息，输出：
{{"preferences": {{}}, "facts": []}}

JSON："""

    def __init__(self, storage_path: str = "data/user_memory.json"):
        self.store = MemoryStore(storage_path)
        self._extraction_llm = None  # 延迟初始化

    @property
    def extraction_llm(self):
        """延迟初始化提取用的LLM"""
        if self._extraction_llm is None:
            self._extraction_llm = get_llm(temperature=0)
        return self._extraction_llm

    def _safe_parse_json(self, content: str) -> Dict:
        """安全解析JSON，失败返回空结构"""
        if not content:
            return {"preferences": {}, "facts": []}

        content = content.strip()

        # 尝试多种解析方式
        for attempt in range(4):
            try:
                if attempt == 0:
                    # 直接解析
                    return json.loads(content)
                elif attempt == 1:
                    # 提取代码块
                    match = re.search(r'```(? : json)?\s*(\{[\s\S]*?\})\s*```', content)
                    if match:
                        return json.loads(match.group(1))
                elif attempt == 2:
                    # 提取花括号内容
                    start = content.find('{')
                    end = content.rfind('}')
                    if start != -1 and end > start:
                        return json.loads(content[start:end+1])
                elif attempt == 3:
                    # 修复格式问题
                    fixed = re.sub(r'[\n\r\t]', ' ', content)
                    fixed = re.sub(r',\s*([}\]])', r'\1', fixed)
                    start = fixed.find('{')
                    end = fixed.rfind('}')
                    if start != -1 and end > start:
                        return json.loads(fixed[start:end+1])
            except (json.JSONDecodeError, Exception):
                continue

        return {"preferences": {}, "facts": []}

    def extract_and_save_memory(
        self,
        user_id: str,
        user_message: str,
        assistant_message: str
    ) -> None:
        """从对话中提取记忆并保存（异常安全）"""
        try:
            # 跳过太短的消息
            if len(user_message) < 10:
                return

            prompt = self.MEMORY_EXTRACTION_PROMPT.format(
                user_message=user_message[: 200]
            )

            response = self.extraction_llm.invoke([HumanMessage(content=prompt)])
            extracted = self._safe_parse_json(response.content)

            # 验证并保存
            prefs = extracted.get("preferences", {})
            facts = extracted. get("facts", [])

            if isinstance(prefs, dict) and prefs:
                self.store.update_user_memory(user_id, {"preferences": prefs})
                print(f"💾 记住偏好: {prefs}")

            if isinstance(facts, list) and facts:
                self.store. update_user_memory(user_id, {"facts": facts})
                print(f"💾 记住信息: {facts}")

        except Exception as e:
            # 完全静默处理，不影响主流程
            pass

    def get_memory_context(self, user_id: str) -> str:
        """获取记忆上下文"""
        try:
            memory = self.store.get_user_memory(user_id)

            if not memory.get("preferences") and not memory.get("facts"):
                return ""

            parts = ["[用户记忆]"]

            if memory.get("preferences"):
                parts.append("偏好：" + str(memory["preferences"]))

            if memory.get("facts"):
                parts.append("已知：" + ", ".join(memory["facts"]))

            return "\n". join(parts)
        except Exception:
            return ""

    def clear_memory(self, user_id: str) -> None:
        """清除用户记忆"""
        try:
            self.store.clear_user_memory(user_id)
            print(f"🗑️ 已清除用户 {user_id} 的记忆")
        except Exception:
            pass