# Ore veins. Every chunk replays the veins started in the chunks next to it
# (veins are at most ~12 blocks long), so veins continue across borders.
# Only STONE is ever replaced: caves, water, dirt and lava stay untouched.
from core.blocks import STONE, COAL, IRON, GOLD, DIAMOND
from core.noise import Rng

CH = 16
WORLD_H = 96
MIN_SURFACE_COVER = 3
DX = (1, -1, 0, 0, 1, 1, -1, -1)
DY = (0, 0, 1, -1, 1, -1, 1, -1)

# (ore, salt, attempts per chunk, chance %, min size, size spread,
#  height mode, lowest Y, highest Y)
# mode 0 = uniform, 1 = peaks in the middle, 2 = most common at lowest Y
TABLE = (
    (COAL, 1, 4, 100, 5, 6, 0, 3, 80),
    (IRON, 2, 3, 100, 4, 5, 1, 4, 56),
    (GOLD, 3, 2, 55, 3, 4, 2, 2, 34),
    (DIAMOND, 4, 1, 45, 1, 4, 2, 1, 15),
)


def _vein(cols, surface_levels, x0, rng, x, y, size, ore):
    for i in range(size):
        k = x - x0
        if (k >= 0 and k < CH and y >= 1 and y < WORLD_H
                and y < surface_levels[k] - MIN_SURFACE_COVER):
            c = cols[k]
            if c[y] == STONE:
                c[y] = ore
        d = rng.below(8)
        x += DX[d]
        y += DY[d]


def place(cols, cx, surface_levels):
    x0 = cx * CH
    for s in range(cx - 1, cx + 2):
        for t in TABLE:
            rng = Rng(s, t[1], 53)
            span = t[8] - t[7] + 1
            for k in range(t[2]):
                roll = rng.below(100)
                x = s * CH + rng.below(CH)
                if t[6] == 0:
                    y = t[7] + rng.below(span)
                elif t[6] == 1:
                    y = t[7] + (rng.below(span) + rng.below(span)) // 2
                else:
                    a = rng.below(span)
                    b = rng.below(span)
                    if b < a:
                        a = b
                    y = t[7] + a
                size = t[4] + rng.below(t[5])
                if roll < t[3]:
                    _vein(cols, surface_levels, x0, rng, x, y, size, t[0])
