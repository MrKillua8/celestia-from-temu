import pygame
import csv
import os
from scripts.constants import *


class Tilemap:

    def __init__(self, path: str, tile_images: dict):
        self.tiles       = []
        self.goal_rects  = []
        self.spike_rects = []
        self.spawn       = (100, 300)
        self.tile_images = tile_images
        self._load(path)

    def _load(self, path: str):
        if not os.path.exists(path):
            self._generate_default()
            return
        with open(path, newline="") as f:
            reader = csv.reader(f)
            for row_idx, row in enumerate(reader):
                for col_idx, cell in enumerate(row):
                    val = int(cell.strip()) if cell.strip() else 0
                    x    = col_idx * TILE_SIZE
                    y    = row_idx * TILE_SIZE
                    rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
                    if val == TILE_SOLID:
                        self.tiles.append((rect, TILE_SOLID))
                    elif val == TILE_PLATFORM:
                        self.tiles.append((rect, TILE_PLATFORM))
                    elif val == TILE_GOAL:
                        self.goal_rects.append(rect)
                    elif val == TILE_SPIKE:
                        self.spike_rects.append(rect)
                    elif val == 9:
                        self.spawn = (x, y)

    def _generate_default(self):
        cols = 40
        for c in range(cols):
            r = pygame.Rect(c * TILE_SIZE, 14 * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            self.tiles.append((r, TILE_SOLID))
        for c in range(5, 10):
            r = pygame.Rect(c * TILE_SIZE, 11 * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            self.tiles.append((r, TILE_PLATFORM))
        self.goal_rects.append(pygame.Rect(35 * TILE_SIZE, 13 * TILE_SIZE, TILE_SIZE, TILE_SIZE))
        self.spawn = (2 * TILE_SIZE, 12 * TILE_SIZE)

    def get_solid_rects(self):
        return [r for r, tid in self.tiles if tid == TILE_SOLID]

    def get_platform_rects(self):
        return [r for r, tid in self.tiles if tid == TILE_PLATFORM]

    def draw(self, surface, camera_x, camera_y):
        SW = surface.get_width()
        SH = surface.get_height()

        for rect, tid in self.tiles:
            dx = rect.x - camera_x
            dy = rect.y - camera_y
            if -TILE_SIZE < dx < SW + TILE_SIZE and -TILE_SIZE < dy < SH + TILE_SIZE:
                key = "solid" if tid == TILE_SOLID else "platform"
                img = self.tile_images.get(key)
                if img:
                    surface.blit(img, (dx, dy))
                else:
                    color = (120, 80, 60) if tid == TILE_SOLID else (80, 140, 80)
                    pygame.draw.rect(surface, color, (dx, dy, TILE_SIZE, TILE_SIZE))

        for rect in self.goal_rects:
            dx = rect.x - camera_x
            dy = rect.y - camera_y
            if -TILE_SIZE < dx < SW + TILE_SIZE and -TILE_SIZE < dy < SH + TILE_SIZE:
                img = self.tile_images.get("goal")
                if img:
                    surface.blit(img, (dx, dy))
                else:
                    pygame.draw.rect(surface, GOLD, (dx, dy, rect.w, rect.h))

        for rect in self.spike_rects:
            dx = rect.x - camera_x
            dy = rect.y - camera_y
            if -TILE_SIZE < dx < SW + TILE_SIZE and -TILE_SIZE < dy < SH + TILE_SIZE:
                img = self.tile_images.get("spike")
                if img:
                    surface.blit(img, (dx, dy))
                else:
                    pygame.draw.rect(surface, RED, (dx, dy, rect.w, rect.h))
