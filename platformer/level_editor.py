"""
level_editor.py  –  Simple grid-based level editor
Run:  python level_editor.py [level_number]

Controls:
  Left-click   : place selected tile
  Right-click  : erase (set to 0)
  S            : save CSV
  L            : load CSV
  1-6          : select tile type
  WASD / arrows: scroll the view
  +/-          : zoom (NOT implemented yet, tiles are fixed 32px)
  ESC          : quit

Tile palette:
  1 = SOLID
  2 = PLATFORM (one-way)
  3 = GOAL (finish)
  4 = SPIKE
  9 = SPAWN (only one should exist per level)
  0 = AIR (erase)
"""

import pygame
import sys
import csv
import os

TILE_SIZE  = 32
COLS       = 40
ROWS       = 16
SCREEN_W   = 1280
SCREEN_H   = 720
FPS        = 60

PALETTE_COLORS = {
    0: (30,  30,  50),    # air
    1: (120, 80,  60),    # solid
    2: (80,  140, 80),    # platform
    3: (255, 200, 50),    # goal
    4: (220, 60,  60),    # spike
    9: (100, 200, 255),   # spawn
}

PALETTE_LABELS = {1:"SOLID", 2:"PLATFORM", 3:"GOAL", 4:"SPIKE", 9:"SPAWN", 0:"AIR"}


def load_level(path):
    grid = [[0]*COLS for _ in range(ROWS)]
    if not os.path.exists(path):
        return grid
    with open(path, newline="") as f:
        reader = csv.reader(f)
        for r, row in enumerate(reader):
            if r >= ROWS: break
            for c, cell in enumerate(row):
                if c >= COLS: break
                try:
                    grid[r][c] = int(cell.strip())
                except:
                    pass
    return grid


def save_level(path, grid):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        for row in grid:
            writer.writerow(row)
    print(f"Saved → {path}")


def main():
    level_num = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    path = os.path.join("assets", "maps", f"level_{level_num:02d}.csv")

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption(f"Level Editor  –  level_{level_num:02d}.csv")
    clock  = pygame.time.Clock()
    font   = pygame.font.SysFont("monospace", 18)

    grid     = load_level(path)
    selected = 1   # currently selected tile
    cam_x    = 0   # scroll offset in pixels
    cam_y    = 0

    PANEL_H  = 60  # bottom HUD panel

    running = True
    while running:
        clock.tick(FPS)
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_s:
                    save_level(path, grid)
                if event.key == pygame.K_l:
                    grid = load_level(path)
                if event.key in (pygame.K_1,): selected = 1
                if event.key in (pygame.K_2,): selected = 2
                if event.key in (pygame.K_3,): selected = 3
                if event.key in (pygame.K_4,): selected = 4
                if event.key in (pygame.K_9,): selected = 9
                if event.key in (pygame.K_0,): selected = 0

        # Scroll
        keys = pygame.key.get_pressed()
        speed = 6
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: cam_x += speed
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]: cam_x -= speed
        if keys[pygame.K_DOWN]  or keys[pygame.K_s]: cam_y += speed
        if keys[pygame.K_UP]    or keys[pygame.K_w]: cam_y -= speed
        cam_x = max(0, min(cam_x, COLS * TILE_SIZE - SCREEN_W))
        cam_y = max(0, min(cam_y, ROWS * TILE_SIZE - (SCREEN_H - PANEL_H)))

        # Paint
        if my < SCREEN_H - PANEL_H:
            col = (mx + cam_x) // TILE_SIZE
            row = (my + cam_y) // TILE_SIZE
            if 0 <= row < ROWS and 0 <= col < COLS:
                if pygame.mouse.get_pressed()[0]:
                    # Clear existing spawn if placing new one
                    if selected == 9:
                        for r in range(ROWS):
                            for c in range(COLS):
                                if grid[r][c] == 9:
                                    grid[r][c] = 0
                    grid[row][col] = selected
                if pygame.mouse.get_pressed()[2]:
                    grid[row][col] = 0

        # ── Draw ── #
        screen.fill((10, 10, 20))

        # Tiles
        for r in range(ROWS):
            for c in range(COLS):
                tid = grid[r][c]
                x   = c * TILE_SIZE - cam_x
                y   = r * TILE_SIZE - cam_y
                color = PALETTE_COLORS.get(tid, (0,0,0))
                if tid != 0:
                    pygame.draw.rect(screen, color, (x, y, TILE_SIZE-1, TILE_SIZE-1))
                pygame.draw.rect(screen, (40, 40, 60), (x, y, TILE_SIZE, TILE_SIZE), 1)

        # Cursor highlight
        col = (mx + cam_x) // TILE_SIZE
        row = (my + cam_y) // TILE_SIZE
        if 0 <= row < ROWS and 0 <= col < COLS and my < SCREEN_H - PANEL_H:
            hx = col * TILE_SIZE - cam_x
            hy = row * TILE_SIZE - cam_y
            pygame.draw.rect(screen, (255,255,255), (hx, hy, TILE_SIZE, TILE_SIZE), 2)

        # Panel
        pygame.draw.rect(screen, (20, 20, 40), (0, SCREEN_H - PANEL_H, SCREEN_W, PANEL_H))
        info = (f"  Level {level_num}  |  Selected: [{selected}] {PALETTE_LABELS.get(selected,'')} "
                f" |  Row {row} Col {col}  |  S=Save  L=Load  0-4,9=Tile  Arrows=Scroll  ESC=Quit")
        txt = font.render(info, True, (200, 220, 255))
        screen.blit(txt, (8, SCREEN_H - PANEL_H + 8))

        # Palette swatches
        for i, (tid, lbl) in enumerate(PALETTE_LABELS.items()):
            sx = 8 + i * 110
            sy = SCREEN_H - PANEL_H + 30
            color = PALETTE_COLORS[tid]
            border = (255,255,0) if tid == selected else (100,100,140)
            pygame.draw.rect(screen, color,  (sx, sy, 26, 22))
            pygame.draw.rect(screen, border, (sx, sy, 26, 22), 2)
            t = font.render(f"{tid}:{lbl}", True, border)
            screen.blit(t, (sx + 30, sy + 2))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
