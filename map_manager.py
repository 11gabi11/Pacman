import pygame
from settings import *
from sprite_manager import SpriteManager

class MapManager:
    def __init__(self, filename):
        self.filename = filename
        self.grid = []
        self.food_positions = set()
        self.fruit_positions = {} 
        self.pacman_spawn = None
        self.ghost_spawns = []

    def load_map(self, difficulty='MEDIUM'):
        self.grid = []
        self.food_positions.clear()
        self.fruit_positions.clear()
        self.pacman_spawn = None
        self.ghost_spawns = []
        
        fruit_index = 0
        
        try:
            with open(self.filename, 'r') as f:
                for r_idx, line in enumerate(f):
                    raw = line.strip().split(',')
                    row = []
                    for c_idx, val in enumerate(raw):
                        char = val[0] if val else ' '
                        
                        #interpretez fiecare caracter din CSV
                        if char == FOOD_CHAR:
                            self.food_positions.add((r_idx, c_idx))
                        elif char == FRUIT_CHAR:
                            #la dificultatea hard am eliminat fructele
                            if difficulty == 'HARD':
                                char = FOOD_CHAR
                                self.food_positions.add((r_idx, c_idx))
                            else:
                                self.fruit_positions[(r_idx, c_idx)] = fruit_index
                                fruit_index += 1
                        elif char == PACMAN_CHAR:
                            self.pacman_spawn = (r_idx, c_idx)
                            char = EMPTY_CHAR #inlocuiesc cu spatiu gol in grid
                        elif char == GHOST_CHAR:
                            self.ghost_spawns.append((r_idx, c_idx))
                            char = EMPTY_CHAR
                            
                        row.append(char)
                    
                    while len(row) < COLS:
                        row.append(' ')
                    self.grid.append(row[:COLS])
            
            while len(self.grid) < ROWS:
                self.grid.append([' '] * COLS)
                
        except FileNotFoundError:
            print(f"Nu s-a putut deschide harta: {self.filename}")
            import sys
            sys.exit(1)

    def is_wall(self, r, c):
        if 0 <= r < ROWS:
            c_wrapped = c % COLS
            return self.grid[r][c_wrapped] in [WALL_CHAR, GATE_CHAR]
        return True

    def is_wall_for_ghost(self, r, c, ghost):
        if 0 <= r < ROWS:
            c_wrapped = c % COLS
            char = self.grid[r][c_wrapped]
            if char == WALL_CHAR:
                return True
            if char == GATE_CHAR:
                return ghost.has_left_box
            return False
        return True

    #verific daca este ceva de mancat
    def try_eat_food(self, r, c):
        if (r, c) in self.food_positions:
            self.food_positions.remove((r, c))
            self.grid[r][c] = EMPTY_CHAR
            return "dot"
        elif (r, c) in self.fruit_positions:
            del self.fruit_positions[(r, c)]
            self.grid[r][c] = EMPTY_CHAR
            return "fruit"
        return None

    def get_remaining_food(self):
        return len(self.food_positions) + len(self.fruit_positions)

    #desenez peretii cu alb pentru superputere
    def draw_wall_flash(self, surface):
        for r in range(ROWS):
            for c in range(COLS):
                if self.grid[r][c] == WALL_CHAR:
                    rect = pygame.Rect(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    pygame.draw.rect(surface, (255, 255, 255), rect)

    def draw(self, surface):
        for r in range(ROWS):
            for c in range(COLS):
                rect = pygame.Rect(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                
                if self.is_wall(r, c):
                    if self.grid[r][c] == GATE_CHAR:
                        gate_rect = pygame.Rect(c * TILE_SIZE, r * TILE_SIZE + TILE_SIZE//2 - 2, TILE_SIZE, 4)
                        pygame.draw.rect(surface, (255, 184, 255), gate_rect)
                    
                elif (r, c) in self.fruit_positions:
                    #desenez fructele
                    fruit_idx = self.fruit_positions[(r, c)]
                    if fruit_idx < len(SpriteManager.fruits_sprites):
                        surface.blit(SpriteManager.fruits_sprites[fruit_idx], rect)
                        
                elif self.grid[r][c] == FOOD_CHAR:
                    #desenez punctele
                    center = (c * TILE_SIZE + TILE_SIZE // 2, r * TILE_SIZE + TILE_SIZE // 2)
                    pygame.draw.circle(surface, (255, 255, 255), center, round(TILE_SIZE * 0.15))
