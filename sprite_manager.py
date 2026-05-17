import pygame
import os

class SpriteManager:    
    spritesheet = None
    map_image = None
    map_image_flash = None
    pacman_sprites = {}
    ghost_sprites = {}
    ghost_weak_sprites = []
    fruits_sprites = []
    pacman_die_sprites = []
    plasm_sprites = []
    circle_sprites = []
    heart_full = None
    heart_half = None
    heart_empty = None

    @staticmethod
    def init():
        base_path = os.path.dirname(__file__)
        assets_path = os.path.join(base_path, 'assets')
        images_path = os.path.join(assets_path, 'images')
        from settings import WIDTH, HEIGHT

        #incarc harta normala si harta pentru superputere
        try:
            raw_map = pygame.image.load(os.path.join(images_path, 'map.png')).convert_alpha()
        except: raw_map = None

        if raw_map:
            SpriteManager.map_image = pygame.transform.scale(raw_map, (WIDTH, HEIGHT))
            
            #harta pentru superputere
            try:
                raw_for_flash = pygame.image.load(os.path.join(images_path, 'map.png')).convert()
            except: raw_for_flash = None

            #verific pixel cu pixel si pe cei albastrii in colorez in alb
            if raw_for_flash:
                for x in range(raw_for_flash.get_width()):
                    for y in range(raw_for_flash.get_height()):
                        c = raw_for_flash.get_at((x, y))
                        if max(c.r, c.g, c.b) > 60:
                            raw_for_flash.set_at((x, y), (255, 255, 255))
                        else:
                            raw_for_flash.set_at((x, y), (0, 0, 0))
                SpriteManager.map_image_flash = pygame.transform.scale(raw_for_flash, (WIDTH, HEIGHT))
            else:
                SpriteManager.map_image_flash = SpriteManager.map_image

        SpriteManager.load_individual_assets(images_path)

    @staticmethod
    def load_individual_assets(path):
        dir_map = {(0, 1): 'r', (0, -1): 'l', (-1, 0): 'u', (1, 0): 'd'}

        #pacman
        try:
            for d_vec, d_suffix in dir_map.items():
                frames = []
                for f in range(1, 3):
                    p = os.path.join(path, f'pacman_{d_suffix}{f}.png')
                    if os.path.exists(p):
                        frames.append(pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24)))
                if frames: SpriteManager.pacman_sprites[d_vec] = frames
        except: pass

        #fantome
        ghost_colors = ['red', 'pink', 'cyan', 'orange']
        try:
            for color in ghost_colors:
                color_dict = {}
                for d_vec, d_suffix in dir_map.items():
                    frames = []
                    for f in range(1, 3):
                        p = os.path.join(path, f'ghost_{color}_{d_suffix}{f}.png')
                        if os.path.exists(p):
                            frames.append(pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24)))
                    if frames: color_dict[d_vec] = frames
                if color_dict: SpriteManager.ghost_sprites[color] = color_dict
        except: pass

        #fantome la superputere
        try:
            SpriteManager.ghost_weak_sprites = []
            for f in range(1, 3):
                p = os.path.join(path, f'ghost_weak{f}.png')
                if os.path.exists(p):
                    SpriteManager.ghost_weak_sprites.append(
                        pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24))
                    )
        except: pass

        #vieti
        try:
            p = os.path.join(path, 'heart_full.png')
            if os.path.exists(p): SpriteManager.heart_full = pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24))
            p = os.path.join(path, 'heart_half.png')
            if os.path.exists(p): SpriteManager.heart_half = pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24))
            p = os.path.join(path, 'heart_empty.png')
            if os.path.exists(p): SpriteManager.heart_empty = pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24))
        except: pass

        #fructe
        try:
            for i in range(1, 5):
                p = os.path.join(path, f'fruit{i}.png')
                if os.path.exists(p): SpriteManager.fruits_sprites.append(pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24)))
        except: pass

        #animatie moarte pacman
        try:
            for i in range(1, 13):
                p = os.path.join(path, f'pacman_die{i}.png')
                if os.path.exists(p): SpriteManager.pacman_die_sprites.append(pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24)))
        except: pass

        #animatie moarte fantome
        try:
            for i in range(1, 4):
                p = os.path.join(path, f'plasm{i}.png')
                if os.path.exists(p): SpriteManager.plasm_sprites.append(pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24)))
        except: pass

        #animatie level up
        try:
            for i in range(1, 6):
                p = os.path.join(path, f'circle{i}.png')
                if os.path.exists(p): SpriteManager.circle_sprites.append(pygame.transform.scale(pygame.image.load(p).convert_alpha(), (24, 24)))
        except: pass
