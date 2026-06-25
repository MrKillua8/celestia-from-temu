"""
Asset loader — charge les 12 sprites animés de Celestia.

Animations:
  idle  → frames 1, 2
  down  → frames 3, 4
  up    → frames 5, 6
  dash  → frames 7, 8
  jump  → frames 9, 10
  die   → frames 11, 12
"""

import pygame
import os

_SPRITE_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "sprites")
PLAYER_SIZE = (64, 64)   # taille affichée en jeu


def _load(n: int) -> pygame.Surface:
    path = os.path.join(_SPRITE_DIR, f"s{n}.png")
    if not os.path.exists(path):
        # fallback: carré bleu
        s = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
        s.fill((80, 180, 255, 200))
        return s
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(img, PLAYER_SIZE)


def load_all() -> dict:
    assets = {}

    assets["anims"] = {
        "idle": [_load(1), _load(2)],
        "down": [_load(3), _load(4)],
        "up":   [_load(5), _load(6)],
        "dash": [_load(7), _load(8)],
        "jump": [_load(9), _load(10)],
        "die":  [_load(11), _load(12)],
    }

    # Compatibilité tilemap (pas de textures = rectangles colorés)
    assets["tiles"] = {"solid": None, "platform": None}

    return assets
