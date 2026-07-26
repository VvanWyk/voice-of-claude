"""Unit tests for text_filter.clean() - markdown stripping and prosody."""
from __future__ import annotations

import config
import text_filter


def test_code_fence_becomes_notice():
    text = "Here's the fix.\n\n```python\nprint('hi')\n```\n\nDone."
    spoken = text_filter.clean(text)
    assert "print" not in spoken
    assert "I shared a code block." in spoken


def test_multiple_code_fences_are_counted():
    text = "```a\ncode\n```\ntext\n```b\nmore code\n```"
    spoken = text_filter.clean(text)
    assert "I shared 2 code blocks." in spoken


def test_table_becomes_notice():
    text = "| a | b |\n|---|---|\n| 1 | 2 |\n"
    spoken = text_filter.clean(text)
    assert "I shared a table." in spoken
    assert "|" not in spoken


def test_heading_gets_pause_token():
    text = "# Here's the fix"
    spoken = text_filter.clean(text)
    assert spoken.startswith("Here's the fix.")
    assert config.PAUSE_TOKEN in spoken


def test_list_items_get_ordinal_labels():
    text = "- first thing\n- second thing\n- third thing"
    spoken = text_filter.clean(text)
    assert "First: first thing." in spoken
    assert "Second: second thing." in spoken
    assert "Third: third thing." in spoken


def test_emdash_becomes_comma():
    assert text_filter.clean("one — two") == "one, two"


def test_links_keep_label_drop_url():
    spoken = text_filter.clean("See the [docs](https://example.com) for details.")
    assert "docs" in spoken
    assert "example.com" not in spoken


def test_inline_code_spoken_as_plain_words():
    spoken = text_filter.clean("Run the `retry` wrapper.")
    assert "retry" in spoken
    assert "`" not in spoken


def test_emphasis_markers_stripped():
    spoken = text_filter.clean("This is **bold** and *italic* text.")
    assert "*" not in spoken
    assert "bold" in spoken and "italic" in spoken


def test_empty_input_returns_empty():
    assert text_filter.clean("") == ""


def test_truncation_notice_appended_when_over_cap():
    long_text = "This is a sentence. " * 200
    spoken = text_filter.clean(long_text, max_chars=100)
    assert len(spoken) < len(long_text)
    assert "see the terminal for the rest" in spoken.lower()


def test_zero_max_chars_disables_cap():
    long_text = "This is a sentence. " * 200
    spoken = text_filter.clean(long_text, max_chars=0)
    assert "see the terminal" not in spoken.lower()
