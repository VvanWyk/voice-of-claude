"""Shared configuration for the Claude Code local voice (TTS) feature.

Everything is driven by environment variables so behaviour can be tweaked
without editing code. Both the daemon (tts_server.py) and the hook client
(speak.py) import this module.
"""
from __future__ import annotations

import os
from pathlib import Path

__version__ = "0.1.0"

# --- Paths -----------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
MODEL_PATH = MODELS_DIR / "kokoro-v1.0.int8.onnx"   # Kokoro int8 weights
VOICES_PATH = MODELS_DIR / "voices-v1.0.bin"        # Kokoro voice styles
PIPER_DIR = MODELS_DIR / "piper"
STATE_DIR = PROJECT_ROOT / ".state"  # last-spoken tracking, daemon log
TOKEN_PATH = STATE_DIR / "token"  # per-run auth token, written by tts_server.py


def _env(name: str, default: str) -> str:
    val = os.environ.get(name)
    return val if val not in (None, "") else default


def _env_int(name: str, default: int) -> int:
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(_env(name, str(default)))
    except ValueError:
        return default


def _env_bool(name: str, default: bool) -> bool:
    return _env(name, "1" if default else "0").strip().lower() in ("1", "true", "yes", "on")


# --- Network ---------------------------------------------------------------
HOST = "127.0.0.1"
PORT = _env_int("TTS_PORT", 7766)

# --- Engine selection ------------------------------------------------------
# "piper"  -> fast, low latency (DEFAULT; ~0.5x real-time on an i7-1265U)
# "kokoro" -> more natural, but ~3.7x real-time on the same CPU
ENGINE = _env("TTS_ENGINE", "piper").lower()
_VALID_ENGINES = ("piper", "kokoro")
_ENGINE_DEFAULT = "piper"

# Compute device:
#   auto (default) -> use a GPU ONNX provider if one is installed, else CPU
#   cpu            -> force CPU
#   cuda           -> NVIDIA only (needs onnxruntime-gpu; Piper + Kokoro)
#   dml            -> DirectML, any DX12 GPU incl. Intel/AMD (needs
#                     onnxruntime-directml; Kokoro only - Piper has no DML path)
# GPU only engages if the installed onnxruntime exposes the provider; the
# default CPU-only onnxruntime always falls back to CPU.
DEVICE = _env("TTS_DEVICE", "auto").lower()
_VALID_DEVICES = ("auto", "cpu", "cuda", "dml", "directml", "gpu")
_DEVICE_DEFAULT = "auto"

# --- Voice / synthesis -----------------------------------------------------
SPEED = _env_float("TTS_SPEED", 1.0)
LANG = _env("TTS_LANG", "en-us")

# Kokoro voice style + thread count (tuning matters on hybrid P/E-core CPUs).
VOICE = _env("TTS_VOICE", "af_heart")
KOKORO_THREADS = _env_int("TTS_KOKORO_THREADS", 4)

# Per-event voices (Kokoro only; Piper has a single voice model). Distinct
# voices let your ears identify a permission prompt or a question before
# parsing the words. Empty = use TTS_VOICE for that event too.
VOICE_NOTIFY = _env("TTS_VOICE_NOTIFY", "")     # permission / input prompts
VOICE_QUESTION = _env("TTS_VOICE_QUESTION", "") # AskUserQuestion

# Piper voice model name (file <name>.onnx under models/piper/).
PIPER_VOICE = _env("TTS_PIPER_VOICE", "en_US-lessac-medium")

# Speaker index for multi-speaker Piper voices (e.g. en_US-libritts_r-medium).
# Leave unset for single-speaker voices. This is the integer index from the
# voice's speaker_id_map, e.g. 16 = LibriTTS speaker "2769".
_piper_speaker = _env("TTS_PIPER_SPEAKER", "").strip()
PIPER_SPEAKER = int(_piper_speaker) if _piper_speaker.lstrip("-").isdigit() else None


def piper_model_path() -> Path:
    return PIPER_DIR / f"{PIPER_VOICE}.onnx"

# --- Behaviour -------------------------------------------------------------
MUTE = _env_bool("TTS_MUTE", False)
# Cap on how much of a reply is spoken before "see the terminal for the rest".
# Set to 0 (or any value <= 0) to disable the cap and speak the whole reply.
MAX_CHARS = _env_int("TTS_MAX_CHARS", 10000)
# Extra silence (milliseconds) inserted between spoken chunks - i.e. at sentence
# boundaries for Piper. Widens the pauses WITHOUT slowing the words (which is
# what TTS_SPEED does). 0 = no added gap.
GAP_MS = _env_int("TTS_GAP_MS", 0)
# If True, a new response interrupts whatever is currently being spoken
# (latest reply wins). If False, responses queue up.
BARGE_IN = _env_bool("TTS_BARGE_IN", True)

# Virtual-key code polled to interrupt playback. Default 0x1B = ESC.
# Common alternatives: 0x13 = PAUSE/Break, 0x91 = ScrollLock.
INTERRUPT_VK = _env_int("TTS_INTERRUPT_VK", 0x1B)

# --- Dictation truce -----------------------------------------------------------
# Claude Code dictation = holding spacebar. When the bare spacebar stays held
# past this many ms while a reply is being spoken, playback auto-pauses so the
# voice doesn't talk over the microphone; it resumes on release. Normal typing
# never holds space that long. TTS_DICTATION_TRUCE=0 disables.
DICTATION_TRUCE = _env_bool("TTS_DICTATION_TRUCE", True)
DICTATION_MS = _env_int("TTS_DICTATION_MS", 400)

# --- Audio ducking -------------------------------------------------------------
# While speaking, other apps' audio sessions are lowered to this percentage of
# their current volume (Windows Core Audio, via pycaw) and restored afterwards.
# 100 disables ducking entirely.
DUCK_PCT = _env_int("TTS_DUCK", 30)

# --- TL;DR mode ---------------------------------------------------------------
# When > 0, replies longer than this many characters are summarised before
# being spoken (via a `claude -p` subprocess with a fast model); the overlay
# shows the summary too. 0 = always speak replies in full.
TLDR_CHARS = _env_int("TTS_TLDR_CHARS", 0)
TLDR_MODEL = _env("TTS_TLDR_MODEL", "haiku")
TLDR_TIMEOUT = _env_int("TTS_TLDR_TIMEOUT", 25)  # seconds; fallback: full text

# --- Overlay ----------------------------------------------------------------
# Floating text overlay that highlights the sentence currently being spoken.
# Set TTS_OVERLAY=0 to disable entirely.
OVERLAY = _env_bool("TTS_OVERLAY", True)
OVERLAY_PORT = _env_int("TTS_OVERLAY_PORT", 7767)

# --- System tray --------------------------------------------------------------
# Tray icon with mute toggle and voice switcher. The port is only a
# single-instance lock. Set TTS_TRAY=0 to disable.
TRAY = _env_bool("TTS_TRAY", True)
TRAY_PORT = _env_int("TTS_TRAY_PORT", 7768)
# Extra delay (ms) added to the word-sweep start to cover output latency the
# audio stack doesn't report (WASAPI shared-mode mixer buffering). Raise if the
# highlight runs ahead of the voice, lower (or negative) if it lags behind.
SWEEP_OFFSET_MS = _env_int("TTS_SWEEP_OFFSET_MS", 200)

# --- Which events to speak --------------------------------------------------
# Stop (the finished reply) is always spoken. These add the other moments where
# Claude is waiting on you, so a voice-only workflow doesn't miss them.
#   Notifications: permission prompts, MCP input dialogs, etc.
#   Questions:     the AskUserQuestion tool (structured multiple-choice asks).
SPEAK_NOTIFICATIONS = _env_bool("TTS_SPEAK_NOTIFICATIONS", True)
SPEAK_QUESTIONS = _env_bool("TTS_SPEAK_QUESTIONS", True)
# "idle_prompt" fires right after Stop ("waiting for your input"), so it is
# redundant with the spoken reply; off by default. Flip on if you want it.
SPEAK_IDLE = _env_bool("TTS_SPEAK_IDLE", False)

# Invisible marker (private-use codepoint) inserted by text_filter after
# headings; the engine turns it into extra silence. Never appears in normal
# text, survives newline collapsing, and is stripped from anything displayed.
PAUSE_TOKEN = "\ue000"

# Control verbs sent over the socket (newline-delimited UTF-8 protocol).
CTRL_STOP = "__STOP__"
CTRL_AS = "__AS__"            # __AS__ <voice> <text> - one-off voice override
CTRL_NOTIFY = "__NOTIFY__"    # __NOTIFY__ <text> - speak in the notify voice
CTRL_QUESTION = "__QUESTION__"  # __QUESTION__ <text> - the question voice
CTRL_MUTE = "__MUTE__"
CTRL_UNMUTE = "__UNMUTE__"
CTRL_PING = "__PING__"
# __RELOAD__ re-reads config and rebuilds the engine in place (no process
# restart). Optional inline overrides apply first, e.g.
#   __RELOAD__ TTS_PIPER_VOICE=en_US-amy-medium TTS_SPEED=1.1
CTRL_RELOAD = "__RELOAD__"

# Transport controls - act on the reply currently being spoken.
CTRL_PAUSE = "__PAUSE__"  # toggle pause / resume
CTRL_NEXT = "__NEXT__"    # skip forward one sentence chunk
CTRL_PREV = "__PREV__"    # jump back one sentence chunk
CTRL_SEEK = "__SEEK__"    # __SEEK__ <char-offset> - jump to the chunk at that offset

# Reply history (last 10 spoken replies, newest first).
CTRL_HISTORY = "__HISTORY__"  # -> one JSON line: [{"ts", "preview"}, ...]
CTRL_SAY = "__SAY__"          # __SAY__ <n> - re-speak history item n (0 = latest)
CTRL_EXPORT = "__EXPORT__"    # __EXPORT__ <n> - export item n to WAV -> path line
EXPORT_DIR = _env("TTS_EXPORT_DIR", str(PROJECT_ROOT / "exports"))

# --- Socket auth -------------------------------------------------------------
# tts_server.py writes a fresh random token to TOKEN_PATH on startup; every
# command except __PING__ must be prefixed "AUTH <token> " or it's dropped.
# Raises the bar against an unrelated local process (e.g. a browser tab
# reaching localhost) - it can't read this file. Doesn't defend against a
# malicious process already running as your own Windows user; see SECURITY.md.
AUTH_PREFIX = "AUTH "


def read_token() -> str:
    """Read the daemon's current auth token, or "" if unavailable."""
    try:
        return TOKEN_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def authed(line: str) -> str:
    """Prefix *line* with the daemon's current auth token, if one exists.

    Used by every client (speak.py, tray.py, overlay.py) before sending a
    command. If no token file exists yet (daemon never started), the line is
    sent as-is - the daemon will simply reject it rather than crash.
    """
    token = read_token()
    return f"{AUTH_PREFIX}{token} {line}" if token else line


def validate() -> list[str]:
    """Check enum-like settings, correcting and describing any invalid value.

    An unrecognized TTS_ENGINE/TTS_DEVICE currently falls through silently to
    a default elsewhere (engines.py) - this makes that fallback explicit and
    returns a human-readable warning for each invalid setting so the caller
    can log it. Never raises: a typo in an env var must not break the hook.
    """
    global ENGINE, DEVICE
    messages = []
    if ENGINE not in _VALID_ENGINES:
        options = " or ".join(repr(e) for e in _VALID_ENGINES)
        messages.append(
            f"Unknown TTS_ENGINE {ENGINE!r} (expected {options}) - using {_ENGINE_DEFAULT!r}"
        )
        ENGINE = _ENGINE_DEFAULT
    if DEVICE not in _VALID_DEVICES:
        options = ", ".join(repr(d) for d in _VALID_DEVICES)
        messages.append(
            f"Unknown TTS_DEVICE {DEVICE!r} (expected {options}) - using {_DEVICE_DEFAULT!r}"
        )
        DEVICE = _DEVICE_DEFAULT
    return messages
