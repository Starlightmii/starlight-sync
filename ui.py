"""
Lenovo LOQ White Keyboard Effects - System Tray UI
===================================================
A minimal Tkinter + pystray GUI that lives in your system tray.
Lets you select and apply lighting effects, with global hotkey to cycle modes.

Usage:
    python ui.py

Run as Administrator!
"""

import tkinter as tk
from tkinter import ttk
import sys
import multiprocessing
import threading
import os
import time
import json
import ctypes
import keyboard_effects

# Auto-elevation logic removed because it broke the Virtual Environment PATH.
# We now rely on start.bat or PyInstaller's --uac-admin manifest to handle elevation nicely.

# Removed stdout wrapper for multiprocessing stability

# ─── Configuration ────────────────────────────────────────────────────────────

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json')

DEFAULT_CONFIG = {
    "default_mode": "breathing",
    "startup_minimized": False,
    "hotkey": "ctrl+shift+k",
}

MODES = [
    'breathing', 'stepped', 'breathe_sw', 'wave_ltr', 'wave_rtl', 'wave_sw',
    'type', 'music', 'music_zones', 'cpu', 'heartbeat',
    'lightning', 'candle', 'pomodoro', 'morse', 'strobe', 'ripple', 
    'pulse', 'fireflies', 'siren', 'glitch', 'raindrop', 'throb', 'off'
]

MODE_LABELS = {
    'breathing':   '🌬️  Breathing (HW)',
    'stepped':     '📶 Stepped Breathe',
    'breathe_sw':  '🌬️  Breathing (SW)',
    'wave_ltr':    '🌊 Wave L→R (HW)',
    'wave_rtl':    '🌊 Wave R→L (HW)',
    'wave_sw':     '🌊 Wave (SW)',
    'type':        '⌨️  Typing Reactive',
    'music':       '🎵 Music Sync',
    'music_zones': '🎵 Music Zones',
    'cpu':         '💾 CPU Monitor',
    'heartbeat':   '💗 Heartbeat',
    'lightning':   '⛈️  Lightning',
    'candle':      '🔥 Candle Flicker',
    'pomodoro':    '🍅 Pomodoro',
    'morse':       '💻 Morse Code',
    'strobe':      '🪩 Strobe',
    'ripple':      '💫 Ripple',
    'pulse':       '📡 Single Pulse',
    'fireflies':   '✨ Fireflies',
    'siren':       '🚨 Police Siren',
    'glitch':      '👾 Cyber Glitch',
    'raindrop':    '💧 Raindrop',
    'throb':       '⚙️  Processing Throb',
    'off':         '🌑 Off',
}


# ─── Helpers ──────────────────────────────────────────────────────────────────

def load_config():
    try:
        with open(CONFIG_PATH, 'r') as f:
            cfg = json.load(f)
            return {**DEFAULT_CONFIG, **cfg}
    except Exception:
        return DEFAULT_CONFIG.copy()


def save_config(cfg):
    try:
        with open(CONFIG_PATH, 'w') as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


# ─── Process Management ──────────────────────────────────────────────────────

current_process = None
stop_event_global = None


def run_mode(mode_name, stop_evt):
    """Run a keyboard effect in a separate process."""
    import keyboard_effects
    keyboard_effects.stop_event = stop_evt
    sys.argv = ['keyboard_effects.py', '--mode', mode_name]
    try:
        keyboard_effects.main(from_ui=True)
    except Exception as e:
        print(f"Error running mode {mode_name}: {e}")


def apply_mode(mode):
    """Apply a lighting mode, stopping any running mode first."""
    global current_process, stop_event_global

    # Stop previous
    if stop_event_global is not None:
        stop_event_global.set()

    if current_process and current_process.is_alive():
        current_process.join(timeout=2.0)
        if current_process.is_alive():
            current_process.terminate()
            current_process.join()

    stop_event_global = multiprocessing.Event()

    if mode != "off":
        current_process = multiprocessing.Process(
            target=run_mode, args=(mode, stop_event_global)
        )
        current_process.start()
    else:
        # Quick process to send off command
        p = multiprocessing.Process(
            target=run_mode, args=("off", stop_event_global)
        )
        p.start()
        p.join(timeout=3.0)


# ─── System Tray ──────────────────────────────────────────────────────────────

def create_tray_image():
    """Create a simple icon for the system tray."""
    try:
        from PIL import Image, ImageDraw
        img = Image.new('RGBA', (64, 64), color=(20, 20, 30, 255))
        d = ImageDraw.Draw(img)
        # Draw a glowing "K" for keyboard
        d.rounded_rectangle([8, 8, 56, 56], radius=8, fill=(30, 30, 50, 255),
                            outline=(100, 150, 255, 255), width=2)
        # Inner glow dots representing keys
        for row in range(3):
            for col in range(4):
                x = 16 + col * 10
                y = 18 + row * 10
                d.rectangle([x, y, x + 6, y + 6], fill=(150, 200, 255, 255))
        return img
    except ImportError:
        return None


# ─── Main App ─────────────────────────────────────────────────────────────────

class KeyboardEffectsApp:
    def __init__(self, root):
        self.config = load_config()
        self.root = root
        self.root.title("Starlight Syncs")
        self.root.geometry("460x440")
        self.root.resizable(False, False)

        # Set custom app icon (works in dev + PyInstaller)
        try:
            import sys as _sys
            search_dirs = [
                os.path.dirname(os.path.abspath(__file__)),
                getattr(_sys, '_MEIPASS', ''),
                os.path.dirname(_sys.executable),
                os.getcwd(),
            ]
            for d in search_dirs:
                candidate = os.path.join(d, 'app_icon.ico')
                if d and os.path.exists(candidate):
                    self.root.iconbitmap(default=candidate)
                    break
        except Exception:
            pass

        # Catppuccin Mocha Dark theme
        BG = '#1e1e2e'
        FG = '#cdd6f4'
        ACCENT = '#cba6f7' # Mauve
        BTN = '#313244'
        BTN_ACTIVE = '#45475a'

        self.root.configure(bg=BG)
        # Entry Animation
        self.root.attributes("-alpha", 0.0)
        self._fade_in()
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('.', background=BG, foreground=FG, font=('Segoe UI', 10))
        style.configure('TFrame', background=BG)
        style.configure('TLabelframe', background=BG, foreground=ACCENT, bordercolor=BTN)
        style.configure('TLabelframe.Label', background=BG, foreground=ACCENT, font=('Segoe UI', 10, 'bold'))
        style.configure('TLabel', background=BG, foreground=FG, font=('Segoe UI', 10))
        style.configure('Header.TLabel', background=BG, foreground=ACCENT, font=('Segoe UI', 18, 'bold'))
        style.configure('Status.TLabel', background=BG, foreground='#a6e3a1', font=('Segoe UI', 10, 'italic'))
        style.configure('Developer.TLabel', background=BG, foreground='#6c7086', font=('Segoe UI', 9, 'italic'))
        style.configure('DevGlow.TLabel', background=BG, foreground='#cba6f7', font=('Segoe UI', 9, 'italic'))
        
        # Rounded-looking flat buttons
        style.configure('TButton', font=('Segoe UI', 10, 'bold'), background=BTN, foreground=FG, borderwidth=0, padding=8)
        style.map('TButton', background=[('active', BTN_ACTIVE), ('pressed', ACCENT)])
        
        # Combobox
        style.configure('TCombobox', fieldbackground=BTN, background=BTN, foreground=FG, bordercolor=BTN, arrowcolor=ACCENT)
        style.map('TCombobox', fieldbackground=[('readonly', BTN)], selectbackground=[('readonly', BTN_ACTIVE)])
        
        # Checkbuttons
        style.configure('TCheckbutton', background=BG, foreground=FG, font=('Segoe UI', 10))
        style.map('TCheckbutton', background=[('active', BG)], indicatorcolor=[('selected', ACCENT), ('!selected', BTN)])

        self.mode_var = tk.StringVar(value=self.config.get('default_mode', 'breathing'))
        self.current_mode = None
        self.icon = None

        self._build_ui()
        self._setup_hotkey()
        self._setup_cleanup()

        # Auto-start default mode
        self.root.after(500, self._auto_start)

    def _fade_in(self, alpha=0.0):
        """Intro animation: incremental opacity fade-in."""
        if alpha < 1.0:
            alpha += 0.05
            self.root.attributes("-alpha", alpha)
            self.root.after(15, self._fade_in, alpha)

    def _animate_dev_glow(self):
        """Pulse the developer label color in a breathing pattern."""
        try:
            color = self._dev_glow_colors[self._dev_glow_idx % len(self._dev_glow_colors)]
            self.dev_label.configure(fg=color)
            self._dev_glow_idx += 1
            self.root.after(150, self._animate_dev_glow)
        except Exception:
            pass

    def _build_ui(self):
        # Animated developer watermark at center bottom
        self.dev_label = tk.Label(
            self.root, text="✦ Developed by starlightmii ✦",
            font=('Segoe UI', 9, 'italic'),
            bg='#1e1e2e', fg='#6c7086'
        )
        self.dev_label.pack(side='bottom', pady=4)
        self._dev_glow_colors = [
            '#45475a', '#585b70', '#6c7086', '#7f849c', '#9399b2',
            '#a6adc8', '#b4befe', '#cba6f7', '#b4befe', '#a6adc8',
            '#9399b2', '#7f849c', '#6c7086', '#585b70'
        ]
        self._dev_glow_idx = 0
        self._animate_dev_glow()

        main = ttk.Frame(self.root, padding="20")
        main.pack(fill=tk.BOTH, expand=True)

        # Header
        header = ttk.Label(main, text="✦ Starlight Syncs ✦", style='Header.TLabel')
        header.pack(pady=(0, 20))

        # Mode selection
        mode_frame = ttk.Frame(main)
        mode_frame.pack(fill=tk.X, pady=10)

        ttk.Label(mode_frame, text="Active Effect:").pack(side=tk.LEFT, padx=(0, 15))

        display_values = [MODE_LABELS.get(m, m) for m in MODES]
        self.dropdown = ttk.Combobox(mode_frame, textvariable=self.mode_var,
                                     values=MODES, state="readonly", width=22)
        self.dropdown.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Buttons
        btn_frame = ttk.Frame(main)
        btn_frame.pack(pady=20)

        self.apply_btn = ttk.Button(btn_frame, text="▶️ Apply", command=self.on_apply, width=12)
        self.apply_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(btn_frame, text="⏹ Stop", command=self.on_stop, width=12)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.tray_btn = ttk.Button(btn_frame, text="📥 To Tray", command=self.hide_window, width=12)
        self.tray_btn.pack(side=tk.LEFT, padx=5)

        # Status
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(main, textvariable=self.status_var, style='Status.TLabel')
        status_label.pack(pady=(5, 10))

        # Background Monitors
        monitor_frame = ttk.LabelFrame(main, text=" Background Modifiers ", padding="10")
        monitor_frame.pack(fill=tk.X, pady=10)
        
        self.var_usb = tk.BooleanVar(value=self.config.get('monitor_usb', False))
        self.var_remind = tk.BooleanVar(value=self.config.get('monitor_reminder', False))
        self.var_notif = tk.BooleanVar(value=self.config.get('monitor_notif', False))
        
        ttk.Checkbutton(monitor_frame, text="Flash on USB Connect/Disconnect", variable=self.var_usb, 
                        command=self.on_monitor_toggle).grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Checkbutton(monitor_frame, text="Flash Hourly Reminder", variable=self.var_remind, 
                        command=self.on_monitor_toggle).grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Checkbutton(monitor_frame, text="Flash on Notification", variable=self.var_notif, 
                        command=self.on_monitor_toggle).grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)

        # Hotkey info & Dev
        bottom_frame = ttk.Frame(main)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(15, 0))

        hotkey = str(self.config.get('hotkey', 'ctrl+shift+k'))
        info = ttk.Label(bottom_frame, text=f"Hotkey: {hotkey.upper()}", style='Developer.TLabel')
        info.pack(side=tk.LEFT)

        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)

    def on_monitor_toggle(self):
        self.config.update({
            'monitor_usb': self.var_usb.get(),
            'monitor_reminder': self.var_remind.get(),
            'monitor_notif': self.var_notif.get()
        })
        save_config(self.config)
        # Restart the current effect to seamlessly inject the new background toggles
        if self.current_mode:
            self.on_apply()

    def _auto_start(self):
        default = self.config.get('default_mode', 'breathing')
        self.mode_var.set(default)
        self.on_apply()

    def _setup_hotkey(self):
        try:
            import keyboard as kb_module
            hotkey = self.config.get('hotkey', 'ctrl+shift+k')
            kb_module.add_hotkey(hotkey, self._cycle_mode)
        except Exception as e:
            print(f"[WARN] Could not register global hotkey: {e}")

    def _cycle_mode(self):
        """Cycle to next mode via hotkey."""
        current = self.mode_var.get()
        try:
            idx = MODES.index(current)
        except ValueError:
            idx = 0
        next_idx = (idx + 1) % len(MODES)
        self.mode_var.set(MODES[next_idx])
        self.root.after(0, self.on_apply)

    def _setup_cleanup(self):
        """Ensure cleanup on exit."""
        if os.name == 'nt':
            import ctypes

            if hasattr(ctypes, 'windll') and hasattr(ctypes, 'WINFUNCTYPE'):
                HandlerRoutine = getattr(ctypes, 'WINFUNCTYPE')(ctypes.c_bool, ctypes.c_uint)
                def console_ctrl_handler(ctrl_type):
                    if ctrl_type in (0, 1, 2, 5, 6): # CTRL_C_EVENT, CTRL_BREAK_EVENT, CTRL_CLOSE_EVENT, CTRL_SHUTDOWN_EVENT, CTRL_LOGOFF_EVENT
                        self._cleanup()
                        return True
                    return False
                self._ctrl_handler = HandlerRoutine(console_ctrl_handler)
                getattr(ctypes, 'windll').kernel32.SetConsoleCtrlHandler(self._ctrl_handler, True)

    def _cleanup(self):
        """Stop current mode and turn off lights."""
        global current_process, stop_event_global
        if stop_event_global:
            stop_event_global.set()
        if current_process and current_process.is_alive():
            current_process.join(timeout=2.0)
            if current_process.is_alive():
                current_process.terminate()
        apply_mode("off")

    def on_apply(self):
        mode = self.mode_var.get()
        self.current_mode = str(mode)
        label = MODE_LABELS.get(mode, mode)
        self.status_var.set(f"Applying {label}...")
        self.root.update_idletasks()

        # Save as default
        self.config.update({'default_mode': self.current_mode})
        save_config(self.config)

        # Apply in background thread to not block UI
        threading.Thread(target=apply_mode, args=(mode,), daemon=True).start()

    def on_stop(self):
        self._cleanup()
        self.status_var.set("Stopped")
        self.current_mode = None

    def hide_window(self):
        self.root.withdraw()
        self._show_tray()

    def _show_tray(self):
        try:
            import pystray
            img = create_tray_image()
            if img is None:
                from PIL import Image
                img = Image.new('RGBA', (64, 64), (100, 150, 255, 255))

            def on_show(icon, item):
                icon.stop()
                self.root.after(0, self.root.deiconify)

            def on_quit(icon, item):
                icon.stop()
                self._cleanup()
                self.root.after(0, self.root.destroy)

            # Build mode menu items
            def make_mode_action(m):
                def action(icon, item):
                    self.mode_var.set(m)
                    self.root.after(0, self.on_apply)
                return action

            mode_items = [
                pystray.MenuItem(MODE_LABELS.get(m, m), make_mode_action(m))
                for m in MODES[:8]  # First 8 modes in tray menu
            ]

            menu = pystray.Menu(
                *mode_items,
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Show Window", on_show, default=True),
                pystray.MenuItem("Quit", on_quit),
            )

            self.icon = pystray.Icon("kb_effects", img, "Keyboard Effects", menu)
            threading.Thread(target=self.icon.run, daemon=True).start()

        except ImportError:
            # No pystray, just minimize
            self.root.iconify()

    def on_closing(self):
        self._cleanup()
        self.root.destroy()


def main():
    multiprocessing.freeze_support()
    root = tk.Tk()
    app = KeyboardEffectsApp(root)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        app._cleanup()
    finally:
        app._cleanup()


if __name__ == '__main__':
    main()
