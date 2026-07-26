## What & why



## How I tested this

Most of this codebase talks to real audio devices, sockets, and Win32 APIs,
so it isn't all unit-testable. Describe what you ran manually (e.g. "started
tts_server.py, sent a reply through speak.py, confirmed the overlay
highlighted correctly and playback wasn't glitchy").



## Checklist

- [ ] `ruff check .` passes
- [ ] `pytest -q` passes
- [ ] I manually tested the affected behavior (described above)
- [ ] I updated `CHANGELOG.md` under `[Unreleased]` if this is a user-facing change
- [ ] I updated `README.md` / other docs if behavior or config changed
