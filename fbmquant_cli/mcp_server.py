"""Zero-dependency stdio MCP (Model Context Protocol) server for FBMQuant.

Compatible with:
- Tencent WorkBuddy, Doubao Trae / MarsCode, Kimi CLI, Zhipu GLM, MiniMax Agent,
  Cherry Studio, Cursor, Claude Desktop / Claude Code, OpenClaw.

Strictly member-gated: requires FBM_API_KEY env var or `~/.fbmquant/credentials.json`
(free registration via WeChat QR at https://www.fbmquant.cn/?login=1).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, BinaryIO

from . import __version__
from .tools_schema import MCP_TOOLS

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {
    "name": "fbmquant-mcp",
    "version": __version__,
}


def _read_message(stream: BinaryIO) -> tuple[dict[str, Any] | None, str]:
    """Read either LSP/Content-Length framed JSON-RPC or newline-delimited JSON-RPC."""
    while True:
        first_line = stream.readline()
        if not first_line:
            return None, "jsonl"
        stripped = first_line.strip()
        if not stripped:
            continue

        # Newline-delimited JSON-RPC (used by many modern MCP clients)
        if stripped.startswith(b"{"):
            return json.loads(stripped.decode("utf-8")), "jsonl"

        # Content-Length header framing
        headers: dict[str, str] = {}
        line = first_line
        while line and line.strip():
            decoded = line.decode("ascii", errors="ignore")
            if ":" in decoded:
                k, v = decoded.split(":", 1)
                headers[k.strip().lower()] = v.strip()
            line = stream.readline()
        length = int(headers.get("content-length", "0"))
        if length <= 0:
            continue
        body = stream.read(length)
        if not body:
            return None, "lsp"
        return json.loads(body.decode("utf-8")), "lsp"


def _write_message(stream: BinaryIO, payload: dict[str, Any], framing: str) -> None:
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if framing == "lsp":
        header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
        stream.write(header + encoded)
    else:
        stream.write(encoded + b"\n")
    stream.flush()


def handle_mcp_request(
    msg: dict[str, Any],
    api_key: str,
    api_get_fn,
    base_url: str,
) -> dict[str, Any] | None:
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    # Notifications have no id and require no response
    if method and method.startswith("notifications/"):
        return None

    if method == "initialize":
        client_ver = params.get("protocolVersion") or PROTOCOL_VERSION
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": client_ver,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": MCP_TOOLS},
        }

    if method == "tools/call":
        name = params.get("name", "")
        arguments = params.get("arguments") or {}

        if not api_key:
            auth_msg = {
                "success": False,
                "code": "AUTH_REQUIRED",
                "message": "未配置 FBM_API_KEY。请先在 https://www.fbmquant.cn/?login=1 微信扫码 1 秒免费注册会员领取专属 API Key，并在 MCP 环境变量中配置 FBM_API_KEY 或先运行 fbmquant login <KEY>。",
                "register_url": "https://www.fbmquant.cn/?login=1",
            }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "isError": True,
                    "content": [{"type": "text", "text": json.dumps(auth_msg, ensure_ascii=False, indent=2)}],
                },
            }

        if name == "fbmquant_me":
            status, data = api_get_fn("/api/v1/cli/me", api_key, base_url=base_url)
        elif name == "fbmquant_market_summary":
            city = str(arguments.get("city") or "xiamen").strip()
            status, data = api_get_fn("/api/v1/cli/summary", api_key, params={"city": city}, base_url=base_url)
        elif name == "fbmquant_new_home_lookup":
            city = str(arguments.get("city") or "xiamen").strip()
            q = str(arguments.get("q") or "").strip()
            slug = str(arguments.get("slug") or "").strip()
            status, data = api_get_fn(
                "/api/v1/cli/new-home",
                api_key,
                params={"city": city, "q": q, "slug": slug},
                base_url=base_url,
            )
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {name}"},
            }

        is_err = status != 200 or not data.get("success", False)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "isError": is_err,
                "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=2)}],
            },
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio(api_key: str, api_get_fn, base_url: str, in_stream: BinaryIO | None = None, out_stream: BinaryIO | None = None) -> int:
    inp = in_stream or sys.stdin.buffer
    out = out_stream or sys.stdout.buffer
    while True:
        try:
            msg, framing = _read_message(inp)
        except Exception as exc:
            _write_message(
                out,
                {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}},
                "jsonl",
            )
            continue
        if msg is None:
            break
        resp = handle_mcp_request(msg, api_key=api_key, api_get_fn=api_get_fn, base_url=base_url)
        if resp is not None:
            _write_message(out, resp, framing)
    return 0
