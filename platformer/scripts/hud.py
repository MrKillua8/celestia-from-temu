import pygame
from scripts.constants import *


class HUD:
    def __init__(self, screen):
        self.screen = screen
        self.W, self.H = screen.get_size()
        self.font_big   = pygame.font.SysFont("monospace", 36, bold=True)
        self.font_med   = pygame.font.SysFont("monospace", 24)
        self.font_small = pygame.font.SysFont("monospace", 18)

    def draw_ingame(self, level: int, time_left: float, dash_ready: bool):
        W = self.W

        # Level label top-center
        lvl_surf = self.font_big.render(f"LEVEL  {level}", True, WHITE)
        shadow   = self.font_big.render(f"LEVEL  {level}", True, (0, 60, 120))
        self.screen.blit(shadow,   (W//2 - lvl_surf.get_width()//2 + 2, 12))
        self.screen.blit(lvl_surf, (W//2 - lvl_surf.get_width()//2,     10))

        # Timer (top-right)
        secs = max(0, int(time_left))
        color = RED if secs <= 10 else (GOLD if secs <= 20 else WHITE)
        t_surf = self.font_big.render(f"⏱ {secs:02d}s", True, color)
        self.screen.blit(t_surf, (W - t_surf.get_width() - 16, 10))

        # Dash indicator (top-left)
        dash_color = (100, 200, 255) if dash_ready else GRAY
        d_surf = self.font_small.render("DASH ●" if dash_ready else "DASH ○", True, dash_color)
        self.screen.blit(d_surf, (16, 16))

    def draw_death_screen(self, level: int):
        overlay = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        overlay.fill((180, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        msg = self.font_big.render("YOU DIED", True, RED)
        sub = self.font_med.render("Press R to retry  |  M for menu", True, WHITE)
        self.screen.blit(msg, (self.W//2 - msg.get_width()//2, self.H//2 - 40))
        self.screen.blit(sub, (self.W//2 - sub.get_width()//2, self.H//2 + 20))

    def draw_timeout_screen(self):
        overlay = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        overlay.fill((100, 0, 180, 110))
        self.screen.blit(overlay, (0, 0))

        msg = self.font_big.render("TIME'S UP!", True, GOLD)
        sub = self.font_med.render("Press R to retry  |  M for menu", True, WHITE)
        self.screen.blit(msg, (self.W//2 - msg.get_width()//2, self.H//2 - 40))
        self.screen.blit(sub, (self.W//2 - sub.get_width()//2, self.H//2 + 20))

    def draw_level_clear(self, level: int, time_left: float, best: float):
        overlay = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        overlay.fill((0, 100, 0, 100))
        self.screen.blit(overlay, (0, 0))

        msg  = self.font_big.render("LEVEL CLEAR!", True, GOLD)
        t_s  = self.font_med.render(f"Time left: {time_left:.1f}s", True, WHITE)
        b_s  = self.font_med.render(f"Best:       {best:.1f}s", True, (150, 255, 150))
        nxt  = self.font_med.render("Press ENTER / N for next level", True, WHITE)

        cx = self.W // 2
        cy = self.H // 2
        for i, surf in enumerate([msg, t_s, b_s, nxt]):
            self.screen.blit(surf, (cx - surf.get_width()//2, cy - 60 + i * 40))
