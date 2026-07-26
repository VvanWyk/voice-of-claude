# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Security
- The daemon's socket protocol now requires a per-run auth token (written to
  `.state/token`, regenerated on every start and ACL-restricted to the
  current user on Windows). Every command except `__PING__` must be prefixed
  `AUTH <token> ` or it's dropped and logged as rejected. Closes the
  unauthenticated-localhost-protocol item in `SECURITY.md`. (#8)

### Added
- `config.validate()` checks `TTS_ENGINE`/`TTS_DEVICE` against their known
  values and logs a clear warning (e.g. `Unknown TTS_ENGINE 'bogus' (expected
  'piper' or 'kokoro') - using 'piper'`) instead of silently falling through
  to a default with no explanation. Runs on daemon startup and on
  `__RELOAD__`. (#10)

## [0.1.0] - 2026-07-26

First tagged release. Combines the initial feature set (built 2026-06-26
through 2026-07-25) with the open-source scaffolding and a couple of
install-breaking bug fixes found while preparing this release.

### Added
- Local, offline TTS pipeline for Claude Code: `Stop`/`Notification`/
  `PreToolUse` hooks feed replies, permission prompts, and structured
  questions to a warm background daemon over a localhost socket.
- Two pluggable engines: **Piper** (fast, low latency, GPL-3.0, default) and
  **Kokoro** (more natural, Apache-2.0/MIT, GPU-capable).
- Streaming synthesis + playback so speech starts on the first sentence.
- Karaoke overlay: sentence highlighting with word-level sweep timing,
  draggable/resizable, collapsible to a pill, remembers position/size.
- Transport controls: pause/resume, skip forward/back, click-to-seek, global
  hotkeys, progress bar with time remaining.
- Attention chime for permission prompts and `AskUserQuestion`.
- Per-event voices — replies, permission prompts, and questions can each use
  a different Kokoro voice, configurable live from the system tray.
- Audio ducking: other apps' volume is lowered while Claude speaks and
  restored afterward (Windows Core Audio, per-session).
- Dictation truce: playback auto-pauses while spacebar is held for Claude
  Code's built-in dictation.
- Text normalization for numbers, units, decimals, ordinals, abbreviations,
  and currency.
- Structure-aware prosody: headings get a pause, list items are announced
  "First: ... Second: ...", tables are skipped with a spoken notice.
- GPU acceleration for Kokoro (CUDA / DirectML), falling back to CPU.
- TL;DR mode: long replies summarized to two sentences via a fast model
  subprocess, off by default.
- System tray icon: mute toggle, live voice switchers for all three event
  voices, stop-speaking.
- Reply history: re-speak or export any of the last 10 replies to WAV.
- Self-healing processes: the `Stop` hook restarts the daemon, overlay, or
  tray if any of them crashed.
- `setup.ps1` / `restart-daemon.ps1` for install and engine/voice switching.
- Open-source project scaffolding: MIT license, `THIRD-PARTY-NOTICES.md`,
  `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, issue/PR templates,
  Dependabot, CI (lint + test).
- Real unit tests for `normalizer`, `text_filter`, `transcript`, and
  `engines.chunk_sentences`.
- SHA256 verification for the Kokoro model downloads in `setup.ps1`.
- `config.__version__`.

### Fixed
- The README's hooks snippet used a hook format Claude Code doesn't accept
  (missing the nested `"hooks": [...]` array) — copy-pasting it did nothing.
- `hooks-settings.json` never wired `bell.py`, so the documented "Attention
  chime" feature was silently dead; `Notification` and
  `PreToolUse:AskUserQuestion` now run both `bell.py` (chime) and `speak.py`
  (spoken prompt/question).
- `setup.ps1`'s printed hook snippet omitted the `launch_server.py` self-heal
  step on `Stop` that the README documented. It now generates the snippet
  directly from `hooks-settings.json` instead of keeping a second, divergent
  copy, so the two can't drift apart again.

### Changed
- `sounds/chime.wav` replaced with a version generated from scratch by
  `tools/make_chime.py`, giving it clear, reproducible provenance.
- Rewrote 7 early commits' author identity from a stale employer email to
  the maintainer's personal email (`.mailmap`).

[Unreleased]: https://github.com/VvanWyk/voice-of-claude/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/VvanWyk/voice-of-claude/releases/tag/v0.1.0
