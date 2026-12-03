# -*- coding: utf-8 -*-
"""Tests for the Playwright CLI plumbing (no browser needed)."""

import json
import os
import sys
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from services import browser


class TestSessionArgs:
    def test_session_flag_goes_after_cli(self):
        browser.use_session("itdog-ping-123")
        try:
            with patch.object(browser, "subprocess") as sp:
                sp.run.return_value.returncode = 0
                sp.run.return_value.stdout = ""
                browser.run_cli(["open"])
                cmd = sp.run.call_args[0][0]
                # `playwright -s=x cli` is rejected by the CLI; the flag must
                # follow the `cli` word.
                cli_idx = cmd.index("cli") if "cli" in cmd else -1
                sess_idx = cmd.index("-s=itdog-ping-123")
                assert cli_idx >= 0
                assert sess_idx > cli_idx
        finally:
            browser.use_session("")

    def test_no_session_means_no_flag(self):
        browser.use_session("")
        with patch.object(browser, "subprocess") as sp:
            sp.run.return_value.returncode = 0
            sp.run.return_value.stdout = ""
            browser.run_cli(["open"])
            cmd = sp.run.call_args[0][0]
            assert not any(a.startswith("-s=") for a in cmd)


class TestEvalDecoding:
    def test_object_decodes_once(self):
        # --raw prints the JSON document itself; a single decode is correct.
        payload = json.dumps({"a": 1, "b": [2, 3]})
        with patch.object(browser, "run_cli", return_value=payload):
            assert browser.eval_json("() => ...") == {"a": 1, "b": [2, 3]}

    def test_string_decodes_once(self):
        with patch.object(browser, "run_cli", return_value='"hello"'):
            assert browser.eval_json("() => ...") == "hello"

    def test_invalid_returns_none(self):
        with patch.object(browser, "run_cli", return_value="not json"):
            assert browser.eval_json("() => ...") is None

    def test_json_string_helper_decodes_inner(self):
        # A page returning JSON.stringify(...) yields a string of JSON.
        inner = json.dumps({"num": 306})
        with patch.object(browser, "run_cli", return_value=json.dumps(inner)):
            assert browser.eval_json_string("() => ...") == {"num": 306}

    def test_json_string_helper_passes_objects_through(self):
        with patch.object(browser, "run_cli", return_value=json.dumps([1, 2])):
            assert browser.eval_json_string("() => ...") == [1, 2]
