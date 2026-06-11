# Contributing to Starlight Syncs

Thanks for your interest! This is a small hobby project but contributions are welcome.

## Getting Started

1. **Fork** the repo and clone your fork
2. Create a virtual environment and install dependencies:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Run from source (as Administrator):
   ```powershell
   python ui.py
   ```

## Adding a New Effect

1. Open [`keyboard_effects.py`](keyboard_effects.py)
2. Write your effect function — signature: `def effect_myname(kb): ...`
   - Use `kb.set_state(brightness, mode)` where `brightness` ∈ {0, 1, 2} and `mode` ∈ {1=static, 3=hw-breathe}
   - Use `sleep_check(seconds)` instead of `time.sleep()` so the stop signal is respected
   - Return immediately when `is_stopped()` is True
3. Register it in the `EFFECTS` dict at the bottom of the file
4. Add a label for it in `MODE_LABELS` in [`ui.py`](ui.py)
5. Add it to the `MODES` list in [`ui.py`](ui.py)

### Effect Template

```python
def effect_myname(kb):
    """One-line description of what this does."""
    print("[Effect] My Effect Name - Press Ctrl+C to stop")
    while not is_stopped():
        kb.set_state(2, 1)        # Max brightness
        if sleep_check(0.5): return
        kb.set_state(0, 1)        # Off
        if sleep_check(1.0): return
```

## Code Style

- Follow the existing style — no external formatters required
- Keep effect functions short and self-contained
- Comment timing magic numbers (e.g. `# 120ms — lub duration`)

## Reporting Bugs

Open a GitHub Issue with:
- Your Lenovo model number
- Windows version
- The exact error message / behavior
- Output from running `python keyboard_effects.py --mode breathing` in a terminal

## Pull Requests

- Keep PRs focused — one effect or one fix per PR
- Update `CHANGELOG.md` under `[Unreleased]`
- Test on actual hardware if possible
