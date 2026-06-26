import pygame
import os

_SPRITE_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "sprites")
PLAYER_SIZE = (64, 64)
TILE_SIZE   = 32


def _load_player(n: int) -> pygame.Surface:
    path = os.path.join(_SPRITE_DIR, f"s{n}.png")
    if not os.path.exists(path):
        s = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
        s.fill((80, 180, 255, 200))
        return s
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(img, PLAYER_SIZE)


def _load_tile(filename: str):
    path = os.path.join(_SPRITE_DIR, filename)
    if not os.path.exists(path):
        return None
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))


def load_all() -> dict:
    assets = {}

    assets["anims"] = {
        "idle": [_load_player(1),  _load_player(2)],
        "down": [_load_player(3),  _load_player(4)],
        "up":   [_load_player(5),  _load_player(6)],
        "dash": [_load_player(7),  _load_player(8)],
        "jump": [_load_player(9),  _load_player(10)],
        "die":  [_load_player(11), _load_player(12)],
    }

    assets["tiles"] = {
        "solid":    _load_tile("tile_sol.png"),
        "platform": _load_tile("tile_platform.png"),
        "spike":    _load_tile("tile_spike.png"),
        "goal":     _load_tile("tile_goal.png"),
        "spawn":    _load_tile("tile_spawn.png"),
    }

    bg_path = os.path.join(_SPRITE_DIR, "bg_sky.png")
    if os.path.exists(bg_path):
        from scripts.constants import SCREEN_W, SCREEN_H
        bg = pygame.image.load(bg_path).convert()
        assets["bg_sky"] = pygame.transform.scale(bg, (SCREEN_W, SCREEN_H))
    else:
        assets["bg_sky"] = None

    return assets
