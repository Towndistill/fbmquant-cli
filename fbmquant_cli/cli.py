#!/usr/bin/env python3
"""Official thin CLI client for FBMQuant (https://www.fbmquant.cn).

Zero anonymous scraping: every data command requires a registered FBMQuant member API Key
(free registration via WeChat QR at https://www.fbmquant.cn/?login=1).
"""
from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from . import __version__
from .mcp_server import serve_stdio
from .tools_schema import get_openai_compatible_tools

DEFAULT_BASE_URL = os.environ.get("FBM_API_BASE_URL", "https://www.fbmquant.cn").rstrip("/")
REGISTER_URL = "https://www.fbmquant.cn/?login=1"
CRED_DIR = Path.home() / ".fbmquant"
CRED_FILE = CRED_DIR / "credentials.json"


def load_saved_key(cred_file: Path = CRED_FILE) -> str:
    env_key = os.environ.get("FBM_API_KEY", "").strip()
    if env_key:
        return env_key
    if cred_file.exists():
        try:
            data = json.loads(cred_file.read_text(encoding="utf-8"))
            return str(data.get("api_key", "")).strip()
        except Exception:
            return ""
    return ""


def save_key(api_key: str, cred_file: Path = CRED_FILE) -> None:
    cred_file.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(cred_file.parent, 0o700)
    except OSError:
        pass
    cred_file.write_text(json.dumps({"api_key": api_key.strip()}, indent=2) + "\n", encoding="utf-8")
    try:
        os.chmod(cred_file, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass


def api_get(path: str, api_key: str, params: dict[str, str] | None = None, base_url: str = DEFAULT_BASE_URL) -> tuple[int, dict[str, Any]]:
    url = f"{base_url}{path}"
    if params:
        clean = {k: v for k, v in params.items() if v}
        if clean:
            url = f"{url}?{urllib.parse.urlencode(clean)}"
    headers = {
        "Accept": "application/json",
        "User-Agent": f"fbmquant-cli/{__version__}",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="ignore")
        try:
            payload = json.loads(raw)
        except Exception:
            payload = {"success": False, "message": raw[:300] or f"HTTP {err.code}"}
        return err.code, payload
    except urllib.error.URLError as err:
        return 0, {"success": False, "code": "NETWORK_ERROR", "message": f"无法连接 FBMQuant 服务器：{err.reason}"}


def require_key(cli_key: str | None, cred_file: Path = CRED_FILE) -> str | None:
    key = (cli_key or "").strip() or load_saved_key(cred_file)
    if key:
        return key
    print(
        "未检测到 FBMQuant 会员 API Key（本 CLI 不支持匿名抓取，免费注册会员即可调用）。\n"
        f"1. 打开 {REGISTER_URL} 使用微信扫码 1 秒免费注册\n"
        "2. 在官网账户面板复制您的专属 API Key\n"
        "3. 执行：fbmquant login <YOUR_API_KEY>（或设置环境变量 FBM_API_KEY）",
        file=sys.stderr,
    )
    return None


def print_result(data: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    if not data.get("success", False):
        print(f"错误 [{data.get('code', 'ERROR')}]: {data.get('message', '请求失败')}", file=sys.stderr)
        if data.get("register_url"):
            print(f"免费注册入口：{data['register_url']}", file=sys.stderr)
        if data.get("upgrade_url"):
            print(f"升级 Pro 入口：{data['upgrade_url']}", file=sys.stderr)
        return

    # Pretty human-readable output
    if "available_commands" in data:
        print(f"FBMQuant 会员状态：{data.get('tier')} | 今日剩余配额：{data.get('remaining_today')} / {data.get('daily_limit')}")
        print(f"已开放城市：{', '.join(data.get('supported_cities') or [])}")
        if data.get("upgrade_url"):
            print(f"升级 Pro：{data['upgrade_url']}")
        return

    if "new_home_inventory" in data:
        inv = data.get("new_home_inventory") or {}
        nh = data.get("new_homes_archive") or {}
        land = data.get("land_market") or {}
        q = data.get("quota") or {}
        print(f"=== FBMQuant {data.get('city_name_zh')}楼市量化摘要 ({data.get('tier')}) ===")
        print(f"在售住宅库存：{inv.get('in_sale_residential_units')} 套（在售楼盘 {inv.get('in_sale_projects')} 个，截止 {inv.get('cutoff_time')}）")
        print(f"公开新房档案：{nh.get('published_projects')} 个在售盘（含土拍楼面价 {nh.get('matched_land_floor_price_projects')} 个） -> {nh.get('url')}")
        print(f"土地市场：2026 已收录成交 {land.get('recorded_deals_2026')} 宗，待出让公告 {len(land.get('upcoming_notices') or [])} 宗 -> {land.get('url')}")
        for n in land.get("upcoming_notices") or []:
            print(f"  - 待拍 {n.get('plot_id')} | {n.get('district')} {n.get('usage')} | 计划拍卖 {n.get('auction_date')} | 起拍楼面价 {n.get('starting_floor_price_yuan_sqm')} 元/㎡")
        sh = data.get("secondhand_recent") or {}
        print(f"近 {sh.get('window_days')} 日二手日历记录：{len(sh.get('records') or [])} 条")
        print(f"今日剩余配额：{q.get('remaining_today')} / {q.get('daily_limit')} | 来源：{data.get('source')}")
        if data.get("upgrade_hint"):
            print(f"提示：{data['upgrade_hint']}")
        return

    if data.get("ambiguous"):
        print(data.get("message", "找到多个候选楼盘："))
        for c in data.get("candidates") or []:
            print(f"  - {c.get('canonical_name')} ({c.get('district')}) -> --slug {c.get('slug')}")
        return

    if "project" in data:
        p = data["project"]
        ps = p.get("price_summary") or {}
        inv = p.get("inventory_summary") or {}
        land = p.get("land_benchmark")
        q = data.get("quota") or {}
        print(f"=== {p.get('canonical_name')} ({p.get('city_name_zh')} · {p.get('district')}) ===")
        print(f"官方拟售中位单价（非成交价）：{ps.get('yuan_per_sqm', {}).get('median')} 元/㎡")
        print(f"参考总价区间：{ps.get('total_price_wan', {}).get('min')} ~ {ps.get('total_price_wan', {}).get('max')} 万")
        print(f"官方汇总可售 / 核准：{inv.get('aggregate_available_units')} / {inv.get('approved_residential_units')} 套（推算去化 {inv.get('implied_sell_through_pct')}%）")
        if land:
            print(f"土拍锚点：地块 {land.get('plot_id')} | 楼面价 {land.get('floor_price_yuan_sqm')} 元/㎡ | 房地比 {land.get('proposed_to_floor_ratio')}x")
        print(f"档案详情页：{p.get('url')}")
        print(f"今日剩余配额：{q.get('remaining_today')} / {q.get('daily_limit')} | 来源：{data.get('source')}")
        pro = data.get("pro_enrichment") or {}
        if pro.get("locked"):
            print(f"Pro 提示：{pro.get('upgrade_hint')}")
        return

    print(json.dumps(data, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fbmquant",
        description="FBMQuant 官方会员制楼市量化 CLI（需免费注册会员领取 API Key，禁止匿名抓取）。",
    )
    parser.add_argument("--version", action="version", version=f"fbmquant-cli {__version__}")
    parser.add_argument("--key", default=None, help="直接传入会员 API Key（也可使用 FBM_API_KEY 或 fbmquant login）")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help=argparse.SUPPRESS)
    parser.add_argument("--json", action="store_true", dest="as_json", help="输出结构化 JSON（推荐 AI Agent 使用）")

    sub = parser.add_subparsers(dest="command", required=True)

    p_login = sub.add_parser("login", help="保存并校验您的 FBMQuant 会员 API Key")
    p_login.add_argument("api_key", help="在 https://www.fbmquant.cn/?login=1 登录后获取的 API Key")

    sub.add_parser("logout", help="清除本地保存的 API Key")
    sub.add_parser("me", help="查看当前会员等级与今日剩余调用额度")

    p_sum = sub.add_parser("summary", help="获取指定城市公开楼市量化摘要")
    p_sum.add_argument("--city", default="xiamen", help="城市标识（默认 xiamen）")

    p_nh = sub.add_parser("new-home", help="按名称或 slug 查询单个在售新盘官方量化档案")
    p_nh.add_argument("--city", default="xiamen", help="城市标识（默认 xiamen）")
    p_nh.add_argument("--q", default="", help="楼盘名称或地块关键词（如 环东万宸）")
    p_nh.add_argument("--slug", default="", help="精确楼盘 slug（如 huandong-wanchen）")

    sub.add_parser("mcp", help="启动标准 stdio MCP Server（兼容 WorkBuddy / 豆包 Trae / Kimi / GLM / MiniMax / Cursor / Claude / OpenClaw）")
    sub.add_parser("tools-schema", help="导出 OpenAI 兼容 Function Calling JSON（适用于豆包火山方舟 / Kimi / 智谱 GLM / MiniMax / DeepSeek）")

    return parser


def main(argv: list[str] | None = None, cred_file: Path = CRED_FILE) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "logout":
        if cred_file.exists():
            cred_file.unlink()
        print("已清除本地保存的 FBMQuant API Key。")
        return 0

    if args.command == "login":
        status, data = api_get("/api/v1/cli/me", args.api_key.strip(), base_url=args.base_url)
        if status != 200 or not data.get("success"):
            print_result(data, args.as_json)
            return 1
        save_key(args.api_key.strip(), cred_file=cred_file)
        if args.as_json:
            print_result(data, True)
        else:
            print(f"登录成功！密钥已加密权限保存至 {cred_file}")
            print_result(data, False)
        return 0

    if args.command == "tools-schema":
        print(json.dumps(get_openai_compatible_tools(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "mcp":
        key = (args.key or "").strip() or load_saved_key(cred_file)
        return serve_stdio(api_key=key, api_get_fn=api_get, base_url=args.base_url)

    api_key = require_key(args.key, cred_file=cred_file)
    if not api_key:
        return 2

    if args.command == "me":
        status, data = api_get("/api/v1/cli/me", api_key, base_url=args.base_url)
    elif args.command == "summary":
        status, data = api_get("/api/v1/cli/summary", api_key, params={"city": args.city}, base_url=args.base_url)
    elif args.command == "new-home":
        status, data = api_get(
            "/api/v1/cli/new-home",
            api_key,
            params={"city": args.city, "q": args.q, "slug": args.slug},
            base_url=args.base_url,
        )
    else:
        parser.print_help()
        return 1

    print_result(data, args.as_json)
    return 0 if status == 200 and data.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
