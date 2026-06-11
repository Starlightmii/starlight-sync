"""
Lenovo LOQ White Keyboard Effects Controller (WMI Edition)
==========================================================
Controls the white-light keyboard on Lenovo LOQ laptops via WMI.
Supports various lighting effects adapted for a 1-zone white backlight.

Usage:
    python keyboard_effects.py --mode breathing
    python keyboard_effects.py --mode music
    python keyboard_effects.py --mode type
    python keyboard_effects.py --list

Run as Administrator!
"""

import time
import argparse
import sys
import os
import threading
import math
import random
import atexit
import ctypes
import tempfile
import traceback

# Removed stdout wrapper for multiprocessing stability

STOP_FILE = os.path.join(tempfile.gettempdir(), "loq_kb_effects_stop.txt")

# ─── Global State ─────────────────────────────────────────────────────────────

global_kb = None
EXITING = False
_CLEANED_UP = False
stop_event = None  # Set by UI when running as subprocess
global_light_lock = threading.Lock()

# ─── Cleanup & Signal Handling ────────────────────────────────────────────────

def cleanup_lights():
    global _CLEANED_UP
    if _CLEANED_UP:
        return
    _CLEANED_UP = True

    if global_kb:
        try:
            global_kb.off()
        except:
            pass

    try:
        import keyboard as kb_module
        kb_module.unhook_all()
    except:
        pass

atexit.register(cleanup_lights)

if os.name == 'nt' and hasattr(ctypes, 'WINFUNCTYPE') and hasattr(ctypes, 'windll'):
    HandlerRoutine = getattr(ctypes, 'WINFUNCTYPE')(ctypes.c_bool, ctypes.c_uint)
    def console_ctrl_handler(ctrl_type):
        if ctrl_type in (0, 1, 2, 5, 6):
            global EXITING
            EXITING = True
            cleanup_lights()
            os._exit(0)
            return True
        return False
    _ctrl_handler = HandlerRoutine(console_ctrl_handler)
    getattr(ctypes, 'windll').kernel32.SetConsoleCtrlHandler(_ctrl_handler, True)


def is_stopped():
    if EXITING:
        return True
    if stop_event is not None and stop_event.is_set():
        return True
    if os.path.exists(STOP_FILE):
        return True
    return False

def sleep_check(duration):
    steps = int(duration / 0.05)
    for _ in range(steps):
        if is_stopped():
            return True
        time.sleep(0.05)
    remainder = duration - (steps * 0.05)
    if remainder > 0:
        time.sleep(remainder)
    return is_stopped()

# ─── Keyboard Class (WMI) ─────────────────────────────────────────────────────

class LenovoWhiteKeyboardWMI:
    def __init__(self):
        import wmi
        self.c = None
        self.lighting = None
        self.last_brightness = -1
        self.last_mode = -1
        self._connect(wmi)

    def _connect(self, wmi):
        try:
            self.c = wmi.WMI(namespace="root\\wmi")
            if not hasattr(self.c, 'LENOVO_LIGHTING_METHOD'):
                print("[ERROR] LENOVO_LIGHTING_METHOD not present in WMI!")
                sys.exit(1)
            methods = self.c.LENOVO_LIGHTING_METHOD()
            if not methods:
                print("[ERROR] LENOVO_LIGHTING_METHOD WMI class not found.")
                sys.exit(1)
            self.lighting = methods[0]
            print("[OK] Connected to Lenovo WMI Lighting Controller (1-zone white)")
        except Exception as e:
            print(f"[ERROR] Failed to connect to WMI (Run as Administrator!): {e}")
            sys.exit(1)

    def _send_wmi_command(self, brightness, mode):
        """Internal method to send the WMI command."""
        try:
            if hasattr(self.lighting, 'Set_Lighting_Current_Status'):
                self.lighting.Set_Lighting_Current_Status(
                    Lighting_ID=0, 
                    Current_Brightness_Level=brightness, 
                    Current_State_Type=mode
                )
            self.last_brightness = brightness
            self.last_mode = mode
        except Exception:
            pass

    def set_state(self, brightness=2, mode=1):
        """
        Set backlight state directly.
        brightness: 0 (Off), 1 (Low), 2 (High)
        mode: 1 (Static), 3 (Breathing)
        """
        if self.last_brightness == brightness and self.last_mode == mode:
            return  # Prevent spamming WMI calls if state hasn't changed
            
        # Prevent effect threads from fighting with background interrupt monitors
        with global_light_lock:
            self._send_wmi_command(brightness, mode)

    def set_zones(self, brightness_values):
        """WMI LOQ White is 1-zone. We average or max the list and set global."""
        val = max(brightness_values)
        self.set_all(val)

    def set_all(self, brightness_255):
        """Map 0-255 to WMI 0, 1, 2 states."""
        # WMI operations are slow, so we only update when threshold crossed
        if brightness_255 < 40:
            b = 0
        elif brightness_255 < 160:
            b = 1
        else:
            b = 2
        self.set_state(brightness=b, mode=1)

    def off(self):
        self.set_state(brightness=0, mode=1)

    def close(self):
        self.off()


# ─── Effect Implementations ──────────────────────────────────────────────────

def effect_breathing_hw(kb):
    """Hardware breathing effect using WMI mode=3 at MAX brightness."""
    print("[Effect] Hardware Breathing (Max) - Press Ctrl+C to stop")
    kb.set_state(brightness=2, mode=3)
    while not is_stopped():
        time.sleep(0.5)

def effect_breathing_sw(kb):
    """Software breathing - smooth cycle through all 3 brightness levels."""
    print("[Effect] Software Breathing (0→1→2→1→0) - Press Ctrl+C to stop")
    # Full cycle: Off → Dim → Max → Max(hold) → Dim → Off → Off(hold)
    seq = [0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, 0]
    while not is_stopped():
        for b in seq:
            kb.set_state(brightness=b, mode=1)
            if sleep_check(0.3):
                return

def effect_wave_hw(kb):
    """No hardware wave for 1-zone white. Fallback to breathing."""
    effect_breathing_hw(kb)

def effect_typing_reactive(kb):
    """Lights up on key DOWN at MAX, turns OFF on key UP."""
    import keyboard as kb_module
    print("[Effect] Typing Reactive (Press=ON, Release=OFF) - Press Ctrl+C to stop")
    
    # Track which keys are currently held down
    held_keys = set()
    
    def on_key(event):
        if event.event_type == kb_module.KEY_DOWN:
            held_keys.add(event.scan_code)
        elif event.event_type == kb_module.KEY_UP:
            held_keys.discard(event.scan_code)
    
    kb_module.hook(on_key)
    
    try:
        is_lit = False
        while not is_stopped():
            should_light = len(held_keys) > 0
            
            if should_light and not is_lit:
                # Key pressed - LIGHT ON at MAX brightness
                kb.last_brightness = -1
                kb._send_wmi_command(2, 1)
                is_lit = True
                
            elif not should_light and is_lit:
                # All keys released - LIGHT OFF
                kb.last_brightness = -1
                kb._send_wmi_command(0, 1)
                is_lit = False
            
            time.sleep(0.008)  # 8ms polling for instant response
            
    finally:
        kb_module.unhook_all()
        kb.last_brightness = -1
        kb._send_wmi_command(0, 1)

def effect_music_sync(kb):
    """Music sync - uses FFT to isolate bass frequencies for beat-matching with Auto-Gain."""
    import soundcard as sc
    import numpy as np
    import warnings
    
    # Suppress the spammy "data discontinuity in recording" warning from WASAPI
    warnings.filterwarnings("ignore", message="data discontinuity in recording")
    
    print("[Effect] Music Sync (Auto-Gain Bass) - Play some music! Press Ctrl+C to stop")

    speakers = sc.default_speaker()
    loopback = sc.get_microphone(speakers.id, include_loopback=True)

    SAMPLE_RATE = 44100
    BLOCK_SIZE = 2048  # Enough for decent FFT resolution
    dt = 0.05
    
    smooth_bass = 0.0
    smooth_vol = 0.0
    
    # Auto Gain Control tracking
    peak_bass = 0.01
    peak_vol = 0.01
    decay_rate = 0.99  # Peaks decay over time slowly

    with loopback.recorder(samplerate=SAMPLE_RATE, blocksize=BLOCK_SIZE) as mic:
        while not is_stopped():
            data = mic.record(numframes=BLOCK_SIZE)
            mono = np.mean(data, axis=1) if len(data.shape) > 1 else data
            
            # 1. Overall volume
            rms = np.sqrt(np.mean(mono ** 2))
            smooth_vol = smooth_vol * 0.5 + rms * 0.5
            
            # AGC for Volume
            if smooth_vol > peak_vol: peak_vol = smooth_vol
            else: peak_vol *= decay_rate
            norm_vol = smooth_vol / peak_vol if peak_vol > 0.001 else 0.0
            
            # 2. FFT for Bass detection (20Hz - 150Hz)
            fft = np.abs(np.fft.rfft(mono))
            freqs = np.fft.rfftfreq(len(mono), 1.0 / SAMPLE_RATE)
            bass_mask = (freqs >= 20) & (freqs <= 150)
            
            bass_energy = np.mean(fft[bass_mask]) if np.any(bass_mask) else 0.0
            smooth_bass = smooth_bass * 0.4 + bass_energy * 0.6
            
            # AGC for Bass
            if smooth_bass > peak_bass: peak_bass = smooth_bass
            else: peak_bass *= decay_rate
            norm_bass = smooth_bass / peak_bass if peak_bass > 0.001 else 0.0
            
            # 3. Dynamic Threshold Mapping
            brightness = 0
            if norm_bass > 0.75:
                brightness = 2  # Strong bass transient (Beat)
            elif norm_vol > 0.35:
                brightness = 1  # Moderate volume (Ambient)
            else:
                brightness = 0  # Quiet
                
            kb.set_state(brightness=brightness, mode=1)
            
            if sleep_check(dt):
                break

def effect_cpu_monitor(kb):
    """CPU Monitor - keyboard gets brighter under heavy load."""
    import psutil
    print("[Effect] CPU Monitor - Press Ctrl+C to stop")
    while not is_stopped():
        usage = psutil.cpu_percent(interval=0.5)
        kb.set_all(int((usage / 100.0) * 255))
        if is_stopped():
            break

def effect_heartbeat(kb):
    """Heartbeat - lub-dub pattern using both brightness stages."""
    print("[Effect] Heartbeat (Max) - Press Ctrl+C to stop")
    while not is_stopped():
        # Lub - sharp max burst
        kb.set_state(2, 1)
        if sleep_check(0.12): return
        kb.set_state(0, 1)
        if sleep_check(0.08): return
        # Dub - slightly softer follow-up with dim
        kb.set_state(1, 1)
        if sleep_check(0.08): return
        kb.set_state(2, 1)
        if sleep_check(0.15): return
        kb.set_state(1, 1)
        if sleep_check(0.05): return
        kb.set_state(0, 1)
        if sleep_check(0.9): return

def effect_lightning(kb):
    """Lightning storm - random MAX bright flashes with dim afterglow."""
    print("[Effect] Lightning Storm (Max) - Press Ctrl+C to stop")
    while not is_stopped():
        kb.set_state(0, 1) # Dark sky
        if sleep_check(random.uniform(1.0, 4.0)): return
        
        # Lightning strike - MAX
        for _ in range(random.randint(1, 3)):
            kb.set_state(2, 1)
            if sleep_check(random.uniform(0.03, 0.08)): return
            kb.set_state(0, 1)
            if sleep_check(random.uniform(0.03, 0.1)): return
        # Afterglow - dim ambient
        kb.set_state(1, 1)
        if sleep_check(0.3): return
        kb.set_state(0, 1)
            
def effect_candle(kb):
    """Candle flicker - weighted random using all 3 levels."""
    print("[Effect] Candle Flicker (0-1-2) - Press Ctrl+C to stop")
    while not is_stopped():
        # Weighted: mostly dim(1) and max(2), occasional off(0) for flicker
        b = random.choices([0, 1, 2], weights=[1, 3, 4])[0]
        kb.set_state(b, 1)
        if sleep_check(random.uniform(0.04, 0.18)):
            break

def effect_pomodoro(kb):
    """Pomodoro timer - dim(1) during work, max(2) flash for break."""
    print("[Effect] Pomodoro Timer (Dim→Max) - Press Ctrl+C to stop")
    WORK_MIN = 25
    BREAK_MIN = 5

    while not is_stopped():
        print(">> WORK PHASE (Dim)")
        kb.set_state(1, 1) # Dim ambient while working
        start = time.time()
        while time.time() - start < WORK_MIN * 60:
            if sleep_check(1.0): return
            
        print(">> BREAK PHASE (Max Flash!)")
        # Attention-grabbing max flash sequence
        for _ in range(6):
            kb.set_state(2, 1)
            if sleep_check(0.15): return
            kb.set_state(0, 1)
            if sleep_check(0.15): return
            
        # Hardware breathe at max for break
        kb.set_state(2, 3)
        start = time.time()
        while time.time() - start < BREAK_MIN * 60:
            if sleep_check(1.0): return

def effect_morse(kb, message="SOS"):
    """Flash a message in Morse code."""
    print(f"[Effect] Morse Code: '{message}' - Press Ctrl+C to stop")

    MORSE = { 'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--', 'Z': '--..', '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.', ' ': ' ' }
    DOT = 0.2
    DASH = DOT * 3

    while not is_stopped():
        for char in message.upper():
            if is_stopped(): return
            if char == ' ':
                kb.set_state(0, 1)
                if sleep_check(DOT * 7): return
                continue
            code = MORSE.get(char, '')
            for i, sym in enumerate(code):
                kb.set_state(2, 1) # Max Brightness
                if sleep_check(DOT if sym == '.' else DASH): return
                kb.set_state(0, 1)
                if sleep_check(DOT): return
            if sleep_check(DOT * 3): return
        if sleep_check(2.0): return

def effect_strobe(kb):
    """Strobe flash effect."""
    print("[Effect] Strobe - Press Ctrl+C to stop")
    while not is_stopped():
        kb.set_state(2, 1) # Max
        if sleep_check(0.05): return
        kb.set_state(0, 1)
        if sleep_check(0.1): return

def effect_stepped_breathing(kb):
    """Off → Dim → Max → Dim → Off smooth staircase."""
    print("[Effect] Stepped Breathing (0→1→2→1→0) - Press Ctrl+C to stop")
    while not is_stopped():
        kb.set_state(0, 1)  # Off
        if sleep_check(0.6): return
        kb.set_state(1, 1)  # Dim
        if sleep_check(0.5): return
        kb.set_state(2, 1)  # Max!
        if sleep_check(1.0): return
        kb.set_state(1, 1)  # Dim
        if sleep_check(0.5): return

def effect_pulse(kb):
    """Single radar-like pulse: Max → Dim → Off."""
    print("[Effect] Single Pulse (2→1→0) - Press Ctrl+C to stop")
    while not is_stopped():
        kb.set_state(2, 1)  # Max burst
        if sleep_check(0.1): return
        kb.set_state(1, 1)  # Dim decay
        if sleep_check(0.25): return
        kb.set_state(0, 1)  # Off
        if sleep_check(1.8): return

def effect_fireflies(kb):
    """Random sparse flashes resembling fireflies (Max bursts with dim trails)."""
    print("[Effect] Fireflies (Max) - Press Ctrl+C to stop")
    while not is_stopped():
        kb.set_state(0, 1)  # Dark
        if sleep_check(random.uniform(0.8, 2.5)): return
        kb.set_state(2, 1)  # Firefly flash (Max)
        if sleep_check(0.04): return
        kb.set_state(1, 1)  # Dim glow trail
        if sleep_check(0.15): return
        kb.set_state(0, 1)  # Fade out
        if sleep_check(0.1): return

def effect_siren(kb):
    """Police siren - Max intensity rapid flashes."""
    print("[Effect] Police Siren (Max) - Press Ctrl+C to stop")
    while not is_stopped():
        # Quick triple burst at max
        for _ in range(3):
            kb.set_state(2, 1)
            if sleep_check(0.08): return
            kb.set_state(0, 1)
            if sleep_check(0.08): return
        # Dim lingering glow between bursts
        kb.set_state(1, 1)
        if sleep_check(0.2): return
        kb.set_state(0, 1)
        if sleep_check(0.4): return

def effect_glitch(kb):
    """Cyberpunk neon glitch - solid Max with chaotic 0-1-2 flickering."""
    print("[Effect] Cyber Glitch (0-1-2) - Press Ctrl+C to stop")
    while not is_stopped():
        kb.set_state(2, 1)  # Solid Max
        if sleep_check(random.uniform(1.0, 3.5)): return
        
        # Erratic flickering across ALL levels
        for _ in range(random.randint(2, 6)):
            kb.set_state(random.choice([0, 0, 1, 2]), 1)
            if sleep_check(random.uniform(0.02, 0.06)): return
        # End with brief dim before returning to solid
        kb.set_state(1, 1)
        if sleep_check(0.05): return

def effect_raindrop(kb):
    """Water droplet - Max impact with dim ripple fade."""
    print("[Effect] Raindrop (2→1→0) - Press Ctrl+C to stop")
    while not is_stopped():
        kb.set_state(0, 1)  # Silence
        if sleep_check(random.uniform(0.5, 2.0)): return
        
        # Droplet impact - MAX
        kb.set_state(2, 1)
        if sleep_check(0.05): return
        
        # Ripple fade: Max → Dim → Off
        kb.set_state(1, 1)
        if sleep_check(0.2): return
        kb.set_state(0, 1)
        if sleep_check(0.1): return

def effect_throb(kb):
    """Fast processing throb: Dim → Max → Dim → Off."""
    print("[Effect] Throb (1→2→1→0) - Press Ctrl+C to stop")
    while not is_stopped():
        kb.set_state(1, 1)  # Dim ramp up
        if sleep_check(0.12): return
        kb.set_state(2, 1)  # Max peak
        if sleep_check(0.15): return
        kb.set_state(1, 1)  # Dim ramp down
        if sleep_check(0.12): return
        kb.set_state(0, 1)  # Off rest
        if sleep_check(0.35): return

# ─── Effect Registry ──────────────────────────────────────────────────────────

EFFECTS = {
    'breathing':   ('🌬️  Breathing',             lambda kb: effect_breathing_hw(kb)),
    'stepped':     ('📶 Stepped Breathing',       lambda kb: effect_stepped_breathing(kb)),
    'breathe_sw':  ('🌬️  Breathing (SW)',        lambda kb: effect_breathing_sw(kb)),
    'wave_ltr':    ('🌊 Wave (Fallback)',        lambda kb: effect_wave_hw(kb)),
    'wave_rtl':    ('🌊 Wave (Fallback)',        lambda kb: effect_wave_hw(kb)),
    'wave_sw':     ('🌊 Wave (Fallback)',        lambda kb: effect_breathing_sw(kb)),
    'type':        ('⌨️  Typing Reactive',       lambda kb: effect_typing_reactive(kb)),
    'music':       ('🎵 Music Sync',             lambda kb: effect_music_sync(kb)),
    'music_zones': ('🎵 Music Sync',             lambda kb: effect_music_sync(kb)),
    'cpu':         ('💾 CPU Monitor',            lambda kb: effect_cpu_monitor(kb)),
    'heartbeat':   ('💗 Heartbeat',              lambda kb: effect_heartbeat(kb)),
    'lightning':   ('⛈️  Lightning Storm',       lambda kb: effect_lightning(kb)),
    'candle':      ('🔥 Candle Flicker',         lambda kb: effect_candle(kb)),
    'pomodoro':    ('🍅 Pomodoro Timer',         lambda kb: effect_pomodoro(kb)),
    'morse':       ('💻 Morse Code (SOS)',       lambda kb: effect_morse(kb, "SOS")),
    'strobe':      ('🪩 Strobe / Disco',         lambda kb: effect_strobe(kb)),
    'ripple':      ('💫 Ripple (Fallback)',      lambda kb: effect_breathing_sw(kb)),
    'pulse':       ('📡 Single Pulse',           lambda kb: effect_pulse(kb)),
    'fireflies':   ('✨ Fireflies',              lambda kb: effect_fireflies(kb)),
    'siren':       ('🚨 Police Siren',           lambda kb: effect_siren(kb)),
    'glitch':      ('👾 Cyber Glitch',           lambda kb: effect_glitch(kb)),
    'raindrop':    ('💧 Raindrop',               lambda kb: effect_raindrop(kb)),
    'throb':       ('⚙️  Processing Throb',     lambda kb: effect_throb(kb)),
    'off':         ('🌑 Off',                    lambda kb: kb.off()),
}

# ─── Background Monitors ──────────────────────────────────────────────────────

def flash_interrupt(kb, pattern):
    """Briefly interrupts the current effect to flash a pattern via decoupled thread."""
    def _do_flash():
        import pythoncom
        import wmi
        pythoncom.CoInitialize()
        
        with global_light_lock:
            try:
                w = wmi.WMI(namespace="root\\wmi")
                methods = w.LENOVO_LIGHTING_METHOD()
                if methods:
                    lighting_class = methods[0]
                    for bright, duration in pattern:
                        if is_stopped(): break
                        try:
                            lighting_class.Set_Lighting_Current_Status(Current_Brightness_Level=bright, Current_State_Type=1, Lighting_ID=1)
                        except Exception:
                            pass
                        time.sleep(duration)
            except Exception as e:
                print(f"[WARN] Interrupt failed: {e}")
            finally:
                pythoncom.CoUninitialize()
                
    import threading
    threading.Thread(target=_do_flash, daemon=True).start()

def monitor_device_connect(kb):
    print("[Monitor] USB Connect Listener running (win32gui).")
    try:
        import win32gui
        import win32con
        import win32api
        
        def wndproc(hwnd, msg, wparam, lparam):
            if msg == win32con.WM_DEVICECHANGE:
                if wparam == 0x8000: # DBT_DEVICEARRIVAL
                    flash_interrupt(kb, [(2, 0.1), (0, 0.1), (2, 0.1), (0, 0.1), (2, 0.2), (0, 0.1)])
                elif wparam == 0x8004: # DBT_DEVICEREMOVECOMPLETE
                    flash_interrupt(kb, [(1, 0.1), (0, 0.1), (1, 0.1), (0, 0.1)])
            return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

        wc = win32gui.WNDCLASS()
        wc.lpfnWndProc = wndproc
        wc.lpszClassName = "USBMonitor_" + str(time.time())
        wc.hInstance = win32api.GetModuleHandle(None)
        class_atom = win32gui.RegisterClass(wc)
        win32gui.CreateWindow(class_atom, "USBMon", 0, 0, 0, 0, 0, 0, 0, wc.hInstance, None)
        
        while not is_stopped():
            win32gui.PumpWaitingMessages()
            time.sleep(0.5)
            
    except ImportError:
        print("[WARN] pywin32 not installed, USB monitor disabled.")
    except Exception as e:
        print(f"[WARN] Device monitor failed: {e}")

def monitor_reminder(kb, mins):
    print(f"[Monitor] Reminder clock running ({mins}m).")
    secs = mins * 60
    while not is_stopped():
        if sleep_check(secs): break
        # Hourly reminder sweep
        flash_interrupt(kb, [(1, 0.5), (2, 1.0), (1, 0.5), (0, 0.5), (2, 0.2), (0, 0.2)])

def monitor_notif(kb):
    """Monitor Windows notifications via Event Log polling."""
    print("[Monitor] Notification Listener running (Event Log).")
    try:
        import subprocess
        
        # Hide the PowerShell window completely
        CREATE_NO_WINDOW = 0x08000000
        
        # Get the current count of notification events
        def get_notif_count():
            try:
                result = subprocess.run(
                    ['powershell', '-NoProfile', '-Command',
                     '(Get-WinEvent -LogName "Microsoft-Windows-PushNotification-Platform/Operational" -MaxEvents 1 -ErrorAction SilentlyContinue).TimeCreated'],
                    capture_output=True, text=True, timeout=5,
                    creationflags=CREATE_NO_WINDOW
                )
                return result.stdout.strip()
            except Exception:
                return ""
        
        last_ts = get_notif_count()
        
        while not is_stopped():
            if sleep_check(3.0): break
            
            current_ts = get_notif_count()
            if current_ts and current_ts != last_ts:
                last_ts = current_ts
                # Triple-beep flash pattern for notification!
                flash_interrupt(kb, [
                    (2, 0.08), (0, 0.06),
                    (2, 0.08), (0, 0.06),
                    (2, 0.08), (0, 0.1)
                ])
                
    except Exception as e:
        print(f"[WARN] Notif monitor error: {e}")

def load_config():
    import json, os
    try:
        cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json')
        with open(cfg_path, 'r') as f: return json.load(f)
    except Exception:
        return {}
        
def main(from_ui=False):
    global global_kb

    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', type=str, default='breathing')
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--morse-text', type=str, default='SOS')

    if from_ui:
        args, _ = parser.parse_known_args()
    else:
        args = parser.parse_args()

    if args.list:
        print("\nAvailable Effects:")
        for key, (name, _) in EFFECTS.items():
            print(f"  {key:15s}  {name}")
        return

    mode = args.mode.lower()
    if mode not in EFFECTS:
        print(f"[ERROR] Unknown mode: '{mode}'")
        sys.exit(1)

    kb = LenovoWhiteKeyboardWMI()
    global_kb = kb
    
    # Start Background monitors
    cfg = load_config()
    if cfg.get('monitor_usb', False):
        threading.Thread(target=monitor_device_connect, args=(kb,), daemon=True).start()
    if cfg.get('monitor_reminder', False):
        threading.Thread(target=monitor_reminder, args=(kb, 60), daemon=True).start()
    if cfg.get('monitor_notif', False):
        threading.Thread(target=monitor_notif, args=(kb,), daemon=True).start()
        
    effect_name, effect_fn = EFFECTS[mode]
    print(f"\n{'='*50}\n  {effect_name}\n{'='*50}\n")

    try:
        if mode == 'morse':
            effect_morse(kb, args.morse_text)
        else:
            effect_fn(kb)
    except KeyboardInterrupt:
        print("\n[STOPPED]")
    finally:
        cleanup_lights()

if __name__ == '__main__':
    main()
