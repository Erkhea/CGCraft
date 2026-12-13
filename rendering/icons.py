# Item icons shared by the hotbar and the inventory screen.
from core.blocks import tool_kind, tool_tier, is_block
from core.blocks import armor_slot, armor_material
from inventory.items import ITEM_ICONS, ITEM_ICON_COLORS, TOOL_ICONS, TOOL_COLORS
from inventory.items import HANDLE
from rendering.renderer import blit, spr, _pixel

ARMOR_ICONS = (
    (".######.", "########", "########", "##....##",
     "##....##", "........", "........", "........"),
    ("##....##", "########", "########", ".######.",
     ".######.", ".######.", ".######.", "........"),
    ("########", "########", "###..###", "###..###",
     "###..###", "##....##", "##....##", "##....##"),
    ("........", "........", "##....##", "##....##",
     "##....##", "##....##", "########", "########")
)
ARMOR_COLORS = ((160, 112, 70), (214, 218, 224),
                (250, 214, 40), (78, 238, 230))
def _shade(color, amount):
    return tuple(max(0, min(255, component + amount)) for component in color)


TOOL_PAL = []
for _color in TOOL_COLORS:
    TOOL_PAL.append({"h": _color, "H": _shade(_color, 46),
                     "d": _shade(_color, -55), "s": HANDLE,
                     "t": _shade(HANDLE, 36), "D": _shade(HANDLE, -48)})
ITEM_PAL = {}
for _i in ITEM_ICON_COLORS:
    _color = ITEM_ICON_COLORS[_i]
    ITEM_PAL[_i] = {"#": _color, "+": _shade(_color, 42),
                    "-": _shade(_color, -48)}


def _paint(pattern, x, y, palette):
    for r in range(8):
        line = pattern[r]
        for c in range(8):
            ch = line[c]
            if ch != ".":
                _pixel(x + c, y + r, palette[ch])


def _paint_item(pattern, x, y, palette):
    for r in range(8):
        for c in range(8):
            symbol = pattern[r][c]
            if symbol == "#":
                exposed = (r == 0 or c == 0 or r == 7 or c == 7
                           or pattern[r - 1][c] == "."
                           or pattern[r + 1][c] == "."
                           or pattern[r][c - 1] == "."
                           or pattern[r][c + 1] == ".")
                if exposed:
                    symbol = "+" if r + c < 7 else "-"
            if symbol != ".":
                _pixel(x + c, y + r, palette[symbol])


def draw_item(item, x, y):
    # 8x8 icon with its top-left corner at (x, y).
    if item is None:
        return
    if is_block(item):
        blit(spr(item), x, y)
    elif tool_kind(item) >= 0:
        _paint(TOOL_ICONS[tool_kind(item)], x, y, TOOL_PAL[tool_tier(item)])
    elif armor_slot(item) >= 0:
        palette = {"#": ARMOR_COLORS[armor_material(item)]}
        _paint(ARMOR_ICONS[armor_slot(item)], x, y, palette)
    elif item in ITEM_ICONS:
        _paint_item(ITEM_ICONS[item], x, y, ITEM_PAL[item])
