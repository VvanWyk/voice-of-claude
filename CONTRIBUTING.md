# Contributing

Thanks for your interest in improving The Voice of Claude.

## Platform

This project is **Windows 10/11 only**. It uses Win32 APIs (`ctypes`,
`WinDLL`), `pycaw` (Windows Core Audio), a named-mutex singleton guard, and
`explorer /select`. If you're contributing cross-platform support, that's
welcome, but it's a bigger change — open an issue to discuss the approach
first (see the "good first issue" list for a smaller-scoped starting point).

## Dev setup

```powershell
git clone https://github.com/VvanWyk/voice-of-claude.git
cd voice-of-claude
./setup.ps1                              # venv, runtime deps, models
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

`requirements-dev.txt` adds `pytest` and `ruff` on top of the runtime
dependencies `setup.ps1` already installs.

## Before opening a PR

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest -q
```

(`ruff format` is not enforced — the existing code uses a deliberately dense
style in places that doesn't match ruff's formatter defaults, so reformatting
is left as a separate, opt-in decision rather than a CI gate.)

Most of this codebase talks to real audio devices, sockets, and Win32 APIs,
so it isn't all unit-testable — the pure-logic modules (`normalizer.py`,
`text_filter.py`, `transcript.py`, `engines.chunk_sentences`) have real test
coverage under `tests/`; everything else needs a manual check. Describe what
you manually tested in the PR (see the PR template).

## Branch & PR conventions

- Fork the repo and branch off `main`.
- Keep PRs focused — one behavior change per PR is easier to review and to
  revert if something's wrong.
- CI (lint + test) must pass; `main` is protected and requires it.
- Conventional, imperative commit subjects are preferred (`fix: ...`,
  `feat: ...`, `docs: ...`), matching the existing history — not enforced,
  just appreciated.

## Release checklist (maintainer)

1. Update `CHANGELOG.md` under a new version heading.
2. Bump `__version__` in `src/config.py`.
3. Tag `vX.Y.Z` and push the tag.
4. Create a GitHub Release from the changelog entry. **Source only** — never
   attach a build that bundles Piper or a `voice-of-claude.exe` produced by
   `src/brand_exe.py` (see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)
   for why).

## Reporting bugs / requesting features

Use the issue templates. For "how do I configure X" questions, prefer
[Discussions](https://github.com/VvanWyk/voice-of-claude/discussions) over an
issue — there are 30+ `TTS_*` environment variables and Discussions is a
better fit than a bug tracker for those.

For security issues, see [SECURITY.md](SECURITY.md) — please don't file a
public issue.
