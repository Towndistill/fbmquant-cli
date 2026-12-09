import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from fbmquant_cli import cli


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


if __name__ == "__main__":
    unittest.main()
