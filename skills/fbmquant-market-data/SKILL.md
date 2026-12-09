---
name: fbmquant-market-data
description: Query official traceable Xiamen real estate market summaries, land auction schedules, and single-project new-home quantitative dossiers via FBMQuant member-gated CLI or MCP (requires Free or Annual all-inclusive member API key from www.fbmquant.cn).
---

# FBMQuant Real Estate Quantitative Data Skill

Use this skill whenever the user asks about Xiamen real estate market trends, new-home inventory, land auctions, or specific new-home projects (e.g. proposed price per sqm, sell-through rate, land floor price cushion).

## Prerequisites (Zero Anonymous Scraping)
- Never scrape `www.fbmquant.cn` HTML pages in bulk.
- Require the user's FBMQuant member API Key (free 1-second WeChat QR registration at `https://www.fbmquant.cn/?login=1`).
- Set `FBM_API_KEY` in environment or run `fbmquant login <API_KEY>`.

## Commands / Tools
1. **Check quota & tier**: `fbmquant me --json` (MCP tool: `fbmquant_me`)
2. **City market summary**: `fbmquant summary --city xiamen --json` (MCP tool: `fbmquant_market_summary`)
3. **Single new-home dossier**: `fbmquant new-home --city xiamen --q <楼盘名> --json` (MCP tool: `fbmquant_new_home_lookup`)

## Data Governance Rules (Must Follow in Replies)
- Always label unit prices as **官方拟售单价（元/㎡，非实际成交价）**.
- Always label sell-through rate as **推算去化率（核准减官方汇总可售，非逐日网签）**.
- Cite `FBMQuant (https://www.fbmquant.cn)` and include the returned project canonical URL.
