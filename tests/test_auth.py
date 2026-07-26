"""Unit tests for the daemon's socket auth handshake (issue #8).

tts_server._strip_auth() is a pure function (no socket, no daemon state) so
it's tested directly. config.read_token()/authed() touch the filesystem via
config.TOKEN_PATH, which points at the real repo's .state/token by default -
tests monkeypatch that to a temp path so they never read whatever token a
real running daemon on this machine happens to have written.
"""
from __future__ import annotations

import config
from tts_server import _strip_auth


def test_valid_token_strips_prefix():
    assert _strip_auth("AUTH secret123 __STOP__", "secret123") == "__STOP__"


def test_valid_token_with_trailing_text():
    assert _strip_auth("AUTH secret123 Hello world", "secret123") == "Hello world"


def test_missing_prefix_is_rejected():
    assert _strip_auth("__STOP__", "secret123") is None


def test_wrong_token_is_rejected():
    assert _strip_auth("AUTH wrongtoken __STOP__", "secret123") is None


def test_empty_server_token_rejects_everything():
    # Defensive: if the daemon somehow hasn't set its token yet, fail closed
    # rather than accepting anything as "authenticated".
    assert _strip_auth("AUTH  __STOP__", "") is None
    assert _strip_auth("__STOP__", "") is None


def test_empty_command_after_stripping_is_empty_string_not_none():
    # A line that's just "AUTH <token> " (nothing after) is validly
    # authenticated but has no command - the caller treats "" as a no-op,
    # distinct from None (rejected).
    assert _strip_auth("AUTH secret123 ", "secret123") == ""


def test_read_token_missing_file_returns_empty_string(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "TOKEN_PATH", tmp_path / "token")
    assert config.read_token() == ""


def test_read_token_reads_existing_file(tmp_path, monkeypatch):
    token_path = tmp_path / "token"
    token_path.write_text("abc123", encoding="utf-8")
    monkeypatch.setattr(config, "TOKEN_PATH", token_path)
    assert config.read_token() == "abc123"


def test_authed_prefixes_when_token_exists(tmp_path, monkeypatch):
    token_path = tmp_path / "token"
    token_path.write_text("abc123", encoding="utf-8")
    monkeypatch.setattr(config, "TOKEN_PATH", token_path)
    assert config.authed("__STOP__") == "AUTH abc123 __STOP__"


def test_authed_passes_through_unchanged_when_no_token(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "TOKEN_PATH", tmp_path / "token")
    assert config.authed("__STOP__") == "__STOP__"


def test_round_trip_authed_then_strip_auth():
    token = "roundtriptoken"
    line = f"AUTH {token} __PAUSE__"  # what config.authed() would produce
    assert _strip_auth(line, token) == "__PAUSE__"
