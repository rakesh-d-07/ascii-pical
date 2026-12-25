import sys
from pathlib import Path

import cv2
import numpy as np
import pygame

# Settings
FOLDER = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "images"
ASCII_CHARS = " .:-=+*#%@"   # dark -> bright
CELL_W, CELL_H = 4, 6        # character size in pixels (3, 5 = even finer)
FLY_TIME = 3.0               # first image: seconds to spiral into place
HOLD_TIME = 4.0              # seconds each finished image stays
FADE_TIME = 0.8              # seconds to disappear / appear
TURNS = 1.5                  # rotations made on the way
STAGGER = 0.35               # 0 = all move together, 0.6 = strong spiral trail
SHARPEN = 0.8                # edge detail for faces (0 = off)
LEVELS = 32                  # grey shades per character
GLOW = 0.6                   # tone behind each character; 0 = characters only
EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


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


def load_characters(path, screen_w, screen_h):
    """Turn an image into characters: final x, y, glyph and grey shade."""
    img = cv2.imread(str(path))
    if img is None:
        return None
    h, w = img.shape[:2]
    scale = min(screen_w / w, screen_h / h)
    cols = max(1, int(w * scale / CELL_W))
    rows = max(1, int(h * scale / CELL_H))

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(gray, (cols, rows), interpolation=cv2.INTER_AREA)
    small = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8)).apply(small)
    blur = cv2.GaussianBlur(small, (0, 0), 1.0)
    small = cv2.addWeighted(small, 1 + SHARPEN, blur, -SHARPEN, 0)

    # Dark areas get light characters, but never so light that they vanish
    index = np.ceil(small / 255 * (len(ASCII_CHARS) - 1)).astype(int)
    shade = small.astype(int) * (LEVELS - 1) // 255

    ys, xs = np.nonzero(shade)   # skip pure black cells
    final_x = (screen_w - cols * CELL_W) // 2 + xs * CELL_W
    final_y = (screen_h - rows * CELL_H) // 2 + ys * CELL_H
    return final_x, final_y, index[ys, xs], shade[ys, xs]


def main():
    files = sorted(p for p in FOLDER.glob("*") if p.suffix.lower() in EXTENSIONS)
    if not files:
        print("No images found in", FOLDER)
        sys.exit(1)

    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("ASCII Slideshow")
    pygame.mouse.set_visible(False)
    screen_w, screen_h = screen.get_size()

    glyphs = make_glyphs()
    clock = pygame.time.Clock()
    screen.fill((0, 0, 0))
    pygame.display.flip()

    slides = []
    for path in files:
        data = load_characters(path, screen_w, screen_h)
        if data is None:
            print("Skipping unreadable file:", path.name)
            continue
        final_x, final_y, chars, shades = data
        images = [glyphs[c][v] for c, v in zip(chars, shades)]
        picture = pygame.Surface((screen_w, screen_h)).convert()
        picture.fill((0, 0, 0))
        picture.blits(list(zip(images, zip(final_x.tolist(), final_y.tolist()))),
                      doreturn=False)
        slides.append((final_x, final_y, images, picture))
    if not slides:
        sys.exit("None of the images could be read.")

    def animate(duration, draw):
        """Run draw(0..1) for the given time. Space skips, Esc quits."""
        start = pygame.time.get_ticks()
        while True:
            skip = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (
                        event.type == pygame.KEYDOWN
                        and event.key == pygame.K_ESCAPE):
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    skip = True
            t = 1 if skip else min(
                (pygame.time.get_ticks() - start) / (duration * 1000), 1)
            draw(t)
            pygame.display.flip()
            clock.tick(60)
            if t >= 1:
                return

    def show(picture, alpha=1.0):
        screen.fill((0, 0, 0))
        picture.set_alpha(int(255 * alpha))
        screen.blit(picture, (0, 0))

    def spiral(final_x, final_y, images):
        """First image only: characters rotate out from the centre."""
        cx, cy = screen_w / 2, screen_h / 2
        dx, dy = final_x - cx, final_y - cy
        radius = np.hypot(dx, dy)
        angle = np.arctan2(dy, dx)
        rng = np.random.default_rng()
        delay = (0.8 * radius / max(radius.max(), 1)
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

    current = 0
    while True:
        final_x, final_y, images, picture = slides[current]
        if current == 0:
            spiral(final_x, final_y, images)
        else:
            animate(FADE_TIME, lambda t: show(picture, t))          # appear
        animate(HOLD_TIME, lambda t: show(picture))
        animate(FADE_TIME, lambda t: show(picture, 1 - t))          # disappear
        current = (current + 1) % len(slides)


if __name__ == "__main__":
    main()