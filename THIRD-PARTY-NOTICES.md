# Third-party notices

This project's own source code is licensed under the [MIT License](LICENSE)
and contains no third-party code. It depends on a small number of packages
and downloaded model files at runtime, listed below with their licenses.

## The Piper / GPL-3.0 situation

**[`piper-tts`](https://github.com/OHF-Voice/piper1-gpl) is licensed
GPL-3.0**, and it is the **default** TTS engine (`TTS_ENGINE=piper`).

This project does not bundle or redistribute Piper. `PiperEngine` in
[`src/engines.py`](src/engines.py) imports it lazily at runtime, and
`setup.ps1` installs it onto *your own machine* via `pip install -r
requirements.txt`. That means:

- Using this project locally, including with the Piper engine, does not
  require this project itself to be GPL-licensed.
- **If you package, bundle, or redistribute a build of this project that
  includes Piper** (for example, a standalone installer or a zipped `.venv`),
  that combined work is subject to GPL-3.0 terms — source availability,
  same-license redistribution, etc. `src/brand_exe.py` produces a
  `voice-of-claude.exe` launcher for local use only; it embeds the CPython
  interpreter and MSVC runtime DLLs from your own `.venv` and is **not**
  intended to be redistributed as a release artifact. Don't attach it (or
  anything containing Piper) to a GitHub Release or any other distribution
  channel without separately satisfying GPL-3.0.
- If you need a fully permissive alternative, set `TTS_ENGINE=kokoro` — see
  below.

## Runtime dependencies (`requirements.txt`)

| Package | License | Notes |
|---|---|---|
| [`piper-tts`](https://github.com/OHF-Voice/piper1-gpl) | GPL-3.0 | Default engine — see above. |
| [`kokoro-onnx`](https://github.com/thewh1teagle/kokoro-onnx) | MIT | Optional engine (`TTS_ENGINE=kokoro`), fully permissive. |
| Kokoro model weights (`kokoro-v1.0.int8.onnx`, `voices-v1.0.bin`) | Apache-2.0 | Downloaded by `setup.ps1`, not committed to this repo. |
| [`onnxruntime`](https://github.com/microsoft/onnxruntime) | MIT | |
| [`sounddevice`](https://github.com/spatialaudio/python-sounddevice) | MIT | |
| [`numpy`](https://numpy.org/) | BSD-3-Clause | |
| [`pystray`](https://github.com/moses-palmer/pystray) | LGPL-3.0 | Used as an unmodified library dependency (dynamic import), not linked/modified. |
| [`Pillow`](https://python-pillow.org/) | MIT-CMU (HPND) | |
| [`pycaw`](https://github.com/AndreMiras/pycaw) | MIT | |

## Piper voice model

The default Piper voice, `en_US-lessac-medium`, is downloaded by `setup.ps1`
via `piper.download_voices` and is **not** committed to this repository.
Piper voices are typically distributed under Creative Commons licenses (the
Lessac voice traces to a CC BY-derived recording); check the voice's own
license page under the [Piper voices
index](https://github.com/OHF-Voice/piper1-gpl/blob/main/VOICES.md) before
redistributing synthesized audio commercially.

## Attention chime

`sounds/chime.wav` is generated locally by [`tools/make_chime.py`](tools/make_chime.py) —
a short two-tone bell synthesized from scratch with `numpy` and the stdlib
`wave` module. No external audio asset is used, so there is no third-party
provenance to track. Regenerate it any time with:

```powershell
.\.venv\Scripts\python.exe .\tools\make_chime.py
```
