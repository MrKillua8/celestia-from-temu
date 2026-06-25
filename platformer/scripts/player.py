import pygame
from scripts.constants import *


class Player:
    WIDTH  = 36
    HEIGHT = 40

    # Vitesse d'animation (frames de jeu par frame de sprite)
    ANIM_SPEED = {
        "idle": 18,
        "down": 14,
        "up":   14,
        "dash": 6,
        "jump": 10,
        "die":  20,
    }

    def __init__(self, x, y, anims: dict):
        self.rect = pygame.Rect(x, y, self.WIDTH, self.HEIGHT)
        self.vel_x = 0.0
        self.vel_y = 0.0

        # Animations  {nom: [Surface, ...]}
        self.anims        = anims
        self.anim_state   = "idle"
        self.anim_frame   = 0      # index dans la liste de frames
        self.anim_timer   = 0      # compteur de jeu-frames
        self.facing_right = True

        # Physique
        self.on_ground    = False
        self.jumps_left   = 2
        self.coyote_timer = 0
        self.jump_buffer  = 0

        # Dash
        self.dash_timer    = 0
        self.dash_cooldown = 0
        self.dash_dir      = (1, 0)
        self.is_dashing    = False

        # Mort
        self.dead        = False
        self.death_timer = 0          # frames avant fin de l'anim mort
        self._death_anim_done = False

        # Particules
        self.particles = []

    # ------------------------------------------------------------------ #
    #  Input
    # ------------------------------------------------------------------ #
    def handle_input(self, keys, events):
        if self.dead:
            return

        # Horizontal
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -WALK_SPEED
            self.facing_right = False
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = WALK_SPEED
            self.facing_right = True
        else:
            self.vel_x = 0

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w, pygame.K_z):
                    self.jump_buffer = 8

                if event.key in (pygame.K_LSHIFT, pygame.K_x) and self.dash_cooldown <= 0:
                    dx = 0
                    dy = 0
                    if keys[pygame.K_LEFT]  or keys[pygame.K_a]: dx = -1
                    if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx =  1
                    if keys[pygame.K_UP]    or keys[pygame.K_w] or keys[pygame.K_z]: dy = -1
                    if keys[pygame.K_DOWN]  or keys[pygame.K_s]: dy =  1
                    if dx == 0 and dy == 0:
                        dx = 1 if self.facing_right else -1
                    self.dash_dir      = (dx, dy)
                    self.dash_timer    = DASH_DURATION
                    self.dash_cooldown = DASH_COOLDOWN
                    self.is_dashing    = True
                    self._spawn_dash_particles()

    # ------------------------------------------------------------------ #
    #  Update
    # ------------------------------------------------------------------ #
    def update(self, tilemap):
        if self.dead:
            self._update_death()
            return

        # Coyote time
        if self.on_ground:
            self.coyote_timer = 6
        elif self.coyote_timer > 0:
            self.coyote_timer -= 1

        # Jump buffer
        if self.jump_buffer > 0:
            self.jump_buffer -= 1
            if self.coyote_timer > 0 or self.jumps_left > 0:
                if self.coyote_timer > 0:
                    self.vel_y = JUMP_FORCE
                    self.coyote_timer = 0
                    self.jumps_left = 1
                else:
                    self.vel_y = DOUBLE_JUMP_FORCE
                    self.jumps_left -= 1
                self.jump_buffer = 0
                self._spawn_jump_particles()

        # Dash
        if self.dash_timer > 0:
            self.dash_timer -= 1
            dx, dy = self.dash_dir
            self.vel_x = dx * DASH_SPEED
            self.vel_y = dy * DASH_SPEED if dy != 0 else self.vel_y * 0.2
            self._spawn_dash_particles()
            if self.dash_timer == 0:
                self.is_dashing = False
                self.vel_x = dx * WALK_SPEED
        else:
            self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)

        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1

        # Mouvement
        self.rect.x += int(self.vel_x)
        self._collide_x(tilemap.get_solid_rects())
        self.rect.y += int(self.vel_y)
        self.on_ground = False
        self._collide_y(tilemap.get_solid_rects())
        self._collide_platforms(tilemap.get_platform_rects())

        if self.on_ground:
            self.jumps_left = 2
            if self.is_dashing:
                self.is_dashing = False

        # Particules
        for p in self.particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += 0.1
            p["life"] -= 1
        self.particles = [p for p in self.particles if p["life"] > 0]

        # Mort spikes / chute
        for spike in tilemap.spike_rects:
            if self.rect.colliderect(spike):
                self.die()
                return
        if self.rect.y > 3000:
            self.die()
            return

        # Animation
        self._update_anim()

    def _update_death(self):
        """Avance l'animation de mort frame par frame."""
        speed = self.ANIM_SPEED["die"]
        self.anim_timer += 1
        if self.anim_timer >= speed:
            self.anim_timer = 0
            frames = self.anims["die"]
            if self.anim_frame < len(frames) - 1:
                self.anim_frame += 1
            else:
                self._death_anim_done = True
        # Particules de mort
        import random
        if not self._death_anim_done:
            self.particles.append({
                "x": self.rect.centerx + random.randint(-12, 12),
                "y": self.rect.centery + random.randint(-12, 12),
                "vx": random.uniform(-3, 3),
                "vy": random.uniform(-4, -1),
                "life": 18, "color": (100, 200, 255)
            })
        for p in self.particles:
            p["x"] += p["vx"]; p["y"] += p["vy"]
            p["vy"] += 0.15;    p["life"] -= 1
        self.particles = [p for p in self.particles if p["life"] > 0]

    def _update_anim(self):
        """Choisit l'état d'animation selon l'état physique."""
        if self.is_dashing:
            new_state = "dash"
        elif not self.on_ground and self.vel_y < -2:
            new_state = "up"
        elif not self.on_ground and self.vel_y > 2:
            new_state = "down"
        elif not self.on_ground:
            new_state = "jump"
        else:
            new_state = "idle"

        if new_state != self.anim_state:
            self.anim_state = new_state
            self.anim_frame = 0
            self.anim_timer = 0

        speed = self.ANIM_SPEED.get(self.anim_state, 12)
        self.anim_timer += 1
        if self.anim_timer >= speed:
            self.anim_timer = 0
            frames = self.anims[self.anim_state]
            self.anim_frame = (self.anim_frame + 1) % len(frames)

    # ------------------------------------------------------------------ #
    #  Collision
    # ------------------------------------------------------------------ #
    def _collide_x(self, rects):
        for r in rects:
            if self.rect.colliderect(r):
                if self.vel_x > 0: self.rect.right = r.left
                elif self.vel_x < 0: self.rect.left = r.right
                self.vel_x = 0

    def _collide_y(self, rects):
        for r in rects:
            if self.rect.colliderect(r):
                if self.vel_y > 0:
                    self.rect.bottom = r.top
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = r.bottom
                self.vel_y = 0

    def _collide_platforms(self, rects):
        if self.vel_y >= 0:
            for r in rects:
                prev_bottom = self.rect.bottom - int(self.vel_y)
                if self.rect.colliderect(r) and prev_bottom <= r.top:
                    self.rect.bottom = r.top
                    self.vel_y = 0
                    self.on_ground = True

    # ------------------------------------------------------------------ #
    #  Particules
    # ------------------------------------------------------------------ #
    def _spawn_jump_particles(self):
        import random
        for _ in range(8):
            self.particles.append({
                "x": self.rect.centerx, "y": self.rect.bottom,
                "vx": random.uniform(-2, 2), "vy": random.uniform(-3, -1),
                "life": 12, "color": (80, 180, 255)
            })

    def _spawn_dash_particles(self):
        import random
        for _ in range(4):
            self.particles.append({
                "x": self.rect.centerx + random.randint(-8, 8),
                "y": self.rect.centery + random.randint(-8, 8),
                "vx": random.uniform(-1.5, 1.5), "vy": random.uniform(-2, 0),
                "life": 10, "color": (180, 230, 255)
            })

    # ------------------------------------------------------------------ #
    #  Mort
    # ------------------------------------------------------------------ #
    def die(self):
        if not self.dead:
            self.dead       = True
            self.anim_state = "die"
            self.anim_frame = 0
            self.anim_timer = 0
            self._death_anim_done = False

    def is_death_done(self):
        return self.dead and self._death_anim_done

    # ------------------------------------------------------------------ #
    #  Draw
    # ------------------------------------------------------------------ #
    def draw(self, surface, cam_x, cam_y):
        # Particules
        for p in self.particles:
            max_life = 18 if self.dead else 12
            alpha = max(0, int(255 * p["life"] / max_life))
            s = pygame.Surface((5, 5), pygame.SRCALPHA)
            s.fill((*p["color"], alpha))
            surface.blit(s, (int(p["x"]) - cam_x - 2, int(p["y"]) - cam_y - 2))

        # Sprite courant
        frames = self.anims.get(self.anim_state, self.anims["idle"])
        frame_idx = min(self.anim_frame, len(frames) - 1)
        img = frames[frame_idx]

        if not self.facing_right:
            img = pygame.transform.flip(img, True, False)

        # Centrer le sprite 64×64 sur le rect de collision 36×40
        sx = self.rect.x - cam_x - (img.get_width()  - self.WIDTH)  // 2
        sy = self.rect.y - cam_y - (img.get_height() - self.HEIGHT) // 2
        surface.blit(img, (sx, sy))
