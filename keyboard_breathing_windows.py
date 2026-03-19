#!/usr/bin/env python3
"""
Lenovo LOQ Keyboard Breathing Effect - Windows Version
Uses win32com.client (pywin32) for proper WMI COM calls.

Hardware: Lenovo LOQ 15IAX9 (83GS0098IN / MP2PC9YK)
OS: Windows

Requires: pip install pywin32
Run as Administrator.
"""

import win32com.client
import pythoncom
import time
import math
import sys

WMI_NAMESPACE = r"root\wmi"
CLASS_NAME = "LENOVO_LIGHTING_METHOD"


def check_admin():
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def get_wmi_service():
    """Get a proper WMI service object via COM."""
    pythoncom.CoInitialize()
    locator = win32com.client.Dispatch("WbemScripting.SWbemLocator")
    # Connect to the local machine
    service = locator.ConnectServer(".", WMI_NAMESPACE)
    service.Security_.ImpersonationLevel = 3  # Impersonate
    return service


def get_wmi_object(service, class_name):
    """Get a WMI class object (not instance) for calling methods."""
    return service.Get(class_name)


def test_method(service, class_name, method_name, brightness=0):
    """
    Test calling a method on LENOVO_LIGHTING_METHOD.
    brightness: 0-100 integer value for backlight level.
    Returns (success: bool, message: str)
    """
    try:
        obj = service.Get(class_name)
        # ExecMethod_ (underscore) calls the raw COM method
        # Arguments: method name, then positional args
        result = obj.ExecMethod_(method_name, brightness)

        # Result is an SWbemObject (the out params)
        if result is not None:
            # Check if there's a ReturnValue property
            try:
                rv = result.ReturnValue
                return True, f"ok, ReturnValue={rv}"
            except AttributeError:
                return True, "ok"
        return True, "called (no return value)"

    except pythoncom.com_error as e:
        # e.args is (hr, src, msg, help, help_ctx)
        error_msg = str(e.args[2]) if len(e.args) > 2 else str(e)
        error_hr = e.args[0] if e.args else 0

        # Decode common WMI errors
        if error_hr == 0x80041033:  # WBEM_E_NOT_IMPLEMENTED
            return False, "not implemented"
        elif error_hr == 0x8004102F:  # WBEM_E_ACCESS_DENIED
            return False, "access denied"
        elif error_hr == 0x80041001:  # WBEM_E_FAILED
            return False, "failed"
        elif error_hr == 0x80070005:  # Access denied (generic)
            return False, "access denied (generic)"
        else:
            return False, f"COM error 0x{error_hr:08X}: {error_msg[:60]}"

    except Exception as e:
        return False, str(e)[:60]


def find_working_method(service, class_name):
    """Try all known method names, return the first that works."""
    # All known Lenovo keyboard backlight method names
    methods = [
        # Real method names found via WMI scan
        "Set_Lighting_Current_Status",
        "Get_Lighting_Current_Status",
        # Common Lenovo WMI patterns
        "SetLighting",
        "SetKeyboardBacklight",
        "SetKeyboardBacklightBrightness",
        "SetBacklightLevel",
        "SetKbdBacklight",
        "SetLight",
        "WriteKeyboardBacklight",
        "KbdBacklightSet",
        "SetKBDBacklight",
        "SetKBDBacklightBrightness",
        "SetKBDBacklightLevel",
        "SetKeyboardBacklightLevel",
        "KeyboardBacklightSet",
        "SetKeyboardBacklightState",
        "SetState",
        "Set",
    ]

    print(f"\n  Testing methods on {class_name}...")

    for method in methods:
        success, msg = test_method(service, class_name, method, 0)
        if success:
            print(f"  [OK] {method}() - {msg}")
            return method
        elif "not implemented" in msg.lower():
            print(f"  [--] {method}() - not implemented")
        elif "access denied" in msg.lower():
            print(f"  [!!] {method}() - access denied")
        else:
            print(f"  [--] {method}() - {msg}")

    return None


def set_brightness(service, class_name, method, level):
    """Set keyboard backlight brightness (0-100)."""
    clamped = max(0, min(100, int(level)))
    try:
        obj = service.Get(class_name)
        result = obj.ExecMethod_(method, clamped)
        # Some methods return a status code
        try:
            return result.ReturnValue if hasattr(result, 'ReturnValue') else 0
        except Exception:
            return 0
    except Exception as e:
        raise RuntimeError(f"Failed to set brightness {clamped}: {e}")


def breathing_loop(service, class_name, method):
    """Smooth sinusoidal breathing."""
    steps = 80

    print(f"\n  Starting breathing effect!")
    print(f"  Method: {class_name}::{method}()")
    print(f"  Cycle: 3.5s inhale + 3.5s exhale")
    print(f"  Press Ctrl+C to stop.\n")

    try:
        while True:
            # Inhale: 0 -> 100
            for i in range(steps + 1):
                brightness = 100 * math.sin((i / steps) * math.pi / 2)
                set_brightness(service, class_name, method, brightness)
                time.sleep(3.5 / steps)

            time.sleep(0.1)

            # Exhale: 100 -> 0
            for i in range(steps + 1):
                brightness = 100 * math.cos((i / steps) * math.pi / 2)
                set_brightness(service, class_name, method, brightness)
                time.sleep(3.5 / steps)

            time.sleep(0.15)

    except KeyboardInterrupt:
        print("\n\n  Restoring minimum brightness...")
        try:
            set_brightness(service, class_name, method, 0)
        except Exception:
            pass
        print("  Done.")


def main():
    print("=" * 60)
    print("  Lenovo LOQ Keyboard Breathing Effect - Windows")
    print("=" * 60)
    print()

    if not check_admin():
        print("[X] Administrator privileges required!")
        sys.exit(1)

    print(f"[*] Connecting to WMI: {WMI_NAMESPACE}")
    try:
        service = get_wmi_service()
        print("  [OK] Connected")
    except Exception as e:
        print(f"[X] Failed to connect: {e}")
        sys.exit(1)

    # Verify the class exists
    print(f"\n[*] Checking class: {CLASS_NAME}")
    try:
        obj = service.Get(CLASS_NAME)
        print(f"  [OK] Class exists")
        # Try to list methods
        try:
            methods = obj.Methods_
            print(f"  Methods available: {[m.Name for m in methods]}")
        except Exception:
            pass
    except Exception as e:
        print(f"  [--] Class check: {e}")

    # Find working method
    method = find_working_method(service, CLASS_NAME)

    if not method:
        print("\n[X] No working backlight method found.")
        print("    All methods returned 'not implemented' or errors.")
        print()
        print("    On Arch Linux, the sysfs approach works reliably.")
        sys.exit(1)

    print(f"\n[OK] Using: {method}()")
    breathing_loop(service, CLASS_NAME, method)


if __name__ == "__main__":
    main()
