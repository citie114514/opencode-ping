# -*- coding: utf-8 -*-
"""Tests for the text-output language layer."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from i18n import LANGUAGES, _STRINGS, resolve_lang, t


class TestResolveLang:
    def test_exact(self):
        assert resolve_lang("zh") == "zh"
        assert resolve_lang("en") == "en"

    def test_locale_variants(self):
        assert resolve_lang("zh-CN") == "zh"
        assert resolve_lang("zh_TW") == "zh"
        assert resolve_lang("en-US") == "en"
        assert resolve_lang("EN") == "en"

    def test_default_is_zh(self):
        assert resolve_lang("") == "zh"
        assert resolve_lang("fr") == "zh"


class TestTranslate:
    def test_both_languages_have_same_keys(self):
        expected = set(_STRINGS["zh"])
        for lang in LANGUAGES:
            missing = expected - set(_STRINGS[lang])
            extra = set(_STRINGS[lang]) - expected
            assert not missing, f"{lang} missing keys: {sorted(missing)}"
            assert not extra, f"{lang} has unknown keys: {sorted(extra)}"

    def test_format_zh(self):
        out = t("zh", "sent_received", sent=10, received=9)
        assert "10" in out and "9" in out

    def test_format_en(self):
        out = t("en", "sent_received", sent=10, received=9)
        assert "sent" in out and "received" in out
        assert "发" not in out

    def test_unknown_key_passthrough(self):
        assert t("en", "no_such_key") == "no_such_key"

    def test_unknown_lang_falls_back_to_zh(self):
        assert t("fr", "title") == t("zh", "title")
