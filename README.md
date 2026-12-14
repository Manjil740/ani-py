# Neon ASCII Heart

## Overview

Glowing pink and purple characters spell **I LOVE YOU** over faint falling code, then swirl into a 3D heart. The heart turns, pulses at 72 BPM and sends a wave of light through a pink, purple and cyan gradient. Each beat launches ASCII sparks that fall and fade. Love notes in 12 languages type out, then float upward. The animation targets 60 FPS and runs until you close it. The beat is simulated, so playback is silent.

## Prerequisites

- Python 3.8 or newer with pip. Python 3.12 is a tested choice.
- A graphical desktop. The animation runs best on Windows, Linux or macOS.
- NumPy and Pygame, installed below. No additional assets are required.

## Installation

Save `heart.py` in a folder. On Windows, open that folder in File Explorer, type `cmd` in the address bar and press **Enter**. In Command Prompt, run each line in order.

```bat
python --version
python -m venv venv
venv\Scripts\activate
pip install numpy pygame
```

After activation, the prompt should start with `(venv)`. If you use PowerShell, replace the activation line with the following command.

```powershell
.\venv\Scripts\Activate.ps1
```

## How to Run

In the same terminal, run

```bat
python heart.py
```

When you open a new Command Prompt in the project folder, run `venv\Scripts\activate` again before launching.

**PyCharm** users can open the project folder, select `venv\Scripts\python.exe` as the project interpreter in **Settings > Python Interpreter**, then right-click `heart.py` and choose **Run 'heart'**.

## Font / Display Notes

ASCII art needs a monospaced font so each character occupies the same width. The script tries Consolas first. If the letters look squished, set `FONT` near the top of `heart.py` to an installed font such as `"Courier New"`, `"Fira Code"` or `"Consolas"`. Save and restart the script.

The animation uses a 1280 × 720 canvas. Resize the window to fit your screen. Black bars preserve the proportions.

## Controls

| Key | Action |
| --- | --- |
| Space | Pause or resume |
| R | Restart from the title, even while paused |
| Esc | Quit |

## Troubleshooting

**`ModuleNotFoundError`** — Activate the virtual environment and reinstall the libraries using the same Python interpreter that runs the script.

```bat
python -m pip install --force-reinstall numpy pygame
```

**Low FPS** — Change `GRID_ROWS = 42` to `GRID_ROWS = 32` and restart. This reduces the number of characters drawn each frame.

**Window won't open or Pygame reports a display error** — Run the script from a local desktop session with a display available. Update Pygame and try again.

```bat
python -m pip install --upgrade pygame
python heart.py
```

**Misaligned characters** — Switch `FONT` to an installed monospaced font and restart.

## Customization

Edit the constants near the top of `heart.py`, save the file and relaunch.

| Constant | What it changes |
| --- | --- |
| `BPM` | Beats per minute. Try `90` for a faster pulse. |
| `COLORS` | Gradient stops as RGB triples, each channel from 0 to 255. |
| `HEART_SIZE` | Heart scale in pixels. Try `220` for more space around it. |
| `ROTATION_SPEED` | Speed of the pitch and yaw. Set to `0` to stop rotation. |
| `PHRASES` | Messages in display order. Keep them short and use plain ASCII for consistent spacing. |
| `GRID_ROWS` | Detail level of the title and heart. Lower values draw fewer, larger characters. |
