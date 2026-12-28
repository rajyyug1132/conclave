"""The rules must stay as they were before each sealed test."""

import json

from fivevotes import seal, v2, v3_open


def test_version_1_is_unchanged():
    saved = json.loads(seal.SEAL.read_text())
    assert (saved["code"], saved["settings"]) == (seal.code_hash(), seal.MAIN.fingerprint())


def test_version_2_is_unchanged():
    assert json.loads(v2.SEAL.read_text())["rules"] == v2.rules_hash()


def test_version_3_is_unchanged():
    assert json.loads(v3_open.SEAL.read_text())["rules"] == v3_open.rules_hash()
