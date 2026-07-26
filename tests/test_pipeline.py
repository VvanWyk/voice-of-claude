"""End-to-end test of the transcript -> text_filter pipeline.

Builds a fake Claude Code transcript containing markdown, a code block, and
an over-long paragraph, then runs it through the real transcript parser and
text filter and checks what would be spoken. This used to be a hand-rolled
script (tests/smoke_test.py); it's now real pytest so it runs in CI.

Sending the result to a live daemon (for a manual listen) is opt-in via the
`live` marker, since CI has no daemon running - see the bottom of this file.
"""
from __future__ import annotations

import json
import socket
from pathlib import Path

import pytest

import config
import text_filter
import transcript

LONG = ("This is a deliberately long sentence designed to push past the "
        "character cap so that the truncation logic and the trailing notice "
        "are exercised properly during the smoke test. ") * 8

ASSISTANT_TEXT = (
    "# Here's the fix\n\n"
    "I updated the **handler** and added a `retry` wrapper. "
    "See the [docs](https://example.com) for details.\n\n"
    "```python\n"
    "def retry(fn):\n"
    "    return fn()\n"
    "```\n\n"
    "That should resolve the *timeout* issue.\n\n"
    + LONG
)


def _build_transcript(path: Path) -> None:
    lines = [
        {"type": "user", "uuid": "u1",
         "message": {"role": "user", "content": "fix the bug"}},
        {"type": "assistant", "uuid": "a1",
         "message": {"role": "assistant",
                     "content": [{"type": "text", "text": "older reply"}]}},
        {"type": "assistant", "uuid": "a2",
         "message": {"role": "assistant",
                     "content": [
                         {"type": "text", "text": ASSISTANT_TEXT},
                         {"type": "tool_use", "name": "Edit", "input": {}},
                     ]}},
    ]
    path.write_text("\n".join(json.dumps(o) for o in lines), encoding="utf-8")


def test_extracts_last_assistant_message(tmp_path):
    transcript_path = tmp_path / "transcript.jsonl"
    _build_transcript(transcript_path)

    uuid, raw = transcript.last_assistant_message(str(transcript_path))

    assert uuid == "a2"
    assert raw  # non-empty


def test_filtered_text_hides_code_and_notes_truncation(tmp_path):
    transcript_path = tmp_path / "transcript.jsonl"
    _build_transcript(transcript_path)
    _, raw = transcript.last_assistant_message(str(transcript_path))

    # Cap deliberately small (independent of config.MAX_CHARS's env-driven
    # default) so the truncation path is reliably exercised regardless of
    # how long ASSISTANT_TEXT happens to be.
    spoken = text_filter.clean(raw, max_chars=500)

    assert "def retry" not in spoken, "code leaked into speech!"
    assert "code block" in spoken, "code-block notice missing!"
    assert "see the terminal" in spoken.lower(), "truncation notice missing!"


def test_full_reply_under_default_cap_is_not_truncated(tmp_path):
    transcript_path = tmp_path / "transcript.jsonl"
    _build_transcript(transcript_path)
    _, raw = transcript.last_assistant_message(str(transcript_path))

    spoken = text_filter.clean(raw, max_chars=config.MAX_CHARS)

    assert "see the terminal" not in spoken.lower()


@pytest.mark.live
def test_send_to_live_daemon(tmp_path):
    """Opt-in: only runs if a real tts_server.py daemon is listening.

    Run explicitly with: pytest -m live
    """
    transcript_path = tmp_path / "transcript.jsonl"
    _build_transcript(transcript_path)
    _, raw = transcript.last_assistant_message(str(transcript_path))
    spoken = text_filter.clean(raw, max_chars=config.MAX_CHARS)

    with socket.create_connection((config.HOST, config.PORT), timeout=1.0) as s:
        s.sendall((spoken + "\n").encode("utf-8"))
