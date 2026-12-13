from casioplot import draw_string, set_pixel
from core.blocks import HOTBAR_SLOTS
from rendering.renderer import rect, frame, GREY, EMPTY, BLACK, SCREEN_WIDTH, sky_color
from rendering.renderer import DRAW_OFFSET_X, DRAW_OFFSET_Y, _pixel
from rendering.icons import draw_item
from entities.vitals import MAX_AIR
from core.blocks import tool_max_durability, tool_kind

COORD_X = 4
COORD_WIDTH = 120

ICON_W = 8
ICON_H = 8
ICON_GAP = 1
STATUS_ICONS = 10
STATUS_WIDTH = STATUS_ICONS * ICON_W + (STATUS_ICONS - 1) * ICON_GAP
STATUS_X = SCREEN_WIDTH - STATUS_WIDTH - 4
HEALTH_Y = 0
HUNGER_Y = 9
AIR_Y = 18

SLOT_WIDTH = 34
SLOT_HEIGHT = 20
SLOT_GAP = 3
HOTBAR_WIDTH = HOTBAR_SLOTS * SLOT_WIDTH + (HOTBAR_SLOTS - 1) * SLOT_GAP
HOTBAR_X = (SCREEN_WIDTH - HOTBAR_WIDTH) // 2
HOTBAR_Y = 168

HEART = (
    "##..##..", "########", "########", ".######.",
    "..####..", "...##...", "....#...", "........"
)
DRUMSTICK = (
    "..##....", ".####...", "######..", ".#####BB",
    "..####BB", "...###..", "....#...", "........"
)
BUBBLE = ("..##..", ".#..#.", "#....#", "#....#", ".#..#.", "..##..")

DARK_GREY = (86, 88, 96)
LIGHT_GREY = (172, 174, 180)
HEART_RED = (220, 35, 50)
HEART_LIGHT = (255, 104, 112)
HEART_DARK = (145, 18, 30)
MEAT = (192, 101, 34)
MEAT_LIGHT = (238, 157, 63)
MEAT_DARK = (128, 58, 24)
BONE = (244, 224, 172)
BONE_DARK = (184, 155, 105)
BUBBLE_BLUE = (60, 130, 230)

DIGITS = ("111101101101111", "010110010010111", "111001111100111",
          "111001111001111", "101101111001001", "111100111001111",
          "111100111101111", "111001001001001", "111101111101111",
          "111101111001111")
_ICO = {}      # (kind, state) -> [(dx, dy, colour), ...]


def _number(x, y, n, color):
    for ch in str(n):
        pattern = DIGITS[int(ch)]
        for r in range(5):
            for c in range(3):
                if pattern[r * 3 + c] == "1":
                    _pixel(x + c, y + r, color)
        x += 4


def _icon_color(kind, filled, row, col, cell):
    if kind == 0:
        if filled:
            if row >= 5:
                return HEART_DARK
            return HEART_LIGHT if row == 0 and col < 4 else HEART_RED
        return DARK_GREY if row >= 5 else LIGHT_GREY
    if filled and cell == "B":
        return BONE_DARK if row > 3 else BONE
    if filled:
        if row < 3:
            return MEAT_LIGHT
        return MEAT_DARK if row >= 5 else MEAT
    return LIGHT_GREY if cell == "B" else DARK_GREY


def _icon(kind, state):
    # state: 0 empty, 1 half, 2 full. Built once, then just replayed.
    key = kind * 3 + state
    lst = _ICO.get(key)
    if lst is None:
        lst = []
        pattern = HEART if kind == 0 else DRUMSTICK
        for row in range(ICON_H):
            for col in range(ICON_W):
                cell = pattern[row][col]
                if cell != ".":
                    filled = state == 2 or (state == 1 and col < 4)
                    lst.append((col, row,
                                _icon_color(kind, filled, row, col, cell)))
        _ICO[key] = lst
    return lst


def _put(x, y, lst):
    x += DRAW_OFFSET_X
    y += DRAW_OFFSET_Y
    for p in lst:
        set_pixel(x + p[0], y + p[1], p[2])


def _state(points):
    if points >= 2:
        return 2
    return 1 if points == 1 else 0


def draw_status(health, hunger, air=MAX_AIR):
    rect(STATUS_X - 2, 0, STATUS_WIDTH + 4, 24, sky_color())
    for i in range(STATUS_ICONS):
        x = STATUS_X + i * (ICON_W + ICON_GAP)
        _put(x, HEALTH_Y, _icon(0, _state(health - i * 2)))
        _put(x, HUNGER_Y, _icon(1, _state(hunger - i * 2)))
    if air < MAX_AIR:                           # bubbles only while diving
        right = STATUS_X + (STATUS_ICONS - 1) * (ICON_W + ICON_GAP) + 1
        for i in range((air + 1) // 2):
            bx = right - i * (ICON_W + ICON_GAP)
            for r in range(6):
                for c in range(6):
                    if BUBBLE[r][c] == "#":
                        _pixel(bx + c, AIR_Y + r, BUBBLE_BLUE)


def draw_hotbar(items, counts, selected, damages=None):
    for i in range(HOTBAR_SLOTS):
        x = HOTBAR_X + i * (SLOT_WIDTH + SLOT_GAP)
        y = HOTBAR_Y
        frame(x, y, SLOT_WIDTH, SLOT_HEIGHT,
              BLACK if i == selected else GREY, sky_color())
        item = items[i]
        if item is None:
            rect(x + 4, y + 4, 10, 10, EMPTY)
        else:
            draw_item(item, x + 5, y + 5)
        if damages is not None and tool_kind(item) >= 0:
            maximum = tool_max_durability(item)
            remaining = maximum - damages[i]
            width = remaining * 24 // maximum
            rect(x + 5, y + SLOT_HEIGHT - 3, 24, 1, (120, 35, 35))
            if width > 0:
                rect(x + 5, y + SLOT_HEIGHT - 3, width, 1, (55, 180, 65))
        if counts[i] > 1:
            _number(x + 23, y + 8, counts[i], BLACK)


def coord_text(x, y):
    return "X:" + str(x) + " Y:" + str(y)


def draw_coords(x, y):
    text = coord_text(x, y)
    rect(0, 0, COORD_WIDTH, 12, sky_color())
    draw_string(COORD_X + DRAW_OFFSET_X, 2 + DRAW_OFFSET_Y,
                text, BLACK, "small")


def draw_top_hud(x, y):
    draw_coords(x, y)


def draw_hud(items, counts, selected, x, y, health, hunger, air=MAX_AIR,
             damages=None, show_coordinates=True):
    if show_coordinates:
        draw_top_hud(x, y)
    draw_status(health, hunger, air)
    draw_hotbar(items, counts, selected, damages)


def draw_death():
    rect(92, 60, 200, 60, (60, 10, 10))
    rect(94, 62, 196, 56, (130, 24, 24))
    text = "YOU DIED!"
    draw_string((SCREEN_WIDTH - len(text) * 6) // 2, 74, text,
                (255, 255, 255), "small")
    text = "Press EXE to respawn"
    draw_string((SCREEN_WIDTH - len(text) * 6) // 2, 94, text,
                (255, 220, 220), "small")
