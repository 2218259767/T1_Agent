"""
记忆存储模块
===========
负责用户记忆的持久化存储和读取。
使用 JSON 文件作为存储后端。
"""

import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path


class MemoryStore:
    """
    记忆存储类
    
    功能：
    1. 将用户记忆持久化到 JSON 文件
    2. 从 JSON 文件加载用户记忆
    3. 支持按用户 ID 分离存储
    
    存储结构示例：
    {
        "user_123": {
            "preferences": {"喜欢的旅游类型": "自然风景"},
            "facts": ["来自北京", "喜欢摄影"],
            "last_updated": "2024-01-01T12:00:00"
        }
    }
    """
    
    def __init__(self, storage_path: str = "data/user_memory.json"):
        """
        初始化记忆存储
        
        Args:
            storage_path:  JSON 文件存储路径
        """
        self.storage_path = Path(storage_path)
        self._ensure_storage_exists()
        self._memory_data:  Dict[str, Any] = self._load_all()
        
    def _ensure_storage_exists(self):
        """确保存储目录和文件存在"""
        # 创建目录
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 如果文件不存在，创建空文件
        if not self. storage_path.exists():
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump({}, f)
    
    def _load_all(self) -> Dict[str, Any]:
        """从文件加载所有记忆数据"""
        try:
            with open(self. storage_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    
    def _save_all(self):
        """将所有记忆数据保存到文件"""
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json. dump(self._memory_data, f, ensure_ascii=False, indent=2)
    
    def get_user_memory(self, user_id: str) -> Dict[str, Any]:
        """
        获取指定用户的记忆
        
        Args:
            user_id: 用户 ID
            
        Returns:
            用户记忆字典，如果不存在则返回空结构
        """
        if user_id not in self._memory_data:
            # 初始化新用户的记忆结构
            self._memory_data[user_id] = {
                "preferences": {},      # 用户偏好（键值对）
                "facts":  [],            # 用户相关事实（列表）
                "travel_history": [],   # 旅行历史
                "last_updated": None
            }
        return self._memory_data[user_id]
    
    def update_user_memory(self, user_id: str, memory_data: Dict[str, Any]):
        """
        更新用户记忆
        
        Args:
            user_id: 用户 ID
            memory_data: 要更新的记忆数据
        """
        current = self. get_user_memory(user_id)
        
        # 合并偏好
        if "preferences" in memory_data: 
            current["preferences"]. update(memory_data["preferences"])
        
        # 追加事实（去重）
        if "facts" in memory_data:
            for fact in memory_data["facts"]:
                if fact not in current["facts"]:
                    current["facts"].append(fact)
        
        # 追加旅行历史
        if "travel_history" in memory_data:
            current["travel_history"].extend(memory_data["travel_history"])
        
        # 更新时间戳
        current["last_updated"] = datetime.now().isoformat()
        
        # 持久化保存
        self._save_all()
    
    def add_preference(self, user_id: str, key: str, value: str):
        """添加单个用户偏好"""
        memory = self.get_user_memory(user_id)
        memory["preferences"][key] = value
        memory["last_updated"] = datetime.now().isoformat()
        self._save_all()
    
    def add_fact(self, user_id: str, fact: str):
        """添加单个用户事实"""
        memory = self.get_user_memory(user_id)
        if fact not in memory["facts"]: 
            memory["facts"].append(fact)
            memory["last_updated"] = datetime.now().isoformat()
            self._save_all()
    
    def clear_user_memory(self, user_id: str):
        """清除指定用户的所有记忆"""
        if user_id in self._memory_data:
            del self._memory_data[user_id]
            self._save_all()