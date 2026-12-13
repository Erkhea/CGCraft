# Lava: a lake on the cave floor near the bottom, pools in deep caverns and
# small pockets. Lava only ever replaces AIR (cave space) and only rests on
# something solid or on more lava, so it never floats and never eats terrain.
from core.blocks import AIR, LAVA, is_solid
from core.noise import Rng

CH = 16
LAVA_LEVEL = 10        # every cave cell at or below this Y is lava


def _fill(cols, x0, xa, xb, level, depth):
    lo = level - depth
    if lo < 1:
        lo = 1
    for wx in range(xa, xb + 1):
        i = wx - x0
        if i < 0 or i >= CH:
            continue
        c = cols[i]
        for y in range(lo, level + 1):
            if c[y] == AIR:
                b = c[y - 1]
                if b == LAVA or is_solid(b):
                    c[y] = LAVA


def place(cols, cx, pools):
    x0 = cx * CH
    for p in pools:                           # pools inside deep caverns
        _fill(cols, x0, p[0], p[1], p[2], 6)
    for s in range(cx - 1, cx + 2):           # small pockets
        rng = Rng(s, 0, 61)
        for k in range(4):
            x = s * CH + rng.below(CH)
            y = 11 + rng.below(30)
            r = 1 + rng.below(2)
            _fill(cols, x0, x - r, x + r, y, 2)
    for c in cols:                            # the lava sea at the bottom
        for y in range(1, LAVA_LEVEL + 1):
            if c[y] == AIR:
                c[y] = LAVA
