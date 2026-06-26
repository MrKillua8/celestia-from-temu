import pygame
from scripts.constants import *


class Button:
    def __init__(self, text, x, y, w, h, font):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.hovered = False

    def draw(self, surface):
        color  = (60, 130, 200)  if self.hovered else (30, 80, 150)
        border = (120, 200, 255) if self.hovered else (60, 120, 200)
        pygame.draw.rect(surface, color,  self.rect, border_radius=8)
        pygame.draw.rect(surface, border, self.rect, 2, border_radius=8)
        label = self.font.render(self.text, True, WHITE)
        lx = self.rect.centerx - label.get_width()  // 2
        ly = self.rect.centery - label.get_height() // 2
        surface.blit(label, (lx, ly))

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and
                event.button == 1 and
                self.rect.collidepoint(event.pos))


# ──────────────────────────────────────────────────────────────────────── #
class MainMenu:
    def __init__(self, screen, save_data):
        self.screen = screen
        self.save_data = save_data
        self.W, self.H = screen.get_size()

        self.font_title  = pygame.font.SysFont("monospace", 56, bold=True)
        self.font_btn    = pygame.font.SysFont("monospace", 28)
        self.font_sub    = pygame.font.SysFont("monospace", 18)

        cx = self.W // 2
        bw, bh = 220, 52
        self.btn_play     = Button("▶  PLAY",     cx - bw//2, 220, bw, bh, self.font_btn)
        self.btn_settings = Button("⚙  SETTINGS", cx - bw//2, 290, bw, bh, self.font_btn)
        self.btn_credits  = Button("✦  CREDITS",  cx - bw//2, 360, bw, bh, self.font_btn)
        self.btn_quit     = Button("✕  QUIT",     cx - bw//2, 430, bw, bh, self.font_btn)

        self.buttons = [self.btn_play, self.btn_settings, self.btn_credits, self.btn_quit]

        # Animated stars
        import random
        self.stars = [{"x": random.randint(0, self.W), "y": random.randint(0, self.H),
                       "speed": random.uniform(0.1, 0.4), "r": random.randint(1, 2)}
                      for _ in range(80)]

    def update(self):
        mp = pygame.mouse.get_pos()
        for b in self.buttons:
            b.update(mp)
        for s in self.stars:
            s["y"] += s["speed"]
            if s["y"] > self.H:
                s["y"] = 0

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                return "quit"
            if self.btn_play.is_clicked(event):     return "play"
            if self.btn_settings.is_clicked(event): return "settings"
            if self.btn_credits.is_clicked(event):  return "credits"
            if self.btn_quit.is_clicked(event):     return "quit"
        return None

    def draw(self):
        self.screen.fill((10, 10, 25))
        for s in self.stars:
            pygame.draw.circle(self.screen, (200, 220, 255), (int(s["x"]), int(s["y"])), s["r"])

        # Title glow effect
        for offset in range(4, 0, -1):
            glow = self.font_title.render("FLAME  RUNNER", True, (0, 60 + offset*15, 120 + offset*20))
            self.screen.blit(glow, (self.W//2 - glow.get_width()//2 + offset, 100 + offset))

        title = self.font_title.render("FLAME  RUNNER", True, (100, 200, 255))
        self.screen.blit(title, (self.W//2 - title.get_width()//2, 100))

        lvl_txt = self.font_sub.render(
            f"Save: Level {self.save_data.get('current_level', 1)} unlocked", True, GRAY)
        self.screen.blit(lvl_txt, (self.W//2 - lvl_txt.get_width()//2, 170))

        for b in self.buttons:
            b.draw(self.screen)

        pygame.display.flip()


# ──────────────────────────────────────────────────────────────────────── #
class SettingsMenu:
    VOLUMES = [0, 25, 50, 75, 100]

    def __init__(self, screen, save_data):
        self.screen    = screen
        self.save_data = save_data
        self.W, self.H = screen.get_size()
        self.font_t = pygame.font.SysFont("monospace", 36, bold=True)
        self.font   = pygame.font.SysFont("monospace", 24)

        cx = self.W // 2
        self.btn_back = Button("← BACK", cx - 110, 460, 220, 48, self.font)

        self.music_vol  = save_data.get("music_vol",  50)
        self.sfx_vol    = save_data.get("sfx_vol",    75)

        self.sliders = [
            {"label": "Music Volume", "key": "music_vol",  "val": self.music_vol,  "y": 220},
            {"label": "SFX Volume",   "key": "sfx_vol",    "val": self.sfx_vol,    "y": 310},
        ]

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                return "quit"
            if self.btn_back.is_clicked(event):
                # save volume prefs
                for s in self.sliders:
                    self.save_data[s["key"]] = s["val"]
                return "menu"
            if event.type == pygame.MOUSEBUTTONDOWN:
                for s in self.sliders:
                    bar = pygame.Rect(self.W//2 - 150, s["y"] + 30, 300, 20)
                    if bar.collidepoint(event.pos):
                        rel = (event.pos[0] - bar.x) / bar.w
                        s["val"] = max(0, min(100, int(rel * 100)))
            if event.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]:
                for s in self.sliders:
                    bar = pygame.Rect(self.W//2 - 150, s["y"] + 30, 300, 20)
                    if bar.collidepoint(event.pos):
                        rel = (event.pos[0] - bar.x) / bar.w
                        s["val"] = max(0, min(100, int(rel * 100)))
        self.btn_back.update(pygame.mouse.get_pos())
        return None

    def draw(self):
        self.screen.fill((10, 10, 25))
        title = self.font_t.render("SETTINGS", True, (100, 200, 255))
        self.screen.blit(title, (self.W//2 - title.get_width()//2, 100))

        for s in self.sliders:
            lbl = self.font.render(f"{s['label']}: {s['val']}%", True, WHITE)
            self.screen.blit(lbl, (self.W//2 - lbl.get_width()//2, s["y"]))
            bar = pygame.Rect(self.W//2 - 150, s["y"] + 40, 300, 16)
            pygame.draw.rect(self.screen, GRAY, bar, border_radius=4)
            fill = pygame.Rect(bar.x, bar.y, int(bar.w * s["val"] / 100), bar.h)
            pygame.draw.rect(self.screen, BLUE, fill, border_radius=4)
            handle_x = bar.x + int(bar.w * s["val"] / 100)
            pygame.draw.circle(self.screen, WHITE, (handle_x, bar.centery), 10)

        self.btn_back.draw(self.screen)
        pygame.display.flip()


# ──────────────────────────────────────────────────────────────────────── #
class CreditsScreen:
    LINES = [
        ("FLAME  RUNNER", 40, True),
        ("", 20, False),
        ("Inspire par Celeste", 24, False),
        ("", 16, False),
        ("— Development —", 26, True),
        ("Code : Kyan et l`ia", 22, False),
        ("", 10, False),
        ("— Assets —", 26, True),
        ("Pixel Art et maps: Alex Timeo Kyan", 22, False),
        ("Sound : Cedric et Rayan", 22, False),
        ("Game Design : Kyan", 10, False),
        ("— Controls —", 26, True),
        ("Move: A / D  or  ← →", 22, False),
        ("Jump: Space / W / Z  (double jump!)", 22, False),
        ("Dash: Shift / X  (8 directions)", 22, False),
        ("", 20, False),
        ("Thanks for playing ♥", 28, True),
    ]

    def __init__(self, screen):
        self.screen = screen
        self.W, self.H = screen.get_size()
        self.scroll = 0.0
        self.font_b = pygame.font.SysFont("monospace", 36, bold=True)
        self.font   = pygame.font.SysFont("monospace", 22)
        self.btn_back = Button("← BACK", self.W//2 - 110, self.H - 70, 220, 48,
                               pygame.font.SysFont("monospace", 24))

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT: return "quit"
            if self.btn_back.is_clicked(event): return "menu"
        self.btn_back.update(pygame.mouse.get_pos())
        return None

    def update(self):
        self.scroll += 0.4

    def draw(self):
        self.screen.fill((10, 10, 25))
        y = 60 - self.scroll
        for text, size, bold in self.LINES:
            f = pygame.font.SysFont("monospace", size, bold=bold)
            col = (100, 200, 255) if bold else WHITE
            surf = f.render(text, True, col)
            self.screen.blit(surf, (self.W//2 - surf.get_width()//2, y))
            y += size + 8

        if self.scroll > y + self.H:
            self.scroll = 0

        self.btn_back.draw(self.screen)
        pygame.display.flip()
