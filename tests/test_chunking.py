"""Unit tests for engines.chunk_sentences() - sentence grouping and the
PAUSE_TOKEN hard boundary. Only needs numpy, not the full TTS stack, since
chunk_sentences() itself has no engine dependency."""
from __future__ import annotations

import config
import engines


def test_groups_short_sentences_into_one_chunk():
    text = "One. Two. Three."
    chunks = list(engines.chunk_sentences(text, target=220))
    assert len(chunks) == 1
    assert chunks[0] == ("One. Two. Three.", False)


def test_splits_when_target_exceeded():
    long_sentence = "A" * 150 + "."
    text = f"{long_sentence} {long_sentence}"
    chunks = list(engines.chunk_sentences(text, target=100))
    assert len(chunks) == 2
    assert chunks[0][0] == long_sentence
    assert chunks[1][0] == long_sentence


def test_pause_token_is_hard_boundary_with_pause_after_true():
    text = f"Heading.{config.PAUSE_TOKEN}Body text here."
    chunks = list(engines.chunk_sentences(text, target=220))
    assert len(chunks) == 2
    assert chunks[0] == ("Heading.", True)
    assert chunks[1] == ("Body text here.", False)


def test_empty_text_yields_nothing():
    assert list(engines.chunk_sentences("", target=220)) == []


def test_final_segment_pause_after_false_when_no_trailing_token():
    text = "Just one sentence."
    chunks = list(engines.chunk_sentences(text, target=220))
    assert chunks[-1][1] is False
