<div align="center">

# ✦ Starlight Syncs ✦

**Keyboard lighting effects controller for Lenovo LOQ laptops**  
*24 effects · System tray UI · Music sync · Background monitors*

[![Release](https://img.shields.io/github/v/release/Starlightmii/starlight-sync?style=for-the-badge&color=cba6f7&labelColor=1e1e2e)](https://github.com/Starlightmii/starlight-sync/releases)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white&color=89b4fa&labelColor=1e1e2e)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-informational?style=for-the-badge&logo=windows&color=89dceb&labelColor=1e1e2e)](https://microsoft.com/windows)
[![License](https://img.shields.io/github/license/Starlightmii/starlight-sync?style=for-the-badge&color=a6e3a1&labelColor=1e1e2e)](LICENSE)

<br/>

> **For Lenovo LOQ laptops with single-color white backlight.**  
> Controls brightness via the `LENOVO_LIGHTING_METHOD` WMI interface — no third-party driver needed.

</div>

---

## 📥 Download

**→ Grab the latest `.exe` from [Releases](https://github.com/Starlightmii/starlight-sync/releases)**

No Python required — just run as Administrator and go.

---

## ✨ Features

- **24 lighting effects** — breathing, music sync, typing reactive, heartbeat, lightning, and more
- **System tray app** — minimize to tray, switch effects from the tray menu
- **Global hotkey** `Ctrl+Shift+K` to cycle effects without opening the window
- **Music sync** — FFT bass detection with Auto-Gain Control on your system audio
- **Background monitors** — flash on USB plug/unplug, Windows notifications, hourly reminders
- **Persistent config** — your last-used effect and monitor settings are remembered
- **Catppuccin Mocha UI** — dark theme with fade-in animation and glowing header
- **No install needed** — single portable `.exe` via PyInstaller

---

## 🎮 Effect Gallery

| Key | Effect | Description |
|-----|--------|-------------|
| `breathing` | 🌬️ Breathing (HW) | Native WMI hardware breathing at max brightness |
| `stepped` | 📶 Stepped Breathe | Staircase: Off → Dim → Max → Dim → Off |
| `breathe_sw` | 🌬️ Breathing (SW) | Software-driven smooth breathing cycle |
| `type` | ⌨️ Typing Reactive | Lights at max on keypress, off on release |
| `music` | 🎵 Music Sync | FFT bass-beat sync with auto-gain (loopback audio) |
| `cpu` | 💾 CPU Monitor | Brightness tracks CPU usage in real time |
| `heartbeat` | 💗 Heartbeat | Lub-dub cardiac pulse pattern |
| `lightning` | ⛈️ Lightning Storm | Random storm flashes with dim afterglow |
| `candle` | 🔥 Candle Flicker | Weighted random flicker across all 3 levels |
| `pomodoro` | 🍅 Pomodoro Timer | Dim during 25 min work, max flash on 5 min break |
| `morse` | 💻 Morse Code | Flashes SOS in Morse (configurable) |
| `strobe` | 🪩 Strobe | Disco strobe flash |
| `pulse` | 📡 Single Pulse | Radar-style max burst → dim decay → off |
| `fireflies` | ✨ Fireflies | Sparse max-burst glows with dim trails |
| `siren` | 🚨 Police Siren | Triple-burst emergency siren pattern |
| `glitch` | 👾 Cyber Glitch | Cyberpunk solid max with chaotic flicker |
| `raindrop` | 💧 Raindrop | Max impact → dim ripple → silence |
| `throb` | ⚙️ Processing Throb | Fast Dim → Max → Dim → Off cycle |
| `off` | 🌑 Off | Turn off backlight |

---

## 🔧 Hardware Compatibility

| Model | Status |
|-------|--------|
| Lenovo LOQ 15IAX9 (i5-12450HX) | ✅ Tested |
| Lenovo LOQ 15IRX9 (i5-12450HX) | ✅ Expected to work |
| Other Lenovo consumer laptops (white backlight) | 🔶 Likely works |
| Lenovo Legion RGB models | ❌ Not supported (use Legion Toolkit) |

> **Note:** Your keyboard only has **3 brightness levels** (Off / Low / Max) — not true PWM.  
> Effects are carefully designed around this constraint to feel smooth and natural.

---

## 🚀 Quick Start (Pre-built `.exe`)

1. Download `Starlight Syncs.exe` from [Releases](https://github.com/Starlightmii/starlight-sync/releases)
2. **Right-click → Run as Administrator** (required for WMI keyboard access)
3. Select an effect from the dropdown and click **▶️ Apply**
4. Optionally click **📥 To Tray** to minimize to system tray

---

## 🐍 Running from Source

### Prerequisites

- Python **3.10+**
- Windows **10 or 11**
- **Administrator** privileges

### Setup

```powershell
# 1. Clone the repository
git clone https://github.com/Starlightmii/starlight-sync.git
cd starlight-sync

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run (as Administrator)
python ui.py
```

Or just double-click **`start.bat`** — it handles elevation automatically.

### CLI Usage

You can also run effects headlessly without the UI:

```powershell
# Run a specific effect
python keyboard_effects.py --mode breathing
python keyboard_effects.py --mode music
python keyboard_effects.py --mode morse --morse-text "HELLO"

# List all available effects
python keyboard_effects.py --list
```

---

## ⚙️ Configuration

Settings are saved automatically to `config.json` in the app directory:

```jsonc
{
  "default_mode": "breathing",     // Effect to apply on startup
  "startup_minimized": false,      // Start minimized to tray
  "hotkey": "ctrl+shift+k",        // Global mode-cycle hotkey
  "monitor_usb": true,             // Flash on USB connect/disconnect
  "monitor_reminder": false,       // Flash hourly reminder
  "monitor_notif": true            // Flash on Windows notification
}
```

Changes made in the UI are written to `config.json` instantly.

---

## 🔔 Background Monitors

These run **alongside** any active effect, briefly interrupting it with a flash:

| Monitor | Trigger | Flash Pattern |
|---------|---------|---------------|
| **USB** | Device plugged in | 3× max flash |
| **USB** | Device removed | 2× dim flash |
| **Reminder** | Every 60 minutes | Sweep: dim → max → dim |
| **Notification** | Windows toast/notification | 3× rapid max flash |

Enable/disable each from the **Background Modifiers** section in the UI.

---

## 🏗️ Building from Source

Make sure you have the `.venv` active and dependencies installed, then:

```powershell
.\build_release.bat
```

This produces `dist\Starlight Syncs.exe` — a fully self-contained portable executable.  
Upload it to the **GitHub Releases** section for distribution.

---

## 🛠️ Troubleshooting

### ❌ "LENOVO_LIGHTING_METHOD not present in WMI"

Your laptop may not expose this WMI class. This affects some firmware versions.

- Try updating your BIOS/firmware via Lenovo Vantage
- Check if `Lenovo Vantage` service is running (`services.msc`)

### ❌ "Failed to connect to WMI (Run as Administrator!)"

You must run as Administrator. Right-click the `.exe` or `start.bat` and choose **"Run as administrator"**.

### ❌ Push fails with "Permission denied to rakeshkumawat0084"

Your Windows Credential Manager has a cached token for the wrong GitHub account. Clear it:

```powershell
# Clear the cached credential
cmdkey /delete:LegacyGeneric:target=git:https://github.com

# Then push again — GCM will prompt you to log in fresh
git push -u origin master
```

### ❌ Music sync doesn't react

- Make sure audio is actually playing through your default speakers
- Music sync uses **loopback recording** — it captures what your speakers output
- Try increasing the volume; very quiet audio won't trigger the bass threshold

### ❌ Typing reactive feels delayed

The effect polls at 8ms intervals. If it feels sluggish, check CPU load — high system load can introduce jitter.

---

## 📁 Project Structure

```
starlight-sync/
├── keyboard_effects.py    ← Core engine: WMI controller + all 24 effects
├── ui.py                  ← Tkinter system tray UI (Catppuccin Mocha theme)
├── config.json            ← Persistent user settings (auto-updated by UI)
├── requirements.txt       ← Python dependencies
├── start.bat              ← Launcher with UAC elevation prompt
├── build_release.bat      ← PyInstaller build script → dist/Starlight Syncs.exe
├── Starlight Syncs.spec   ← PyInstaller build spec
├── app_icon.ico           ← App icon
├── LICENSE                ← MIT License
├── CHANGELOG.md           ← Version history
└── CONTRIBUTING.md        ← Guide for contributors
```

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `wmi` | WMI interface to Lenovo keyboard controller |
| `pywin32` | Win32 API (device monitor, window messages) |
| `keyboard` | Global hotkey registration + typing reactive |
| `soundcard` | WASAPI loopback audio capture (music sync) |
| `numpy <2` | FFT for bass detection in music sync |
| `psutil` | CPU usage for CPU monitor effect |
| `pystray` | System tray icon and menu |
| `Pillow` | Tray icon image generation |

---

## 🙏 Credits

- WMI interface reverse-engineered from [Lenovo Legion Toolkit](https://github.com/BartoszCichecki/LenovoLegionToolkit) by Bartosz Cichecki (archived 2025)
- Catppuccin color palette — [catppuccin/catppuccin](https://github.com/catppuccin/catppuccin)

---

## 📄 License

MIT © 2026 [Starlightmii](https://github.com/Starlightmii)

See [LICENSE](LICENSE) for the full text.

---

<div align="center">
<sub>✦ Made with 💜 by starlightmii ✦</sub>
</div>
