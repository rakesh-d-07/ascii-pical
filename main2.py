import sys
from pathlib import Path

import cv2
import numpy as np
import pygame

# Settings
FOLDER = Path(__file__).parent / "images"   # used when no file is given
ASCII_CHARS = " .:-=+*#%@"   # dark -> bright
CELL_W, CELL_H = 4, 6        # character size in pixels (3, 5 = even finer)
FLY_TIME = 3.0               # seconds to spiral into place
GRAY_HOLD = 2.0              # delay before colour starts to appear
COLOR_FADE = 2.5             # seconds for gray -> colour
COLOR_HOLD = 2.0             # seconds the coloured characters stay
PHOTO_FADE = 2.0             # seconds for characters -> original image
TURNS = 1.5                  # rotations made on the way
STAGGER = 0.35               # 0 = all move together, 0.6 = strong spiral trail
SHARPEN = 0.8                # edge detail for faces (0 = off)
LEVELS = 32                  # grey shades per character
GLOW = 0.6                   # tone behind each character; 0 = characters only
COLOR_BOOST = 1.2            # colour strength (1 = natural)
EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def find_image():
    """The file given on the command line, else the first one in the folder."""
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FOLDER
    if path.is_file():
        return path
    files = sorted(p for p in path.glob("*") if p.suffix.lower() in EXTENSIONS)
    if not files:
        sys.exit(f"No image found: {path}")
    return files[0]


def make_glyphs():
    """Tiny characters in several grey shades: glyphs[char][shade]."""
    font = pygame.font.SysFont("Courier New", 32, bold=True)
    size = (font.size("A")[0], font.get_linesize())
    glyphs = []
    for char in ASCII_CHARS:
        big = pygame.Surface(size).convert()
        big.blit(font.render(char, True, (255, 255, 255)), (0, 0))
        small = pygame.transform.smoothscale(big, (CELL_W, CELL_H))
        # Brighten: shrunken characters would otherwise look faint
        pixels = pygame.surfarray.array3d(small).astype(float)
        if pixels.max() > 0:
            pixels *= 255 / pixels.max()
        mask = np.clip(pixels / 255, 0, 1)
        shades = []
        for level in range(LEVELS):
            # Character on a softer background of the same grey
            tone = 255 * (GLOW + (1 - GLOW) * mask) * level / (LEVELS - 1)
            shade = pygame.surfarray.make_surface(tone.astype(np.uint8)).convert()
            shades.append(shade)
        glyphs.append(shades)
    return glyphs


def to_surface(bgr):
    """OpenCV image (BGR) -> pygame surface."""
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return pygame.surfarray.make_surface(rgb.swapaxes(0, 1)).convert()


def load_image(path, screen_w, screen_h):
    """Read the image and work out the character grid and its position."""
    img = cv2.imread(str(path))
    if img is None:
        sys.exit(f"Could not read image: {path}")
    h, w = img.shape[:2]
    scale = min(screen_w / w, screen_h / h)
    cols = max(1, int(w * scale / CELL_W))
    rows = max(1, int(h * scale / CELL_H))
    size = (cols * CELL_W, rows * CELL_H)
    offset = ((screen_w - size[0]) // 2, (screen_h - size[1]) // 2)
    return img, cols, rows, size, offset


def make_characters(img, cols, rows, offset):
    """Turn the image into characters: final x, y, glyph and grey shade."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(gray, (cols, rows), interpolation=cv2.INTER_AREA)
    small = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8)).apply(small)
    blur = cv2.GaussianBlur(small, (0, 0), 1.0)
    small = cv2.addWeighted(small, 1 + SHARPEN, blur, -SHARPEN, 0)

    # Dark areas get light characters, but never so light that they vanish
    index = np.ceil(small / 255 * (len(ASCII_CHARS) - 1)).astype(int)
    shade = small.astype(int) * (LEVELS - 1) // 255

    ys, xs = np.nonzero(shade)   # skip pure black cells
    final_x = offset[0] + xs * CELL_W
    final_y = offset[1] + ys * CELL_H
    return final_x, final_y, index[ys, xs], shade[ys, xs]


def colorize(gray_picture, img, cols, rows, size, offset):
    """Tint the grey character picture with the colours of the image."""
    small = cv2.resize(img, (cols, rows), interpolation=cv2.INTER_AREA)
    lum = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
    # Colour relative to its own brightness, so the characters stay as bright
    tint = small[:, :, ::-1] / np.maximum(lum, 1)[:, :, None]   # RGB order
    tint = np.clip(1 + (tint - 1) * COLOR_BOOST, 0, 3).astype(np.float32)
    tint = cv2.resize(tint, size, interpolation=cv2.INTER_NEAREST)

    picture = gray_picture.copy()
    pixels = pygame.surfarray.pixels3d(picture)   # indexed [x, y]
    area = pixels[offset[0]:offset[0] + size[0], offset[1]:offset[1] + size[1]]
    area[:] = np.clip(area * tint.swapaxes(0, 1), 0, 255).astype(np.uint8)
    del area, pixels                              # unlock the surface
    return picture


def main():
    path = find_image()

    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("ASCII Reveal")
    pygame.mouse.set_visible(False)
    screen_w, screen_h = screen.get_size()
    clock = pygame.time.Clock()
    screen.fill((0, 0, 0))
    pygame.display.flip()

    img, cols, rows, size, offset = load_image(path, screen_w, screen_h)
    glyphs = make_glyphs()
    final_x, final_y, chars, shades = make_characters(img, cols, rows, offset)
    images = [glyphs[c][v] for c, v in zip(chars, shades)]

    # Stage 1: grey characters
    gray_picture = pygame.Surface((screen_w, screen_h)).convert()
    gray_picture.fill((0, 0, 0))
    gray_picture.blits(list(zip(images, zip(final_x.tolist(), final_y.tolist()))),
                       doreturn=False)
    # Stage 2: coloured characters
    color_picture = colorize(gray_picture, img, cols, rows, size, offset)
    # Stage 3: original image, same size and place so nothing jumps
    photo = gray_picture.copy()
    photo.fill((0, 0, 0))
    interpolation = cv2.INTER_AREA if size[0] < img.shape[1] else cv2.INTER_CUBIC
    photo.blit(to_surface(cv2.resize(img, size, interpolation=interpolation)),
               offset)

    def check_events():
        """Return True if Space was pressed. Esc quits."""
        skip = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN
                    and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                skip = True
        return skip

    def animate(duration, draw):
        """Run draw(0..1) for the given time. Space skips."""
        start = pygame.time.get_ticks()
        while True:
            t = 1 if check_events() else min(
                (pygame.time.get_ticks() - start) / max(duration * 1000, 1), 1)
            draw(t)
            pygame.display.flip()
            clock.tick(60)
            if t >= 1:
                return

    def crossfade(old, new, progress):
        ease = progress * progress * (3 - 2 * progress)
        new.set_alpha(int(255 * ease))
        screen.blit(old, (0, 0))
        screen.blit(new, (0, 0))

    def spiral():
        """Grey characters rotate out from the centre."""
        cx, cy = screen_w / 2, screen_h / 2
        dx, dy = final_x - cx, final_y - cy
        radius = np.hypot(dx, dy)
        angle = np.arctan2(dy, dx)
        rng = np.random.default_rng()
        delay = (0.8 * radius / max(radius.max(initial=0), 1)
                 + 0.2 * rng.random(len(radius))) * STAGGER

        def draw(progress):
            t = np.clip((progress - delay) / (1 - STAGGER), 0, 1)
            ease = t * t * (3 - 2 * t)
            a = angle + (1 - ease) * TURNS * 2 * np.pi
            x = np.rint(cx + radius * ease * np.cos(a)).astype(int)
            y = np.rint(cy + radius * ease * np.sin(a)).astype(int)
            screen.fill((0, 0, 0))
            screen.blits(list(zip(images, zip(x.tolist(), y.tolist()))),
                         doreturn=False)

        animate(FLY_TIME, draw)

    spiral()
    animate(GRAY_HOLD, lambda t: screen.blit(gray_picture, (0, 0)))
    animate(COLOR_FADE, lambda t: crossfade(gray_picture, color_picture, t))
    color_picture.set_alpha(None)
    animate(COLOR_HOLD, lambda t: screen.blit(color_picture, (0, 0)))
    animate(PHOTO_FADE, lambda t: crossfade(color_picture, photo, t))

    photo.set_alpha(None)
    while True:                       # original image stays until Esc
        check_events()
        screen.blit(photo, (0, 0))
        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()