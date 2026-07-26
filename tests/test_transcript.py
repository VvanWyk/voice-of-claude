"""Unit tests for transcript.last_assistant_message()."""
from __future__ import annotations

import json

import transcript


def _write(path, objs):
    path.write_text("\n".join(json.dumps(o) for o in objs), encoding="utf-8")


def test_picks_last_assistant_message(tmp_path):
    p = tmp_path / "t.jsonl"
    _write(p, [
        {"type": "assistant", "uuid": "a1",
         "message": {"role": "assistant", "content": [{"type": "text", "text": "old"}]}},
        {"type": "user", "uuid": "u1", "message": {"role": "user", "content": "next"}},
        {"type": "assistant", "uuid": "a2",
         "message": {"role": "assistant", "content": [{"type": "text", "text": "new"}]}},
    ])

    uuid, text = transcript.last_assistant_message(str(p))

    assert uuid == "a2"
    assert text == "new"


def test_joins_streaming_chunks_from_same_turn(tmp_path):
    """Claude Code writes one JSONL line per streaming chunk; consecutive
    assistant lines belong to the same turn and should be joined in order."""
    p = tmp_path / "t.jsonl"
    _write(p, [
        {"type": "assistant", "uuid": "a1",
         "message": {"role": "assistant", "content": [{"type": "text", "text": "Hello"}]}},
        {"type": "assistant", "uuid": "a2",
         "message": {"role": "assistant", "content": [{"type": "text", "text": "world"}]}},
    ])

    uuid, text = transcript.last_assistant_message(str(p))

    assert uuid == "a2"
    assert text == "Hello\n\nworld"


def test_handles_mixed_text_and_tool_use_blocks(tmp_path):
    p = tmp_path / "t.jsonl"
    _write(p, [
        {"type": "assistant", "uuid": "a1",
         "message": {"role": "assistant", "content": [
             {"type": "text", "text": "I'll fix it"},
             {"type": "tool_use", "name": "Edit", "input": {}},
         ]}},
    ])

    uuid, text = transcript.last_assistant_message(str(p))

    assert uuid == "a1"
    assert text == "I'll fix it"


def test_handles_plain_string_content(tmp_path):
    p = tmp_path / "t.jsonl"
    _write(p, [
        {"type": "assistant", "uuid": "a1",
         "message": {"role": "assistant", "content": "just a string"}},
    ])

    uuid, text = transcript.last_assistant_message(str(p))

    assert uuid == "a1"
    assert text == "just a string"


def test_tolerates_malformed_json_lines(tmp_path):
    p = tmp_path / "t.jsonl"
    p.write_text(
        "not valid json\n"
        + json.dumps({"type": "assistant", "uuid": "a1",
                       "message": {"role": "assistant",
                                   "content": [{"type": "text", "text": "ok"}]}}),
        encoding="utf-8",
    )

    uuid, text = transcript.last_assistant_message(str(p))

    assert uuid == "a1"
    assert text == "ok"


def test_missing_file_returns_empty_strings(tmp_path):
    missing = tmp_path / "does_not_exist.jsonl"

    uuid, text = transcript.last_assistant_message(str(missing))

    assert (uuid, text) == ("", "")


def test_no_assistant_messages_returns_empty_strings(tmp_path):
    p = tmp_path / "t.jsonl"
    _write(p, [
        {"type": "user", "uuid": "u1", "message": {"role": "user", "content": "hi"}},
    ])

    uuid, text = transcript.last_assistant_message(str(p))

    assert (uuid, text) == ("", "")
