# Pellicle Audio Core

> Real-time, local-first acoustic voice isolation engine delivering deterministic speech-noise separation from live microphone feeds across browser AudioWorklets, headless CLI streams, non-Tkinter desktop GUIs, and native DAW audio plugins.

- **SemVer:** 1.0.0
- **UUIDv7:** 019b5ce4-0670-71a0-8a11-000000000002
- **Timestamp (UTC):** 2026-12-26T06:09:00Z
- **Target Runtimes:** Cloudflare Pages (Mobile-Optimized Web), Python CLI, PySide6 GUI, Cockos REAPER JSFX

---

## 1. Cloudflare Pages Deployment & Mobile Verification

The web modality (`modalities/web/`) is pre-configured for direct, zero-build deployment on **Cloudflare Pages**:
* **Static Assets:** Vanilla HTML5, CSS3, and ES2022 JavaScript with zero bundler or NPM dependencies.
* **Headers & Security:** Pre-configured `_headers` file enforcing Content Security Policy (`default-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' blob:`), `Cross-Origin-Opener-Policy: same-origin`, and `Cross-Origin-Embedder-Policy: require-corp`.
* **Mobile Optimization:** Full touch-action support, safe-area-inset geometry for iOS notches/Dynamic Island, responsive dynamic rem layout, and automatic Web Audio API context unlocking on initial touch.

### Deploying to Cloudflare Pages (CLI or Dashboard)
```bash
# Option A: Deploy using Wrangler CLI
npx wrangler pages deploy modalities/web --project-name=pellicle-voice-core

# Option B: Git Integration Dashboard
# Point Cloudflare Pages root directory to: modalities/web
# Build command: [LEAVE BLANK]
# Build output directory: [LEAVE BLANK]
```

---

## 2. Desktop, CLI & DAW Setup Instructions

### Python Prerequisites & Virtual Environment
```bash
# 1. Initialize Python 3.11+ environment
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 3. Run Verification Test Suite
pytest tests/test_core.py -v
```

### Running the Python CLI Modality
```bash
# Launch live microphone isolation (Buffer size: 256 samples, 85% attenuation)
python -m modalities.cli.main --buffer-size 256 --strength 0.85

# Execute automated 10-second test stream with exit code verification
python -m modalities.cli.main --buffer-size 128 --duration 10
```

### Running the Python Desktop GUI (Strictly Non-Tkinter PySide6)
```bash
# Launch hardware-accelerated 60fps desktop visualizer
python -m modalities.gui.app_window
```

### Installing the Cockos REAPER JSFX Plugin
Copy `modalities/jsfx/voice_isolation_buffer.jsfx` directly into the REAPER Effects directory:
* **macOS:** `~/Library/Application Support/REAPER/Effects/`
* **Linux:** `~/.config/REAPER/Effects/`
* **Windows:** `%APPDATA%\REAPER\Effects\`

---

## 3. License
Licensed under the Apache License, Version 2.0.
