import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from fbmquant_cli import cli, mcp_server


class TestFbmquantThinCli(unittest.TestCase):
    def test_requires_member_key_no_anonymous_calls(self):
        with tempfile.TemporaryDirectory() as td:
            cred = Path(td) / "credentials.json"
            err = io.StringIO()
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("FBM_API_KEY", None)
                with mock.patch.object(cli, "api_get") as mocked_get:
                    with redirect_stderr(err):
                        rc = cli.main(["summary", "--city", "xiamen"], cred_file=cred)
            self.assertEqual(rc, 2)
            self.assertIn("https://www.fbmquant.cn/?login=1", err.getvalue())
            mocked_get.assert_not_called()

    def test_login_verifies_and_persists_0600(self):
        with tempfile.TemporaryDirectory() as td:
            cred = Path(td) / "credentials.json"
            out = io.StringIO()
            fake_payload = {
                "success": True,
                "tier": "free_member",
                "daily_limit": 40,
                "remaining_today": 39,
                "supported_cities": ["xiamen"],
                "available_commands": ["fbmquant me"],
            }
            with mock.patch.object(cli, "api_get", return_value=(200, fake_payload)):
                with redirect_stdout(out):
                    rc = cli.main(["login", "fbm_test_key_123"], cred_file=cred)
            self.assertEqual(rc, 0)
            self.assertTrue(cred.exists())
            saved = json.loads(cred.read_text(encoding="utf-8"))
            self.assertEqual(saved["api_key"], "fbm_test_key_123")
            mode = cred.stat().st_mode & 0o777
            self.assertEqual(mode, 0o600)

    def test_new_home_json_output_for_agents(self):
        with tempfile.TemporaryDirectory() as td:
            cred = Path(td) / "credentials.json"
            cli.save_key("fbm_member_key", cred_file=cred)
            out = io.StringIO()
            fake_resp = {
                "success": True,
                "tier": "free_member",
                "project": {"canonical_name": "中海·环东万宸", "slug": "huandong-wanchen"},
            }
            with mock.patch.object(cli, "api_get", return_value=(200, fake_resp)) as mocked_get:
                with redirect_stdout(out):
                    rc = cli.main(["--json", "new-home", "--city", "xiamen", "--q", "环东万宸"], cred_file=cred)
            self.assertEqual(rc, 0)
            parsed = json.loads(out.getvalue())
            self.assertEqual(parsed["project"]["slug"], "huandong-wanchen")
            mocked_get.assert_called_once()

    def test_tools_schema_export_for_doubao_kimi_glm_minimax(self):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["tools-schema"])
        self.assertEqual(rc, 0)
        tools = json.loads(out.getvalue())
        self.assertEqual(len(tools), 3)
        names = [t["function"]["name"] for t in tools]
        self.assertIn("fbmquant_market_summary", names)
        self.assertIn("fbmquant_new_home_lookup", names)

    def test_mcp_stdio_initialize_list_and_member_gated_call(self):
        # Test JSONL stdio round-trip: initialize -> tools/list -> tools/call (unauthenticated) -> tools/call (authenticated)
        reqs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "fbmquant_market_summary", "arguments": {"city": "xiamen"}}},
        ]
        raw_in = ("\n".join(json.dumps(r) for r in reqs) + "\n").encode("utf-8")

        # 1. Without API key -> tool call MUST fail closed with AUTH_REQUIRED
        out_anon = io.BytesIO()
        called = []
        mcp_server.serve_stdio(
            api_key="",
            api_get_fn=lambda *a, **kw: called.append(a) or (200, {}),
            base_url="https://www.fbmquant.cn",
            in_stream=io.BytesIO(raw_in),
            out_stream=out_anon,
        )
        lines = [json.loads(ln) for ln in out_anon.getvalue().decode("utf-8").splitlines() if ln.strip()]
        self.assertEqual(len(lines), 3)  # notification yields no reply
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "fbmquant-mcp")
        self.assertEqual(len(lines[1]["result"]["tools"]), 3)
        self.assertTrue(lines[2]["result"]["isError"])
        self.assertIn("AUTH_REQUIRED", lines[2]["result"]["content"][0]["text"])
        self.assertEqual(len(called), 0)

        # 2. With valid API key -> tool call succeeds cleanly
        out_auth = io.BytesIO()
        fake_summary = (200, {"success": True, "city": "xiamen", "tier": "free_member"})
        mcp_server.serve_stdio(
            api_key="fbm_valid_member_key",
            api_get_fn=lambda *a, **kw: fake_summary,
            base_url="https://www.fbmquant.cn",
            in_stream=io.BytesIO(raw_in),
            out_stream=out_auth,
        )
        lines2 = [json.loads(ln) for ln in out_auth.getvalue().decode("utf-8").splitlines() if ln.strip()]
        self.assertFalse(lines2[2]["result"]["isError"])
        self.assertIn('"city": "xiamen"', lines2[2]["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
