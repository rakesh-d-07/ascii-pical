# ASCII Art & Animation Studio (Python)

A collection of Python scripts that turn images and videos into fullscreen or windowed ASCII art using OpenCV, NumPy, and Pygame. It includes static monochrome and color image viewers, ASCII video players, a spiraling ASCII slideshow, and a reveal animation that transitions from ASCII characters into the original photo.

---

## Table of Contents

1. [Project Structure](#project-structure)
2. [Prerequisites](#prerequisites)
3. [Setup & Library Installation (`.venv`)](#setup--library-installation-venv)
4. [How the Code Works](#how-the-code-works)
5. [How to Run Every Script](#how-to-run-every-script)
6. [Keyboard Controls](#keyboard-controls)
7. [File-by-File Purpose (3–4 Lines Each)](#file-by-file-purpose-34-lines-each)
8. [Troubleshooting](#troubleshooting)

---

## Project Structure

```text
Hello/
├── .venv/               # Local Python virtual environment (created during setup)
├── images/
│   └── 1.txt            # Note explaining how to add images for slideshow/reveal scripts
├── colour_eye.py        # Windowed RGB color ASCII video player (uses eye.mp4)
├── eye.mp4              # Sample video file for ASCII video playback
├── eye.py               # Fullscreen white-on-black ASCII video/frame player
├── main.py              # Fullscreen color ASCII image viewer (CLI arg support)
├── main_no_color.py     # Fullscreen black-and-white ASCII image viewer (CLI arg support)
├── main2.py             # Animated spiral ASCII reveal: gray -> color -> original photo
├── transformatin.py     # Continuous fullscreen ASCII image slideshow
├── RADEME.md            # Empty placeholder file (superseded by README.md)
└── README.md            # Project documentation
```

---

## Prerequisites

- **Python 3.10+** (this workspace's `.venv` uses **Python 3.14.4**)
- **`pip`** and **`venv`** module (on Debian/Ubuntu, install `python3-venv` if missing)
- A graphical display environment (required by **Pygame** to open windows/fullscreen)

### Required Python Libraries

| Library | Version in current `.venv` | Used For |
| --- | --- | --- |
| `opencv-python` | `5.1.0.95` | Reading images/videos, resizing, grayscale/HSV conversion, CLAHE contrast enhancement, Gaussian blur |
| `numpy` | `2.5.5` | Fast array math for colors, brightness mapping, sharpening, and spiral animation coordinates |
| `pygame` | `2.6.1` | Rendering ASCII glyphs, managing windows/fullscreen display, timing animations, keyboard events, saving PNGs |

> **Note:** `pillow` (`13.0.0`) is also installed in the existing `.venv`, but none of the current Python scripts import it directly.

---

## Setup & Library Installation (`.venv`)

Always run these commands from the project root folder (`Hello/`).

### 1. Create the Virtual Environment (`.venv`)

**Linux / macOS:**
```bash
python3 -m venv .venv
```

*(If `python3 -m venv .venv` fails on Ubuntu/Debian, install venv first with `sudo apt install python3-venv` and run it again.)*

**Windows (PowerShell):**
```powershell
python -m venv .venv
```

### 2. Activate `.venv`

**Linux / macOS:**
```bash
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

When activated, your terminal prompt will start with `(.venv)`.

### 3. Upgrade `pip` and Install Libraries

```bash
python -m pip install --upgrade pip
pip install opencv-python numpy pygame
```

### 4. Verify the Installation

```bash
python -c "import cv2, numpy, pygame; print('OpenCV:', cv2.__version__); print('NumPy:', numpy.__version__); print('Pygame:', pygame.__version__)"
```

### 5. Deactivate `.venv` (When Finished)

```bash
deactivate
```

### Optional: Save or Recreate Dependencies with `requirements.txt`

To freeze your current environment's packages:
```bash
pip freeze > requirements.txt
```

To install later in a fresh `.venv`:
```bash
pip install -r requirements.txt
```

---

## How the Code Works

Every script follows the same core pipeline to convert pixels into ASCII art, with extra visual stages added in the more advanced scripts.

### 1. Character Ramp (`ASCII_CHARS`)
All scripts map pixel brightness (`0` = black, `255` = white) to the density ramp:
```python
ASCII_CHARS = " .:-=+*#%@"
```
Dark areas map to empty spaces (` `) or light punctuation (`.`, `:`), while bright areas map to dense characters (`#`, `%`, `@`).

### 2. Aspect-Ratio Fitting & Cell Grid
Monospace characters are taller than they are wide. To avoid stretching the image or video:
- Scripts measure each character cell's width (`CELL_W`) and height (`CELL_H`) from the font (or set fixed values `4x6` in `main2.py` and `transformatin.py`).
- The source image/frame is resized with `cv2.resize(..., interpolation=cv2.INTER_AREA)` to `(COLS, ROWS)` cells so each pixel represents one character.
- Fullscreen scripts calculate center offsets (`OX`, `OY`) so the artwork sits centered on a black background.

### 3. Brightness & Contrast Enhancement
Different scripts prepare brightness in different ways:
- **`main_no_color.py`:** Converts BGR to grayscale (`cv2.cvtColor`) and boosts local contrast with **CLAHE** (`cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))`).
- **`main.py`:** Uses the strongest color channel (`img.max(axis=2)`) so vivid reds and blues stay bright instead of dimming out, then applies CLAHE.
- **`eye.py`:** Converts each frame to grayscale and stretches contrast across `0–255` using `cv2.normalize(..., cv2.NORM_MINMAX)`.
- **`colour_eye.py`:** Uses standard grayscale conversion (`BGR2GRAY`) directly for character selection and `BGR2RGB` for color.
- **`main2.py` & `transformatin.py`:** Apply CLAHE (`clipLimit=1.5`) followed by an unsharp-mask edge sharpening pass (`GaussianBlur` + `addWeighted` controlled by `SHARPEN = 0.8`) so facial features and edges stay crisp.

### 4. Color Rendering & Glyph Caching
Rendering thousands of individual text characters every frame can be slow, so the scripts optimize it:
- **`main_no_color.py`:** Pre-renders the 10 white ASCII characters once into `glyphs` and blits them across the screen.
- **`main.py`:** Boosts saturation (`SATURATION = 1.4`) and brightness (`BRIGHTNESS = 1.9`) in HSV space, quantizes colors (`(colors // 16) * 17`) to reduce unique shades, and caches `(char, r, g, b)` surfaces in a dictionary.
- **`main2.py` & `transformatin.py`:** Render large `32pt` Courier New glyphs, downscale them smoothly to `4x6` pixels, brighten their masks, and generate `LEVELS = 32` grayscale shades per character with a subtle background glow (`GLOW = 0.6`).
- **`main2.py` Colorization:** Divides the resized RGB image by its luminance to compute a brightness-preserving color tint, then multiplies it onto the pre-rendered grayscale ASCII surface.

### 5. Animations (`main2.py` & `transformatin.py`)
- **Spiral Entry:** Each character calculates its polar coordinates `(radius, angle)` from the center of the screen. Over `FLY_TIME = 3.0` seconds, characters spiral outward with smoothstep easing (`t * t * (3 - 2 * t)`), `TURNS = 1.5` rotations, and radial + random stagger (`STAGGER = 0.35`).
- **Smooth Crossfades:** `main2.py` sequences five timed stages:
  1. Spiral in grayscale ASCII (`FLY_TIME = 3.0s`)
  2. Hold grayscale ASCII (`GRAY_HOLD = 2.0s`)
  3. Crossfade grayscale ASCII to colored ASCII (`COLOR_FADE = 2.5s`)
  4. Hold colored ASCII (`COLOR_HOLD = 2.0s`)
  5. Crossfade colored ASCII to the original resized photo (`PHOTO_FADE = 2.0s`), then keep it displayed until `Esc`.
- **Slideshow Loop (`transformatin.py`):** Spirals the first image into place, then loops forever through every image in `images/` with fade-in (`0.8s`), hold (`4.0s`), and fade-out (`0.8s`).

### 6. Video Playback (`colour_eye.py` & `eye.py`)
Both scripts open the media source with `cv2.VideoCapture`, read its FPS (falling back to `30` if unavailable), draw each frame character-by-character onto the Pygame surface, and throttle playback with `clock.tick(fps)`.

---

## How to Run Every Script

Make sure `.venv` is activated first (`source .venv/bin/activate` on Linux/macOS or `.venv\Scripts\Activate.ps1` on Windows).

### 1. Prepare Sample Images (for Image/Slideshow Scripts)
Several scripts expect image files that are not included in the repository yet:
- Place one or more images (`.jpg`, `.jpeg`, `.png`, `.bmp`, or `.webp`) inside the `images/` folder (e.g., `images/1.jpg`, `images/2.jpg`, `images/3.jpg`).
- Or pass the path to any image directly on the command line where supported.

### 2. Run Color ASCII Video Player (`colour_eye.py`)
Uses the included `eye.mp4` automatically:
```bash
python colour_eye.py
```

### 3. Run Monochrome ASCII Video Player (`eye.py`)
> **Note:** `eye.py` currently has `VIDEO_PATH = "main.jpg"` hardcoded (and `main.jpg` is not in the folder by default). Either place a `main.jpg` file in the project root or update `VIDEO_PATH` inside `eye.py` (for example, to `"eye.mp4"`).

```bash
python eye.py
```

### 4. Run Color ASCII Image Viewer (`main.py`)
Pass an image path as an argument (if omitted, it looks for `main1.jpg` in the project root):
```bash
# Run with a specific image
python main.py images/1.jpg

# Or run using the default filename (requires main1.jpg)
python main.py
```

### 5. Run Black-and-White ASCII Image Viewer (`main_no_color.py`)
Pass an image path as an argument (if omitted, it looks for `main.jpg` in the project root):
```bash
# Run with a specific image
python main_no_color.py images/1.jpg

# Or run using the default filename (requires main.jpg)
python main_no_color.py
```

### 6. Run Spiral ASCII Reveal Animation (`main2.py`)
Pass a single image file, pass a folder (it picks the first sorted supported image), or omit the argument to use `images/`:
```bash
# Run with the first image in images/
python main2.py

# Run with a specific image file
python main2.py images/1.jpg

# Run with a different folder (picks the first sorted image inside)
python main2.py /path/to/photos
```

### 7. Run ASCII Slideshow (`transformatin.py`)
> **Note:** Use the exact filename spelling `transformatin.py`.

Reads all supported images (`.jpg`, `.jpeg`, `.png`, `.bmp`, `.webp`) in sorted order from `images/`, or from a custom folder passed as an argument:
```bash
# Run using the default images/ folder
python transformatin.py

# Run using a custom image folder
python transformatin.py /path/to/photos
```

### Running Directly Without Activating `.venv`
You can invoke the virtual environment's Python binary directly:
```bash
# Linux / macOS
.venv/bin/python colour_eye.py
.venv/bin/python main.py images/1.jpg

# Windows (PowerShell)
.venv\Scripts\python.exe colour_eye.py
```

---

## Keyboard Controls

| Key | Supported Scripts | Action |
| --- | --- | --- |
| `Esc` (or close window) | All scripts | Quit immediately |
| `S` | `main.py`, `main_no_color.py` | Save the current screen as `ascii_art.png` in the project folder |
| `Space` | `main2.py`, `transformatin.py` | Skip the current animation phase (spiral, hold, or fade) |

---

## File-by-File Purpose (3–4 Lines Each)

### `colour_eye.py`
Opens `eye.mp4` using OpenCV and plays it back in a windowed Pygame display as colored ASCII art.
It resizes every video frame to `110` columns while correcting for character height-to-width aspect ratio.
Grayscale brightness picks each ASCII character from ` .:-=+*#%@`, and the original RGB pixel value colors it.
Playback speed matches the video's FPS (defaulting to `30` if unavailable), and pressing `Esc` exits the player.

### `eye.py`
A fullscreen white-on-black ASCII player built with OpenCV, NumPy, and Pygame.
It reads from `VIDEO_PATH` (currently hardcoded to `"main.jpg"`, though designed for video files via `cv2.VideoCapture`).
Each frame is converted to grayscale, resized to fill the entire screen grid, and contrast-normalized from `0` to `255`.
Characters are drawn in white on a black canvas at the source FPS until the stream ends or `Esc` is pressed.

### `main.py`
Displays any single image as vibrant fullscreen colored ASCII art, accepting the image path via CLI or defaulting to `main1.jpg`.
It extracts brightness from each pixel's strongest RGB channel and applies CLAHE so details in dark and colored regions stay visible.
Colors are boosted in HSV space, quantized for faster glyph caching, and rendered with `Courier New` (configurable via `FONT_SIZE`).
Press `S` to export the rendered screen as `ascii_art.png`, or press `Esc` to close the fullscreen window.

### `main_no_color.py`
Displays a single image as clean fullscreen black-and-white ASCII art, taking a CLI image path or defaulting to `main.jpg`.
It fits the image proportionally onto the screen grid, converts it to grayscale, and enhances local contrast with CLAHE.
Each of the 10 ASCII characters is pre-rendered once in white and reused across the screen for fast rendering.
Press `S` to save the output to `ascii_art.png`, or press `Esc` to quit.

### `main2.py`
Creates a dramatic fullscreen ASCII reveal animation from a CLI image/folder path or the first supported image inside `images/`.
It builds high-detail `4x6` multi-shade glyphs with edge sharpening and glow, then spirals them out from the screen center.
After holding the grayscale ASCII art, it crossfades into a luminance-preserving colored ASCII version and finally into the real photo.
The original photo stays visible until you press `Esc`, and pressing `Space` skips ahead through any animation phase.

### `transformatin.py`
Runs a continuous fullscreen grayscale ASCII slideshow over every supported image found in `images/` or a custom folder argument.
It pre-processes all images into `4x6` sharpened, multi-shade ASCII surfaces with subtle cell glow before starting playback.
The first image spirals into place from the center, and every slide then loops smoothly with configurable fade-in, hold, and fade-out durations.
Press `Space` to skip the current transition or hold phase, and press `Esc` to exit the slideshow.

### `eye.mp4`
A sample video file (~5.3 MB) stored in the project root directory.
It serves as the default input source for `colour_eye.py` so you can test ASCII video playback right away without adding extra media.
It can also be used with `eye.py` if you change `VIDEO_PATH` inside `eye.py` from `"main.jpg"` to `"eye.mp4"`.

### `images/1.txt`
A short instruction note inside the `images/` folder explaining how to populate it with your own pictures.
It recommends naming image files sequentially (such as `1.jpg`, `2.jpg`, `3.jpg`) so they load in a predictable order.
Because `main2.py` and `transformatin.py` sort filenames alphabetically and ignore `.txt` files, this note stays safe inside the folder.

### `RADEME.md`
An empty placeholder file (0 bytes) left in the project directory with a misspelled name.
It contains no code or instructions and is replaced by this properly named `README.md` file.
You can safely delete `RADEME.md` whenever you want to tidy up the workspace.

---

## Troubleshooting

- **`ModuleNotFoundError: No module named 'cv2'` (or `pygame` / `numpy`):**
  Your `.venv` is not activated, or libraries were installed globally. Activate `.venv` and run `pip install opencv-python numpy pygame`.
- **`Error: Cannot open image: main.jpg` / `main1.jpg` / `No image found`:**
  Those default image files are not included in the repository. Add your own images into `images/` or pass a valid file path as a command-line argument (e.g., `python main.py path/to/image.jpg`).
- **`pygame.error: No available video device`:**
  Pygame needs a desktop display session (X11/Wayland on Linux, or Windows/macOS GUI). It will not open a window inside a headless SSH/container session without a display server.
- **Font looks slightly different on Linux:**
  The scripts request `Courier New`. If it is not installed on your system, Pygame automatically falls back to a default monospace font, which works properly but may slightly change grid proportions.
- **Running too slowly on large/high-res screens:**
  Increase `FONT_SIZE` in `main.py`/`main_no_color.py` (e.g., from `5` to `7` or `8`), lower `COLS` in `colour_eye.py` (e.g., from `110` to `80`), or increase `CELL_W, CELL_H` in `main2.py`/`transformatin.py` (e.g., from `4, 6` to `6, 9`).
