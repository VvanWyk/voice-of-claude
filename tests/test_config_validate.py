"""Unit tests for config.validate() - enum-like TTS_ENGINE/TTS_DEVICE checks.

config.ENGINE/config.DEVICE are plain module globals (set once from the
environment at import time), so tests mutate and restore them directly
rather than reimporting the module or touching os.environ.
"""
from __future__ import annotations

import pytest

import config


@pytest.fixture(autouse=True)
def _restore_engine_and_device():
    original_engine, original_device = config.ENGINE, config.DEVICE
    yield
    config.ENGINE, config.DEVICE = original_engine, original_device


def test_valid_engine_and_device_produce_no_warnings():
    config.ENGINE = "piper"
    config.DEVICE = "auto"

    assert config.validate() == []
    assert config.ENGINE == "piper"
    assert config.DEVICE == "auto"


def test_invalid_engine_warns_and_resets_to_default():
    config.ENGINE = "bogus"
    config.DEVICE = "auto"

    messages = config.validate()

    assert messages == ["Unknown TTS_ENGINE 'bogus' (expected 'piper' or 'kokoro') - using 'piper'"]
    assert config.ENGINE == "piper"


def test_invalid_device_warns_and_resets_to_default():
    config.ENGINE = "kokoro"
    config.DEVICE = "gpu-fast"

    messages = config.validate()

    assert len(messages) == 1
    assert "Unknown TTS_DEVICE 'gpu-fast'" in messages[0]
    assert "using 'auto'" in messages[0]
    assert config.DEVICE == "auto"


def test_both_invalid_produces_two_messages():
    config.ENGINE = "pyper"
    config.DEVICE = "nvidia"

    messages = config.validate()

    assert len(messages) == 2
    assert config.ENGINE == "piper"
    assert config.DEVICE == "auto"


def test_all_documented_devices_are_accepted():
    config.ENGINE = "piper"
    for device in ("auto", "cpu", "cuda", "dml", "directml", "gpu"):
        config.DEVICE = device
        assert config.validate() == [], f"{device!r} should be a valid TTS_DEVICE"
