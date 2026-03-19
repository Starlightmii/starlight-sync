#!/usr/bin/env python3
"""
Lenovo LOQ Keyboard Breathing Effect — Linux Version
Controls white backlight brightness via sysfs LED interface.

Hardware: Lenovo LOQ (i5 12450HX) with single-color white backlit keyboard
OS: Arch Linux (also works on other distros)

Requires: No extra packages (uses only /sys/class/leds)

--- Keyboard Backlight Paths ---
The driver exposes keyboard backlight at one of these paths:
  /sys/class/leds/platform::keyboard_backlight/brightness
  /sys/class/leds/ideapad::keyboard_backlight/brightness
  /sys/class/leds/lenovo::keyboard/brightness
  /sys/class/leds/input0::capslock/brightness  (rare, avoid)

Run as root (sudo) since /sys/class/leds requires elevated access.

--- Effect ---
Smooth sinusoidal breathing/pulsing of white LED backlight.
For white-only keyboards, this creates a rhythmic "heartbeat" pulse
rather than color shifts.

--- Safety ---
Sleep delays between brightness steps prevent overloading the
Embedded Controller (EC). The loop runs at ~25 steps/second.
"""

import time
import math
import os
import sys
from pathlib import Path

# ── Brightness range ────────────────────────────────────────────────────────
MIN_BRIGHT = 0      # Off
MAX_BRIGHT = 100    # Full brightness

# ── Known sysfs LED paths for Lenovo keyboard backlight ─────────────────────
POSSIBLE_PATHS = [
    # Lenovo Legion Linux driver (custom kernel module)
    "/sys/class/leds/platform::keyboard_backlight/brightness",
    # Standard ideapad driver (most consumer Lenovo laptops)
    "/sys/class/leds/ideapad::keyboard_backlight/brightness",
    # Alternate naming
    "/sys/class/leds/lenovo::keyboard/brightness",
    # Legion 7 / more recent models
    "/sys/class/leds/legion::keyboard_backlight/brightness",
]


def find_backlight_path() -> str:
    """Scan POSSIBLE_PATHS and return the first existing one."""
    print("Scanning for keyboard backlight LED path...")
    for path in POSSIBLE_PATHS:
        if Path(path).exists():
            print(f"  ✓ Found: {path}")
            return path

    print("  ✗ None of the known paths exist.")
    print()
    print("  If you have LenovoLegionLinux driver installed, try:")
    print("    sudo modprobe legion_laptop")
    print()
    print("  If not, you may need to load the standard ideapad driver:")
    print("    sudo modprobe ideapad_laptop")
    print()
    print("  Current /sys/class/leds contents:")
    leds_path = Path("/sys/class/leds")
    if leds_path.exists():
        for entry in sorted(leds_path.iterdir()):
            print(f"    {entry.name}")
    else:
        print("    (no /sys/class/leds found)")
    sys.exit(1)


def read_brightness(path: str) -> int:
    """Read current brightness value (0-100)."""
    try:
        with open(path, "r") as f:
            return int(f.read().strip())
    except (IOError, ValueError):
        return 0


def write_brightness(path: str, value: int):
    """Write brightness value (0-100) to sysfs LED file."""
    clamped = max(MIN_BRIGHT, min(MAX_BRIGHT, int(value)))
    try:
        with open(path, "w") as f:
            f.write(str(clamped))
    except IOError as e:
        # This is normal when brightness is read-only at this level
        pass


def smooth_step(start: float, end: float, progress: float) -> float:
    """Hermite smooth-step for silky ease-in-out."""
    t = max(0.0, min(1.0, progress))
    return start + (end - start) * (t * t * (3 - 2 * t))


def sinusoidal_step(start: float, end: float, progress: float) -> float:
    """Sinusoidal interpolation — very smooth, natural breathing feel."""
    t = max(0.0, min(1.0, progress))
    # Half-sine curve for natural inhale/exhale feel
    return start + (end - start) * (math.sin(t * math.pi / 2))


def breathing_cycle(led_path: str,
                    cycle_up: float = 3.5,
                    cycle_down: float = 3.5,
                    steps: int = 80):
    """
    One full breathing cycle: brightness rises then falls smoothly.

    Args:
        led_path:   sysfs brightness file path
        cycle_up:   seconds to go from MIN to MAX
        cycle_down: seconds to go from MAX back to MIN
        steps:      number of interpolation steps (higher = smoother)
    """
    step_duration = cycle_up / steps
    # Ramp UP: MIN -> MAX (inhale)
    for i in range(steps + 1):
        progress = i / steps
        brightness = sinusoidal_step(MIN_BRIGHT, MAX_BRIGHT, progress)
        write_brightness(led_path, brightness)
        time.sleep(step_duration)

    # Brief pause at peak brightness
    time.sleep(0.1)

    # Ramp DOWN: MAX -> MIN (exhale)
    step_duration = cycle_down / steps
    for i in range(steps + 1):
        progress = i / steps
        brightness = sinusoidal_step(MAX_BRIGHT, MIN_BRIGHT, progress)
        write_brightness(led_path, brightness)
        time.sleep(step_duration)

    # Brief pause at off state before repeating
    time.sleep(0.2)


def main():
    print("=" * 55)
    print("  Lenovo LOQ Keyboard Breathing Effect — Linux")
    print("=" * 55)
    print()

    # Require root privileges
    if os.geteuid() != 0:
        print("❌ Root privileges required.")
        print(f"   Run with: sudo python3 {sys.argv[0]}")
        sys.exit(1)

    led_path = find_backlight_path()
    print()
    print(f"Current brightness: {read_brightness(led_path)}")
    print()
    print("Starting breathing effect... Press Ctrl+C to stop.")
    print("  Cycle: 3.5s inhale  +  3.5s exhale  (≈7s per breath)")
    print("  Smooth sinusoidal interpolation")
    print()

    try:
        while True:
            breathing_cycle(led_path, cycle_up=3.5, cycle_down=3.5, steps=80)
    except KeyboardInterrupt:
        print("\nRestoring minimum brightness...")
        write_brightness(led_path, MIN_BRIGHT)
        print("Done. Goodbye!")


if __name__ == "__main__":
    main()
