
import cv2
import pygame
import numpy as np
import sys

# Settings
IMAGE_PATH = "main.jpg"
COLS = 140
ASCII_CHARS = " .:-=+*#%@"

# Initialize pygame
pygame.init()

# Load font
font = pygame.font.SysFont("Courier New", 10, bold=True)
CELL_W = font.size("A")[0]
CELL_H = font.get_linesize()

# Load image
frame = cv2.imread(IMAGE_PATH)

if frame is None:
    print("Error: Cannot open image!")
    pygame.quit()
    sys.exit()

# Get image dimensions
h, w = frame.shape[:2]

# Calculate ASCII rows
ROWS = int(COLS * h / w * CELL_W / CELL_H)

# Convert image to grayscale
gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

# Resize image
small = cv2.resize(gray, (COLS, ROWS))

# Normalize brightness
small = cv2.normalize(
    small, None, 0, 255, cv2.NORM_MINMAX
)

# Create fullscreen window
screen = pygame.display.set_mode(
    (0, 0), pygame.FULLSCREEN
)

pygame.display.set_caption("ASCII Image Viewer")

screen_w, screen_h = screen.get_size()

# Calculate centered position
image_w = COLS * CELL_W
image_h = ROWS * CELL_H

offset_x = (screen_w - image_w) // 2
offset_y = (screen_h - image_h) // 2

num_chars = len(ASCII_CHARS) - 1

# Display ASCII image
screen.fill((0, 0, 0))

for y in range(ROWS):
    for x in range(COLS):

        brightness = small[y, x]

        index = int(brightness / 255 * num_chars)

        char = ASCII_CHARS[index]

        if char != " ":
            text = font.render(
                char, True, (255, 255, 255)
            )

            screen.blit(
                text,
                (
                    offset_x + x * CELL_W,
                    offset_y + y * CELL_H
                )
            )

pygame.display.flip()

# Keep window open
running = True

while running:
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

pygame.quit()
sys.exit()
