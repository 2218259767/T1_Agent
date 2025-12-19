"""
搜索工具模块
===========
提供基于 SerpApi 的网页搜索功能。
"""

import os
from typing import Optional
from dotenv import load_dotenv
from langchain_core.tools import tool

load_dotenv()


def search(query: str) -> str:
    """
    基于 SerpApi 的网页搜索引擎工具。
    智能解析搜索结果，优先返回直接答案或知识图谱信息。
    
    Args: 
        query: 搜索查询字符串
        
    Returns: 
        搜索结果的摘要文本
    """
    print(f"🔍 正在执行 [SerpApi] 网页搜索: {query}")
    
    try:
        from serpapi import SerpApiClient
        
        api_key = os.getenv("SERPAPI_API_KEY")
        if not api_key: 
            return "错误:  SERPAPI_API_KEY 未在 .env 文件中配置。"

        params = {
            "engine": "google",
            "q": query,
            "api_key": api_key,
            "gl": "cn",      # 国家代码
            "hl": "zh-cn",   # 语言代码
        }

        client = SerpApiClient(params)
        results = client.get_dict()

        # 智能解析：优先寻找最直接的答案
        if "answer_box_list" in results:
            return "\n".join(results["answer_box_list"])
        if "answer_box" in results and "answer" in results["answer_box"]: 
            return results["answer_box"]["answer"]
        if "knowledge_graph" in results and "description" in results["knowledge_graph"]:
            return results["knowledge_graph"]["description"]
        if "organic_results" in results and results["organic_results"]:
            # 如果没有直接答案，则返回前三个有机结果的摘要
            snippets = [
                f"[{i + 1}] {res. get('title', '')}\n{res.get('snippet', '')}"
                for i, res in enumerate(results["organic_results"][:3])
            ]
            return "\n\n".join(snippets)

        return f"对不起，没有找到关于 '{query}' 的信息。"

    except ImportError:
        return "错误: 请安装 serpapi 库:  pip install google-search-results"
    except Exception as e:
        return f"搜索时发生错误: {e}"


# 使用 LangChain 的 @tool 装饰器，使其可被 Agent 调用
@tool
def search_tool(query: str) -> str:
    """
    搜索工具：用于在互联网上搜索信息。
    当需要查找最新信息、景点介绍、旅游攻略等内容时使用此工具。
    
    Args:
        query: 要搜索的内容，应该是具体的搜索问题
    """
    return search(query)