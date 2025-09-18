import pygame
import sys

# --- Setup ---
pygame.init()

WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pygame Template")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Control loop
running = True
clock = pygame.time.Clock()  # helps control FPS

# --- Game loop ---
while running:
    # 1. Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:  # window close button
            running = False

    # 2. Update game state
    # (your logic goes here — e.g. moving pieces, checking winner)

    # 3. Draw everything
    screen.fill(WHITE)  # clear background
    # (draw shapes, board, pieces, text here)
    pygame.draw.circle(screen, BLACK, (400, 400), 50)

    # 4. Refresh display
    pygame.display.flip()

    # 5. Control speed (60 frames per second)
    clock.tick(60)

# --- Exit cleanly ---
pygame.quit()
sys.exit()
