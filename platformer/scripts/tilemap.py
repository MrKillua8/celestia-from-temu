import pygame
import csv
import os
from scripts.constants import *


class Tilemap:
    """Loads a level from a CSV file and provides collision queries."""

    def __init__(self, path: str, tile_images: dict):
        self.tiles = []       # list of (rect, tile_id)
        self.goal_rects = []
        self.spike_rects = []
        self.spawn = (100, 300)
        self.tile_images = tile_images
        self._load(path)

    def _load(self, path: str):
        if not os.path.exists(path):
            # Generate a simple default level if file missing
            self._generate_default()
            return
        with open(path, newline="") as f:
            reader = csv.reader(f)
            for row_idx, row in enumerate(reader):
                for col_idx, cell in enumerate(row):
                    val = int(cell.strip()) if cell.strip() else 0
                    x = col_idx * TILE_SIZE
                    y = row_idx * TILE_SIZE
                    rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
                    if val == TILE_SOLID or val == TILE_PLATFORM:
                        self.tiles.append((rect, val))
                    elif val == TILE_GOAL:
                        self.goal_rects.append(rect)
                    elif val == TILE_SPIKE:
                        self.spike_rects.append(rect)
                    elif val == 9:  # spawn marker
                        self.spawn = (x, y)

    def _generate_default(self):
        """Fallback procedural level."""
        cols = 40
        # Ground row
        for c in range(cols):
            r = pygame.Rect(c * TILE_SIZE, 14 * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            self.tiles.append((r, TILE_SOLID))
        # Some platforms
        for c in range(5, 10):
            r = pygame.Rect(c * TILE_SIZE, 11 * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            self.tiles.append((r, TILE_SOLID))
        for c in range(14, 20):
            r = pygame.Rect(c * TILE_SIZE, 9 * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            self.tiles.append((r, TILE_SOLID))
        for c in range(24, 30):
            r = pygame.Rect(c * TILE_SIZE, 7 * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            self.tiles.append((r, TILE_SOLID))
        # Goal
        self.goal_rects.append(pygame.Rect(35 * TILE_SIZE, 13 * TILE_SIZE, TILE_SIZE, TILE_SIZE))
        self.spawn = (2 * TILE_SIZE, 12 * TILE_SIZE)

    def get_solid_rects(self):
        return [r for r, tid in self.tiles if tid == TILE_SOLID]

    def get_platform_rects(self):
        return [r for r, tid in self.tiles if tid == TILE_PLATFORM]

    def draw(self, surface, camera_x, camera_y):
        for rect, tid in self.tiles:
            draw_x = rect.x - camera_x
            draw_y = rect.y - camera_y
            if -TILE_SIZE < draw_x < surface.get_width() + TILE_SIZE:
                img_key = "solid" if tid == TILE_SOLID else "platform"
                img = self.tile_images.get(img_key)
                if img:
                    surface.blit(img, (draw_x, draw_y))
                else:
                    color = (120, 80, 60) if tid == TILE_SOLID else (80, 140, 80)
                    pygame.draw.rect(surface, color, (draw_x, draw_y, TILE_SIZE, TILE_SIZE))
                    pygame.draw.rect(surface, (0, 0, 0), (draw_x, draw_y, TILE_SIZE, TILE_SIZE), 1)

        for rect in self.goal_rects:
            draw_x = rect.x - camera_x
            draw_y = rect.y - camera_y
            pygame.draw.rect(surface, GOLD, (draw_x, draw_y, rect.w, rect.h))

        for rect in self.spike_rects:
            draw_x = rect.x - camera_x
            draw_y = rect.y - camera_y
            pygame.draw.rect(surface, RED, (draw_x, draw_y, rect.w, rect.h))
