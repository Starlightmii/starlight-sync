#!/usr/bin/env python3
"""
Full WMI Discovery for Lenovo LOQ 83GS (MP2PC9YK)
Broader scan across multiple namespaces.
"""

import wmi
import sys

def main():
    print("=" * 60)
    print("  Full WMI Keyboard Backlight Discovery")
    print("  Model: Lenovo LOQ 83GS (MP2PC9YK)")
    print("=" * 60)
    
    namespaces = [r"root\wmi", r"root\WMI", r"root", r"root\LENOVO", r"root\LENOVO\Hardware"]
    keywords = ["keyboard", "backlight", "light", "kbd", "led", "legion", "loq", "ideapad", "LsHwid"]
    
    found_classes = []
    
    for ns in namespaces:
        print(f"\nScanning namespace: {ns}")
        try:
            conn = wmi.WMI(namespace=ns)
            
            # Try query patterns for Lenovo-specific classes
            test_queries = [
                "SELECT * FROM LENOVO_KeyboardBacklight",
                "SELECT * FROM LENOVO_Backlight",
                "SELECT * FROM LENOVOKeyboardBacklightTable",
                "SELECT * FROM LENOVO_KSLCKeyboardBacklightTable",
                "SELECT * FROM KeyboardBacklightAccessBehavior",
                "SELECT * FROM IdeapadKeyboardBacklight",
                "SELECT * FROM MSKeyboardBacklight",
                "SELECT * FROM Win32_Keyboard",
                "SELECT * FROM Win32_DesktopMonitor",
            ]
            
            for q in test_queries:
                try:
                    cls_name = q.replace("SELECT * FROM ", "").strip()
                    results = conn.ExecQuery(q)
                    print(f"  OK: {cls_name} ({len(list(results))} instances)")
                    found_classes.append((ns, cls_name))
                except Exception as e:
                    pass  # Not found in this namespace
                    
        except Exception as e:
            print(f"  Cannot access namespace: {e}")
    
    print("\n" + "=" * 60)
    print("  Deeper search - checking root\\wmi for ALL classes")
    print("=" * 60)
    
    # Try the WMI object's method to list all classes
    try:
        conn = wmi.WMI(namespace=r"root\wmi")
        # Use WQL to find anything with keyboard/backlight in name
        all_wmi = conn.ExecQuery("SELECT * FROM Meta_Class WHERE __CLASS LIKE '%keyboard%' OR __CLASS LIKE '%backlight%' OR __CLASS LIKE '%light%'")
        for item in all_wmi:
            cls = item._properties.get('__CLASS', None)
            if cls:
                print(f"  Found: {cls.value}")
    except Exception as e:
        print(f"  WQL search error: {e}")
    
    # Also try PowerShell-style scan
    print("\n" + "=" * 60)
    print("  All WMI classes with 'KBD' or 'LED' or 'Light'")
    print("=" * 60)
    
    try:
        conn = wmi.WMI(namespace=r"root\wmi")
        # Get all classes by querying WMI internal stuff
        for cls_name in ["LENOVO_KBD", "LENOVO_LED", "KBD", "LED", "Keyboard", "Backlight"]:
            try:
                results = conn.ExecQuery(f"SELECT * FROM {cls_name}")
                for r in results:
                    print(f"  {cls_name}: {r}")
            except:
                pass
    except Exception as e:
        print(f"    Error: {e}")

    if not found_classes:
        print("\nNo dedicated keyboard backlight WMI class found.")
        print("\nThis means your keyboard backlight is likely controlled via:")
        print("  1. ACPI (not WMI)")
        print("  2. A kernel-mode driver (Windows kernel)")
        print("  3. The Embedded Controller (EC) directly")
        print("\nNext step: Try the sysfs approach on Arch Linux instead.")

    return found_classes


if __name__ == "__main__":
    main()
