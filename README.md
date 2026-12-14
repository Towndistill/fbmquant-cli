# FBMQuant CLI & MCP (`Towndistill/fbmquant-cli`)

**小镇蒸馏家（Towndistill）× FBMQuant 官方会员制楼市量化 CLI & 零依赖 MCP Server**

一套客户端全面兼容国内与海外主流 AI Agent 生态：**豆包（含扣子 Coze / 火山方舟 / Trae）、腾讯 WorkBuddy、Kimi、智谱 GLM、MiniMax、DeepSeek、OpenClaw、Claude、Cursor、Cherry Studio**。

- 🌐 官网首页：[https://www.fbmquant.cn](https://www.fbmquant.cn)
- 🔌 Agent 接入文档：[https://www.fbmquant.cn/data-access](https://www.fbmquant.cn/data-access)
- 📦 GitHub 开源仓库：[https://github.com/Towndistill/fbmquant-cli](https://github.com/Towndistill/fbmquant-cli)
- 🌍 海外全球站（美/新/英 Hosted Remote MCP）：[https://fbmquant.com](https://fbmquant.com) · [`Towndistill/fbmquant-global-mcp`](https://github.com/Towndistill/fbmquant-global-mcp)

> ⚠️ **零匿名抓取原则**：本仓库由小镇蒸馏家（Towndistill）以 MIT 协议开源维护，纯 Python 3.9+ 标准库、零第三方依赖；**所有数据接口均需先免费注册 FBMQuant 会员领取专属 API Key** 后方可调用，禁止未经授权批量爬取官网或商业转售。

---

## 支持的国内外 AI 平台与一键接入矩阵

| 平台 / 客户端 | 推荐接入协议 | 1 步接入方式 |
|---|---|---|
| **腾讯 WorkBuddy** | 标准 MCP (`stdio`) / `SKILL.md` | 导入 `integrations/mcp-config.json`（运行 `fbmquant mcp`），或加载 `skills/fbmquant-market-data/SKILL.md` |
| **豆包智能体 / 扣子 Coze** | OpenAPI 3.1 HTTP 插件 | 在插件市场选择「通过 JSON/URL 导入」直接导入 `integrations/openapi.json`，鉴权选 `Bearer Token` 填会员 Key |
| **豆包 Trae / MarsCode** | 标准 MCP (`stdio`) | 复制 `integrations/mcp-config.json` 到 MCP 配置并填入 `FBM_API_KEY` |
| **豆包火山方舟（Ark）** | Function Calling (`tools`) | 执行 `fbmquant tools-schema` 获取标准 `tools` JSON 传入大模型 API |
| **Kimi（Moonshot / Kimi CLI）** | 标准 MCP (`stdio`) / Function Calling | MCP 配置指向 `fbmquant mcp`，或用 `fbmquant tools-schema` 对接 Moonshot API |
| **智谱 GLM（BigModel / 智谱智能体）** | Function Calling / OpenAPI / MCP | 用 `fbmquant tools-schema` 对接 GLM-4 `tools`，或导入 `integrations/openapi.json` |
| **MiniMax（MiniMax Agent / API）** | 标准 MCP (`stdio`) / Function Calling | 配置 `fbmquant mcp` 或使用 `fbmquant tools-schema` |
| **DeepSeek / 通义千问 Qwen** | Function Calling (`tools`) | 100% 兼容 OpenAI `tools` 格式（`fbmquant tools-schema`） |
| **Claude / Cursor / OpenClaw / Cherry Studio** | 标准 MCP (`stdio`) / `SKILL.md` | 直接粘贴 `integrations/mcp-config.json` 即可使用 3 个内置工具 |

---

## 快速开始（30 秒接入）

### 1. 安装（纯 Python 3.9+ 标准库，国内环境零依赖秒装）
```bash
pip install git+https://github.com/Towndistill/fbmquant-cli.git
```

### 2. 免费注册会员领取专属 API Key
1. 打开 [https://www.fbmquant.cn/?login=1](https://www.fbmquant.cn/?login=1) 使用微信扫码 **1 秒免费注册**；
2. 在官网右上角账户面板复制您的专属 `API Key`；
3. 绑定密钥（本地以 `0600` 权限保存至 `~/.fbmquant/credentials.json`）：

```bash
fbmquant login <YOUR_API_KEY>
```

---

## 三种接入用法

### 用法 A：命令行直查（人类 & CLI Agent）
```bash
# 查看会员等级与今日剩余调用额度
fbmquant me

# 获取厦门楼市量化公开摘要（加 --json 供 Agent 直接解析）
fbmquant summary --city xiamen --json

# 按名称或 slug 查询单个在售新盘官方量化档案（一房一价中位、推算去化率、土拍楼面价）
fbmquant new-home --city xiamen --q 环东万宸
fbmquant new-home --city xiamen --slug tianyue-yunsong --json
```

### 用法 B：作为标准 MCP Server 接入 WorkBuddy / 豆包 Trae / Kimi / MiniMax / Cursor / Claude
把下面配置粘贴到对应客户端的 MCP 配置文件（同仓库 `integrations/mcp-config.json`）：

```json
{
  "mcpServers": {
    "fbmquant": {
      "command": "fbmquant",
      "args": ["mcp"],
      "env": {
        "FBM_API_KEY": "替换为您的 FBMQuant 会员 API Key"
      }
    }
  }
}
```

内置 3 个 MCP 工具：`fbmquant_me`、`fbmquant_market_summary`、`fbmquant_new_home_lookup`。

### 用法 C：接入豆包 / 扣子 Coze / 智谱 GLM / Kimi / MiniMax / DeepSeek API
- **扣子 Coze / 豆包智能体 / Dify**：直接导入本仓库的 [`integrations/openapi.json`](integrations/openapi.json)（认证方式：`Header` / `Bearer Token` 填入您的会员 API Key）；
- **火山方舟 / Moonshot Kimi / 智谱 GLM / MiniMax / DeepSeek 代码调用**：运行 `fbmquant tools-schema` 即可输出标准 OpenAI 兼容 `tools` 定义。

---

## 会员分层与数据边界（一年一付 · 不拆档位）

| 等级 | 获取方式 | 每日配额 | 开放内容 |
|---|---|---|---|
| **免费会员（Free）** | [官网微信扫码免费注册](https://www.fbmquant.cn/?login=1) | 40 次/天 | 基础城市最新一期公开摘要、近 7 日二手日历摘要、单盘公开量化档案（不含全库批量导出） |
| **年度会员（一年一付全解锁）** | [官网方案与用量](https://www.fbmquant.cn/#plans) | 1,000 次/天 | 近 30 日+历史时间序列、市场走势诊断、逐日销控异动追踪、房企「三道红线」信用评级与全站深度研报（不设月付、不拆 Plus/Pro） |

---

## 🌍 海外全球站：FBMQuant Global（美 / 新 / 英）

如果您需要面向 **美国、新加坡、英国（195 个海外市场）** 的官方房产基准数据与跨国砍价 / 税制量化引擎，请使用独立英文开源仓库 **[`Towndistill/fbmquant-global-mcp`](https://github.com/Towndistill/fbmquant-global-mcp)**（支持免安装远程 Streamable HTTP MCP，与本仓库国内版物理隔离）：

- 🌐 **全球站官网**：[https://fbmquant.com](https://fbmquant.com)
- 🤖 **Hosted Remote MCP（免安装）**：`https://fbmquant.com/api/mcp`（内置 8 个工具：`screen_markets`、`analyze_listing_url`、`run_deal_stress_test`、`run_sensitivity_matrix`、`compare_markets` 等）
- 🔑 **免费 Personal MCP Token**：[https://fbmquant.com/agents](https://fbmquant.com/agents)（Google 登录一键签发 90 天零 PII Bearer Token，免 Key 亦可公开体验）
- 🔌 **OpenAPI 3.1**：[https://fbmquant.com/api/v1/openapi.json](https://fbmquant.com/api/v1/openapi.json)

```json
{
  "mcpServers": {
    "fbmquant-global": {
      "url": "https://fbmquant.com/api/mcp"
    }
  }
}
```

---

## 许可协议与合规说明

- 本仓库客户端代码由 **小镇蒸馏家（Towndistill）** 以 **MIT License** 开源。
- 通过本 CLI / MCP / OpenAPI 获取的所有 FBMQuant 量化数据与研究内容均受 FBMQuant 服务条款保护，仅限授权会员内部研究与合法 Agent 调用，禁止未经授权批量镜像、转售或二次分发。
