#!/usr/bin/env python3
"""
Lenovo LOQ Keyboard Breathing Effect - Windows Version
Controls white backlight brightness via WMI (smooth pulsing effect)

Hardware: Lenovo LOQ (i5 12450HX) with single-color white backlit keyboard
OS: Windows

Requires: pip install wmi pywin32
Run as Administrator.

The breathing effect cycles: Off -> Dim -> Medium -> Bright -> Medium -> Dim -> Off
Smooth sinusoidal interpolation between brightness levels.
"""

import wmi
import time
import math
import sys
from typing import Optional

# ── WMI Connection ────────────────────────────────────────────────────────────
# Lenovo exposes keyboard backlight control via WMI in namespace: root\wmi
# Common class: LENOVO_KSLCKeyboardBacklightTable (or similar on your model)
# Methods vary by BIOS version. The approach below tries known patterns.

WMI_NAMESPACE = r"root\wmi"

# ── Brightness Levels (0-100) ─────────────────────────────────────────────────
# LOQ white backlight typically supports 3-4 brightness states
LEVELS = [0, 25, 50, 75, 100]  # Off, Dim, Medium, Bright, Max


def find_keyboard_backlight_class(wmi_conn) -> Optional[str]:
    """Scan for the correct WMI class that controls keyboard backlight."""
    classes_to_try = [
        "LENOVO_KSLCKeyboardBacklightTable",  # LOQ / consumer lines
        "LENOVOKeyboardBacklightTable",        # older Legion models
        "KeyboardBacklightAccessBehavior",     # alternative naming
        "WMIKeyboardBacklight",               # fallback pattern
    ]

    for class_name in classes_to_try:
        try:
            instances = wmi_conn.ExecQuery(f"SELECT * FROM {class_name}")
            if instances:
                print(f"  ✓ Found WMI class: {class_name}")
                return class_name
        except Exception:
            continue

    return None


def get_backlight_method(wmi_conn, class_name: str) -> Optional[str]:
    """Find the method name used to set brightness (varies by hardware)."""
    # Lenovo WMI typically uses one of these method names:
    methods_to_try = [
        "SetKeyboardBacklightBrightness",
        "SetKeyboardBrightness",
        "KeyboardBacklightSet",
        "SetBacklight",
        "WriteKeyboardBacklight",
    ]

    for method in methods_to_try:
        try:
            # Quick test call — passing 0 as a probe
            wmi_conn.ExecMethod(class_name, method, 0)
            return method
        except Exception:
            continue

    return None


def set_brightness_via_wmi(wmi_conn, class_name: str, method: str, level: int):
    """Send a single brightness value to the keyboard backlight via WMI."""
    try:
        # WMI methods typically accept brightness as an input parameter
        # The exact signature varies — common patterns:
        #   SetKeyboardBacklightBrightness(Brightness=level)
        #   Or: ExecMethod with "Level" as argument index

        brightness = max(0, min(100, int(level)))  # clamp to 0-100

        # Try calling via ExecMethod (most Lenovo WMI classes use this)
        wmi_conn.ExecMethod(class_name, method, brightness)

        # ── Alternative: call via instance ──────────────────────────────
        # instances = wmi_conn.ExecQuery(f"SELECT * FROM {class_name}")
        # if instances:
        #     inst = instances[0]
        #     getattr(inst, method)(brightness)

    except Exception as e:
        print(f"  ⚠ WMI call failed (level={level}): {e}")


def smooth_step(start: float, end: float, progress: float) -> float:
    """Smooth Hermite interpolation for silky transitions."""
    t = max(0.0, min(1.0, progress))
    # Smooth-step (ease-in-out)
    return start + (end - start) * (t * t * (3 - 2 * t))


def breathing_cycle(wmi_conn, class_name: str, method: str,
                    cycle_duration: float = 4.0,
                    steps: int = 50):
    """
    One full breathing cycle: dim -> bright -> dim.
    Uses smooth sinusoidal interpolation for natural "breath" feel.
    """
    for i in range(steps + 1):
        progress = i / steps
        # Half cycle: 0 -> 100 with smooth easing
        brightness = smooth_step(0, 100, math.sin(progress * math.pi / 2))
        set_brightness_via_wmi(wmi_conn, class_name, method, brightness)
        time.sleep(cycle_duration / steps)

    # Smooth return to minimum
    for i in range(steps + 1):
        progress = i / steps
        brightness = smooth_step(100, 0, progress)
        set_brightness_via_wmi(wmi_conn, class_name, method, brightness)
        time.sleep(cycle_duration / steps)


def main():
    print("=" * 55)
    print("  Lenovo LOQ Keyboard Breathing Effect — Windows")
    print("=" * 55)
    print()

    # Check for admin rights
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
        if not is_admin:
            print("❌ Administrator privileges required!")
            print("   Right-click → 'Run as administrator'")
            sys.exit(1)
    except Exception:
        pass  # Not on Windows, continue anyway

    print(f"Connecting to WMI namespace: {WMI_NAMESPACE}")
    try:
        wmi_conn = wmi.WMI(namespace=WMI_NAMESPACE)
    except Exception as e:
        print(f"❌ Failed to connect to WMI: {e}")
        sys.exit(1)

    print("Scanning for keyboard backlight WMI class...")
    class_name = find_keyboard_backlight_class(wmi_conn)
    if not class_name:
        print("❌ Could not find keyboard backlight WMI class!")
        print()
        print("  Try running this to discover available classes:")
        print("    Get-WmiObject -Namespace root\\wmi -Class *Keyboard*")
        print("    Get-WmiObject -Namespace root\\wmi -Class *Backlight*")
        sys.exit(1)

    print("Probing for brightness control method...")
    method = get_backlight_method(wmi_conn, class_name)
    if not method:
        print(f"⚠ Found class '{class_name}' but no known brightness method.")
        print("  Please report this with output of:")
        print("    Get-WmiObject -Namespace root\\wmi -ClassName " + class_name)
        sys.exit(1)

    print(f"  ✓ Using method: {method}")
    print()
    print("Starting breathing effect... Press Ctrl+C to stop.")
    print(f"  Cycle duration: 4s up + 4s down")
    print(f"  Interpolation: smooth Hermite (silky)")
    print()

    try:
        while True:
            breathing_cycle(wmi_conn, class_name, method,
                          cycle_duration=4.0, steps=60)
    except KeyboardInterrupt:
        print("\nRestoring default brightness...")
        set_brightness_via_wmi(wmi_conn, class_name, method, 50)
        print("Done. Goodbye!")


if __name__ == "__main__":
    main()
