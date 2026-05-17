import pygame
import random
from settings import *
from sprite_manager import SpriteManager

SPEED_PX = {1: 1, 2: 2, 3: 3, 4: 4}
GATE_R, GATE_C = 12, 13

class Pacman:
    #coordonate si valori initiale
    def __init__(self, r, c, speed=2):
        self.r = r
        self.c = c
        self.x = c * TILE_SIZE
        self.y = r * TILE_SIZE
        self.speed_px = SPEED_PX.get(speed, 2)
        self.dir = (0, 0)
        self.next_dir = (0, 0)
        self.frame_idx = 0
        self.anim_speed = 0.15

    def set_direction(self, direction):
        self.next_dir = direction

    def update(self, map_manager):
        aligned = (self.x % TILE_SIZE == 0) and (self.y % TILE_SIZE == 0)
        if aligned:
            self.r = self.y // TILE_SIZE
            self.c = self.x // TILE_SIZE
            #pastrez next_dir pana devine valida
            if self.next_dir != (0, 0):
                dr, dc = self.next_dir
                if not map_manager.is_wall(self.r + dr, self.c + dc):
                    self.dir = self.next_dir
                    self.next_dir = (0, 0)
            #oprim daca directia curenta e blocata
            if self.dir != (0, 0):
                dr, dc = self.dir
                if map_manager.is_wall(self.r + dr, self.c + dc):
                    self.dir = (0, 0)

        #miscare cursiva
        if self.dir != (0, 0):
            dr, dc = self.dir
            self.x += dc * self.speed_px
            self.y += dr * self.speed_px
            self.frame_idx += self.anim_speed

        #trecere prin marginile laterale din harta
        if self.x < 0: self.x = (COLS - 1) * TILE_SIZE
        elif self.x >= COLS * TILE_SIZE: self.x = 0
        self.r = self.y // TILE_SIZE
        self.c = self.x // TILE_SIZE

    def draw(self, surface):
        p_sprites = SpriteManager.pacman_sprites
        frames = p_sprites.get(self.dir, p_sprites.get((0, 1)))
        if frames:
            frame = frames[int(self.frame_idx) % len(frames)]
            surface.blit(frame, (self.x, self.y))


class Ghost:
    #coordonate si valori initiale
    def __init__(self, r, c, color, speed=2, chase_radius=5):
        self.r = r
        self.c = c
        self.x = c * TILE_SIZE
        self.y = r * TILE_SIZE
        self.color = color
        self.speed_px = SPEED_PX.get(speed, 2)
        self.dir = (-1, 0)  # Incep miscandu-se in sus (spre poarta)
        self.is_dead = False
        self.chase_radius = chase_radius
        self.has_left_box = False

    #determin directiile valide
    def _get_valid_dirs(self, map_manager, ghosts, allow_reverse=False):
        other_tiles = set(
            (g.r, g.c) for g in ghosts if g is not self and not g.is_dead
        )
        possible = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        valid = []
        for d in possible:
            if not allow_reverse and d == (-self.dir[0], -self.dir[1]):
                continue
            nr, nc = self.r + d[0], self.c + d[1]
            if not map_manager.is_wall_for_ghost(nr, nc, self):
                if (nr, nc) not in other_tiles:
                    valid.append(d)
        return valid

    def update(self, map_manager, p_r, p_c, power_mode, ghosts):
        if self.is_dead:
            return

        aligned = (self.x % TILE_SIZE == 0) and (self.y % TILE_SIZE == 0)
        if aligned:
            self.r = self.y // TILE_SIZE
            self.c = self.x // TILE_SIZE

            #verific daca a iesit din cutia din centru
            if not self.has_left_box:
                if self.r < 13 or self.r > 15 or self.c < 11 or self.c > 16:
                    self.has_left_box = True

            if not self.has_left_box:
                #incerc sa scot fantoma cat mai repede din cutie
                valid_dirs = self._get_valid_dirs(map_manager, ghosts, allow_reverse=True)
                if valid_dirs:
                    self.dir = min(
                        valid_dirs,
                        key=lambda d: abs((self.r + d[0]) - GATE_R) + abs((self.c + d[1]) - GATE_C)
                    )
            else:
                #miscare normala
                dist = abs(self.r - p_r) + abs(self.c - p_c)
                valid_dirs = self._get_valid_dirs(map_manager, ghosts, allow_reverse=False)

                if not valid_dirs:
                    #permit intoarcerea daca nu exista alta optiune
                    valid_dirs = self._get_valid_dirs(map_manager, ghosts, allow_reverse=True)

                if valid_dirs:
                    if power_mode:
                        #fuge de pacman
                        self.dir = max(valid_dirs, key=lambda d: abs((self.r + d[0]) - p_r) + abs((self.c + d[1]) - p_c))
                    elif dist < self.chase_radius:
                        #urmareste pacman
                        self.dir = min(valid_dirs, key=lambda d: abs((self.r + d[0]) - p_r) + abs((self.c + d[1]) - p_c))
                    else:
                        #miscare random
                        self.dir = random.choice(valid_dirs)
                else:
                    self.dir = (0, 0)  #sta pe loc


        #miscare cursiva
        if self.dir != (0, 0):
            dr, dc = self.dir
            self.x += dc * self.speed_px
            self.y += dr * self.speed_px

        #trecere prin marginile laterale din harta
        if self.x < 0: self.x = (COLS - 1) * TILE_SIZE
        elif self.x >= COLS * TILE_SIZE: self.x = 0
        self.r = self.y // TILE_SIZE
        self.c = self.x // TILE_SIZE

    def draw(self, surface, power_mode):
        if self.is_dead:
            return

        #animatie fantome pentru superputere
        if power_mode and SpriteManager.ghost_weak_sprites:
            frame = SpriteManager.ghost_weak_sprites[(pygame.time.get_ticks() // 250) % len(SpriteManager.ghost_weak_sprites)]
            surface.blit(frame, (self.x, self.y))
            return

        #animatia normala
        color_data = SpriteManager.ghost_sprites.get(self.color)
        if not color_data: return
        frames = color_data.get(self.dir, color_data.get((0, 1)))
        if not frames: return
        frame = frames[(pygame.time.get_ticks() // 200) % len(frames)]
        surface.blit(frame, (self.x, self.y))
