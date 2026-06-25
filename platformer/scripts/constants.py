# Screen
SCREEN_W = 960
SCREEN_H = 540
FPS = 60
TILE_SIZE = 32

# Physics
GRAVITY = 0.6
MAX_FALL_SPEED = 14
JUMP_FORCE = -13
DOUBLE_JUMP_FORCE = -11
WALK_SPEED = 4
DASH_SPEED = 12
DASH_DURATION = 12   # frames
DASH_COOLDOWN = 40  # frames

# Timer
LEVEL_TIME = 60  # seconds

# Colors
WHITE    = (255, 255, 255)
BLACK    = (0,   0,   0)
BLUE     = (80,  180, 255)
DARK     = (20,  20,  35)
GRAY     = (100, 100, 120)
RED      = (220, 60,  60)
GOLD     = (255, 200, 50)
TRANS    = (0,   0,   0,  0)

# Tile IDs (used in map CSVs)
TILE_AIR      = 0
TILE_SOLID    = 1
TILE_PLATFORM = 2  # one-way platform
TILE_GOAL     = 3  # level end trigger
TILE_SPIKE    = 4
