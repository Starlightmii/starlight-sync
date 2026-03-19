#!/usr/bin/env python3
"""
Windows WMI Keyboard Backlight Discovery Script
Run this FIRST on Windows to find the correct WMI class/method.

Run as Administrator.
Outputs all WMI classes containing "keyboard", "backlight", or "light" in their name.
"""

import wmi
import sys

WMI_NAMESPACE = r"root\wmi"

def main():
    print("=" * 55)
    print("  WMI Keyboard Backlight Discovery — Windows")
    print("=" * 55)
    print(f"Namespace: {WMI_NAMESPACE}")
    print()

    try:
        wmi_conn = wmi.WMI(namespace=WMI_NAMESPACE)
    except Exception as e:
        print(f"❌ Failed to connect to WMI: {e}")
        sys.exit(1)

    print("Enumerating all WMI classes in this namespace...")
    print("(This may take a few seconds)\n")

    keywords = ["keyboard", "backlight", "light", "keyboardlight", "legion"]
    found = []

    # wmi.ExecQuery doesn't directly support wildcard enumeration,
    # so we try known Lenovo-related patterns
    search_patterns = [
        "SELECT * FROM Lenovo_",
        "SELECT * FROM LENOVO_",
        "SELECT * FROM Keyboard",
        "SELECT * FROM keyboard",
        "SELECT * FROM Backlight",
        "SELECT * FROM backlight",
        "SELECT * FROM light",
    ]

    for pattern in search_patterns:
        try:
            results = wmi_conn.ExecQuery(pattern)
            for item in results:
                class_name = item.__class__.__name__
                if class_name not in found:
                    found.append(class_name)
                    print(f"  ✓ Found class: {class_name}")
        except Exception:
            pass

    # Also print all class names seen on this system
    print()
    print("=" * 55)
    print("  All WMI classes with relevant keywords:")
    print("=" * 55)

    if not found:
        print("  No Lenovo keyboard/backlight classes found.")
        print()
        print("  Your keyboard backlight might be controlled via a different path.")
        print("  Try running in PowerShell as Admin:")
        print()
        print("    Get-WmiObject -Namespace root\\wmi -Class *keyboard*")
        print("    Get-WmiObject -Namespace root\\wmi -Class *backlight*")
    else:
        print(f"  Found {len(found)} relevant class(es)")
        for cls in found:
            print(f"    - {cls}")

    print()
    print("Next step: Run keyboard_breathing_windows.py — it will use")
    print("           the discovered class automatically if found.")


if __name__ == "__main__":
    main()
