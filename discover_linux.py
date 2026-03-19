#!/usr/bin/env python3
"""
Linux Keyboard Backlight Discovery Script
Run this FIRST on Arch Linux to find the correct LED sysfs path.

Run with: sudo python3 discover_linux.py

Output:
  - Lists all LED entries in /sys/class/leds/
  - Attempts to read brightness from known Lenovo paths
  - Confirms which path controls the keyboard backlight
"""

import os
import sys
from pathlib import Path

def main():
    print("=" * 55)
    print("  Keyboard Backlight LED Discovery — Linux")
    print("=" * 55)
    print()

    if os.geteuid() != 0:
        print("❌ Run as root: sudo python3 discover_linux.py")
        sys.exit(1)

    leds_path = Path("/sys/class/leds")
    if not leds_path.exists():
        print("❌ /sys/class/leds not found. Is this Linux?")
        sys.exit(1)

    print("All LED entries in /sys/class/leds/\n")
    entries = sorted(leds_path.iterdir(), key=lambda p: p.name.lower())

    if not entries:
        print("  (no entries found)")
    else:
        for entry in entries:
            print(f"  {entry.name}")

    print()
    print("=" * 55)
    print("  Probing known Lenovo keyboard backlight paths:")
    print("=" * 55)

    paths_to_try = [
        "/sys/class/leds/platform::keyboard_backlight/brightness",
        "/sys/class/leds/ideapad::keyboard_backlight/brightness",
        "/sys/class/leds/lenovo::keyboard/brightness",
        "/sys/class/leds/legion::keyboard_backlight/brightness",
    ]

    found_path = None
    for path_str in paths_to_try:
        path = Path(path_str)
        if path.exists():
            try:
                with open(path, "r") as f:
                    val = f.read().strip()
                print(f"  ✓ {path_str}")
                print(f"      Current brightness: {val}/100")
                found_path = path_str
            except PermissionError:
                print(f"  ✓ {path_str} [exists, but no read permission]")
            except Exception as e:
                print(f"  ✓ {path_str} [error: {e}]")
        else:
            print(f"  ✗ {path_str}")

    print()
    if found_path:
        print(f"✓ Best candidate: {found_path}")
        print("  Use this path in keyboard_breathing_linux.py")
        print("  Or let the script auto-detect it.")
    else:
        print("✗ No known paths found.")
        print()
        print("  Try loading the ideapad driver:")
        print("    sudo modprobe ideapad_laptop")
        print()
        print("  Or load the custom LenovoLegionLinux driver:")
        print("    git clone https://github.com/johnfanv2/LenovoLegionLinux.git")
        print("    cd LenovoLegionLinux/kernel_module && make && sudo make install")
        print()
        print("  Then re-run this script.")

    # Also check max_brightness
    if found_path:
        max_path = Path(found_path.replace("brightness", "max_brightness"))
        if max_path.exists():
            try:
                with open(max_path) as f:
                    print(f"\n  Max brightness: {f.read().strip()}")
            except:
                pass


if __name__ == "__main__":
    main()
