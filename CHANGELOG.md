# Changelog

All notable changes to **Starlight Syncs** are documented here.  
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.0.0] — 2026-06-11

### 🎉 First stable release

#### Added
- **System Tray UI** — Tkinter + pystray app with Catppuccin Mocha dark theme
- **24 Lighting Effects** — full registry of effects for the 1-zone white backlight:
  - `breathing` — Hardware WMI breathing (native, smoothest)
  - `stepped` — Software stepped breathing (Off → Dim → Max → Dim → Off)
  - `breathe_sw` — Pure software breathing cycle
  - `type` — Typing reactive: lights up on keypress, off on release
  - `music` — FFT bass-sync with Auto-Gain Control (loopback audio)
  - `cpu` — CPU usage monitor (brightness = load)
  - `heartbeat` — Lub-dub cardiac pattern
  - `lightning` — Random storm flashes with dim afterglow
  - `candle` — Weighted random flicker across all 3 brightness levels
  - `pomodoro` — 25 min work (dim) / 5 min break (max flash) timer
  - `morse` — SOS in Morse code (configurable message)
  - `strobe` — Disco strobe flash
  - `pulse` — Radar-style single pulse with decay
  - `fireflies` — Sparse max-burst flashes with dim trails
  - `siren` — Triple-burst police siren pattern
  - `glitch` — Cyberpunk solid max with chaotic flicker bursts
  - `raindrop` — Max impact → dim ripple → silence
  - `throb` — Fast processing throb pattern
  - `wave_ltr`, `wave_rtl`, `wave_sw`, `ripple`, `music_zones` — aliases/fallbacks
  - `off` — Turn off keyboard backlight
- **Background Monitors** (run alongside any active effect):
  - USB Connect/Disconnect flash notification
  - Hourly reminder flash
  - Windows notification flash (Event Log polling)
- **Global Hotkey** `Ctrl+Shift+K` to cycle through effects
- **Persistent Config** saved to `config.json` automatically
- **WMI Controller** — `LenovoWhiteKeyboardWMI` with 3-level brightness (Off/Low/Max)
- **Process Isolation** — each effect runs in a child process; UI stays responsive
- **Graceful Shutdown** — `atexit`, Ctrl+C handler, and stop-file IPC mechanism
- **PyInstaller Build** — single-exe distribution via `build_release.bat`
- **UAC Elevation** — `start.bat` handles administrator prompt

#### Technical
- Targets Lenovo LOQ laptops with **white 1-zone backlight** controlled via `LENOVO_LIGHTING_METHOD` WMI class in `root\WMI`
- Reverse-engineered from [Lenovo Legion Toolkit](https://github.com/BartoszCichecki/LenovoLegionToolkit) source code
- Minimum Python 3.10, Windows 10/11

---

## [Unreleased]

### Planned
- Configurable Morse code message from UI
- Adjustable effect speed sliders
- Tray icon that animates with the current effect
- Per-effect settings panel
- Linux support (sysfs interface)
