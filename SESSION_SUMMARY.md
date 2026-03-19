# Project: Lenovo LOQ Keyboard Breathing Effect

## Conversation Summary (Thu 2026-03-19)

### Goal
Create a "breathing" (smooth pulsing) effect on the keyboard backlight of a Lenovo LOQ laptop.

---

## Hardware Identified

- **Model:** Lenovo LOQ 15IAX9 (83GS0098IN / MP2PC9YK)
- **CPU:** Intel i5-12450HX
- **Keyboard:** Single-color WHITE backlight (NOT RGB)
- **OS:** Windows 11 Home Single Language + Arch Linux dual boot

---

## What We Tried (Windows)

### 1. WMI - `root\wmi` (FAILED)
- Found class `LENOVO_LIGHTING_METHOD` with 1 instance
- Methods: `Get_Lighting_Current_Status`, `Set_Lighting_Current_Status`
- All attempts returned "Invalid parameter(s)" or "COM object cannot be converted"
- **Cause:** Wrong namespace AND wrong parameter format

### 2. WMI - `root\WMI` (CORRECT NAMESPACE - NOT TESTED YET)
- From reverse-engineering Lenovo Legion Toolkit source code:
  ```
  Namespace: root\WMI  (capital WMI, not root\wmi!)
  Class: LENOVO_LIGHTING_METHOD
  Method: Set_Lighting_Current_Status(Lighting_ID, Current_State_Type, Current_Brightness_Level)
  Method: Get_Lighting_Current_Status(Lighting_ID) → (Current_State_Type, Current_Brightness_Level)
  ```
- The correct test script is `corrected_wmi_test.bat` — user needs to run this

### 3. Fn+Space Simulation (FAILED)
- Fn key is not a software-scannable key on consumer Lenovo laptops
- Cannot be simulated programmatically without kernel-level driver

### 4. HID USB Approach (NOT TESTED)
- Legion Toolkit uses HID over USB for RGB keyboards:
  - Vendor ID: `0x048D`
  - Product ID mask: `0xC900`
  - Method: `HidD_SetFeature` (Windows kernel-level HID API)
- Your white-backlight keyboard might use the same HID interface
- Script: `hid_scan.bat` to check if HID device is present

---

## Scripts Created (in `C:\Users\panka\Documents\keyboard_breathing\`)

| File | Description |
|------|-------------|
| `corrected_wmi_test.bat` | Tests WMI with correct namespace (`root\WMI`) and 3 params |
| `hid_scan.bat` | Scans for HID keyboard device (VID_048D) |
| `keyboard_breathing_windows.py` | Python script (uses win32com, needs fixing) |
| `keyboard_breathing.ps1` | PowerShell version of breathing effect |
| `hardware_check.bat` | Full hardware/ACPI/driver diagnostic |
| `test_backlight.bat` | Simple WMI brightness test |
| `discover_lenovo.ps1` | WMI class scanner |

---

## Key Files on Disk

```
C:\Users\panka\Documents\keyboard_breathing\
├── corrected_wmi_test.bat     ← RUN THIS FIRST
├── hid_scan.bat              ← CHECK HID DEVICE
├── keyboard_breathing.ps1     ← FULL BREATHING EFFECT (PowerShell)
├── keyboard_breathing_windows.py
├── keyboard_breathing_linux.py  ← FOR ARCH LINUX
├── discover_linux.py            ← FOR ARCH LINUX
└── README.md
```

---

## Next Steps (Recommended Order)

1. **Run `corrected_wmi_test.bat`** — tests WMI with correct namespace/params
2. **Run `hid_scan.bat`** — checks if HID keyboard device exists
3. **If WMI works** → run `keyboard_breathing.ps1` for breathing effect
4. **If HID found** → write Python HID script using `HidD_SetFeature`
5. **Arch Linux** → use `keyboard_breathing_linux.py` via sysfs

---

## Legion Toolkit Source Code Findings

From `LenovoLegionToolkit.Lib/System/Management/WMI.LenovoLightingMethod.cs`:
```csharp
// Correct WMI call (C#):
WMI.LenovoLightingMethod.SetLightingCurrentStatusAsync(lightingId, stateType, level)
WMI.LenovoLightingMethod.GetLightingCurrentStatusAsync(lightingId)

// Parameters:
//   lightingId: int (1 = keyboard backlight?)
//   stateType: int (0 = on/off state?)
//   level: int (0-100 = brightness)
```

From `LenovoLegionToolkit.Lib/Controllers/RGBKeyboardBacklightController.cs`:
```csharp
// RGB keyboards use HID USB (NOT WMI):
//   VendorID=0x048D, ProductID mask=0xC900
//   Uses HidD_SetFeature() from Windows HID API
// White-backlight LOQ might use same HID interface
```

---

## Contact

- User: Panka (Pookie_Pie on Windows, panka on Arch)
- Session started: 2026-03-19 18:41 GMT+5:30
