#!/usr/bin/env python3
"""
Diagnose LENOVO_LIGHTING_METHOD method signatures.
"""

import win32com.client
import pythoncom
import sys

WMI_NAMESPACE = r"root\wmi"
CLASS_NAME = "LENOVO_LIGHTING_METHOD"


def main():
    pythoncom.CoInitialize()
    locator = win32com.client.Dispatch("WbemScripting.SWbemLocator")
    service = locator.ConnectServer(".", WMI_NAMESPACE)
    service.Security_.ImpersonationLevel = 3

    obj = service.Get(CLASS_NAME)

    print("=" * 60)
    print("  LENOVO_LIGHTING_METHOD - Method Signature Discovery")
    print("=" * 60)

    # Get method names
    methods = obj.Methods_
    print(f"\nMethods: {[m.Name for m in methods]}")

    # Get detailed method info for each
    for method in methods:
        print(f"\n--- {method.Name} ---")
        try:
            # Get the in/out parameters for this method
            # In SWbemMethod, we can check the Origin (provider name)
            print(f"  Origin: {method.Origin}")
        except Exception as e:
            print(f"  Origin error: {e}")

    # Try calling with various parameter styles
    print("\n" + "=" * 60)
    print("  Testing Set_Lighting_Current_Status with various args")
    print("=" * 60)

    test_cases = [
        ("no args", []),
        ("int 0", [0]),
        ("int 50", [50]),
        ("dict {\"Level\": 0}", [{"Level": 0}]),
        ("dict {\"Brightness\": 0}", [{"Brightness": 0}]),
        ("dict {\"State\": 0}", [{"State": 0}]),
        ("dict {\"level\": 0}", [{"level": 0}]),
        ("dict {\"value\": 0}", [{"value": 0}]),
        ("tuple (0,)", [(0,)]),
        ("kwargs level=0", None),
        ("int64 0", [0]),
    ]

    for label, args in test_cases:
        print(f"\n  Test: {label}")
        try:
            if args is None:
                result = obj.Set_Lighting_Current_Status(level=0)
            else:
                result = obj.Set_Lighting_Current_Status(*args)
            print(f"    Result: {result}")
            if hasattr(result, 'ReturnValue'):
                print(f"    ReturnValue: {result.ReturnValue}")
        except pythoncom.com_error as e:
            print(f"    COM Error 0x{e.args[0]:08X}: {e.args[2]}")
        except Exception as e:
            print(f"    Error: {type(e).__name__}: {e}")

    # Also try using the WMI service.ExecMethod
    print("\n" + "=" * 60)
    print("  Testing via service.ExecMethod")
    print("=" * 60)

    test_args = [
        ("i=0", {"i": 0}),
        ("Level=0", {"Level": 0}),
        ("level=0", {"level": 0}),
        ("Brightness=0", {"Brightness": 0}),
        ("State=0", {"State": 0}),
        ("value=0", {"value": 0}),
        ("level", 0),  # positional
    ]

    for label, args in test_args:
        print(f"\n  Test: {label}")
        try:
            if isinstance(args, dict):
                result = service.ExecMethod(CLASS_NAME, "Set_Lighting_Current_Status", **args)
            else:
                result = service.ExecMethod(CLASS_NAME, "Set_Lighting_Current_Status", args)
            print(f"    Result: {result}")
            if hasattr(result, 'ReturnValue'):
                print(f"    ReturnValue: {result.ReturnValue}")
        except pythoncom.com_error as e:
            print(f"    COM Error 0x{e.args[0]:08X}: {e.args[2]}")
        except Exception as e:
            print(f"    Error: {type(e).__name__}: {e}")

    pythoncom.CoUninitialize()
    print("\nDone.")


if __name__ == "__main__":
    main()
