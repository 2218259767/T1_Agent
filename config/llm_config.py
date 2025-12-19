"""
LLM 统一管理模块
===============
该模块提供了一个统一的接口来管理多个 LLM Provider。
通过单例模式确保全局只有一个 LLM 管理器实例。
"""

import os
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel

# 加载环境变量
load_dotenv()


class LLMManager:
    """
    LLM 管理器 - 单例模式
    
    功能：
    1. 统一管理多个 LLM Provider 的配置
    2. 提供简洁的接口获取 LLM 实例
    3. 支持动态切换模型
    4. 缓存已创建的 LLM 实例，避免重复创建
    """
    
    _instance:  Optional["LLMManager"] = None  # 单例实例
    _llm_cache: Dict[str, BaseChatModel] = {}  # LLM 实例缓存
    
    def __new__(cls) -> "LLMManager":
        """单例模式：确保全局只有一个 LLMManager 实例"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """初始化 LLM 管理器，只执行一次"""
        if self._initialized:
            return
            
        # 从环境变量加载默认配置
        self. default_config = {
            "openai": {
                "api_key": os.getenv("OPENAI_API_KEY"),
                "base_url": os. getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
                "model": os.getenv("OPENAI_MODEL", "gpt-4o"),
                "temperature": 0.7,
            },
            # 可以在这里添加更多 Provider 的配置
            # "azure": {... },
            # "anthropic":  {...},
        }
        
        self._initialized = True
        print("✅ LLM 管理器初始化完成")
    
    def get_llm(
        self,
        provider: str = "openai",
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> BaseChatModel:
        """
        获取 LLM 实例
        
        Args:
            provider: LLM 提供商名称，默认为 "openai"
            model: 模型名称，如果不指定则使用默认配置
            temperature: 温度参数，控制输出随机性
            **kwargs: 其他传递给 LLM 的参数
            
        Returns:
            BaseChatModel:  LangChain 兼容的 LLM 实例
        """
        # 生成缓存键
        cache_key = f"{provider}_{model}_{temperature}"
        
        # 如果缓存中已有该实例，直接返回
        if cache_key in self._llm_cache:
            return self._llm_cache[cache_key]
        
        # 根据 provider 创建对应的 LLM 实例
        if provider == "openai":
            llm = self._create_openai_llm(model, temperature, **kwargs)
        else:
            raise ValueError(f"不支持的 LLM Provider: {provider}")
        
        # 缓存实例
        self._llm_cache[cache_key] = llm
        return llm
    
    def _create_openai_llm(
        self,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> ChatOpenAI:
        """
        创建 OpenAI LLM 实例
        
        使用配置优先级：传入参数 > 环境变量 > 默认值
        """
        config = self.default_config["openai"]
        
        return ChatOpenAI(
            api_key=config["api_key"],
            base_url=config["base_url"],
            model=model or config["model"],
            temperature=temperature if temperature is not None else config["temperature"],
            **kwargs
        )
    
    def list_providers(self) -> list:
        """列出所有可用的 LLM Provider"""
        return list(self. default_config.keys())


# 便捷函数：快速获取 LLM 实例
def get_llm(
    provider: str = "openai",
    model: Optional[str] = None,
    **kwargs
) -> BaseChatModel:
    """
    便捷函数：获取 LLM 实例
    
    使用示例：
        llm = get_llm()  # 使用默认配置
        llm = get_llm(model="gpt-4o-mini")  # 指定模型
    """
    manager = LLMManager()
    return manager.get_llm(provider=provider, model=model, **kwargs)