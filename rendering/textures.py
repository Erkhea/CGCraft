# 8x8 block textures, built once per block and cached by renderer.py.
from core.blocks import BLOCK_COLORS, BLOCK_EDGES, GRASS, DIRT, STONE, SAND
from core.blocks import WATER, LAVA, LEAVES, BEDROCK, COBBLESTONE
from core.blocks import COAL, IRON, GOLD, DIAMOND
from core.blocks import CRAFTING_TABLE, FURNACE, ORES, LOG_VARIANTS, PLANK_VARIANTS
from core.blocks import LAVA_DOT
from core.blocks import FARMLAND, WHEAT_BLOCKS, CARROT_BLOCKS, POTATO_BLOCKS
from core.blocks import CHEST, NETHERRACK, GLOWSTONE
from core.blocks import QUARTZ_ORE, END_STONE, OBSIDIAN, NETHER_PORTAL, END_PORTAL

SKY = (255, 255, 255)
CAVE_BG = (84, 80, 92)
CAVE_EDGE = (72, 68, 80)

NOISE_A = ((1, 0), (4, 1), (6, 2), (2, 3), (5, 4), (0, 5), (3, 6),
           (6, 6), (1, 2))
NOISE_B = ((3, 0), (0, 1), (5, 2), (1, 4), (4, 5), (2, 6), (6, 3))
STONE_PATTERN = ("..##....", "#..++...", "...##..#", ".++...##",
                 "##....+.", "..###...", ".+..##..", "...#..++")
DIRT_PATTERN = (".#...+..", "...##...", "#....#..", "..+....#",
                "...#..+.", ".##.....", "....#...", "..+...#.")
SAND_PATTERN = ("..+...#.", ".#......", "....+...", "...#..+.",
                ".+......", "......#.", "..#..+..", ".+......")
COBBLE_PATTERN = (".####...", "#####...", "##...###", ".#....##",
                  "###...##", "..####.#", ".#####..", "...##...")
LEAF_PATTERN = ("..++..+.", ".++++##.", "++..+++.", "+.##..++",
                "+++.++++", ".##..++.", "++..++++.", ".+..##.+.")
ORE_PATTERNS = {
    COAL: ("........", ".##.....", ".###....", "..##..##",
           ".....###", "....##..", "...###..", "........"),
    IRON: ("........", "..++....", ".+##....", "..##..+.",
           "....+##.", "...++##.", "........", "........"),
    GOLD: ("........", ".++.....", ".+##....", "..##..++",
           "....+##.", "....++#.", "........", "........"),
    DIAMOND: ("........", "...++...", "..+##...", "...##..+.",
              "....+##.", "....++#.", "........", "........"),
    QUARTZ_ORE: ("........", "..++....", ".+##....", "..##..+.",
                 "....+##.", "...++##.", "........", "........")
}
TABLE_PATTERN = (
    "LLLLLLLL", "LTTLLTTL", "DDDDDDDD", "DD....DD",
    "DL....LD", "DL....LD", "DL....LD", "DDDDDDDD"
)
TABLE_COLORS = {"L": (222, 184, 122), "T": (191, 143, 82),
                "D": (93, 61, 36)}
def _sh(c, n):
    return (max(0, min(255, c[0] + n)), max(0, min(255, c[1] + n)),
            max(0, min(255, c[2] + n)))


def _paint(g, pts, c, y0=0, y1=7):
    for p in pts:
        if p[1] >= y0 and p[1] < y1:
            g[p[1]][p[0]] = c


def _pattern(g, rows, palette, y0=0, y1=8):
    for y in range(len(rows)):
        row = rows[y]
        if y < y0 or y >= y1:
            continue
        for x in range(len(row)):
            symbol = row[x]
            color = palette.get(symbol)
            if color is not None:
                g[y][x] = color


def sprite(key):
    # key 0 = sky, key -1 = cave air, otherwise a block id.
    if key == 0:
        base = SKY
        edge = SKY
    elif key < 0:
        base = CAVE_BG
        edge = CAVE_EDGE
    elif key in ORES or key == QUARTZ_ORE:
        base = BLOCK_COLORS[STONE]
        edge = BLOCK_EDGES[STONE]
    else:
        base = BLOCK_COLORS[key]
        edge = BLOCK_EDGES[key]
    g = [[base] * 8 for _ in range(8)]
    top_edge = edge
    if key == GRASS:
        dirt = BLOCK_COLORS[DIRT]
        for y in range(3, 8):
            g[y] = [dirt] * 8
        for x in (0, 1, 3, 4, 6):
            g[3][x] = base
        _paint(g, NOISE_A, _sh(base, 22), 0, 3)
        _paint(g, NOISE_B, _sh(base, -18), 0, 3)
        _pattern(g, DIRT_PATTERN, {"+": _sh(dirt, 16),
                                   "#": _sh(dirt, -24)}, 4)
        edge = BLOCK_EDGES[DIRT]
        top_edge = BLOCK_EDGES[GRASS]
    elif key == STONE or key in ORES or key == QUARTZ_ORE:
        _pattern(g, STONE_PATTERN, {"+": _sh(base, 18),
                                    "#": _sh(base, -20)})
        if key in ORES or key == QUARTZ_ORE:
            ore = BLOCK_COLORS[key]
            _pattern(g, ORE_PATTERNS[key],
                     {"+": _sh(ore, 35), "#": ore})
    elif key == COBBLESTONE:
        _pattern(g, COBBLE_PATTERN, {".": base, "#": _sh(base, -35)})
        for x, y in ((1, 1), (4, 1), (2, 4), (6, 5), (4, 7)):
            g[y][x] = _sh(base, 24)
    elif key == DIRT:
        _pattern(g, DIRT_PATTERN, {"+": _sh(base, 18),
                                   "#": _sh(base, -25)})
    elif key == SAND:
        _pattern(g, SAND_PATTERN, {"+": _sh(base, 22),
                                   "#": _sh(base, -18)})
    elif key == BEDROCK:
        _pattern(g, ("##..+###", ".##.##..", "##...###", ".+##..##",
                     "###.##..", "..###.##", "##..+###", ".##.##.."),
                 {"+": _sh(base, 40), "#": _sh(base, -35)})
    elif key == LEAVES:
        _pattern(g, LEAF_PATTERN, {"+": _sh(base, 35),
                                   "#": _sh(base, -32)})
    elif key in LOG_VARIANTS:
        _pattern(g, ("..#...#.", "..#...#.", ".+##..#.",
                     "..#...#.", "..#...#.", "#.#...#.",
                     "..#...#.", "..#...#."),
                 {"+": _sh(base, 28), "#": _sh(base, -38)})
        for x, y in ((2, 3), (3, 3), (3, 4), (4, 4)):
            g[y][x] = _sh(base, -10)
    elif key in PLANK_VARIANTS:
        _pattern(g, ("........", "..+.....", "........", "########",
                     "........", ".....+..", "........", "########"),
                 {"+": _sh(base, 22), "#": _sh(base, -35)})
        for x, y in ((1, 2), (6, 5), (4, 1)):
            g[y][x] = _sh(base, 32)
    elif key == WATER:
        _pattern(g, ("........", "..++....", ".++++...", ".....++.",
                     "....++++", "++......", "++++....", "........"),
                 {"+": _sh(base, 35)})
    elif key == LAVA:
        _pattern(g, (".+......", "..++....", ".....+..", "....++..",
                     ".+......", "..++..+.", "....++..", "........"),
                 {"+": LAVA_DOT})
    if key == CRAFTING_TABLE:
        for y in range(8):
            for x in range(8):
                s = TABLE_PATTERN[y][x]
                if s != ".":
                    g[y][x] = TABLE_COLORS[s]
    elif key == FURNACE:
        _pattern(g, ("########", "#++..++#", "#.####.#", "#.#++#.#",
                     "#.#++#.#", "#.####.#", "#......#", "########"),
                 {"#": (43, 45, 50), "+": (88, 91, 98)})
        for y in (3, 4):
            for x in (3, 4):
                g[y][x] = (244, 117, 35)
    elif key == FARMLAND:
        _pattern(g, ("........", ".++++++.", "########", ".++++++.",
                     "########", ".++++++.", "########", "........"),
                 {"+": _sh(base, 22), "#": _sh(base, -28)})
    elif key in WHEAT_BLOCKS + CARROT_BLOCKS + POTATO_BLOCKS:
        if key in WHEAT_BLOCKS:
            stage = WHEAT_BLOCKS.index(key)
            leaf = (74 + stage * 12, 151 + stage * 7, 45)
            crop_color = (220, 187, 56)
        elif key in CARROT_BLOCKS:
            stage = CARROT_BLOCKS.index(key)
            leaf = (58 + stage * 9, 132 + stage * 8, 48)
            crop_color = (238, 126, 48)
        else:
            stage = POTATO_BLOCKS.index(key)
            leaf = (72 + stage * 8, 124 + stage * 9, 47)
            crop_color = (177, 143, 91)
        height = 2 + stage
        if height > 7:
            height = 7
        for y in range(7 - height, 7):
            x = 3 + (y % 3) - 1
            g[y][x] = leaf
            g[y][x + 1] = leaf
        if stage == 7:
            for y in (1, 2):
                g[y][3] = crop_color
                g[y][4] = crop_color
    elif key == CHEST:
        _pattern(g, ("........", ".++++++.", ".######.", ".+....+.",
                     ".+..##+.", ".+....+.", ".######.", "........"),
                 {"+": (178, 112, 50), "#": (92, 48, 24)})
        g[4][3] = g[4][4] = (247, 204, 68)
    elif key == NETHERRACK:
        _pattern(g, ("..##....", ".+..##..", "....+...", "##....#.",
                     "..##....", "...+..##", ".#....+.", "....##.."),
                 {"+": (164, 79, 70), "#": (80, 35, 40)})
    elif key == GLOWSTONE:
        _pattern(g, ("..++..+.", ".+##++..", "++..+##.", ".+##..++",
                     "++..##+.", ".##++..+", "..+##++.", ".+..++.."),
                 {"+": (255, 235, 155), "#": (201, 140, 50)})
    elif key == END_STONE:
        _pattern(g, SAND_PATTERN, {"+": _sh(base, 24),
                                   "#": _sh(base, -18)})
    elif key == OBSIDIAN:
        _pattern(g, ("##......", ".#..++..", "..##....", "....#..+",
                     "...##...", ".+..#...", "....##..", "##......"),
                 {"+": (107, 89, 160), "#": (45, 36, 71)})
    elif key in (NETHER_PORTAL, END_PORTAL):
        portal = (146, 83, 190) if key == NETHER_PORTAL else (29, 22, 43)
        for y in range(1, 7):
            for x in range(1, 7):
                g[y][x] = portal if (x + y) % 3 else _sh(portal, 30)
    for y in range(8):
        g[y][7] = top_edge if y < 3 else edge
    g[7] = [edge] * 8
    return tuple([tuple(r) for r in g])
