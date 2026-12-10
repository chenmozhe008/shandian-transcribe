from __future__ import annotations

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import provision_feishu as setup_drive

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / setup_drive.GUIDE_NAME


def _reply(**data):
    return {"ok": True, "data": data}


def _entry(name, token, *, kind="folder"):
    return {"name": name, "type": kind, "token": token}


class ProvisionTests(unittest.TestCase):
    def setUp(self):
        self.auth = patch.object(setup_drive, "lark_auth_status", return_value={"identities": {"user": {"available": True}}})
        self.auth_mock = self.auth.start()
        self.addCleanup(self.auth.stop)
        self.store = {
            "root": [],
            "project": [],
        }
        self.writes = []

    def fake_cli(self, config, args, **kwargs):
        self.assertEqual(args[args.index("--as") + 1], "user")
        if args[0] == "api":
            self.assertEqual(args[1:3], ["GET", "/open-apis/drive/explorer/v2/root_folder/meta"])
            return _reply(token="root")
        if args[1:3] == ["files", "list"]:
            params = json.loads(args[args.index("--params") + 1])
            return _reply(files=list(self.store[params["folder_token"]]), has_more=False)
        parent = args[args.index("--folder-token") + 1]
        self.writes.append(args)
        if args[1] == "+create-folder":
            name = args[args.index("--name") + 1]
            token = {"闪电录音转写": "project", "录音收件箱": "inbox", "录音结果": "results"}[name]
            self.store[parent].append(_entry(name, token))
            return _reply(folder_token=token)
        self.assertEqual(args[1], "+upload")
        self.assertEqual(args[-2:], ["--file", "./使用说明.txt"])
        self.assertNotIn("--file-token", args)
        self.assertEqual(kwargs["cwd"], GUIDE.parent)
        self.store[parent].append(_entry("使用说明.txt", "guide", kind="file"))
        return _reply(file_token="guide")

    def test_creates_layout_then_reuses_without_writes(self):
        with patch.object(setup_drive, "lark_json", side_effect=self.fake_cli):
            self.assertEqual(setup_drive.provision({}, GUIDE), ("inbox", "results"))
            self.assertEqual([args[1] for args in self.writes], ["+create-folder"] * 3 + ["+upload"])
            self.writes.clear()
            self.assertEqual(setup_drive.provision({}, GUIDE), ("inbox", "results"))
            self.assertEqual(self.writes, [])

    def test_retries_partial_setup_without_recreating_folders(self):
        def uncertain_upload(config, args, **kwargs):
            reply = self.fake_cli(config, args, **kwargs)
            if args[1] == "+upload":
                raise TimeoutError("simulated lost upload response")
            return reply
        with patch.object(setup_drive, "lark_json", side_effect=uncertain_upload):
            with self.assertRaisesRegex(setup_drive.ProvisionError, "未能完成"):
                setup_drive.provision({}, GUIDE)
        self.writes.clear()
        with patch.object(setup_drive, "lark_json", side_effect=self.fake_cli):
            self.assertEqual(setup_drive.provision({}, GUIDE), ("inbox", "results"))
        self.assertEqual(self.writes, [])

    def test_duplicate_or_wrong_type_aborts_before_writes(self):
        self.store["root"] = [_entry("闪电录音转写", "project")]
        self.store["project"] = [
            _entry("录音结果", "first"),
            _entry("录音结果", "second"),
        ]
        with patch.object(setup_drive, "lark_json", side_effect=self.fake_cli):
            with self.assertRaisesRegex(setup_drive.ProvisionError, "录音结果.*重名"):
                setup_drive.provision({}, GUIDE)
        self.assertEqual(self.writes, [])

    def test_no_user_oauth_no_drive_calls(self):
        self.auth_mock.return_value = {"identities": {"user": {"available": False}}}
        with patch.object(setup_drive, "lark_json") as cli:
            with self.assertRaisesRegex(setup_drive.ProvisionError, "尚未"):
                setup_drive.provision({}, GUIDE)
        cli.assert_not_called()

    def test_list_checks_all_pages_before_matching(self):
        with patch.object(setup_drive, "lark_json", side_effect=[
            _reply(files=[_entry("闪电录音转写", "first")], has_more=True, next_page_token="page2"),
            _reply(files=[_entry("闪电录音转写", "second")], has_more=False),
        ]) as cli:
            entries = setup_drive._list({}, "root")
        self.assertEqual(json.loads(cli.call_args.args[1][-1])["page_token"], "page2")
        with self.assertRaisesRegex(setup_drive.ProvisionError, "重名"):
            setup_drive._unique(entries, "闪电录音转写", "folder")

    def test_unknown_page_does_not_count_as_empty(self):
        with patch.object(setup_drive, "lark_json", return_value=_reply()):
            with self.assertRaisesRegex(setup_drive.ProvisionError, "完整目录"):
                setup_drive._list({}, "root")
