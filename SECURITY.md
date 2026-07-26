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
- **The daemon's command protocol is a plain, unauthenticated,
  newline-delimited socket protocol** (`__STOP__`, `__PAUSE__`, `__SAY__ <n>`,
  `__EXPORT__ <n>`, `__RELOAD__ ...`). Any process running as your Windows
  user — including, in principle, a malicious local script or a browser tab
  with a way to reach `localhost` — can connect and issue these commands.
  Impact is limited to making the daemon speak text, change its voice/engine,
  or export the last few replies to a WAV file under `TTS_EXPORT_DIR`; it
  cannot read arbitrary files or execute code. A shared per-session token
  handshake would close this gap — see the open "good first issue" for it if
  you'd like to contribute a fix.
- **Model/voice downloads in `setup.ps1`** are fetched over HTTPS. Checksums
  are being added (tracked separately) to protect against a compromised or
  substituted release asset; until then, treat the download step like any
  other unverified internet download.

If you find something beyond these known items — e.g. a way to escape the
localhost boundary, execute arbitrary code, or read files outside
`TTS_EXPORT_DIR` — that's a real report, please send it privately as above.

## Supported versions

This is a young, actively-developed project without a long-term-support
branch. Security fixes land on `main`; please use the latest release.
