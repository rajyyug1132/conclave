"""The rules must stay as they were before each sealed test."""

import json

from fivevotes import seal, v2


def test_version_1_is_unchanged():
    saved = json.loads(seal.SEAL.read_text())
    assert (saved["code"], saved["settings"]) == (seal.code_hash(), seal.MAIN.fingerprint())


def test_version_2_is_unchanged():
    assert json.loads(v2.SEAL.read_text())["rules"] == v2.rules_hash()
