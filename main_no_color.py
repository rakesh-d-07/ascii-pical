import sys

import cv2
import pygame

# Settings
IMAGE_PATH = sys.argv[1] if len(sys.argv) > 1 else "main.jpg"
ASCII_CHARS = " .:-=+*#%@"   # dark -> bright
FONT_SIZE = 5                # smaller = more detail (try 4 to 8)

img = cv2.imread(IMAGE_PATH)
if img is None:
    print("Error: Cannot open image:", IMAGE_PATH)
    sys.exit(1)

pygame.init()
font = pygame.font.SysFont("Courier New", FONT_SIZE, bold=True)
CELL_W = font.size("A")[0]
CELL_H = font.get_linesize()

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("ASCII Image")
screen_w, screen_h = screen.get_size()

# Fit the image on screen without stretching it
h, w = img.shape[:2]
scale = min(screen_w / w, screen_h / h)
COLS = max(1, int(w * scale / CELL_W))
ROWS = max(1, int(h * scale / CELL_H))
OX = (screen_w - COLS * CELL_W) // 2
OY = (screen_h - ROWS * CELL_H) // 2

# Grayscale, resize, boost contrast
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
small = cv2.resize(gray, (COLS, ROWS), interpolation=cv2.INTER_AREA)
small = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(small)

# Render each character once, then reuse it
glyphs = [font.render(c, True, (255, 255, 255)) for c in ASCII_CHARS]
num_chars = len(ASCII_CHARS) - 1

screen.fill((0, 0, 0))
for y in range(ROWS):
    for x in range(COLS):
        index = int(small[y, x]) * num_chars // 255
        screen.blit(glyphs[index], (OX + x * CELL_W, OY + y * CELL_H))
pygame.display.flip()

# Keep the image on screen until Esc (S saves it)
clock = pygame.time.Clock()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_s:
                pygame.image.save(screen, "ascii_art.png")
                print("Saved ascii_art.png")
    clock.tick(30)

pygame.quit()
