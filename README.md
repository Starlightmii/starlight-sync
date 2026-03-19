# Lenovo LOQ Keyboard Breathing Effect

Creates a smooth, rhythmic "breathing" pulse on your Lenovo LOQ white backlit keyboard.

> **Note:** Since your LOQ has **single-color white LEDs**, the effect is a rhythmic
> brightness pulse (like a heartbeat), not a color wave.

---

## Quick Start

### Linux (Arch) — Recommended 🐧

**1. Discover your LED path:**
```bash
sudo python3 discover_linux.py
```

**2. Run the breathing effect:**
```bash
sudo python3 keyboard_breathing_linux.py
```

**3. (Optional) Install the full driver for more control:**
```bash
# Install LenovoLegionLinux kernel module (fan control, backlight, etc.)
git clone https://github.com/johnfanv2/LenovoLegionLinux.git
cd LenovoLegionLinux/kernel_module
makemake && sudo make install
```

### Windows — Requires Python 🪟

**1. Install dependencies (PowerShell as Admin):**
```powershell
pip install wmi pywin32
```

**2. Discover your WMI class:**
```powershell
python discover_windows.py
```

**3. Run the breathing effect (as Administrator):**
```powershell
python keyboard_breathing_windows.py
```

---

## What Each File Does

| File | Purpose |
|------|---------|
| `keyboard_breathing_linux.py` | Main breathing script for Arch/Linux |
| `keyboard_breathing_windows.py` | Main breathing script for Windows |
| `discover_linux.py` | Finds the correct `/sys/class/leds/...` path |
| `discover_windows.py` | Finds the correct WMI class name |
| `README.md` | This file |

---

## How It Works

### Linux
The script writes to the sysfs LED interface at:
```
/sys/class/leds/ideapad::keyboard_backlight/brightness
```
(or similar path depending on your driver)

Values 0–100 control LED brightness. The driver
communicates with the Embedded Controller (EC) to apply changes.

### Windows
Uses WMI (Windows Management Instrumentation) in the namespace
`root\wmi`. The script finds the Lenovo-specific WMI class that
exposes `SetKeyboardBacklightBrightness` or equivalent.

### The Breathing Algorithm
Smooth sinusoidal interpolation between 0% and 100% brightness:
- **Inhale (up):** 3.5 seconds, 80 smooth steps
- **Exhale (down):** 3.5 seconds, 80 smooth steps
- Creates a natural "heartbeat" rhythm, not a harsh blink

---

## Troubleshooting

### Linux

**"Permission denied" on brightness file**
→ You need to run as root: `sudo python3 keyboard_breathing_linux.py`

**"No known paths exist"**
→ The ideapad or legion kernel driver isn't loaded. Try:
```bash
sudo modprobe ideapad_laptop
```
If that doesn't work, install the LenovoLegionLinux driver.

**Backlight doesn't change at all**
→ Your model may use a different sysfs path. Run `discover_linux.py`
and check all entries in `/sys/class/leds/`.

**The breathing effect is too fast/slow**
→ Adjust `cycle_up` and `cycle_down` in `breathing_cycle()`:
```python
breathing_cycle(led_path, cycle_up=5.0, cycle_down=5.0, steps=100)
```

### Windows

**"Administrator privileges required"**
→ Right-click PowerShell → "Run as Administrator"

**WMI class not found**
→ Run `discover_windows.py` to scan. If nothing is found, your
keyboard backlight may be controlled purely by BIOS (not exposed via WMI).

**Keyboard light turns off but doesn't breathe**
→ The WMI method name may differ. Open an Issue with the output
of `discover_windows.py` and I can update the script.

---

## LOQ Model Compatibility

Tested / expected on:
- ✅ Lenovo LOQ 15IRX9 (i5-12450HX) — your model
- ✅ Lenovo LOQ 15IAX9 (i5-12450HX + AMD)
- Likely works on most Lenovo consumer laptops with white backlight

**Note:** Legion Toolkit (archived) supports only RGB models.
For white-backlight-only LOQ models, direct sysfs/WMI control is the path.

---

## Project Structure

```
keyboard_breathing/
├── keyboard_breathing_windows.py   ← Windows main script
├── keyboard_breathing_linux.py     ← Linux main script
├── discover_windows.py             ← WMI scanner for Windows
├── discover_linux.py               ← LED path scanner for Linux
└── README.md                       ← This file
```

---

## Credits

- WMI patterns reverse-engineered from [Lenovo Legion Toolkit](https://github.com/BartoszCichecki/LenovoLegionToolkit) (archived 2025)
- Linux driver: [LenovoLegionLinux](https://github.com/johnfanv2/LenovoLegionLinux) by johnfanv2
- Algorithm: Sinusoidal interpolation (Hermite smooth-step)
