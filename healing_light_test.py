#!/usr/bin/env python3
"""
Lenovo LOQ Keyboard Healing Light Test - Windows Version
Tests the EXACT method signature from Lenovo Legion Toolkit:
    Set_Lighting_Current_Status(Lighting_ID, Current_State_Type, Current_Brightness_Level)
Namespace: root\WMI
"""

import win32com.client
import pythoncom
import time
import sys

WMI_NAMESPACE = r"root\WMI"
CLASS_NAME = "LENOVO_LIGHTING_METHOD"


def check_admin():
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def test_method():
    """Test the exact method signature."""
    if not check_admin():
        print("[X] Admin required")
        return False

    print("=" * 60)
    print("  Lenovo LOQ WMI Healing Light Test")
    print("=" * 60)
    print()

    print(f"[*] Connecting to WMI namespace: {WMI_NAMESPACE}")
    try:
        service = win32com.client.Dispatch("WbemScripting.SWbemLocator")
        service = service.ConnectServer(".", WMI_NAMESPACE)
        service.Security_.ImpersonationLevel = 3
        print("  [OK] Connected")
    except Exception as e:
        print(f"  [X] Failed: {e}")
        return False

    print(f"\n[*] Getting class: {CLASS_NAME}")
    try:
        obj = service.Get(CLASS_NAME)
        print("  [OK] Class found")
    except Exception as e:
        print(f"  [X] Failed: {e}")
        return False

    print("\n[*] Testing Get_Lighting_Current_Status(1)...")
    try:
        # Call the method exactly as in Legion Toolkit
        result = obj.Get_Lighting_Current_Status(1)
        print(f"  [OK] Result: {result}")
        if hasattr(result, 'Current_State_Type'):
            print(f"      State Type: {result.Current_State_Type}")
            print(f"      Brightness: {result.Current_Brightness_Level}")
        else:
            print(f"      Raw result type: {type(result)}")
            # Try to access as tuple/index
            if isinstance(result, tuple) and len(result) >= 2:
                print(f"      State Type: {result[0]}")
                print(f"      Brightness: {result[1]}")
            elif hasattr(result, '__len__'):
                print(f"      Length: {len(result)}")
                for i, val in enumerate(result):
                    print(f"      [{i}]: {val}")
    except pythoncom.com_error as e:
        hr, msg, _, _ = e.args
        print(f"  [X] COM Error 0x{hr:08X}: {msg}")
        if hr == -2147217404:  # WBEM_E_NOT_FOUND
            print("      Method not found")
        elif hr == -2147217399:  # WBEM_E_NOT_IMPLEMENTED
            print("      Method not implemented by provider")
        elif hr == -2147217392:  # WBEM_E_ACCESS_DENIED
            print("      Access denied")
    except Exception as e:
        print(f"  [X] Error: {e}")

    print("\n[*] Testing Set_Lighting_Current_Status(1, 0, 50)...")
    try:
        result = obj.Set_Lighting_Current_Status(1, 0, 50)
        print(f"  [OK] Result: {result}")
        if hasattr(result, 'ReturnValue'):
            print(f"      ReturnValue: {result.ReturnValue}")
    except pythoncom.com_error as e:
        hr, msg, _, _ = e.args
        print(f"  [X] COM Error 0x{hr:08X}: {msg}")
        if "invalid parameter" in msg.lower():
            print("      Parameter format incorrect")
            print("      Expected: (Lighting_ID, Current_State_Type, Current_Brightness_Level)")
            print("      Try different values for State Type (0=off?, 1=on?)")
        elif hr == -2147217399:  # WBEM_E_NOT_IMPLEMENTED
            print("      Method not implemented by WMI provider")
    except Exception as e:
        print(f"  [X] Error: {e}")

    print("\n[*] Testing Set_Lighting_Current_Status(1, 0, 100)...")
    try:
        result = obj.Set_Lighting_Current_Status(1, 0, 100)
        print(f"  [OK] Result: {result}")
    except pythoncom.com_error as e:
        hr, msg, _, _ = e.args
        print(f"  [X] COM Error 0x{hr:08X}: {msg}")
    except Exception as e:
        print(f"  [X] Error: {e}")

    print("\n[*] Testing Set_Lighting_Current_Status(1, 0, 0)...")
    try:
        result = obj.Set_Lighting_Current_Status(1, 0, 0)
        print(f"  [OK] Result: {result}")
        print("  [OK] Should be off now")
    except pythoncom.com_error as e:
        hr, msg, _, _ = e.args
        print(f"  [X] COM Error 0x{hr:08X}: {msg}")
    except Exception as e:
        print(f"  [X] Error: {e}")

    print("\n" + "=" * 60)
    print("  Test Complete")
    print("=" * 60)
    print()
    print("If you saw brightness changes above, the WMI method works!")
    print("If not, your LOQ may use HID USB instead of WMI.")
    print("Check hid_scan.bat to see if VID_048D device exists.")
    return True


if __name__ == "__main__":
    test_method()
