# sixther

Lightweight demo for a smooth, cartoon-style firework animation using Python and Pygame.

## Running the animation

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Start the animation:

   ```bash
   python fireworks.py
   ```

For quick headless verification (no window, useful in CI), you can run:

```bash
python fireworks.py --headless --duration=2.5
```

Press `Esc` or close the window to exit.

## Building a standalone executable

If you prefer a single runnable binary (for distribution or to run without Python installed):

1. Install PyInstaller (one-time):

   ```bash
   pip install pyinstaller
   ```

2. Build the executable:

   ```bash
   ./build_executable.sh
   ```

The bundled binary will be placed at `dist/smooth_fireworks` (or `dist/smooth_fireworks.exe` on Windows) and can be run directly.
