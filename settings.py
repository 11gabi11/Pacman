FPS = 60
TILE_SIZE = 24
ROWS = 31
COLS = 28
WIDTH = COLS * TILE_SIZE
HEIGHT = ROWS * TILE_SIZE

DIFFICULTY_LEVELS = {
    'EASY': {
        'pacman_speed': 3,
        'ghost_speed': 2,
        'chase_radius': 5,
        'power_duration': 10000
    },
    'MEDIUM': {
        'pacman_speed': 2,
        'ghost_speed': 2,
        'chase_radius': 5,
        'power_duration': 7000
    },
    'HARD': {
        'pacman_speed': 2,
        'ghost_speed': 2,
        'chase_radius': 10
    }
}

SOUND_LEVELS = [0, 1, 1.5, 2]

WALL_CHAR   = '#'
FOOD_CHAR   = '.'
EMPTY_CHAR  = ' '
FRUIT_CHAR  = '*'
PACMAN_CHAR = 'P'
GHOST_CHAR  = 'G'
GATE_CHAR   = '-'
