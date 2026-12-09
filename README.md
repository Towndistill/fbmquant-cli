# FBMQuant CLI (`Towndistill/fbmquant-cli`)

**小镇蒸馏家（Towndistill）× FBMQuant 官方会员制楼市量化 CLI & AI Agent 接入客户端**

面向量化研究者、理性购房分析者及 AI Agent（Claude / OpenClaw / Cursor / Codex），通过官方结构化 JSON 通道获取可追溯的房地产市场数据，替代脆弱的网页 HTML 抓取。

- 🌐 官网首页：[https://www.fbmquant.cn](https://www.fbmquant.cn)
- 🔌 Agent 接入文档：[https://www.fbmquant.cn/data-access](https://www.fbmquant.cn/data-access)
- 📦 GitHub 开源仓库：[https://github.com/Towndistill/fbmquant-cli](https://github.com/Towndistill/fbmquant-cli)

> ⚠️ **零匿名抓取原则**：本客户端由小镇蒸馏家（Towndistill）开源维护，代码完全透明，但**所有数据接口均需先免费注册 FBMQuant 会员领取专属 API Key** 后方可调用；请勿未经授权批量爬取官网网页或商业转售数据。

---

## 快速开始（30 秒接入）

### 1. 安装（纯 Python 3.9+ 标准库，零第三方依赖）
```bash
pip install git+https://github.com/Towndistill/fbmquant-cli.git
```

或克隆到本地安装：
```bash
git clone https://github.com/Towndistill/fbmquant-cli.git
cd fbmquant-cli
pip install -e .
```

### 2. 免费注册会员领取 API Key
1. 打开 [https://www.fbmquant.cn/?login=1](https://www.fbmquant.cn/?login=1) 使用微信扫码 **1 秒免费注册**；
2. 在官网右上角账户面板复制您的专属 `API Key`；
3. 在终端绑定密钥（本地以 `0600` 权限保存至 `~/.fbmquant/credentials.json`）：

```bash
fbmquant login <YOUR_API_KEY>
```

> AI Agent 或自动化工作流也可直接通过环境变量 `export FBM_API_KEY=<YOUR_API_KEY>` 传入。

### 3. 常用命令
```bash
# 查看会员等级与今日剩余调用额度
fbmquant me

# 获取厦门楼市量化公开摘要（加 --json 供 Agent 直接解析）
fbmquant summary --city xiamen
fbmquant summary --city xiamen --json

# 按名称或 slug 查询单个在售新盘官方量化档案（一房一价中位、推算去化率、土拍楼面价）
fbmquant new-home --city xiamen --q 环东万宸
fbmquant new-home --city xiamen --slug tianyue-yunsong --json
```

---

## 会员分层与数据边界

| 等级 | 获取方式 | 每日配额 | 开放内容 |
|---|---|---|---|
| **Free 免费会员** | [官网微信扫码免费注册](https://www.fbmquant.cn/?login=1) | 40 次/天 | 基础城市最新一期公开摘要、近 7 日二手日历摘要、单盘公开量化档案（不含全库批量导出） |
| **Pro 付费会员** | [官网方案与用量](https://www.fbmquant.cn/#plans) | 1,000 次/天 | 30+ 日历史时间序列、逐日销控异动追踪、房企「三道红线」信用评级、多城扩展能力 |

---

## 许可协议与合规说明

- 本仓库客户端代码由 **小镇蒸馏家（Towndistill）** 以 **MIT License** 开源。
- 通过本 CLI 获取的所有 FBMQuant 量化数据与研究内容均受 FBMQuant 服务条款保护，仅限授权会员内部研究与合法 Agent 调用，禁止未经授权批量镜像、转售或二次分发。
