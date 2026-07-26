# The Voice of Claude

[![CI](https://github.com/VvanWyk/voice-of-claude/actions/workflows/ci.yml/badge.svg)](https://github.com/VvanWyk/voice-of-claude/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
![Windows only](https://img.shields.io/badge/platform-Windows%2010%2F11-0078D6)

Give Claude Code a **local voice**. When Claude finishes a response, a local
text-to-speech engine speaks a cleaned-up version aloud. A floating
**karaoke-style overlay** highlights the sentence being spoken in real time.
**Nothing leaves your PC — no cloud.**

> **Windows 10/11 only.** This project uses Win32 APIs (global hotkeys, audio
> ducking via Core Audio, a named-mutex singleton guard) that don't exist on
> macOS/Linux.

Voice *input* is already handled by Claude Code's built-in dictation (hold
spacebar). This project adds the missing half: voice *output*.

## Features

- **Streaming audio** — synthesis and playback overlap so speech starts on the
  first sentence while the rest is being generated.
- **Karaoke overlay** — a borderless always-on-top window shows the full reply
  and highlights each sentence as it is spoken, with a **word-level highlight
  sweeping across it in time with the audio** (word timings are proportional
  to word length within the chunk's exact audio duration, resynced every
  sentence). Auto-scrolled to the middle of the view (mouse wheel scrolls
  manually). Draggable, resizable via the ◢ grip,
  and it remembers its size and position across runs — on any monitor. Press
  **ESC** to stop playback and dismiss, or use the ✕ button. The – button
  collapses it to a compact one-line **pill** showing only the sentence being
  spoken (▢ expands back; the mode is remembered too).
- **Transport controls** — pause/resume, skip forward/back a sentence, and
  **click any sentence in the overlay to jump straight to it**. Global hotkeys
  (work whatever window has focus): `Ctrl+Alt+Space` pause/resume,
  `Ctrl+Alt+→` / `Ctrl+Alt+←` skip, `ESC` stop. The overlay has matching
  ⏮ ⏯ ⏭ buttons.
- **Progress indicator** — a thin bar along the overlay's bottom edge plus a
  "sentence 4 of 12 · ~35s left" readout. Sentence durations are exact for
  synthesized audio; the not-yet-synthesized remainder is estimated from the
  speaking rate observed so far.
- **Attention chime** — a short sound plays when Claude needs your input
  (permission prompt or `AskUserQuestion`), instead of interrupting the current
  reply.
- **Per-event voices** — permission prompts and questions can speak in
  different Kokoro voices than replies (`TTS_VOICE_NOTIFY`,
  `TTS_VOICE_QUESTION`), so your ears identify what's happening before
  parsing the words. Replays from history keep their original voice.
- **Audio ducking** — while Claude speaks, other apps (music, videos) are
  lowered to `TTS_DUCK`% of their volume and restored exactly afterwards.
  Per-session (Windows Core Audio) — the system master volume is untouched.
- **Dictation truce** — hold spacebar to dictate (Claude Code's built-in
  voice input) and playback auto-pauses so the voice doesn't talk into your
  microphone; it resumes the moment you release. A truce pause never
  overrides a manual pause.
- **Text normalisation** — numbers, units, decimals, ordinals, abbreviations
  and currency are converted to natural spoken form before synthesis
  (`15,200kg` → *fifteen thousand two hundred kilograms*; `3.14` → *three
  point one four*; `1.62 m/s` → *one point six two metres per second*).
- **Structure-aware prosody** — the markdown's structure shapes the speech:
  headings become their own sentence followed by a longer pause, list items
  are announced *"First: … Second: …"*, and tables are skipped with *"I
  shared a table."*
- **GPU acceleration** — Kokoro runs on CUDA or DirectML when available; falls
  back to CPU transparently.
- **TL;DR mode** — replies longer than `TTS_TLDR_CHARS` are summarised to two
  spoken sentences by a fast model (`claude -p --model haiku` subprocess)
  before synthesis; any failure or timeout falls back to the full reply. The
  overlay shows the summary. Off by default.
- **System tray icon** — mute toggle (icon shows a red slash while muted),
  live Kokoro voice switchers for all three event voices (reply, permission
  prompt, question — the event voices offer "(same as reply)"), and
  stop-speaking, without touching config files. Voice changes apply in place
  via the daemon's `__RELOAD__` verb.
- **Reply history** — the daemon keeps the last 10 spoken replies. Re-speak
  any of them from the tray's History submenu, replay the latest with
  `Ctrl+Alt+R` (global) or the tray, or export the latest to a WAV file
  (saved under `exports/`, revealed in Explorer with a toast).
- **Self-healing processes** — the `Stop` hook checks the daemon, overlay and
  tray independently and restarts whichever is missing, so a crashed process
  recovers automatically on the next reply.
- **ESC interrupt** — stops playback instantly, polled globally so it works
  regardless of which window has focus.

## Two TTS engines

| Engine | Speed on CPU (i7-1265U) | Voice quality | License |
|--------|--------------------------|---------------|---------|
| **[Piper](https://github.com/OHF-Voice/piper1-gpl)** (default) | ~2× real-time — **low latency** | Good, slightly synthetic | GPL-3.0 |
| **[Kokoro](https://github.com/thewh1teagle/kokoro-onnx)** | ~0.27× real-time on CPU; near-instant on GPU | More natural | Apache-2.0 / MIT |

Piper is the default for CPU users. Switch to Kokoro with `TTS_ENGINE=kokoro`
if you have a GPU or prefer the more natural voice. On an NVIDIA GPU, Kokoro
matches Piper's latency while sounding noticeably better.

## How it works

```
claude finishes a reply ──────────────┐
                                      └─► Stop hook ──► launch_server.py (self-heal)
                                                    └──► speak.py ──(socket)──► tts_server.py
                                                                                  ├─ normalise text
                                                                                  ├─ synthesise chunks
                                                                                  ├─ stream to speaker
                                                                                  └─► overlay.py (highlight)

claude asks for permission / input ───► Notification hook ──┬─► bell.py (chime)
                                                              └─► speak.py (speak the prompt)
claude asks a structured question  ───► PreToolUse hook   ──┬─► bell.py (chime)
                                                              └─► speak.py (speak the question)

SessionStart / Stop hook ─► launch_server.py ─► starts daemon + overlay if not running
```

The daemon loads the model **once** and stays warm, so speech starts quickly
on every reply. A producer-consumer pipeline overlaps synthesis and playback —
by the time the first chunk finishes playing, the second is already synthesised.

## Install

```powershell
./setup.ps1
```

Creates `.venv`, installs dependencies, downloads the Piper voice and the
Kokoro int8 model into `models/`, and prints a hooks snippet. Merge that
snippet into `%USERPROFILE%\.claude\settings.json`, then start a fresh
`claude` session.

> Requires Python 3.10+ on PATH. Download needs internet once; after that
> everything is offline.

### Recommended settings.json hooks

`setup.ps1` prints this snippet with `<repo>` already filled in — the version
below is for reference. Each hook event takes an array of `{"matcher",
"hooks": [...]}` groups (the flat form without `"hooks": [...]` is not
accepted by Claude Code):

```json
{
  "hooks": {
    "SessionStart": [
      { "matcher": "", "hooks": [
        { "type": "command", "command": "\"<repo>\\.venv\\Scripts\\pythonw.exe\" \"<repo>\\src\\launch_server.py\"", "timeout": 15 }
      ] }
    ],
    "Stop": [
      { "matcher": "", "hooks": [
        { "type": "command", "command": "\"<repo>\\.venv\\Scripts\\pythonw.exe\" \"<repo>\\src\\launch_server.py\"", "timeout": 15 },
        { "type": "command", "command": "\"<repo>\\.venv\\Scripts\\python.exe\" \"<repo>\\src\\speak.py\"", "timeout": 15 }
      ] }
    ],
    "Notification": [
      { "matcher": "", "hooks": [
        { "type": "command", "command": "\"<repo>\\.venv\\Scripts\\python.exe\" \"<repo>\\src\\bell.py\"", "timeout": 5 },
        { "type": "command", "command": "\"<repo>\\.venv\\Scripts\\python.exe\" \"<repo>\\src\\speak.py\"", "timeout": 15 }
      ] }
    ],
    "PreToolUse": [
      { "matcher": "AskUserQuestion", "hooks": [
        { "type": "command", "command": "\"<repo>\\.venv\\Scripts\\python.exe\" \"<repo>\\src\\bell.py\"", "timeout": 5 },
        { "type": "command", "command": "\"<repo>\\.venv\\Scripts\\python.exe\" \"<repo>\\src\\speak.py\"", "timeout": 15 }
      ] }
    ]
  },
  "env": {
    "TTS_ENGINE": "kokoro",
    "TTS_DEVICE": "cuda",
    "TTS_VOICE": "af_sarah",
    "TTS_BELL_SOUND": "<repo>\\sounds\\chime.wav"
  }
}
```

Replace `<repo>` with the absolute path to your clone. The `Stop` hook runs
`launch_server.py` first so a crashed daemon/overlay is automatically restarted
before the reply is spoken. `Notification` and `PreToolUse:AskUserQuestion`
both chime (`bell.py`) *and* speak the prompt/question (`speak.py`) — the
chime lands first so you notice immediately, without waiting for synthesis.

## Test before wiring up hooks

1. **Start the daemon** (you'll see logs):
   ```powershell
   .\.venv\Scripts\python.exe .\src\tts_server.py
   ```
2. **Send it text** from another terminal. Every command except `__PING__`
   must be prefixed `AUTH <token> `, where `<token>` is the contents of
   `.state/token` (written fresh on each daemon start — see
   [SECURITY.md](SECURITY.md)):
   ```powershell
   $token = Get-Content .state\token
   .\.venv\Scripts\python.exe -c "import socket,sys; socket.create_connection(('127.0.0.1',7766)).sendall(f'AUTH {sys.argv[1]} Hello from Claude.\n'.encode())" $token
   ```
3. **Start the overlay** (optional):
   ```powershell
   .\.venv\Scripts\pythonw.exe .\src\overlay.py
   ```
4. **Run the smoke test**:
   ```powershell
   .\.venv\Scripts\python.exe .\tests\smoke_test.py
   ```

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `TTS_ENGINE` | `piper` | `piper` (fast) or `kokoro` (natural) |
| `TTS_DEVICE` | `auto` | `auto`, `cpu`, `cuda`, `dml` — GPU provider for onnxruntime |
| `TTS_VOICE` | `af_heart` | Kokoro voice id (`af_sarah`, `am_adam`, `bf_emma`, …) |
| `TTS_VOICE_NOTIFY` | _(unset)_ | Voice for permission/input prompts (empty = `TTS_VOICE`) |
| `TTS_VOICE_QUESTION` | _(unset)_ | Voice for `AskUserQuestion` (empty = `TTS_VOICE`) |
| `TTS_PIPER_VOICE` | `en_US-lessac-medium` | Piper voice model under `models/piper/` |
| `TTS_PIPER_SPEAKER` | _(unset)_ | Speaker index for multi-speaker Piper voices |
| `TTS_SPEED` | `1.0` | Playback speed (`<1` slower, `>1` faster) |
| `TTS_GAP_MS` | `0` | Extra silence between sentences (ms) |
| `TTS_MAX_CHARS` | `10000` | Cap reply length before truncating (`0` = no cap) |
| `TTS_MUTE` | `0` | `1` = stay silent |
| `TTS_BARGE_IN` | `1` | `1` = new reply interrupts the current one |
| `TTS_SPEAK_NOTIFICATIONS` | `1` | `0` = silence Notification hook |
| `TTS_SPEAK_QUESTIONS` | `1` | `0` = silence AskUserQuestion hook |
| `TTS_SPEAK_IDLE` | `0` | `1` = also speak the "waiting for input" nag |
| `TTS_PORT` | `7766` | Daemon localhost port |
| `TTS_INTERRUPT_VK` | `27` (ESC) | Win32 virtual-key code to interrupt playback |
| `TTS_KOKORO_THREADS` | `4` | Kokoro onnxruntime intra-op threads (CPU tuning) |
| `TTS_LANG` | `en-us` | Language for Kokoro phonemisation |
| `TTS_OVERLAY` | `1` | `0` = disable the karaoke overlay |
| `TTS_OVERLAY_PORT` | `7767` | Overlay localhost port |
| `TTS_TRAY` | `1` | `0` = disable the system tray icon |
| `TTS_TRAY_PORT` | `7768` | Tray single-instance lock port |
| `TTS_EXPORT_DIR` | `<repo>/exports` | Where "Export reply to WAV" saves files |
| `TTS_DUCK` | `30` | Other apps' volume (%) while speaking; `100` disables ducking |
| `TTS_DICTATION_TRUCE` | `1` | `0` = don't auto-pause while spacebar is held for dictation |
| `TTS_DICTATION_MS` | `400` | How long spacebar must be held before the truce pauses |
| `TTS_SWEEP_OFFSET_MS` | `200` | Word-sweep trim for unreported audio latency: raise if the highlight runs ahead of the voice, lower if it lags |
| `TTS_BELL_SOUND` | _(unset)_ | Path to a `.wav` file for the attention chime |
| `TTS_BELL_IDLE` | `0` | `1` = also chime for the idle "waiting for your input" reminder (~60s after each reply) |
| `TTS_TLDR_CHARS` | `0` | Replies longer than this are spoken as a 2-sentence summary (`0` = always full) |
| `TTS_TLDR_MODEL` | `haiku` | Model for the `claude -p` summariser |
| `TTS_TLDR_TIMEOUT` | `25` | Seconds before giving up and speaking the full reply |

Changes to engine, voice or device need a daemon restart:

```powershell
# Restart via the helper script
./restart-daemon.ps1 -Engine kokoro -Voice af_sarah

# Or reload config in place (no process restart) - needs the .state/token
# handshake described above:
$token = Get-Content .state\token
.\.venv\Scripts\python.exe -c "import socket,sys; socket.create_connection(('127.0.0.1',7766)).sendall(f'AUTH {sys.argv[1]} __RELOAD__ TTS_VOICE=af_sarah\n'.encode())" $token
```

### GPU acceleration

The default `onnxruntime` package is CPU-only. To enable a GPU:

```powershell
# NVIDIA CUDA (accelerates Piper and Kokoro). The [cuda,cudnn] extras pull the
# CUDA runtime + cuDNN as pip wheels, so no system-wide CUDA toolkit is needed:
.\.venv\Scripts\python.exe -m pip uninstall -y onnxruntime
.\.venv\Scripts\python.exe -m pip install "onnxruntime-gpu[cuda,cudnn]"

# Any DirectX 12 GPU — Intel / AMD (Kokoro only, Piper has no DML path):
.\.venv\Scripts\python.exe -m pip uninstall -y onnxruntime
.\.venv\Scripts\python.exe -m pip install onnxruntime-directml
```

The engine loader calls `onnxruntime.preload_dlls()` at startup so the wheels'
CUDA/cuDNN DLLs are found without touching PATH. If `nvidia-smi` works but the
log still says `device: cpu`, check that only ONE onnxruntime package is
installed — a plain `onnxruntime` sitting next to `onnxruntime-gpu` silently
shadows the GPU build.

`onnxruntime`, `onnxruntime-gpu`, and `onnxruntime-directml` are mutually
exclusive — install exactly one. Set `TTS_DEVICE=cuda` or `TTS_DEVICE=dml`
then restart the daemon. The active device is logged at startup:
`Engine 'kokoro' ready (device: cuda)`.

### Transport controls

While a reply is being spoken:

| Action | Global hotkey | Overlay | Socket command |
|---|---|---|---|
| Stop & dismiss | `ESC` | ✕ button | `__STOP__` |
| Pause / resume | `Ctrl+Alt+Space` | ⏯ button | `__PAUSE__` |
| Next sentence | `Ctrl+Alt+→` | ⏭ button | `__NEXT__` |
| Previous sentence | `Ctrl+Alt+←` | ⏮ button | `__PREV__` |
| Jump anywhere | — | click a sentence | `__SEEK__ <char offset>` |
| Replay last reply | `Ctrl+Alt+R` | tray menu | `__SAY__ 0` |
| Re-speak older reply | — | tray → History | `__SAY__ <n>` |
| Export reply to WAV | — | tray menu | `__EXPORT__ <n>` |

Hotkeys are polled globally (Win32), so they work no matter which window has
focus. Pausing freezes mid-word and resumes exactly where it stopped; skipping
past the last sentence simply ends playback. Seeking to a sentence that hasn't
been synthesised yet waits for it, then jumps.

Socket commands shown above are the bare verb; every one except `__PING__`
needs the `AUTH <token> ` prefix described in [Test before wiring up
hooks](#test-before-wiring-up-hooks) — the hotkeys, overlay buttons, and tray
menu all handle this for you automatically.

### About the ESC interrupt key

ESC also clears the Claude Code input line. To use a different key, set
`TTS_INTERRUPT_VK` — e.g. `19` (Pause/Break) or `145` (Scroll Lock) — and
restart the daemon. The transport hotkeys need `Ctrl+Alt` precisely so they
never hijack normal typing.

## Files

| Path | Role |
|------|------|
| `src/tts_server.py` | Warm daemon: socket server, streaming producer-consumer playback |
| `src/engines.py` | Pluggable Piper / Kokoro engines (`stream()` → `(samples, sr, chunk)`) |
| `src/normalizer.py` | Text normalisation: numbers, units, decimals, ordinals, abbreviations |
| `src/overlay.py` | Karaoke overlay: sentence highlighting, transport buttons, click-to-seek |
| `src/speak.py` | Stop / Notification / AskUserQuestion hook client → daemon socket |
| `src/bell.py` | Attention chime: plays `TTS_BELL_SOUND` WAV or system beep |
| `src/launch_server.py` | SessionStart / Stop hook: start daemon + overlay + tray if not running |
| `src/tray.py` | System tray icon: mute toggle, voice switcher, stop speaking |
| `src/brand_exe.py` | Builds `voice-of-claude.exe` so the tray icon isn't attributed to "Python" |
| `src/transcript.py` | Extract last assistant message from the `.jsonl` transcript |
| `src/text_filter.py` | Markdown strip, em-dash normalisation, code-block summarising, length cap |
| `src/config.py` | Env-var driven configuration |
| `sounds/chime.wav` | Default attention chime (replace with any WAV via `TTS_BELL_SOUND`) |
| `setup.ps1` | venv + deps + model download + prints hook config |
| `restart-daemon.ps1` | Stop + relaunch daemon (optionally change engine/voice/speed/gap) |

## Troubleshooting

- **No audio or overlay**: check `.state/tts_server.log`. Send `__PING__` to
  port 7766 — it should return `PONG`. If not, run `launch_server.py` manually.
- **Delayed first reply**: normal on cold start — the model loads in ~3 s. The
  `Stop` hook self-heals a crashed daemon so you rarely need to restart manually.
- **Duplicate daemon processes**: harmless — the named-mutex singleton guard
  ensures only one instance serves the port; extras exit immediately.
- **Numbers sound wrong**: the normaliser runs before synthesis. Check
  `src/normalizer.py` if a specific pattern isn't converted.
- **It reads code aloud**: it shouldn't — code fences become *"I shared a code
  block."* Inline `code` is read as plain words by design.
- **Unexpected chimes**: every chime decision is logged to `.state/bell.log`
  with the notification type and message — check there to see what fired.
- **`.state/tts_server.log` shows "Rejected command: missing or invalid auth
  token"**: something sent a command without reading `.state/token` first (or
  read a stale one from before the daemon last restarted — the token is
  regenerated on every start). The bundled hooks and helper scripts all
  handle this automatically; this only comes up if you're scripting the
  socket protocol directly. See [SECURITY.md](SECURITY.md).

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for dev
setup, test/lint commands, and PR conventions. Please report security issues
per [SECURITY.md](SECURITY.md) rather than in a public issue.

## License

This project is [MIT licensed](LICENSE). It depends on **Piper**, which is
**GPL-3.0** and is the default engine — see
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) for what that does and
doesn't mean for you, especially if you plan to redistribute a build.
