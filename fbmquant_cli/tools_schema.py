"""OpenAI / Doubao Ark / Kimi / GLM / MiniMax compatible Function Calling & MCP tool definitions."""
from __future__ import annotations

from typing import Any

MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "fbmquant_me",
        "description": "查询当前 FBMQuant 会员等级（Free / Pro）与今日剩余 CLI/API 调用额度。",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "name": "fbmquant_market_summary",
        "description": "获取指定城市（当前支持 xiamen 厦门）的最新一期官方楼市量化摘要：新房在售库存、公开新房档案统计、土拍成交与待出让公告、以及近期二手房日历摘要。需要有效会员 API Key。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "城市标识，默认 xiamen（厦门）。",
                    "default": "xiamen",
                    "enum": ["xiamen"],
                }
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "fbmquant_new_home_lookup",
        "description": "按楼盘名称关键词或精确 slug 查询单个在售新盘的官方量化档案（官方拟售中位单价、参考总价与面积段分布、官方汇总可售/核准套数、推算去化率、土拍楼面价安全垫；Pro 会员同步返回逐日销控与房企信用评级）。不支持无条件全库导出。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "城市标识，默认 xiamen（厦门）。",
                    "default": "xiamen",
                    "enum": ["xiamen"],
                },
                "q": {
                    "type": "string",
                    "description": "楼盘名称或地块关键词（例如：环东万宸、天樾云颂、2026TP02）。q 与 slug 至少提供其一。",
                },
                "slug": {
                    "type": "string",
                    "description": "精确楼盘 slug（例如：huandong-wanchen、tianyue-yunsong）。",
                },
            },
            "additionalProperties": False,
        },
    },
]


def get_openai_compatible_tools() -> list[dict[str, Any]]:
    """Return tools list compatible with Doubao (Volcengine Ark), Kimi (Moonshot), Zhipu GLM, MiniMax, DeepSeek & OpenAI."""
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["inputSchema"],
            },
        }
        for t in MCP_TOOLS
    ]
