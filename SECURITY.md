# Security Policy

## Reporting a vulnerability

Please report security issues privately using **[GitHub's private
vulnerability reporting](https://github.com/VvanWyk/voice-of-claude/security/advisories/new)**
(Security tab → "Report a vulnerability") rather than filing a public issue.
If that's unavailable for any reason, email vvanwyk@gmail.com.

We'll acknowledge your report and follow up with next steps as soon as
possible.

## Known limitations (by design, please read before reporting)

This project runs entirely on your own machine and is not designed to be
exposed beyond it. Some things that look like vulnerabilities from a
network-service mindset are known, accepted trade-offs for a local dev tool:

- **The TTS daemon, overlay, and tray listen on `127.0.0.1` only**
  (`TTS_PORT` 7766, `TTS_OVERLAY_PORT` 7767, `TTS_TRAY_PORT` 7768). They are
  not reachable from other machines.
- **The daemon's command protocol requires a per-run auth token**
  (`__STOP__`, `__PAUSE__`, `__SAY__ <n>`, `__EXPORT__ <n>`, `__RELOAD__ ...`
  must be prefixed `AUTH <token> `, where `<token>` is the contents of
  `.state/token`, regenerated fresh on every daemon start). This defeats a
  caller that can reach `127.0.0.1:7766` but can't read local files — the
  realistic case being a browser tab or an unrelated network-facing process.
  It does **not** defend against a process already running as your own
  Windows user, which could simply read the token file too — that's a
  fundamentally different, much higher-severity threat model (such a process
  could already read your SSH keys or browser cookies), so it's out of scope
  for this mitigation. The one exception is `__PING__` (health check), which
  stays unauthenticated since it has no side effects beyond a `PONG` reply.
- **Model/voice downloads in `setup.ps1`** are fetched over HTTPS and
  verified against a pinned SHA256 checksum before use; a mismatch deletes
  the file and aborts setup rather than silently using a corrupted or
  substituted asset.

If you find something beyond these known items — e.g. a way to escape the
localhost boundary, execute arbitrary code, or read files outside
`TTS_EXPORT_DIR` — that's a real report, please send it privately as above.

## Supported versions

This is a young, actively-developed project without a long-term-support
branch. Security fixes land on `main`; please use the latest release.
