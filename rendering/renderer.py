from casioplot import set_pixel, clear_screen, show_screen
from core.blocks import BEDROCK, BLOCK_IDS
from entities.player import PLAYER_WIDTH, PLAYER_HEIGHT
from world.terrain import WORLD_H
from rendering.skins import skin_rows, SKIN_COLORS, SKIN_COUNT
from rendering.textures import sprite, SKY, CAVE_BG, CAVE_EDGE
import world.world as world

SCREEN_WIDTH = world.SECTION_WIDTH       # 384
SCREEN_HEIGHT = world.SECTION_HEIGHT     # 192
TILE_SIZE = world.TILE_SIZE              # 8
COLS = world.SECTION_COLUMNS             # 48
ROWS = world.VIEW_ROWS                   # 24 rows are on screen at once

# Calibration: if the picture sits a few pixels off on your calculator,
# change these (e.g. DRAW_OFFSET_X = -4). Everything is clipped to the screen.
DRAW_OFFSET_X = 0
DRAW_OFFSET_Y = 0

HUD_HEIGHT = world.HUD_HEIGHT

BLACK = (0, 0, 0)
GREY = (190, 190, 190)
EMPTY = (225, 225, 225)

_NIGHT_SKY_ROW = ((22, 30, 58),) * 8
_NIGHT_SKY = (_NIGHT_SKY_ROW,) * 8
_FALLBACK_LIGHT = (255, 0, 255)
_FALLBACK_DARK = (24, 0, 24)
_FALLBACK_ROW_A = ((_FALLBACK_LIGHT,) * 4
                   + (_FALLBACK_DARK,) * 4)
_FALLBACK_ROW_B = ((_FALLBACK_DARK,) * 4
                   + (_FALLBACK_LIGHT,) * 4)
_FALLBACK_SPRITE = (_FALLBACK_ROW_A, _FALLBACK_ROW_B) * 4

# The view: which section is on screen and the world Y of its top row.
# Screen (col, row) <-> world (x, y):  x = _base + col,  y = _cam - row.
_base = world.base(0)
_cam = ROWS - 1
_skin_index = 0
_night = False
_reduced_effects = False
_SPR = {}        # block id (0 = sky, -1 = cave air) -> 8x8 colour grid
_PSPR = {}       # (skin, facing, frame) -> [(dx, dy, colour), ...]


def set_skin(index):
    global _skin_index
    if (not isinstance(index, int) or isinstance(index, bool)
            or index < 0 or index >= SKIN_COUNT):
        index = 0
    _skin_index = index


def set_night(night):
    global _night
    if _night != night:
        _night = night
        _SPR.pop(0, None)


def set_reduced_effects(enabled):
    global _reduced_effects
    if _reduced_effects != enabled:
        _reduced_effects = enabled
        _SPR.pop(0, None)


def sky_color():
    if _night and not _reduced_effects:
        return (22, 30, 58)
    return (255, 255, 255)


def _pixel(x, y, color):
    x += DRAW_OFFSET_X
    y += DRAW_OFFSET_Y
    if x >= 0 and x < SCREEN_WIDTH and y >= 0 and y < SCREEN_HEIGHT:
        set_pixel(x, y, color)


def _rect(x, y, w, h, color):
    x += DRAW_OFFSET_X
    y += DRAW_OFFSET_Y
    x1 = x + w
    y1 = y + h
    if x < 0:
        x = 0
    if y < 0:
        y = 0
    if x1 > SCREEN_WIDTH:
        x1 = SCREEN_WIDTH
    if y1 > SCREEN_HEIGHT:
        y1 = SCREEN_HEIGHT
    for yy in range(y, y1):
        for xx in range(x, x1):
            set_pixel(xx, yy, color)


rect = _rect


def frame(x, y, w, h, border, fill):
    # Filled box with a 1px border; every pixel is written exactly once.
    _rect(x + 1, y + 1, w - 2, h - 2, fill)
    _rect(x, y, w, 1, border)
    _rect(x, y + h - 1, w, 1, border)
    _rect(x, y + 1, 1, h - 2, border)
    _rect(x + w - 1, y + 1, 1, h - 2, border)


def set_view(section_x, cam_row):
    global _base, _cam
    _base = world.base(section_x)
    _cam = cam_row


def screen_row(world_y):
    return _cam - world_y


def spr(key):
    if not isinstance(key, int) or isinstance(key, bool):
        print("Invalid texture key: " + str(key))
        return _FALLBACK_SPRITE
    if key == 0 and _night and not _reduced_effects:
        return _NIGHT_SKY
    s = _SPR.get(key)
    if s is None:
        if key != -1 and key not in BLOCK_IDS:
            print("Invalid texture key: " + str(key))
            s = _FALLBACK_SPRITE
        else:
            s = sprite(key)
            if not _valid_sprite(s):
                print("Invalid texture shape for key: " + str(key))
                s = _FALLBACK_SPRITE
        _SPR[key] = s
    return s


def _valid_sprite(s):
    if not isinstance(s, tuple) or len(s) != 8:
        return False
    for row in s:
        if not isinstance(row, tuple) or len(row) != 8:
            return False
        for color in row:
            if not isinstance(color, tuple) or len(color) != 3:
                return False
    return True


def blit(s, sx, sy, x0=0, y0=0, x1=8, y1=8):
    # Draw (a sub-rectangle of) an 8x8 sprite at pixel (sx, sy), clipped.
    sx += DRAW_OFFSET_X
    sy += DRAW_OFFSET_Y
    if sx + x0 < 0:
        x0 = -sx
    if sx + x1 > SCREEN_WIDTH:
        x1 = SCREEN_WIDTH - sx
    if sy + y0 < 0:
        y0 = -sy
    if sy + y1 > SCREEN_HEIGHT:
        y1 = SCREEN_HEIGHT - sy
    if x0 < 0:
        x0 = 0
    if y0 < 0:
        y0 = 0
    if x1 > TILE_SIZE:
        x1 = TILE_SIZE
    if y1 > TILE_SIZE:
        y1 = TILE_SIZE
    if x0 >= x1 or y0 >= y1:
        return
    for oy in range(y0, y1):
        r = s[oy]
        py = sy + oy
        for ox in range(x0, x1):
            set_pixel(sx + ox, py, r[ox])


def draw_tile(col, row, block_id, ax0=0, ay0=0, ax1=8, ay1=8):
    # One block at screen (col, row); ax0..ay1 limit it to a sub-rectangle
    # (used to erase only the player's area).
    if block_id == 0:
        # Air: sky at/above the ground, dark background below it (caves).
        if world.surface_at(_base + col) > _cam - row:
            block_id = -1
    blit(spr(block_id), col * TILE_SIZE, row * TILE_SIZE, ax0, ay0, ax1, ay1)


def draw_section(section_x, cam_row):
    # Full redraw of the visible rows only (24 rows x 48 columns).
    set_view(section_x, cam_row)
    clear_screen()
    if _night and not _reduced_effects:
        _rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, sky_color())
    cave = spr(-1)
    for col in range(COLS):
        wx = _base + col
        column = world.column(wx)
        surf = world.surface_at(wx)
        sx = col * TILE_SIZE
        for row in range(ROWS):
            wy = _cam - row
            if wy >= WORLD_H:
                continue                    # open sky is the cleared screen
            if wy < 0:
                block_id = BEDROCK
            else:
                block_id = column[wy]
            if block_id:
                blit(spr(block_id), sx, row * TILE_SIZE)
            elif wy < surf:
                blit(cave, sx, row * TILE_SIZE)


def draw_cursor(col, row, stage):
    x = col * TILE_SIZE
    y = row * TILE_SIZE
    _rect(x, y, TILE_SIZE, 1, BLACK)
    _rect(x, y + TILE_SIZE - 1, TILE_SIZE, 1, BLACK)
    _rect(x, y + 1, 1, TILE_SIZE - 2, BLACK)
    _rect(x + TILE_SIZE - 1, y + 1, 1, TILE_SIZE - 2, BLACK)
    if stage > 0:
        # Crack lines grow with the break progress (0..8).
        n = stage
        if n > 8:
            n = 8
        for i in range(n):
            _pixel(x + 1 + (i * 3) % 6, y + 1 + (i * 5) % 6, BLACK)
            _pixel(x + 2 + (i * 3) % 5, y + 1 + (i * 5) % 6, BLACK)


def player_top(player_y):
    # Screen y of the player's head for feet height player_y.
    return (_cam + 1) * TILE_SIZE - (player_y + PLAYER_HEIGHT)


def _player_pixels(skin, facing, frame_no):
    if (not isinstance(skin, int) or isinstance(skin, bool)
            or skin < 0 or skin >= SKIN_COUNT):
        skin = 0
    if (not isinstance(frame_no, int) or isinstance(frame_no, bool)
            or frame_no not in (0, 1)):
        frame_no = 0
    if facing not in (-1, 1):
        facing = 1
    key = (skin, facing, frame_no)
    p = _PSPR.get(key)
    if p is None:
        rows = skin_rows(skin, frame_no)
        colors = SKIN_COLORS[skin]
        p = []
        for r in range(PLAYER_HEIGHT):
            line = rows[r]
            for c in range(PLAYER_WIDTH):
                sc = c
                if facing < 0:
                    sc = PLAYER_WIDTH - 1 - c
                ch = line[sc]
                if ch != ".":
                    p.append((c, r, colors[ch]))
        _PSPR[key] = p
    return p


def draw_player(player):
    sx = player.x + DRAW_OFFSET_X
    sy = player_top(player.y) + DRAW_OFFSET_Y
    for p in _player_pixels(_skin_index, player.facing, player.frame):
        x = sx + p[0]
        y = sy + p[1]
        if x >= 0 and x < SCREEN_WIDTH and y >= 0 and y < SCREEN_HEIGHT:
            set_pixel(x, y, p[2])


def erase_player(old_x, old_y):
    # Redraw only the part of each block the player was covering.
    sy = player_top(old_y)
    col0 = old_x // TILE_SIZE
    col1 = (old_x + PLAYER_WIDTH - 1) // TILE_SIZE
    row0 = sy // TILE_SIZE
    row1 = (sy + PLAYER_HEIGHT - 1) // TILE_SIZE
    if col0 < 0:
        col0 = 0
    if col1 > COLS - 1:
        col1 = COLS - 1
    if row0 < 0:
        row0 = 0
    if row1 > ROWS - 1:
        row1 = ROWS - 1
    for row in range(row0, row1 + 1):
        ay0 = sy - row * TILE_SIZE
        if ay0 < 0:
            ay0 = 0
        ay1 = sy + PLAYER_HEIGHT - row * TILE_SIZE
        if ay1 > TILE_SIZE:
            ay1 = TILE_SIZE
        for col in range(col0, col1 + 1):
            ax0 = old_x - col * TILE_SIZE
            if ax0 < 0:
                ax0 = 0
            ax1 = old_x + PLAYER_WIDTH - col * TILE_SIZE
            if ax1 > TILE_SIZE:
                ax1 = TILE_SIZE
            draw_tile(col, row, world.block_at(_base + col, _cam - row),
                      ax0, ay0, ax1, ay1)


def show():
    show_screen()
