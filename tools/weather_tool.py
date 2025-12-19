"""
天气查询工具模块
===============
提供天气查询功能，使用免费的 wttr.in API。
"""

import requests
from langchain_core.tools import tool


def get_weather(city: str) -> str:
    """
    查询指定城市的天气信息
    使用 wttr.in 免费天气 API
    
    Args: 
        city: 城市名称（支持中文和英文）
        
    Returns:
        格式化的天气信息字符串
    """
    print(f"🌤️ 正在查询 [{city}] 的天气...")
    
    try:
        # wttr.in API - 免费且无需 API key
        # format 参数说明：
        # %l:  位置, %c: 天气图标, %C: 天气描述
        # %t: 温度, %h: 湿度, %w: 风速
        url = f"https://wttr.in/{city}?format=%l: +%c+%C,+温度: +%t,+湿度:+%h,+风速:+%w&lang=zh"
        
        response = requests.get(url, timeout=10)
        response.encoding = 'utf-8'
        
        if response.status_code == 200:
            weather_info = response.text.strip()
            
            # 获取更详细的预报
            detail_url = f"https://wttr.in/{city}?format=j1"
            detail_response = requests.get(detail_url, timeout=10)
            
            if detail_response.status_code == 200:
                data = detail_response.json()
                current = data.get("current_condition", [{}])[0]
                
                # 构建详细天气信息
                result = f"""
📍 {city} 天气信息：
━━━━━━━━━━━━━━━━━━━━
🌡️ 当前温度:  {current.get('temp_C', 'N/A')}°C (体感:  {current.get('FeelsLikeC', 'N/A')}°C)
☁️ 天气状况: {current.get('lang_zh', [{}])[0].get('value', current.get('weatherDesc', [{}])[0].get('value', 'N/A'))}
💧 湿度: {current.get('humidity', 'N/A')}%
💨 风速: {current. get('windspeedKmph', 'N/A')} km/h
🧭 风向: {current. get('winddir16Point', 'N/A')}
👁️ 能见度: {current.get('visibility', 'N/A')} km
━━━━━━━━━━━━━━━━━━━━
"""
                # 添加未来几天预报
                forecasts = data.get("weather", [])[: 3]
                if forecasts:
                    result += "\n📅 未来天气预报:\n"
                    for day in forecasts:
                        date = day.get("date", "")
                        max_temp = day.get("maxtempC", "N/A")
                        min_temp = day.get("mintempC", "N/A")
                        desc = day.get("hourly", [{}])[4].get("lang_zh", [{}])[0].get("value", "N/A")
                        result += f"  • {date}: {min_temp}°C ~ {max_temp}°C, {desc}\n"
                
                return result
            
            return weather_info
        else:
            return f"无法获取 {city} 的天气信息，请检查城市名称是否正确。"
            
    except requests. Timeout:
        return f"查询 {city} 天气超时，请稍后重试。"
    except Exception as e:
        return f"查询天气时发生错误: {e}"


# LangChain 工具定义
@tool
def weather_tool(city: str) -> str:
    """
    天气查询工具：查询指定城市的天气信息。
    当用户询问某个城市的天气、气温、是否适合出行时使用此工具。
    
    Args:
        city: 要查询天气的城市名称，如"北京"、"上海"、"成都"
    """
    return get_weather(city)