import pygame
import os
import sys

from scripts.constants import *
from scripts.save_system import load_save, write_save, save_level_complete
from scripts.menu       import MainMenu, SettingsMenu, CreditsScreen
from scripts.tilemap    import Tilemap
from scripts.player     import Player
from scripts.hud        import HUD
from scripts.assets     import load_all


# ── Helpers ──────────────────────────────────────────────────────────── #
def _map_path(level: int) -> str:
    """Return the CSV path for a given level number."""
    base = os.path.join(os.path.dirname(__file__), "..", "assets", "maps")
    return os.path.join(base, f"level_{level:02d}.csv")


MAX_LEVELS = 20   # increase as you add CSV files


# ──────────────────────────────────────────────────────────────────────── #
class Game:
    def __init__(self, screen: pygame.Surface):
        self.screen  = screen
        self.clock   = pygame.time.Clock()
        self.save    = load_save()
        self.assets  = load_all()
        self.state   = "menu"   # menu | settings | credits | playing | dead | timeout | clear

        # These are initialised when entering gameplay
        self.level     = 1
        self.tilemap   = None
        self.player    = None
        self.time_left = LEVEL_TIME
        self.hud       = HUD(screen)

        # Screen objects
        self.main_menu    = MainMenu(screen, self.save)
        self.settings     = SettingsMenu(screen, self.save)
        self.credits      = CreditsScreen(screen)

        # Camera
        self.cam_x = 0.0
        self.cam_y = 0.0

    # ------------------------------------------------------------------ #
    def run(self):
        while True:
            dt     = self.clock.tick(FPS)
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    write_save(self.save)
                    pygame.quit()
                    sys.exit()

            if   self.state == "menu":     self._tick_menu(events)
            elif self.state == "settings": self._tick_settings(events)
            elif self.state == "credits":  self._tick_credits(events)
            elif self.state == "playing":  self._tick_playing(events)
            elif self.state == "dead":     self._tick_dead(events)
            elif self.state == "timeout":  self._tick_timeout(events)
            elif self.state == "clear":    self._tick_clear(events)

    # ================================================================== #
    #   MENU STATES
    # ================================================================== #
    def _tick_menu(self, events):
        self.main_menu.update()
        result = self.main_menu.handle_events(events)
        self.main_menu.draw()
        if result == "play":
            self._start_level(self.save.get("current_level", 1))
        elif result == "settings":
            self.settings = SettingsMenu(self.screen, self.save)
            self.state = "settings"
        elif result == "credits":
            self.state = "credits"
        elif result == "quit":
            write_save(self.save)
            pygame.quit()
            sys.exit()

    def _tick_settings(self, events):
        result = self.settings.handle_events(events)
        self.settings.draw()
        if result == "menu":
            write_save(self.save)
            self.main_menu = MainMenu(self.screen, self.save)
            self.state = "menu"
        elif result == "quit":
            write_save(self.save)
            pygame.quit()
            sys.exit()

    def _tick_credits(self, events):
        self.credits.update()
        result = self.credits.handle_events(events)
        self.credits.draw()
        if result == "menu":
            self.state = "menu"

    # ================================================================== #
    #   GAMEPLAY
    # ================================================================== #
    def _start_level(self, level: int):
        self.level = max(1, min(level, MAX_LEVELS))
        path       = _map_path(self.level)
        self.tilemap   = Tilemap(path, self.assets["tiles"])
        sx, sy = self.tilemap.spawn
        self.player    = Player(sx, sy, self.assets["anims"])
        self.time_left = float(LEVEL_TIME)
        self.cam_x     = 0.0
        self.cam_y     = 0.0
        self.state     = "playing"

    def _tick_playing(self, events):
        keys = pygame.key.get_pressed()
        self.player.handle_input(keys, events)

        # Update
        self.player.update(self.tilemap)

        # Timer
        self.time_left -= 1 / FPS
        if self.time_left <= 0:
            self.time_left = 0
            self.state = "timeout"
            return

        # Death
        if self.player.is_death_done():
            self.state = "dead"
            return

        # Goal reached
        for goal in self.tilemap.goal_rects:
            if self.player.rect.colliderect(goal):
                self.save = save_level_complete(self.save, self.level, self.time_left)
                self.state = "clear"
                return

        # Camera follow (smooth)
        target_x = self.player.rect.centerx - SCREEN_W // 2
        target_y = self.player.rect.centery - SCREEN_H // 2
        self.cam_x += (target_x - self.cam_x) * 0.1
        self.cam_y += (target_y - self.cam_y) * 0.1

        # Draw
        self._draw_background()
        self.tilemap.draw(self.screen, int(self.cam_x), int(self.cam_y))
        self.player.draw(self.screen, int(self.cam_x), int(self.cam_y))
        self.hud.draw_ingame(self.level, self.time_left,
                             self.player.dash_cooldown <= 0)
        pygame.display.flip()

    def _draw_background(self):
        """Simple gradient sky."""
        top    = (15, 15, 35)
        bottom = (30, 25, 60)
        for y in range(SCREEN_H):
            t = y / SCREEN_H
            r = int(top[0] + (bottom[0] - top[0]) * t)
            g = int(top[1] + (bottom[1] - top[1]) * t)
            b = int(top[2] + (bottom[2] - top[2]) * t)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_W, y))

    # ------------------------------------------------------------------ #
    def _tick_dead(self, events):
        # Redraw frozen frame
        self._draw_background()
        self.tilemap.draw(self.screen, int(self.cam_x), int(self.cam_y))
        self.player.draw(self.screen, int(self.cam_x), int(self.cam_y))
        self.hud.draw_death_screen(self.level)
        pygame.display.flip()

        keys = pygame.key.get_pressed()
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self._start_level(self.level)
                elif event.key in (pygame.K_m, pygame.K_ESCAPE):
                    self.state = "menu"
                    self.main_menu = MainMenu(self.screen, self.save)

    def _tick_timeout(self, events):
        self._draw_background()
        self.tilemap.draw(self.screen, int(self.cam_x), int(self.cam_y))
        self.hud.draw_timeout_screen()
        pygame.display.flip()

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self._start_level(self.level)
                elif event.key in (pygame.K_m, pygame.K_ESCAPE):
                    self.state = "menu"
                    self.main_menu = MainMenu(self.screen, self.save)

    def _tick_clear(self, events):
        self._draw_background()
        self.tilemap.draw(self.screen, int(self.cam_x), int(self.cam_y))
        best = self.save["best_times"].get(str(self.level), 0)
        self.hud.draw_level_clear(self.level, self.time_left, best)
        pygame.display.flip()

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_n):
                    next_lv = self.level + 1
                    if next_lv <= MAX_LEVELS:
                        self._start_level(next_lv)
                    else:
                        # No more levels – back to menu
                        self.state = "menu"
                        self.main_menu = MainMenu(self.screen, self.save)
                elif event.key in (pygame.K_m, pygame.K_ESCAPE):
                    self.state = "menu"
                    self.main_menu = MainMenu(self.screen, self.save)
