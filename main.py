import sys

import cv2
import numpy as np
import pygame

# Settings
IMAGE_PATH = sys.argv[1] if len(sys.argv) > 1 else "main1.jpg"
ASCII_CHARS = " .:-=+*#%@"   # dark -> bright
FONT_SIZE = 5                # smaller = more detail (try 4 to 8)
SATURATION = 1.4             # colour strength (1.0 = original, 0 = white)
BRIGHTNESS = 1.9             # lifts colours, since characters look dim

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

# Brightness (strongest channel, so reds and blues do not fade out)
gray = img.max(axis=2)
small = cv2.resize(gray, (COLS, ROWS), interpolation=cv2.INTER_AREA)
small = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(small)

# One colour per character cell, taken from the image
colors = cv2.resize(img, (COLS, ROWS), interpolation=cv2.INTER_AREA)
hsv = cv2.cvtColor(colors, cv2.COLOR_BGR2HSV).astype(np.float32)
hsv[..., 1] = np.clip(hsv[..., 1] * SATURATION, 0, 255)
hsv[..., 2] = np.clip(hsv[..., 2] * BRIGHTNESS, 0, 255)
colors = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
colors = (colors // 16) * 17  # fewer shades, so glyphs can be reused

num_chars = len(ASCII_CHARS) - 1
cache = {}

screen.fill((0, 0, 0))
for y in range(ROWS):
    for x in range(COLS):
        char = ASCII_CHARS[int(small[y, x]) * num_chars // 255]
        if char == " ":
            continue
        key = (char, *colors[y, x].tolist())
        if key not in cache:
            cache[key] = font.render(char, True, key[1:])
        screen.blit(cache[key], (OX + x * CELL_W, OY + y * CELL_H))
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
